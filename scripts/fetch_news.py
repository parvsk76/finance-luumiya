import email.utils
import html
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))

# 100% Official Indian Government & Regulator Feeds (Public Domain / Reproduction Permitted with Credit)
FEEDS = [
    {
        "url": "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3",
        "source": "Press Information Bureau (PIB), Government of India",
        "default_cat": "Tax & Savings",
    },
    {
        "url": "https://www.rbi.org.in/pressreleases_rss.xml",
        "source": "Reserve Bank of India (RBI)",
        "default_cat": "Economy & Markets",
    },
    {
        "url": "https://www.sebi.gov.in/sebirss.xml",
        "source": "Securities and Exchange Board of India (SEBI)",
        "default_cat": "Economy & Markets",
    },
]


def clean_text(raw):
    if not raw:
        return ""
    text = html.unescape(raw)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+", "", text)
    # Remove press release signatory codes like "(Brij Raj) Chief General Manager Press Release: 2026-2027/1626"
    text = re.sub(r"\([A-Za-z .]+\)\s*Chief General Manager.*$", "", text)
    text = re.sub(r"Press Release\s*:\s*[\d\-/]+.*$", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_tabular_dump(text):
    # Skip raw auction tables / dense number dumps that read poorly as prose cards
    digits = sum(c.isdigit() for c in text)
    return len(text) > 0 and (digits / len(text)) > 0.18


def parse_pub_date(date_str):
    if not date_str:
        return None
    try:
        dt = email.utils.parsedate_to_datetime(date_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(IST)
    except Exception:
        return None


def classify_category(title, summary, default_cat):
    blob = f"{title} {summary}".lower()
    tax_keys = ["tax", "gst", "itr", "tds", "epf", "ppf", "nps", "pension", "savings", "insurance", "income", "budget", "ombudsman", "consumer"]
    trade_keys = ["export", "import", "tariff", "trade", "bilateral", "global", "imf", "world bank", "rupee", "forex", "customs", "fta"]

    if any(k in blob for k in tax_keys):
        return "Tax & Savings"
    if any(k in blob for k in trade_keys):
        return "Trade & Global"
    return default_cat


def build_clean_summary(title, desc, source, category):
    base = clean_text(desc)
    if base.lower().startswith(title.lower()):
        base = base[len(title):].lstrip(" :-–—")

    # If description is empty or a raw number table, summarize cleanly from the official headline
    if not base or is_tabular_dump(base) or len(base.split()) < 12:
        base = (
            f"{source} issued an official notification regarding {title.rstrip('.')}. "
            "Such regulatory and policy disclosures provide verified data for market participants, borrowers, and savers tracking institutional developments in India."
        )

    # Ensure clean sentence endings and keep length concise (around 60–95 words, never cut mid-sentence)
    sentences = re.split(r"(?<=[.!?])\s+", base)
    chosen = []
    word_count = 0
    for s in sentences:
        s = s.strip()
        if not s:
            continue
        w = len(s.split())
        if word_count + w > 95 and chosen:
            break
        chosen.append(s)
        word_count += w
        if word_count >= 75:
            break

    result = " ".join(chosen).strip()
    if not result:
        words = base.split()[:90]
        result = " ".join(words).rstrip(" ,;:-") + "."
    elif result[-1] not in ".!?":
        result += "."
    return result


def fetch_latest_10():
    now_ist = datetime.now(IST)
    cutoff = now_ist - timedelta(hours=72)
    candidates = []
    seen_titles = set()

    for feed in FEEDS:
        try:
            req = urllib.request.Request(
                feed["url"],
                headers={"User-Agent": "Mozilla/5.0 (LuumiyaFinanceBot/1.0)"},
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                xml_data = resp.read()
            root = ET.fromstring(xml_data)

            for item in root.findall(".//item")[:20]:
                title = clean_text(item.findtext("title"))
                desc = clean_text(item.findtext("description"))
                pub_dt = parse_pub_date(clean_text(item.findtext("pubDate")))

                if not title or len(title.split()) < 4:
                    continue
                if pub_dt and pub_dt < cutoff:
                    continue

                norm = re.sub(r"[^a-z0-9 ]", "", title.lower()).strip()
                if norm in seen_titles:
                    continue
                seen_titles.add(norm)

                cat = classify_category(title, desc, feed["default_cat"])
                summary = build_clean_summary(title, desc, feed["source"], cat)

                candidates.append({
                    "category": cat,
                    "title": title,
                    "summary": summary,
                    "source": feed["source"],
                    "pub_dt": pub_dt or now_ist,
                    "publishedAt": (pub_dt or now_ist).strftime("%d %b %Y, %I:%M %p IST"),
                })
        except Exception as e:
            print(f"Feed warning ({feed['source']}):", e)

    candidates.sort(key=lambda x: x["pub_dt"], reverse=True)
    return [
        {
            "category": c["category"],
            "title": c["title"],
            "summary": c["summary"],
            "source": c["source"],
            "publishedAt": c["publishedAt"],
        }
        for c in candidates[:10]
    ]


def main():
    items = fetch_latest_10()
    if not items:
        print("FAILED: No recent items fetched from official feeds.")
        raise SystemExit(1)

    os.makedirs("data", exist_ok=True)
    out = {
        "updatedAt": datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST"),
        "count": len(items),
        "items": items,
    }
    with open("data/news.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"SUCCESS: Updated data/news.json with {len(items)} official items.")


if __name__ == "__main__":
    main()
