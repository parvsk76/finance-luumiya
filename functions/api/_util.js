// Shared helpers for Cloudflare Pages Functions. Files starting with "_" are not routed.
export const UA = "Mozilla/5.0 (compatible; LuumiyaFinance/1.0; +https://finance.luumiya.com)";

export function json(data, status = 200, maxAge = 60) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": status === 200 ? `public, max-age=${maxAge}, s-maxage=${maxAge}` : "no-store",
      "X-Content-Type-Options": "nosniff"
    }
  });
}

// Same-origin only: browsers on other sites cannot read our API responses.
export function originOk(request) {
  const o = request.headers.get("Origin");
  if (!o) return true;
  try { const h = new URL(o).hostname; return h === "finance.luumiya.com" || h === "localhost" || h.endsWith(".pages.dev"); } catch (e) { return false; }
}

export async function getJson(url, ms = 6000, headers = {}) {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), ms);
  try {
    const r = await fetch(url, { headers: { "User-Agent": UA, "Accept": "application/json", ...headers }, signal: ctl.signal, cf: { cacheTtl: 60, cacheEverything: true } });
    if (!r.ok) throw new Error("HTTP " + r.status);
    return await r.json();
  } finally { clearTimeout(t); }
}

export async function getText(url, ms = 6000, headers = {}) {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), ms);
  try {
    const r = await fetch(url, { headers: { "User-Agent": UA, ...headers }, signal: ctl.signal, cf: { cacheTtl: 300, cacheEverything: true } });
    if (!r.ok) throw new Error("HTTP " + r.status);
    return await r.text();
  } finally { clearTimeout(t); }
}

export const SYMBOL_RE = /^[A-Z0-9&^.\-=]{1,24}$/;

// Yahoo Finance chart endpoint: meta + daily candles. No API key or crumb needed.
export async function chart(symbol, range = "1y", interval = "1d") {
  const d = await getJson(`https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(symbol)}?range=${range}&interval=${interval}&includePrePost=false`);
  const r = d && d.chart && d.chart.result && d.chart.result[0];
  if (!r) throw new Error("No data");
  return r;
}
