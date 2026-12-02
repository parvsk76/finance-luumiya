import json
import os
import re
import urllib.request
from datetime import datetime, timedelta, timezone

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
IST = timezone(timedelta(hours=5, minutes=30))


def generate_same_day_news():
    if not GEMINI_API_KEY:
        print("GEMINI_API_KEY missing.")
        return []

    today_str = datetime.now(IST).strftime("%d %B %Y")
    prompt = f"""
You are a senior Indian personal finance editor writing for an educational finance website (finance.luumiya.com).
Using Google Search, find the top 10 most important, real, and verified Indian financial, stock market (Nifty/Sensex/SEBI), banking (RBI), income tax/GST, or global trade news developments from today ({today_str}) or the last 24 hours.

For each of the 10 news items, write an original, factual, neutral summary in plain Indian English for everyday investors.

Return ONLY a valid JSON array of up to 10 objects (no markdown fences, no extra text). Each object must have these exact keys:
- "category": Must be one of "Economy & Markets", "Tax & Savings", or "Trade & Global"
- "title": Crisp, factual headline (10 to 14 words, no clickbait)
- "summary": Strictly 80 to 100 words explaining what happened and why it matters to Indian investors or taxpayers. Completely original wording, no copied sentences.
- "source": Official or primary news source name (e.g., "Reserve Bank of India (RBI)", "Press Information Bureau (PIB)", "SEBI", "NSE India", "The Economic Times", "Mint", "Business Standard")

Ensure a balanced mix across "Economy & Markets", "Tax & Savings", and "Trade & Global".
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
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        raw_text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.IGNORECASE).strip()
        items = json.loads(raw_text)

        if isinstance(items, dict) and isinstance(items.get("items"), list):
            items = items["items"]

        if not isinstance(items, list):
            print("Unexpected JSON structure from Gemini.")
            return []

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
    except Exception as e:
        print("Gemini news generation error:", e)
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
        print(f"Saved {len(items)} fresh items to data/news.json")
    else:
        print("Generation failed; keeping existing data/news.json")


if __name__ == "__main__":
    main()
