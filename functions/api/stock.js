import { json, chart, getText, getJson, originOk, SYMBOL_RE, UA } from "./_util.js";

// GET /api/stock?symbol=RELIANCE.NS
// Returns quote + 1y daily history + best-effort fundamentals + recent headlines. Every optional block fails soft.

let crumbCache = null; // { crumb, cookie, exp } kept in the isolate between requests

async function getCrumb() {
  if (crumbCache && crumbCache.exp > Date.now()) return crumbCache;
  const r1 = await fetch("https://fc.yahoo.com", { headers: { "User-Agent": UA }, redirect: "manual" });
  const raw = r1.headers.get("set-cookie") || "";
  const cookie = raw.split(",").map((s) => s.split(";")[0].trim()).filter((s) => /^A\d?=/.test(s) || /^A3=/.test(s)).join("; ");
  if (!cookie) throw new Error("no cookie");
  const r2 = await fetch("https://query1.finance.yahoo.com/v1/test/getcrumb", { headers: { "User-Agent": UA, Cookie: cookie } });
  const crumb = (await r2.text()).trim();
  if (!r2.ok || !crumb || crumb.length > 40 || /</.test(crumb)) throw new Error("no crumb");
  crumbCache = { crumb, cookie, exp: Date.now() + 50 * 60 * 1000 };
  return crumbCache;
}

const raw = (o) => (o && typeof o === "object" ? (o.raw !== undefined ? o.raw : null) : (o === undefined ? null : o));

async function fundamentals(symbol) {
  const { crumb, cookie } = await getCrumb();
  const mods = "price,summaryDetail,defaultKeyStatistics,financialData,assetProfile";
  const d = await getJson(`https://query1.finance.yahoo.com/v10/finance/quoteSummary/${encodeURIComponent(symbol)}?modules=${mods}&crumb=${encodeURIComponent(crumb)}`, 6000, { Cookie: cookie });
  const r = d.quoteSummary && d.quoteSummary.result && d.quoteSummary.result[0];
  if (!r) throw new Error("none");
  const sd = r.summaryDetail || {}, ks = r.defaultKeyStatistics || {}, fd = r.financialData || {}, ap = r.assetProfile || {}, pr = r.price || {};
  return {
    marketCap: raw(pr.marketCap) || raw(sd.marketCap), pe: raw(sd.trailingPE), forwardPe: raw(sd.forwardPE || ks.forwardPE), pb: raw(ks.priceToBook),
    eps: raw(ks.trailingEps), beta: raw(sd.beta || ks.beta), dividendYield: raw(sd.dividendYield), payoutRatio: raw(sd.payoutRatio),
    roe: raw(fd.returnOnEquity), roa: raw(fd.returnOnAssets), debtToEquity: raw(fd.debtToEquity), currentRatio: raw(fd.currentRatio),
    profitMargin: raw(fd.profitMargins), operatingMargin: raw(fd.operatingMargins), revenueGrowth: raw(fd.revenueGrowth), earningsGrowth: raw(fd.earningsGrowth),
    totalRevenue: raw(fd.totalRevenue), freeCashflow: raw(fd.freeCashflow), targetMean: null, // analyst targets intentionally not passed on
    sector: ap.sector || null, industry: ap.industry || null, employees: ap.fullTimeEmployees || null,
    summary: ap.longBusinessSummary ? String(ap.longBusinessSummary).slice(0, 900) : null, website: null
  };
}

const decode = (s) => s.replace(/<!\[CDATA\[(.*?)\]\]>/gs, "$1").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/<[^>]+>/g, "").trim();

async function news(name, symbol) {
  const base = String(name || symbol).replace(/\b(Limited|Ltd\.?|Corporation|Corp\.?|Incorporated|Inc\.?)\b/gi, "").trim();
  const q = encodeURIComponent(`"${base}" share OR stock when:14d`);
  const xml = await getText(`https://news.google.com/rss/search?q=${q}&hl=en-IN&gl=IN&ceid=IN:en`, 6000);
  const items = [];
  const re = /<item>([\s\S]*?)<\/item>/g; let m;
  while ((m = re.exec(xml)) && items.length < 10) {
    const b = m[1], t = (b.match(/<title>([\s\S]*?)<\/title>/) || [])[1], p = (b.match(/<pubDate>([\s\S]*?)<\/pubDate>/) || [])[1], s = (b.match(/<source[^>]*>([\s\S]*?)<\/source>/) || [])[1];
    if (!t) continue;
    let title = decode(t), source = s ? decode(s) : "";
    if (source && title.endsWith(" - " + source)) title = title.slice(0, -(source.length + 3));
    items.push({ title, source: source || "News", time: p ? new Date(p).toISOString() : null });
  }
  return items;
}

export async function onRequestGet({ request, waitUntil }) {
  if (!originOk(request)) return json({ error: "forbidden" }, 403);
  const url = new URL(request.url);
  const symbol = (url.searchParams.get("symbol") || "").toUpperCase().trim();
  if (!SYMBOL_RE.test(symbol)) return json({ error: "Invalid symbol" }, 400);

  const cache = caches.default, key = new Request(url.origin + "/api/stock?symbol=" + symbol);
  const hit = await cache.match(key);
  if (hit) return hit;

  let c;
  try { c = await chart(symbol, "1y", "1d"); } catch (e) { return json({ error: "No market data found for this symbol." }, 404); }
  const m = c.meta || {}, q = (c.indicators && c.indicators.quote && c.indicators.quote[0]) || {}, ts = c.timestamp || [];
  const rows = [];
  for (let i = 0; i < ts.length; i++) {
    if (q.close && isFinite(q.close[i]) && q.close[i] !== null) rows.push([ts[i], +q.close[i].toFixed(2), q.high ? +(+q.high[i]).toFixed(2) : null, q.low ? +(+q.low[i]).toFixed(2) : null, q.volume ? q.volume[i] || 0 : 0, q.open ? +(+q.open[i]).toFixed(2) : null]);
  }
  if (rows.length < 5) return json({ error: "Not enough price history for this symbol." }, 404);

  const name = m.longName || m.shortName || symbol;
  const [fund, headlines] = await Promise.all([fundamentals(symbol).catch(() => null), news(name, symbol).catch(() => [])]);
  const prev = m.chartPreviousClose || m.previousClose || rows[rows.length - 2][1];
  const body = {
    symbol, name, exchange: m.fullExchangeName || m.exchangeName || "", currency: m.currency || "INR", instrument: m.instrumentType || "",
    price: m.regularMarketPrice, prevClose: prev, dayHigh: m.regularMarketDayHigh, dayLow: m.regularMarketDayLow, volume: m.regularMarketVolume,
    high52: m.fiftyTwoWeekHigh, low52: m.fiftyTwoWeekLow, time: m.regularMarketTime, history: rows, fundamentals: fund, news: headlines, fetchedAt: new Date().toISOString()
  };
  const res = json(body, 200, 120);
  waitUntil(cache.put(key, res.clone()));
  return res;
}
