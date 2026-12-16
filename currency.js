/* Luumiya Finance - shared currency module (display and input formatting ONLY).
   Source of truth for the data: tools-src/currencies.json. build.py (via currency.py) injects it into this file
   and writes /currency.js, so the Python generator and the browser always use the same list.
   No exchange rates are used or fetched. Switching currency never converts amounts: it only changes the symbol,
   number format, labels, placeholders and the size of the default examples. */
(function () {
  "use strict";
  var CFG = {"version":1,"default":"INR","storageKey":"lf_currency_v1","currencies":[{"code":"INR","symbol":"₹","name":"Indian Rupee","locale":"en-IN","decimals":2,"compact":"indian","symbolSpace":false,"exampleScale":1,"examples":{"monthly":10000,"lumpsum":500000,"loan":5000000,"share":1500}},{"code":"USD","symbol":"$","name":"US Dollar","locale":"en-US","decimals":2,"compact":"western","symbolSpace":false,"exampleScale":0.015,"examples":{"monthly":150,"lumpsum":7500,"loan":75000,"share":25}},{"code":"AUD","symbol":"A$","name":"Australian Dollar","locale":"en-AU","decimals":2,"compact":"western","symbolSpace":false,"exampleScale":0.02,"examples":{"monthly":200,"lumpsum":10000,"loan":100000,"share":30}},{"code":"NZD","symbol":"NZ$","name":"New Zealand Dollar","locale":"en-NZ","decimals":2,"compact":"western","symbolSpace":false,"exampleScale":0.022,"examples":{"monthly":200,"lumpsum":10000,"loan":100000,"share":30}},{"code":"CAD","symbol":"C$","name":"Canadian Dollar","locale":"en-CA","decimals":2,"compact":"western","symbolSpace":false,"exampleScale":0.02,"examples":{"monthly":200,"lumpsum":10000,"loan":100000,"share":30}},{"code":"EUR","symbol":"€","name":"Euro","locale":"en-IE","decimals":2,"compact":"western","symbolSpace":false,"exampleScale":0.013,"examples":{"monthly":150,"lumpsum":6000,"loan":60000,"share":20}},{"code":"GBP","symbol":"£","name":"British Pound","locale":"en-GB","decimals":2,"compact":"western","symbolSpace":false,"exampleScale":0.011,"examples":{"monthly":100,"lumpsum":6000,"loan":60000,"share":15}},{"code":"SGD","symbol":"S$","name":"Singapore Dollar","locale":"en-SG","decimals":2,"compact":"western","symbolSpace":false,"exampleScale":0.019,"examples":{"monthly":200,"lumpsum":10000,"loan":100000,"share":30}},{"code":"AED","symbol":"AED","name":"UAE Dirham","locale":"en-AE","decimals":2,"compact":"western","symbolSpace":true,"exampleScale":0.055,"examples":{"monthly":600,"lumpsum":30000,"loan":300000,"share":80}},{"code":"JPY","symbol":"¥","name":"Japanese Yen","locale":"ja-JP","decimals":0,"compact":"western","symbolSpace":false,"exampleScale":2.2,"examples":{"monthly":20000,"lumpsum":1000000,"loan":10000000,"share":3000}}]};
  if (!CFG || !CFG.currencies || !CFG.currencies.length) return;

  var KEY = CFG.storageKey || "lf_currency_v1", DEF = CFG.default || "INR";
  var byCode = {}, listeners = [];
  CFG.currencies.forEach(function (c) { byCode[c.code] = c; });

  var state = { code: DEF, locked: null };

  function valid(code) { return typeof code === "string" && Object.prototype.hasOwnProperty.call(byCode, code.toUpperCase()); }
  function readStore() { try { var v = localStorage.getItem(KEY); return valid(v) ? v.toUpperCase() : null; } catch (e) { return null; } }
  function writeStore(code) { try { localStorage.setItem(KEY, code); } catch (e) {} }
  function fromUrl() {
    try { var q = new URLSearchParams(location.search).get("cur"); return valid(q) ? q.toUpperCase() : null; } catch (e) { return null; }
  }
  function eff() { return byCode[state.locked || state.code]; }

  /* ---------- formatting ---------- */
  var nfCache = {};
  function nf(c, d) {
    var k = c.locale + "|" + d;
    if (!nfCache[k]) {
      try { nfCache[k] = new Intl.NumberFormat(c.locale, { minimumFractionDigits: d, maximumFractionDigits: d }); }
      catch (e) { nfCache[k] = new Intl.NumberFormat("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }); }
    }
    return nfCache[k];
  }
  function fmt(n, o) {
    o = o || {};
    var c = o.code && byCode[o.code] ? byCode[o.code] : eff();
    n = Number(n); if (!isFinite(n)) n = 0;
    var a = Math.abs(n);
    var d = o.decimals != null ? o.decimals : (c.decimals > 0 && c.code !== "INR" && a < 1000 ? c.decimals : 0);
    var s = nf(c, d).format(a), neg = n < 0 && Number(a.toFixed(d)) > 0;
    return (neg ? "-" : "") + c.symbol + (c.symbolSpace ? " " : "") + s;
  }
  function compact(n, o) {
    var c = o && o.code && byCode[o.code] ? byCode[o.code] : eff();
    n = Number(n); if (!isFinite(n)) n = 0;
    var a = Math.abs(n), sg = n < 0 ? "-" : "", sp = (c.symbolSpace ? " " : "");
    if (c.compact === "indian") {
      if (a >= 1e7) return sg + c.symbol + sp + (a / 1e7).toFixed(2) + " Cr";
      if (a >= 1e5) return sg + c.symbol + sp + (a / 1e5).toFixed(2) + " L";
    } else {
      if (a >= 1e9) return sg + c.symbol + sp + (a / 1e9).toFixed(2) + " B";
      if (a >= 1e6) return sg + c.symbol + sp + (a / 1e6).toFixed(2) + " M";
    }
    return fmt(n, o);
  }
  /* Parse text typed by a person: strips any known symbol or code, separators and spaces. */
  function parse(raw) {
    if (typeof raw === "number") return raw;
    var s = String(raw == null ? "" : raw).replace(/AED|NZ\$|A\$|C\$|S\$|[₹$€£¥,\s]/gi, "");
    var n = parseFloat(s);
    return isFinite(n) ? n : NaN;
  }

  /* ---------- example sizing (NOT an exchange rate) ---------- */
  var STEPS = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 7.5, 8, 10];
  function nice(x) {
    if (!(x > 0)) return 0;
    var p = Math.pow(10, Math.floor(Math.log10(x))), m = x / p, best = STEPS[0], bd = Infinity;
    STEPS.forEach(function (s) { var d = Math.abs(Math.log(m / s)); if (d < bd) { bd = d; best = s; } });
    return Number((best * p).toPrecision(12));
  }
  function niceFloor(x) {   /* 1-2-5 sequence at or below x, for slider steps */
    if (!(x > 0)) return 0;
    var p = Math.pow(10, Math.floor(Math.log10(x))), m = x / p, s = m >= 5 ? 5 : m >= 2 ? 2 : 1;
    return Number((s * p).toPrecision(12));
  }
  function sc() { return eff().exampleScale || 1; }
  function scaleAmount(base) { var s = sc(); return s === 1 ? base : (base === 0 ? 0 : nice(base * s)); }
  function scaleStep(base) { var s = sc(); return s === 1 ? base : (niceFloor(base * s) || base); }

  /* ---------- UI ---------- */
  function all(sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); }
  function announce(c) {
    var el = document.getElementById("cur-status");
    if (!el) return;
    el.textContent = state.locked
      ? "This tool uses Indian rules, so amounts are shown in INR."
      : "Currency set to " + c.name + " (" + c.symbol + "). Display only: amounts are not converted.";
  }
  function paint(quiet) {
    var c = eff();
    var root = document.documentElement;
    root.setAttribute("data-currency", c.code);
    all("[data-cur-select]").forEach(function (s) { if (s.value !== c.code) s.value = c.code; s.disabled = !!state.locked; });
    all("[data-cur-sym]").forEach(function (n) { n.textContent = c.symbol + (c.symbolSpace ? " " : ""); });
    all("[data-cur-code]").forEach(function (n) { n.textContent = c.code; });
    all("[data-cur-name]").forEach(function (n) { n.textContent = c.name; });
    all("[data-cur-placeholder]").forEach(function (n) {
      var v = c.examples && c.examples[n.getAttribute("data-cur-placeholder")];
      if (v != null) n.setAttribute("placeholder", "e.g. " + nf(c, 0).format(v));
    });
    if (!quiet) announce(c);
  }
  function emit() {
    var c = eff(), detail = { code: c.code, currency: c };
    listeners.slice().forEach(function (fn) { try { fn(detail); } catch (e) {} });
    try { window.dispatchEvent(new CustomEvent("lf:currency", { detail: detail })); } catch (e) {}
  }
  function set(code, opts) {
    opts = opts || {};
    if (!valid(code)) return false;
    code = code.toUpperCase();
    state.code = code;
    if (opts.persist !== false) writeStore(code);
    paint(opts.quiet);
    emit();
    return true;
  }
  function lock(code) {            /* used by India-only tools (tax, PPF, NPS): shown in INR, saved choice untouched */
    state.locked = valid(code) ? code.toUpperCase() : null;
    paint(true);
    emit();
  }

  state.code = fromUrl() || readStore() || DEF;

  document.addEventListener("change", function (e) {
    var t = e.target;
    if (t && t.matches && t.matches("[data-cur-select]") && !state.locked) set(t.value);
  });
  window.addEventListener("storage", function (e) {
    if (e.key === KEY && valid(e.newValue) && !state.locked && e.newValue !== state.code) { state.code = e.newValue; paint(); emit(); }
  });

  window.LF_CURRENCY = {
    list: CFG.currencies, byCode: byCode, defaultCode: DEF, storageKey: KEY,
    get code() { return eff().code; }, get saved() { return state.code; }, get current() { return eff(); },
    get locked() { return !!state.locked; },
    symbol: function () { var c = eff(); return c.symbol + (c.symbolSpace ? " " : ""); },
    set: set, lock: lock, fmt: fmt, compact: compact, parse: parse,
    scaleAmount: scaleAmount, scaleStep: scaleStep,
    onChange: function (fn) { if (typeof fn === "function") listeners.push(fn); }
  };

  function init() { paint(true); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
