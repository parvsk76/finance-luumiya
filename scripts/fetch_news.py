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
        "url": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
        "source": "The Economic Times Markets",
        "default_cat": "Economy & Markets",
    },
    {
        "url": "https://www.livemint.com/rss/markets",
        "source": "Mint Markets",
        "default_cat": "Economy & Markets",
    },
    {
        "url": "https://www.livemint.com/rss/money",
        "source": "Mint Personal Finance",
        "default_cat": "Tax & Savings",
    },
]


def clean_text(raw):
    if not raw:
        return ""
    text = html.unescape(raw)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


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
    tax_keys = ["tax", "gst", "itr", "tds", "epf", "ppf", "nps", "pension", "savings", "insurance", "income tax", "budget", "cess"]
    trade_keys = ["export", "import", "tariff", "trade", "fed", "crude", "oil", "dollar", "forex", "global", "imf", "world bank", "rupee"]

    if any(k in blob for k in tax_keys):
        return "Tax & Savings"
    if any(k in blob for k in trade_keys):
        return "Trade & Global"
    return default_cat


def format_80_to_100_words(title, desc, source, category):
    base = clean_text(desc)
    # Remove duplicate headline prefix if RSS repeats title inside description
    if base.lower().startswith(title.lower()):
        base = base[len(title):].lstrip(" :-–—")

    # Add neutral investor context if RSS snippet is shorter than 80 words
    context_map = {
        "Economy & Markets": (
            f" Reported by {source}, this market update reflects shifting liquidity, institutional flows, "
            "and sector sentiment across Indian equities and fixed-income benchmarks. Retail investors tracking "
            "broad index funds, banking stocks, and debt yields should watch official notifications and daily closing "
            "trends before adjusting their asset allocation."
        ),
        "Tax & Savings": (
            f" According to {source}, this policy and personal finance update affects household savings, "
            "tax compliance, or long-term wealth planning in India. Taxpayers and savers should verify applicable "
            "thresholds, assessment year rules, and official circulars before making fresh investment or filing decisions."
        ),
        "Trade & Global": (
            f" As reported by {source}, external trade flows, currency movements, and global macroeconomic signals "
            "directly influence Indian inflation, import costs, and export-oriented sectors. Investors should factor "
            "these broader macro cues into diversified portfolios rather than reacting to short-term volatility."
        ),
    }

    combined = f"{base} {context_map.get(category, '')}".strip()
    words = combined.split()

    if len(words) > 100:
        trimmed = " ".join(words[:98]).rstrip(" ,;:-")
        if not trimmed.endswith("."):
            trimmed += "."
        return trimmed

    return " ".join(words)


def fetch_latest_10():
    now_ist = datetime.now(IST)
    cutoff = now_ist - timedelta(hours=36)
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

            for item in root.findall(".//item")[:15]:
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
                summary = format_80_to_100_words(title, desc, feed["source"], cat)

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

    # Sort newest first and keep strictly top 10 (older items are automatically dropped)
    candidates.sort(key=lambda x: x["pub_dt"], reverse=True)
    top10 = []
    for c in candidates[:10]:
        top10.append({
            "category": c["category"],
            "title": c["title"],
            "summary": c["summary"],
            "source": c["source"],
            "publishedAt": c["publishedAt"],
        })
    return top10


def main():
    items = fetch_latest_10()
    if not items:
        print("FAILED: No recent items fetched from feeds.")
        raise SystemExit(1)

    os.makedirs("data", exist_ok=True)
    out = {
        "updatedAt": datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST"),
        "count": len(items),
        "items": items,
    }
    with open("data/news.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"SUCCESS: Updated data/news.json with {len(items)} latest items.")


if __name__ == "__main__":
    main()
