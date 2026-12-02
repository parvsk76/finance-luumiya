import email.utils
import html
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))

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

# Skip individual recovery/PAN notices and raw auction tables not useful for general readers
SKIP_PATTERNS = re.compile(
    r"(notice of attachment|release order|recovery certificate|appeal no\.|proclamation of sale|"
    r"pan\s*:|defaulter|corrigendum to notice|treasury bills:\s*full auction result|"
    r"government stock.*auction result|state development loans.*auction result)",
    re.IGNORECASE,
)


def clean_text(raw):
    if not raw:
        return ""
    text = html.unescape(raw)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"\([A-Za-z .]+\)\s*Chief General Manager.*$", "", text)
    text = re.sub(r"Press Release\s*:\s*[\d\-/]+.*$", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_tabular_dump(text):
    digits = sum(c.isdigit() for c in text)
    return len(text) > 0 and (digits / len(text)) > 0.16


def parse_pub_date(date_str, now_ist):
    if not date_str:
        return now_ist
    try:
        dt = email.utils.parsedate_to_datetime(date_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=IST)
        else:
            dt = dt.astimezone(IST)
        # RBI RSS often labels IST wall-clock time as GMT (+05:30 ahead)
        while dt > now_ist + timedelta(minutes=5):
            dt = dt - timedelta(hours=5, minutes=30)
        return dt
    except Exception:
        return now_ist


def classify_category(title, summary, default_cat):
    blob = f"{title} {summary}".lower()
    tax_keys = ["tax", "gst", "itr", "tds", "epf", "ppf", "nps", "pension", "savings", "insurance", "income", "budget", "ombudsman", "consumer", "deposit"]
    trade_keys = ["export", "import", "tariff", "trade", "bilateral", "global", "imf", "world bank", "rupee", "forex", "customs", "fta"]

    if any(k in blob for k in tax_keys):
        return "Tax & Savings"
    if any(k in blob for k in trade_keys):
        return "Trade & Global"
    return default_cat


def build_clean_summary(title, desc):
    base = clean_text(desc)
    if base.lower().startswith(title.lower()):
        base = base[len(title):].lstrip(" :-–—")

    # Skip items that don't have a real descriptive paragraph in the official feed
    if not base or is_tabular_dump(base) or len(base.split()) < 18:
        return ""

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
        if word_count >= 70:
            break

    result = " ".join(chosen).strip()
    if len(result.split()) < 18:
        return ""
    if result[-1] not in ".!?":
        result += "."
    return result


def fetch_latest_10():
    now_ist = datetime.now(IST)
    cutoff = now_ist - timedelta(days=7)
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

            for item in root.findall(".//item")[:35]:
                title = clean_text(item.findtext("title"))
                desc = clean_text(item.findtext("description"))
                pub_dt = parse_pub_date(clean_text(item.findtext("pubDate")), now_ist)

                if not title or len(title.split()) < 4:
                    continue
                if SKIP_PATTERNS.search(title):
                    continue
                if pub_dt < cutoff:
                    continue

                norm = re.sub(r"[^a-z0-9 ]", "", title.lower()).strip()
                if norm in seen_titles:
                    continue
                seen_titles.add(norm)

                summary = build_clean_summary(title, desc)
                if not summary:
                    continue

                cat = classify_category(title, summary, feed["default_cat"])
                candidates.append({
                    "category": cat,
                    "title": title,
                    "summary": summary,
                    "source": feed["source"],
                    "pub_dt": pub_dt,
                    "publishedAt": pub_dt.strftime("%d %b %Y, %I:%M %p IST"),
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
        print("FAILED: No qualifying official items fetched.")
        raise SystemExit(1)

    os.makedirs("data", exist_ok=True)
    out = {
        "updatedAt": datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST"),
        "count": len(items),
        "items": items,
    }
    with open("data/news.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"SUCCESS: Updated data/news.json with {len(items)} clean official items.")


if __name__ == "__main__":
    main()
