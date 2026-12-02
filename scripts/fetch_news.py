import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
IST = timezone(timedelta(hours=5, minutes=30))


def generate_same_day_news():
    if not GEMINI_API_KEY:
        print("ERROR: GEMINI_API_KEY environment variable is empty or missing.")
        return []

    today_str = datetime.now(IST).strftime("%d %B %Y")
    prompt = f"""
You are a senior Indian personal finance editor writing for finance.luumiya.com.
Using Google Search, find 10 real, verified Indian financial, stock market (Nifty/Sensex/SEBI), banking (RBI), income tax/GST, or global trade news developments from today ({today_str}) or the last 24 hours.

For each of the 10 news items, write an original, factual, neutral summary in plain Indian English.

Return ONLY a valid JSON array of 10 objects (no markdown fences, no commentary before or after). Each object must have these exact keys:
- "category": Must be one of "Economy & Markets", "Tax & Savings", or "Trade & Global"
- "title": Crisp, factual headline (10 to 14 words, no clickbait)
- "summary": Strictly 80 to 100 words explaining what happened and why it matters to Indian investors or taxpayers. Completely original wording.
- "source": Official or primary news source name (e.g., "Reserve Bank of India (RBI)", "Press Information Bureau (PIB)", "SEBI", "NSE India", "The Economic Times", "Mint", "Business Standard")
"""

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "tools": [{"google_search": {}}],
        "generationConfig": {
            "temperature": 0.2,
        },
    }

    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        raw_text = "".join(p.get("text", "") for p in parts).strip()

        # Extract JSON array even if Gemini adds extra text around it
        match = re.search(r"\[[\s\S]*\]", raw_text)
        if not match:
            print("ERROR: No JSON array found in Gemini response:", raw_text[:400])
            return []

        items = json.loads(match.group(0))
        valid_cats = {"Economy & Markets", "Tax & Savings", "Trade & Global"}
        now_label = datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST")
        cleaned = []

        for item in items:
            if not isinstance(item, dict):
                continue
            cat = str(item.get("category", "")).strip()
            title = str(item.get("title", "")).strip()
            summary = str(item.get("summary", "")).strip()
            source = str(item.get("source", "")).strip()

            if cat in valid_cats and title and summary and source:
                cleaned.append({
                    "category": cat,
                    "title": title,
                    "summary": summary,
                    "source": source,
                    "publishedAt": now_label,
                })
            if len(cleaned) >= 10:
                break

        return cleaned
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        print(f"HTTP Error {e.code}: {err_body[:500]}")
        return []
    except Exception as e:
        print("Gemini news generation error:", repr(e))
        return []


def main():
    items = generate_same_day_news()
    if items:
        os.makedirs("data", exist_ok=True)
        out = {
            "updatedAt": datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST"),
            "count": len(items),
            "items": items[:10],
        }
        with open("data/news.json", "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"SUCCESS: Saved {len(items)} fresh items to data/news.json")
    else:
        print("FAILED: No items generated; data/news.json not updated.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
