import { json, getJson, originOk } from "./_util.js";

// GET /api/search?q=reliance  ->  [{symbol, name, exchange}]  (NSE/BSE equities and ETFs only)
export async function onRequestGet({ request }) {
  if (!originOk(request)) return json({ error: "forbidden" }, 403);
  const q = (new URL(request.url).searchParams.get("q") || "").trim().slice(0, 40);
  if (q.length < 2) return json({ results: [] });
  try {
    const d = await getJson(`https://query2.finance.yahoo.com/v1/finance/search?q=${encodeURIComponent(q)}&quotesCount=10&newsCount=0&lang=en-IN&region=IN`);
    const results = (d.quotes || [])
      .filter((x) => x.symbol && /\.(NS|BO)$/.test(x.symbol) && (x.quoteType === "EQUITY" || x.quoteType === "ETF"))
      .slice(0, 8)
      .map((x) => ({ symbol: x.symbol, name: x.longname || x.shortname || x.symbol, exchange: x.symbol.endsWith(".NS") ? "NSE" : "BSE" }));
    return json({ results }, 200, 300);
  } catch (e) {
    return json({ results: [], error: "search unavailable" }, 200, 20);
  }
}
