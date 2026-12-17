/* Luumiya Stock Insight - search an NSE/BSE stock and get price action, technical signals, key ratios and recent headlines.
   Data comes from our own /api/stock endpoint. Analysis is rule-based and educational: it is not a recommendation. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var input = $("#si-input"), list = $("#si-list"), out = $("#si-out"), form = $("#si-form");
  if (!input) return;
  if (!input.getAttribute("name")) input.setAttribute("name", "stock_symbol");

  var POP = [["RELIANCE", "Reliance Industries"], ["TCS", "Tata Consultancy Services"], ["HDFCBANK", "HDFC Bank"], ["INFY", "Infosys"], ["ICICIBANK", "ICICI Bank"], ["SBIN", "State Bank of India"], ["BHARTIARTL", "Bharti Airtel"], ["ITC", "ITC"], ["LT", "Larsen & Toubro"], ["HINDUNILVR", "Hindustan Unilever"], ["KOTAKBANK", "Kotak Mahindra Bank"], ["AXISBANK", "Axis Bank"], ["BAJFINANCE", "Bajaj Finance"], ["MARUTI", "Maruti Suzuki"], ["SUNPHARMA", "Sun Pharmaceutical"], ["TATAMOTORS", "Tata Motors"], ["TATASTEEL", "Tata Steel"], ["WIPRO", "Wipro"], ["HCLTECH", "HCL Technologies"], ["ASIANPAINT", "Asian Paints"], ["NTPC", "NTPC"], ["POWERGRID", "Power Grid Corporation"], ["ONGC", "Oil and Natural Gas Corporation"], ["COALINDIA", "Coal India"], ["ADANIENT", "Adani Enterprises"], ["ADANIPORTS", "Adani Ports"], ["TITAN", "Titan Company"], ["ULTRACEMCO", "UltraTech Cement"], ["NESTLEIND", "Nestle India"], ["M&M", "Mahindra & Mahindra"], ["BAJAJ-AUTO", "Bajaj Auto"], ["TECHM", "Tech Mahindra"], ["JSWSTEEL", "JSW Steel"], ["HINDALCO", "Hindalco Industries"], ["DRREDDY", "Dr. Reddy's Laboratories"], ["CIPLA", "Cipla"], ["EICHERMOT", "Eicher Motors"], ["BPCL", "Bharat Petroleum"], ["GRASIM", "Grasim Industries"], ["INDUSINDBK", "IndusInd Bank"], ["ZOMATO", "Zomato"], ["IRCTC", "IRCTC"], ["DMART", "Avenue Supermarts (DMart)"], ["HAL", "Hindustan Aeronautics"], ["VEDL", "Vedanta"], ["PNB", "Punjab National Bank"], ["BANKBARODA", "Bank of Baroda"], ["IDEA", "Vodafone Idea"], ["YESBANK", "Yes Bank"], ["SUZLON", "Suzlon Energy"], ["NIFTYBEES", "Nippon India Nifty 50 BeES ETF"]];
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var fmt = function (n, d) { return n == null || !isFinite(n) ? "-" : Number(n).toLocaleString("en-IN", { maximumFractionDigits: d == null ? 2 : d, minimumFractionDigits: d == null ? 2 : d }); };
  var inr = function (n) { return n == null || !isFinite(n) ? "-" : "₹" + fmt(n); };
  var big = function (n) { if (n == null || !isFinite(n)) return "-"; var a = Math.abs(n); return a >= 1e12 ? "₹" + (n / 1e12).toFixed(2) + " lakh Cr" : a >= 1e7 ? "₹" + (n / 1e7).toLocaleString("en-IN", { maximumFractionDigits: 0 }) + " Cr" : inr(n); };
  var pctf = function (n, d) { return n == null || !isFinite(n) ? "-" : (n * 100).toFixed(d == null ? 1 : d) + "%"; };
  var sign = function (n, d) { return (n >= 0 ? "+" : "") + n.toFixed(d == null ? 2 : d); };
  var store = { get: function (k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }, set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
  var cleanSym = function (s) { return String(s == null ? "" : s).replace(/\.(NS|BO)$/i, ""); };

  /* ---------- indicators ---------- */
  function sma(a, n) { if (a.length < n) return null; var s = 0, i; for (i = a.length - n; i < a.length; i++) s += a[i]; return s / n; }
  function smaSeries(a, n) { var o = [], s = 0, i; for (i = 0; i < a.length; i++) { s += a[i]; if (i >= n) s -= a[i - n]; o.push(i >= n - 1 ? s / n : null); } return o; }
  function ema(a, n) { var k = 2 / (n + 1), e = a[0], o = [e], i; for (i = 1; i < a.length; i++) { e = a[i] * k + e * (1 - k); o.push(e); } return o; }
  function rsi(a, n) {
    n = n || 14; if (a.length <= n) return null; var g = 0, l = 0, i, d;
    for (i = 1; i <= n; i++) { d = a[i] - a[i - 1]; if (d >= 0) g += d; else l -= d; }
    g /= n; l /= n;
    for (i = n + 1; i < a.length; i++) { d = a[i] - a[i - 1]; g = (g * (n - 1) + Math.max(d, 0)) / n; l = (l * (n - 1) + Math.max(-d, 0)) / n; }
    return l === 0 ? 100 : 100 - 100 / (1 + g / l);
  }
  function macd(a) { var e12 = ema(a, 12), e26 = ema(a, 26), m = e12.map(function (x, i) { return x - e26[i]; }), sg = ema(m, 9); return { macd: m[m.length - 1], signal: sg[sg.length - 1], hist: m[m.length - 1] - sg[sg.length - 1] }; }
  function vol(a) { var r = [], i; for (i = 1; i < a.length; i++) r.push(Math.log(a[i] / a[i - 1])); var mu = r.reduce(function (x, y) { return x + y; }, 0) / r.length, v = r.reduce(function (x, y) { return x + (y - mu) * (y - mu); }, 0) / (r.length - 1); return Math.sqrt(v) * Math.sqrt(250); }
  function maxDD(a) { var pk = a[0], dd = 0, i; for (i = 0; i < a.length; i++) { if (a[i] > pk) pk = a[i]; dd = Math.min(dd, a[i] / pk - 1); } return dd; }
  function ret(a, n) { return a.length > n ? a[a.length - 1] / a[a.length - 1 - n] - 1 : null; }

  var POS = ["profit", "profits", "surge", "surges", "jump", "jumps", "gain", "gains", "rally", "rallies", "record", "beat", "beats", "upgrade", "upgrades", "growth", "wins", "win", "order", "orders", "buyback", "dividend", "bullish", "strong", "rise", "rises", "soar", "soars", "expansion", "approval", "outperform"];
  var NEG = ["loss", "losses", "fall", "falls", "slump", "slumps", "plunge", "plunges", "drop", "drops", "miss", "misses", "downgrade", "downgrades", "probe", "fraud", "penalty", "fine", "weak", "decline", "declines", "bearish", "cut", "cuts", "default", "raid", "lawsuit", "layoff", "layoffs", "crash", "tumble", "tumbles", "concern", "concerns", "ban", "warning"];
  function tone(t) { var w = String(t || "").toLowerCase().replace(/[^a-z0-9% ]/g, " ").split(/\s+/), p = 0, n = 0; w.forEach(function (x) { if (POS.indexOf(x) > -1) p++; if (NEG.indexOf(x) > -1) n++; }); return p > n ? 1 : n > p ? -1 : 0; }

  /* ---------- analysis ---------- */
  function analyse(d) {
    var rows = d.history, c = rows.map(function (r) { return r[1]; }), v = rows.map(function (r) { return r[4]; }), last = d.price || c[c.length - 1];
    c[c.length - 1] = last;
    var s20 = sma(c, 20), s50 = sma(c, 50), s200 = sma(c, 200), r = rsi(c), m = macd(c), sd = vol(c), dd = maxDD(c);
    var hi = d.high52 || Math.max.apply(null, c), lo = d.low52 || Math.min.apply(null, c), pos = hi > lo ? (last - lo) / (hi - lo) : .5;
    var avgV = v.slice(-21, -1).reduce(function (x, y) { return x + y; }, 0) / 20, vr = avgV ? v[v.length - 1] / avgV : null;
    var f = d.fundamentals || {}, sig = [], score = 0, wsum = 0;
    function add(label, val, tag, text, weight, pts) { sig.push({ label: label, value: val, tag: tag, text: text }); if (pts != null) { score += pts * weight; wsum += weight; } }

    var tpts = 0.5, ttxt, ttag;
    if (s50 && s200) {
      if (last > s50 && s50 > s200) { tpts = 1; ttag = "g"; ttxt = "Price is above both the 50-day and 200-day averages and the 50-day is above the 200-day. That is a classic uptrend structure."; }
      else if (last < s50 && s50 < s200) { tpts = 0; ttag = "r"; ttxt = "Price is below both averages and the 50-day is below the 200-day, which describes a downtrend."; }
      else { tpts = .5; ttag = "y"; ttxt = "Price and the moving averages are sending mixed messages, so there is no clear trend right now."; }
    } else if (s50) { tpts = last > s50 ? .8 : .25; ttag = last > s50 ? "g" : "r"; ttxt = "Less than a year of history is available. Price is " + (last > s50 ? "above" : "below") + " the 50-day average."; }
    else { ttag = "y"; ttxt = "Not enough history to judge the trend."; }
    add("Trend", s200 ? (last > s200 ? "Above 200-day average" : "Below 200-day average") : "Limited history", ttag, ttxt, 30, tpts);

    var mp = .5, mtag = "y", mtxt;
    if (r != null) {
      if (r >= 70) { mp = .45; mtag = "y"; mtxt = "RSI is " + r.toFixed(0) + ", in the overbought zone. Strong stocks can stay overbought, but sharp pullbacks are also more common after such runs."; }
      else if (r <= 30) { mp = .4; mtag = "y"; mtxt = "RSI is " + r.toFixed(0) + ", in the oversold zone. It shows heavy recent selling; it does not tell you that a bounce is due."; }
      else if (r >= 50) { mp = .8; mtag = "g"; mtxt = "RSI is " + r.toFixed(0) + ", in the healthy 50 to 70 range where buying momentum is stronger than selling."; }
      else { mp = .3; mtag = "r"; mtxt = "RSI is " + r.toFixed(0) + ", below 50, so recent selling pressure is stronger than buying."; }
    } else mtxt = "Not enough data for RSI.";
    if (m.hist > 0) mp = Math.min(1, mp + .1); else mp = Math.max(0, mp - .1);
    add("Momentum (RSI 14 and MACD)", r != null ? "RSI " + r.toFixed(0) + " · MACD " + (m.hist > 0 ? "positive" : "negative") : "-", mtag, mtxt + " The MACD histogram is " + (m.hist > 0 ? "positive, a sign that short-term momentum is improving." : "negative, a sign that short-term momentum is fading."), 20, mp);

    var rp = sd < .22 ? 1 : sd < .32 ? .75 : sd < .45 ? .45 : .2, rtag = rp >= .75 ? "g" : rp >= .45 ? "y" : "r";
    add("Volatility and drawdown", "Volatility " + (sd * 100).toFixed(0) + "% · Max drawdown " + (dd * 100).toFixed(0) + "%", rtag, "Annualised volatility of about " + (sd * 100).toFixed(0) + "% means the price has typically moved that much over a year. The worst peak-to-trough fall in the last year was " + (dd * 100).toFixed(0) + "%. Higher numbers mean a bumpier ride.", 15, rp);

    var pp = pos > .85 ? .6 : pos > .5 ? .8 : pos > .25 ? .45 : .3;
    add("52-week range position", (pos * 100).toFixed(0) + "% of range", pos > .5 ? "g" : pos > .25 ? "y" : "r", "The price sits " + (pos * 100).toFixed(0) + "% of the way from its 52-week low (" + inr(lo) + ") to its high (" + inr(hi) + "). It is " + ((1 - last / hi) * 100).toFixed(1) + "% below the high and " + ((last / lo - 1) * 100).toFixed(1) + "% above the low.", 10, pp);

    if (vr != null) add("Volume", vr.toFixed(1) + "x average", vr > 1.5 ? "y" : "g", "Latest volume is " + vr.toFixed(1) + " times the 20-day average. " + (vr > 1.5 ? "Unusually high activity often accompanies news or a large move." : "Trading activity looks normal."), 0, null);

    if (f.pe != null && f.pe > 0) {
      var vp = f.pe < 15 ? .9 : f.pe < 25 ? .7 : f.pe < 40 ? .45 : .25;
      add("Valuation (P/E)", "P/E " + f.pe.toFixed(1) + (f.pb ? " · P/B " + f.pb.toFixed(1) : ""), vp >= .7 ? "g" : vp >= .45 ? "y" : "r", "The stock trades at " + f.pe.toFixed(1) + " times trailing earnings. A lower P/E is not automatically cheap and a higher one is not automatically expensive; compare it with the company's own history and its sector peers.", 15, vp);
    } else if (f.pe != null || f.eps != null) add("Valuation (P/E)", "Not meaningful", "y", "Trailing earnings are zero or negative, so P/E cannot be used. Look at revenue growth and cash flow instead.", 15, .3);
    if (f.roe != null || f.debtToEquity != null || f.profitMargin != null) {
      var q = 0, qn = 0, qt = [];
      if (f.roe != null) { qn++; q += f.roe > .15 ? 1 : f.roe > .08 ? .6 : .25; qt.push("return on equity " + pctf(f.roe)); }
      if (f.debtToEquity != null) { qn++; q += f.debtToEquity < 50 ? 1 : f.debtToEquity < 120 ? .6 : .25; qt.push("debt-to-equity " + (f.debtToEquity / 100).toFixed(2)); }
      if (f.profitMargin != null) { qn++; q += f.profitMargin > .12 ? 1 : f.profitMargin > .05 ? .6 : .25; qt.push("net margin " + pctf(f.profitMargin)); }
      var qp = q / qn;
      add("Business quality", qt.join(" · "), qp >= .75 ? "g" : qp >= .5 ? "y" : "r", "Quality ratios from the latest reported financials: " + qt.join(", ") + ". Banks and finance companies carry high debt by nature, so read these ratios differently for them.", 10, qp);
    }

    var nt = 0, nn = (d.news || []).length;
    (d.news || []).forEach(function (n) { n.tone = tone(n.title); nt += n.tone; });
    if (nn) { var np = nt > 1 ? .8 : nt < -1 ? .2 : .5; add("Headline tone", (nt > 0 ? "Leaning positive" : nt < 0 ? "Leaning negative" : "Neutral") + " (" + nn + " headlines)", nt > 1 ? "g" : nt < -1 ? "r" : "y", "A simple word-based reading of the latest headlines. It is only a rough guide to sentiment and cannot judge whether the news is already reflected in the price.", 10, np); }

    var final = wsum ? Math.round(score / wsum * 100) : 50;
    var verdict = final >= 70 ? ["Strong market signals", "g"] : final >= 50 ? ["Mixed to positive signals", "y"] : final >= 35 ? ["Mixed to weak signals", "y"] : ["Weak market signals", "r"];
    var rets = [["1 week", ret(c, 5)], ["1 month", ret(c, 21)], ["3 months", ret(c, 63)], ["6 months", ret(c, 126)], ["1 year", c.length > 240 ? ret(c, c.length - 1) : null]];
    var win = c.slice(-60), sup = Math.min.apply(null, win), res = Math.max.apply(null, win);
    return { c: c, last: last, s20: s20, s50: s50, s200: s200, rsi: r, sd: sd, dd: dd, hi: hi, lo: lo, pos: pos, sig: sig, score: final, verdict: verdict, rets: rets, sup: sup, res: res, f: f };
  }

  /* ---------- chart ---------- */
  function lineChart(d, a, days) {
    var rows = d.history.slice(-days), c = a.c.slice(-days), W = 700, H = 300, pl = 56, pr = 12, pt = 14, pb = 28;
    var s50 = smaSeries(a.c, 50).slice(-days), s200 = smaSeries(a.c, 200).slice(-days);
    var all = c.concat(s50.filter(Boolean)).concat(s200.filter(Boolean)), mn = Math.min.apply(null, all), mx = Math.max.apply(null, all), padv = (mx - mn) * .08 || 1; mn -= padv; mx += padv;
    var iw = W - pl - pr, ih = H - pt - pb, X = function (i) { return pl + iw * i / Math.max(1, c.length - 1); }, Y = function (v) { return pt + ih - ih * (v - mn) / (mx - mn); };
    var g = "", i, t;
    for (t = 0; t <= 4; t++) { var v = mn + (mx - mn) * t / 4, y = Y(v); g += '<line x1="' + pl + '" x2="' + (W - pr) + '" y1="' + y + '" y2="' + y + '" stroke="currentColor" stroke-opacity=".1"/><text x="' + (pl - 6) + '" y="' + (y + 4) + '" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">' + fmt(v, 0) + "</text>"; }
    var step = Math.max(1, Math.floor(c.length / 5));
    for (i = 0; i < c.length; i += step) { var dt = new Date(rows[i][0] * 1000); g += '<text x="' + X(i) + '" y="' + (H - 8) + '" text-anchor="middle" font-size="11" fill="currentColor" fill-opacity=".6">' + dt.toLocaleDateString("en-IN", { day: "2-digit", month: "short" }) + "</text>"; }
    var path = function (arr) { var s = "", first = true; arr.forEach(function (x, k) { if (x == null) return; s += (first ? "M" : "L") + X(k).toFixed(1) + " " + Y(x).toFixed(1); first = false; }); return s; };
    var p = path(c), up = c[c.length - 1] >= c[0], col = up ? "#10b981" : "#ef4444";
    g += '<path d="' + p + "L" + X(c.length - 1).toFixed(1) + " " + (pt + ih) + "L" + X(0) + " " + (pt + ih) + 'Z" fill="' + col + '" fill-opacity=".12"/>';
    if (s200.some(Boolean)) g += '<path d="' + path(s200) + '" fill="none" stroke="#7c3aed" stroke-width="1.6" stroke-dasharray="5 4"/>';
    if (s50.some(Boolean)) g += '<path d="' + path(s50) + '" fill="none" stroke="#f59e0b" stroke-width="1.6"/>';
    g += '<path class="draw" d="' + p + '" fill="none" stroke="' + col + '" stroke-width="2.4" stroke-linejoin="round"/>';
    return '<svg class="chart" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Price chart of ' + esc(d.name) + '">' + g + '</svg><div class="legend"><span><i style="background:' + col + '"></i>Price</span><span><i style="background:#f59e0b"></i>50-day average</span><span><i style="background:#7c3aed"></i>200-day average</span></div>';
  }

  /* ---------- render ---------- */
  var cur = null;
  function watch() {
    var w = store.get("lf-watch");
    return Array.isArray(w) ? w.filter(function (x) { return typeof x === "string" && x.trim(); }) : [];
  }
  function render(d) {
    var a = analyse(d), chg = d.price - d.prevClose, chgp = chg / d.prevClose * 100, up = chg >= 0, f = a.f;
    cur = { d: d, a: a };
    var time = d.time ? new Date(d.time * 1000).toLocaleString("en-IN", { timeZone: "Asia/Kolkata", day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" }) + " IST" : "";
    var inW = watch().indexOf(d.symbol) > -1;
    var h = '<div class="card reveal in"><div class="si-head"><div><span class="badge">' + esc(d.exchange || "") + " · " + esc(d.symbol) + "</span><h2 style=\"margin:8px 0 4px\">" + esc(d.name) + '</h2>' +
      '<div class="price-big">' + inr(d.price) + ' <span class="' + (up ? "up" : "down") + '" style="font-size:1.1rem;font-weight:700">' + (up ? "▲" : "▼") + " " + sign(chg) + " (" + sign(chgp) + "%)</span></div>" +
      '<p style="margin:6px 0 0;color:var(--muted);font-size:.86rem">Last trade ' + esc(time) + ". Prices can be delayed; confirm on your broker before acting.</p></div>" +
      '<div style="text-align:center"><div class="score-ring" style="--p:' + a.score + ";--c:" + (a.score >= 60 ? "#10b981" : a.score >= 40 ? "#f59e0b" : "#ef4444") + '"><b>' + a.score + "</b><small>/ 100</small></div><div style=\"margin-top:8px\"><span class=\"badge " + (a.verdict[1] === "g" ? "good" : a.verdict[1] === "r" ? "bad" : "warn") + '">' + a.verdict[0] + "</span></div></div></div>" +
      '<div class="btn-row"><button class="btn ghost sm" id="si-watch" type="button">' + (inW ? "Remove from watchlist" : "Add to watchlist") + '</button><button class="btn ghost sm" id="si-share" type="button">Share</button><a class="btn ghost sm" href="/stock-analyzer">Open valuation analyzer</a></div></div>';

    h += '<div class="grid cols-2" style="margin-top:18px;align-items:start"><div class="card reveal in"><div class="tabs" role="tablist" aria-label="Chart range">' + [["1M", 21], ["3M", 63], ["6M", 126], ["1Y", 260]].map(function (r, i) { return '<button class="tab" role="tab" type="button" data-days="' + r[1] + '" aria-selected="' + (i === 2) + '">' + r[0] + "</button>"; }).join("") + '</div><div id="si-chart">' + lineChart(d, a, 126) + "</div></div>";
    h += '<div class="card reveal in"><h3>Key numbers</h3><div class="kv">' +
      [["Previous close", inr(d.prevClose)], ["Day range", inr(d.dayLow) + " - " + inr(d.dayHigh)], ["52-week high", inr(a.hi)], ["52-week low", inr(a.lo)], ["Volume", d.volume ? d.volume.toLocaleString("en-IN") : "-"], ["Market cap", big(f.marketCap)], ["P/E (trailing)", f.pe != null ? fmt(f.pe, 1) : "-"], ["P/B", f.pb != null ? fmt(f.pb, 2) : "-"], ["EPS (trailing)", f.eps != null ? inr(f.eps) : "-"], ["Dividend yield", f.dividendYield != null ? pctf(f.dividendYield, 2) : "-"], ["ROE", f.roe != null ? pctf(f.roe) : "-"], ["Debt / equity", f.debtToEquity != null ? (f.debtToEquity / 100).toFixed(2) : "-"], ["Net margin", f.profitMargin != null ? pctf(f.profitMargin) : "-"], ["Revenue growth", f.revenueGrowth != null ? pctf(f.revenueGrowth) : "-"], ["Beta", f.beta != null ? fmt(f.beta, 2) : "-"], ["Sector", f.sector || "-"]].map(function (x) { return "<div><span>" + x[0] + "</span><b>" + esc(x[1]) + "</b></div>"; }).join("") +
      '</div><div class="range-bar" aria-label="Position in 52-week range"><i style="left:' + Math.max(1, Math.min(99, a.pos * 100)) + '%"></i></div><div style="display:flex;justify-content:space-between;font-size:.8rem;color:var(--muted)"><span>52w low ' + fmt(a.lo, 0) + "</span><span>52w high " + fmt(a.hi, 0) + "</span></div></div></div>";

    h += '<div class="grid cols-2" style="margin-top:18px;align-items:start"><div class="card reveal in"><h3>What the signals say</h3>' + a.sig.map(function (s) { return '<div class="signal"><span class="dot ' + s.tag + '"></span><div><strong>' + esc(s.label) + '</strong> <span class="badge">' + esc(s.value) + "</span><p style=\"margin:4px 0 0;font-size:.92rem\">" + esc(s.text) + "</p></div></div>"; }).join("") + "</div>" +
      '<div><div class="card reveal in"><h3>Returns</h3><div class="table-wrap"><table><thead><tr><th>Period</th><th>Change</th></tr></thead><tbody>' + a.rets.map(function (r) { return "<tr><td>" + r[0] + '</td><td class="' + (r[1] == null ? "" : r[1] >= 0 ? "up" : "down") + '"><b>' + (r[1] == null ? "-" : sign(r[1] * 100) + "%") + "</b></td></tr>"; }).join("") + "</tbody></table></div>" +
      '<h3 style="margin-top:18px">Recent price levels</h3><p style="margin:0;font-size:.92rem">Over the last 60 sessions the stock found a <b>floor near ' + inr(a.sup) + "</b> and a <b>ceiling near " + inr(a.res) + "</b>. Traders watch such levels because prices often pause or reverse there; they are not guarantees.</p></div></div></div>";

    h += '<div class="card reveal in" style="margin-top:18px"><h3>Latest updates</h3>' + ((d.news && d.news.length) ? '<div class="grid cols-2">' + d.news.slice(0, 8).map(function (n) { return '<div class="news-card" style="padding:10px 0;border-bottom:1px solid var(--line)"><span class="badge ' + (n.tone > 0 ? "good" : n.tone < 0 ? "bad" : "") + '">' + (n.tone > 0 ? "Positive tone" : n.tone < 0 ? "Negative tone" : "Neutral") + "</span><h3 style=\"margin:6px 0 2px\">" + esc(n.title) + "</h3><time>" + esc(n.source) + (n.time ? " · " + new Date(n.time).toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" }) : "") + "</time></div>"; }).join("") + "</div><p class=\"credit\" style=\"font-size:.8rem;color:var(--muted)\">Headlines are shown with source credit and without links. Tone is a simple keyword reading, not a judgement.</p>" : '<p class="empty">No recent headlines found for this company.</p>') + "</div>";

    if (f.summary) h += '<div class="card reveal in" style="margin-top:18px"><h3>About the company</h3><p>' + esc(f.summary) + (f.summary.length >= 899 ? "…" : "") + "</p><p style=\"font-size:.85rem;color:var(--muted)\">" + (f.industry ? "Industry: " + esc(f.industry) + ". " : "") + (f.employees ? "Employees: " + f.employees.toLocaleString("en-IN") + "." : "") + "</p></div>";
    h += '<p class="note" style="margin-top:18px"><strong>Educational tool, not advice.</strong> The Insight Score blends trend, momentum, risk, valuation, quality and headline tone using fixed rules. It does not predict prices and is not a buy, sell or hold recommendation. Luumiya Finance is not a SEBI-registered investment adviser or research analyst. Data comes from third-party sources, may be delayed or incomplete and must be verified before you act. <a href="/disclaimer">Read the full disclaimer</a>.</p>';
    out.innerHTML = h;
    document.title = d.name + " Share Price, Analysis and Signals | Luumiya Finance";
    out.querySelectorAll(".tab[data-days]").forEach(function (b) { b.addEventListener("click", function () { out.querySelectorAll(".tab[data-days]").forEach(function (x) { x.setAttribute("aria-selected", x === b); }); $("#si-chart").innerHTML = lineChart(d, a, +b.getAttribute("data-days")); }); });
    $("#si-watch").addEventListener("click", function () { var w = watch(), i = w.indexOf(d.symbol); if (i > -1) w.splice(i, 1); else w.unshift(d.symbol); store.set("lf-watch", w.slice(0, 20)); this.textContent = i > -1 ? "Add to watchlist" : "Remove from watchlist"; drawWatch(); });
    $("#si-share").addEventListener("click", function () { var u = location.href; if (navigator.share) navigator.share({ title: d.name, url: u }).catch(function () {}); else if (navigator.clipboard) navigator.clipboard.writeText(u).then(function () { $("#si-share").textContent = "Link copied"; }); });
  }

  /* ---------- load ---------- */
  function load(symbol, label) {
    list.innerHTML = ""; input.value = label || cleanSym(symbol);
    out.innerHTML = '<div class="card"><div class="skeleton" style="height:34px;width:50%;margin-bottom:12px"></div><div class="skeleton" style="height:56px;width:35%;margin-bottom:18px"></div><div class="skeleton" style="height:240px"></div></div>';
    try { history.replaceState(null, "", "?s=" + encodeURIComponent(symbol)); } catch (e) {}
    fetch("/api/stock?symbol=" + encodeURIComponent(symbol)).then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || "Could not load data"); return j; }); })
      .then(function (d) {
        render(d);
        var rawRecent = store.get("lf-recent");
        var rc = Array.isArray(rawRecent) ? rawRecent.filter(function (x) { return typeof x === "string" && x.trim(); }) : [];
        rc = [symbol].concat(rc.filter(function (x) { return x !== symbol; })).slice(0, 8);
        store.set("lf-recent", rc);
        drawWatch();
      })
      .catch(function (e) { out.innerHTML = '<div class="card"><p class="error">' + esc(e && e.message ? e.message : "Could not load data") + '</p><p>Try the NSE symbol (for example RELIANCE or TCS), or pick a stock from the suggestions. If the problem continues the data source may be busy; please try again in a minute.</p></div>'; });
  }
  function norm(q) { q = String(q || "").trim().toUpperCase(); if (!q) return null; return /\.(NS|BO)$/.test(q) ? q : q + ".NS"; }

  /* ---------- suggestions ---------- */
  var timer = null, idx = -1;
  function local(q) { q = q.toLowerCase(); return POP.filter(function (p) { return p[0].toLowerCase().indexOf(q) === 0 || p[1].toLowerCase().indexOf(q) > -1; }).slice(0, 6).map(function (p) { return { symbol: p[0] + ".NS", name: p[1], exchange: "NSE" }; }); }
  function showList(items) {
    idx = -1;
    list.innerHTML = items.map(function (x, i) { return '<button type="button" role="option" data-i="' + i + '" data-s="' + esc(x.symbol) + '" data-n="' + esc(x.name) + '"><span>' + esc(x.name) + "</span><small>" + esc(cleanSym(x.symbol)) + " · " + esc(x.exchange) + "</small></button>"; }).join("");
  }
  input.addEventListener("input", function () {
    var q = input.value.trim(); clearTimeout(timer);
    if (q.length < 1) { list.innerHTML = ""; return; }
    var l = local(q); showList(l);
    if (q.length >= 2) timer = setTimeout(function () {
      fetch("/api/search?q=" + encodeURIComponent(q)).then(function (r) { return r.json(); }).then(function (j) {
        if (input.value.trim() !== q) return;
        var seen = {}, m = l.concat(j.results || []).filter(function (x) { if (!x || !x.symbol || seen[x.symbol]) return false; seen[x.symbol] = 1; return true; }).slice(0, 8);
        if (m.length) showList(m);
      }).catch(function () {});
    }, 250);
  });
  list.addEventListener("click", function (e) { var b = e.target.closest("button[data-s]"); if (b) load(b.getAttribute("data-s"), b.getAttribute("data-n")); });
  input.addEventListener("keydown", function (e) {
    var bs = list.querySelectorAll("button");
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); if (!bs.length) return; idx = (idx + (e.key === "ArrowDown" ? 1 : -1) + bs.length) % bs.length; bs.forEach(function (b, i) { b.setAttribute("aria-selected", i === idx); }); bs[idx].scrollIntoView({ block: "nearest" }); }
    if (e.key === "Escape") list.innerHTML = "";
  });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var bs = list.querySelectorAll("button"), pick = idx > -1 ? bs[idx] : null;
    if (pick) return load(pick.getAttribute("data-s"), pick.getAttribute("data-n"));
    var s = norm(input.value); if (s) load(s);
  });
  document.addEventListener("click", function (e) { if (!e.target.closest(".si-search")) list.innerHTML = ""; });

  /* ---------- chips, watchlist, recent ---------- */
  var chipStyle = "color:var(--text,#0f172a);border:1px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);opacity:1;font-weight:600";
  var chips = $("#si-chips");
  if (chips) {
    chips.style.marginTop = "12px";
    chips.innerHTML = POP.slice(0, 12).map(function (p) { return '<button class="chip" type="button" data-s="' + p[0] + '.NS" data-n="' + esc(p[1]) + '" style="' + chipStyle + '">' + esc(p[0]) + "</button>"; }).join("");
    chips.addEventListener("click", function (e) { var b = e.target.closest("[data-s]"); if (b) load(b.getAttribute("data-s"), b.getAttribute("data-n")); });
  }
  function drawWatch() {
    var w = watch(), rawR = store.get("lf-recent");
    var r = (Array.isArray(rawR) ? rawR.filter(function (x) { return typeof x === "string" && x.trim(); }) : []).filter(function (x) { return w.indexOf(x) < 0; });
    var box = $("#si-lists");
    if (!box) return;
    var mk = function (arr) { return arr.map(function (s) { return '<button class="chip" type="button" data-s="' + esc(s) + '" style="' + chipStyle + '">' + esc(cleanSym(s)) + "</button>"; }).join(" "); };
    box.innerHTML = (w.length ? "<p><strong>Your watchlist</strong></p><p>" + mk(w) + "</p>" : "") + (r.length ? "<p><strong>Recently viewed</strong></p><p>" + mk(r) + "</p>" : "");
    box.onclick = function (e) { var b = e.target.closest("[data-s]"); if (b) load(b.getAttribute("data-s")); };
  }
  drawWatch();

  var qs = new URLSearchParams(location.search);
  if (qs.get("s")) load(qs.get("s").toUpperCase());
  else if (qs.get("q")) { var q0 = qs.get("q"); input.value = q0; var lm = local(q0); load(lm.length ? lm[0].symbol : norm(q0), lm.length ? lm[0].name : null); }
})();
