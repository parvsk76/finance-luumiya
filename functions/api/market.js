import { json, chart, originOk } from "./_util.js";

// GET /api/market -> same shape as data/market.json so the existing market cards work unchanged.
const LIST = [["Nifty 50", "^NSEI"], ["Sensex", "^BSESN"], ["Bank Nifty", "^NSEBANK"], ["USD/INR", "INR=X"], ["Gold (USD/oz)", "GC=F"], ["Brent Crude", "BZ=F"]];
export async function onRequestGet({ request }) {
  if (!originOk(request)) return json({ error: "forbidden" }, 403);
  const out = await Promise.all(LIST.map(async ([name, sym]) => {
    try {
      const r = await chart(sym, "5d", "1d"), m = r.meta;
      if (!m || !isFinite(m.regularMarketPrice)) return null;
      return { name, symbol: sym, price: m.regularMarketPrice, prevClose: m.chartPreviousClose || m.previousClose, time: m.regularMarketTime };
    } catch (e) { return null; }
  }));
  const indices = out.filter(Boolean);
  if (!indices.length) return json({ updated: null, indices: [] }, 200, 20);
  return json({ updated: new Date().toISOString(), indices }, 200, 60);
}
