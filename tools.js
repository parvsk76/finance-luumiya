/* Luumiya Finance - calculator engine. One page per calculator: <div id="calc" data-calc="sip">.
   All maths runs in the browser; nothing is sent to a server. Formulas are documented on each page. */
(function () {
  "use strict";
  var root = document.getElementById("calc");
  if (!root) return;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var LF = window.LF_CURRENCY || null;
  /* Symbols and number format always follow the selected currency. Tools that apply Indian rules (tax, PPF, NPS) keep their
     rupee-sized default amounts, because slabs and limits are defined in rupees; the page shows a warning for them. */
  var inrRules = root.hasAttribute("data-inr-rules");
  var inr = function (n) {
    if (LF) return LF.fmt(n);
    if (!isFinite(n)) n = 0;
    n = Math.round(n);
    return (n < 0 ? "-" : "") + "\u20b9" + Math.abs(n).toLocaleString("en-IN");
  };
  var crore = function (n) {
    if (LF) return LF.compact(n);
    if (!isFinite(n)) n = 0;
    var a = Math.abs(n);
    if (a >= 1e7) return (n < 0 ? "-" : "") + "\u20b9" + (a / 1e7).toFixed(2) + " Cr";
    if (a >= 1e5) return (n < 0 ? "-" : "") + "\u20b9" + (a / 1e5).toFixed(2) + " L";
    return inr(n);
  };
  var pc = function (n, d) { return (isFinite(n) ? n : 0).toFixed(d == null ? 2 : d) + "%"; };

  /* ---------- pure formulas (also mirrored in the generator to print worked examples) ---------- */
  function sipFV(p, r, years) {
    var i = r / 1200, n = Math.round(years * 12);
    if (n <= 0) return 0;
    return i ? p * ((Math.pow(1 + i, n) - 1) / i) * (1 + i) : p * n;
  }
  function emiOf(p, r, months) {
    if (months <= 0) return 0;
    var i = r / 1200;
    return i ? p * i * Math.pow(1 + i, months) / (Math.pow(1 + i, months) - 1) : p / months;
  }
  var SLABS_NEW = [[400000, 0], [800000, .05], [1200000, .10], [1600000, .15], [2000000, .20], [2400000, .25], [Infinity, .30]];
  var SLABS_OLD = [[250000, 0], [500000, .05], [1000000, .20], [Infinity, .30]];
  function slabTax(x, slabs) { var t = 0, prev = 0; slabs.forEach(function (s) { if (x > prev) t += (Math.min(x, s[0]) - prev) * s[1]; prev = s[0]; }); return t; }
  function surcharge(tax, income, newReg) {
    var r = income > 5e7 ? (newReg ? .25 : .37) : income > 2e7 ? .25 : income > 1e7 ? .15 : income > 5e6 ? .10 : 0;
    return tax * r;
  }
  function newRegime(gross, salaried, nps) {
    var taxable = Math.max(0, gross - (salaried ? 75000 : 0) - nps), tax = slabTax(taxable, SLABS_NEW);
    if (taxable <= 1200000) tax = 0; else tax = Math.min(tax, taxable - 1200000);
    var s = surcharge(tax, taxable, true);
    return { taxable: taxable, tax: tax, sur: s, cess: (tax + s) * .04, total: (tax + s) * 1.04 };
  }
  function oldRegime(gross, salaried, d) {
    var ded = (salaried ? 50000 : 0) + Math.min(d.c80, 150000) + Math.min(d.d80, 100000) + Math.min(d.hl, 200000) + Math.min(d.nps, 50000) + d.hra + d.other;
    var taxable = Math.max(0, gross - ded), tax = slabTax(taxable, SLABS_OLD);
    if (taxable <= 500000) tax = 0;
    var s = surcharge(tax, taxable, false);
    return { taxable: taxable, ded: ded, tax: tax, sur: s, cess: (tax + s) * .04, total: (tax + s) * 1.04 };
  }

  /* ---------- engines: each returns {stats, labels, series[], mode, table, note} ---------- */
  var E = {};

  E.sip = function (v) {
    var yrs = Math.max(1, Math.round(v.y)), labels = [], inv = [], val = [], y;
    for (y = 1; y <= yrs; y++) { labels.push("Y" + y); inv.push(v.p * 12 * y); val.push(sipFV(v.p, v.r, y)); }
    var fv = sipFV(v.p, v.r, yrs), invested = v.p * 12 * yrs;
    return { stats: [["Invested amount", inr(invested)], ["Estimated returns", inr(fv - invested)], ["Total value", inr(fv), 1], ["Wealth multiple", (invested > 0 ? (fv / invested).toFixed(2) : "0.00") + "x"]],
      labels: labels, series: [["Invested", inv, "#94a3b8"], ["Value", val, "#10b981"]], mode: "area" };
  };

  E.stepup = function (v) {
    var yrs = Math.max(1, Math.round(v.y)), bal = 0, invested = 0, p = v.p, i = v.r / 1200, labels = [], inv = [], val = [], y, m, rows = [];
    for (y = 1; y <= yrs; y++) {
      for (m = 0; m < 12; m++) { bal = (bal + p) * (1 + i); invested += p; }
      labels.push("Y" + y); inv.push(invested); val.push(bal); rows.push(["Year " + y, inr(p), inr(invested), inr(bal)]);
      p = p * (1 + v.s / 100);
    }
    var flat = sipFV(v.p, v.r, yrs);
    return { stats: [["Invested amount", inr(invested)], ["Estimated returns", inr(bal - invested)], ["Total value", inr(bal), 1], ["Gain vs flat SIP", inr(bal - flat)]],
      labels: labels, series: [["Invested", inv, "#94a3b8"], ["Value", val, "#10b981"]], mode: "area",
      table: { head: ["Year", "Monthly SIP", "Invested so far", "Value"], rows: rows } };
  };

  E.lumpsum = function (v) {
    var yrs = Math.max(1, Math.round(v.y)), labels = [], inv = [], val = [], y;
    for (y = 1; y <= yrs; y++) { labels.push("Y" + y); inv.push(v.p); val.push(v.p * Math.pow(1 + v.r / 100, y)); }
    var fv = v.p * Math.pow(1 + v.r / 100, yrs);
    return { stats: [["Invested amount", inr(v.p)], ["Estimated returns", inr(fv - v.p)], ["Total value", inr(fv), 1], ["Rule of 72 doubling", (v.r > 0 ? (72 / v.r).toFixed(1) : "-") + " yrs"]],
      labels: labels, series: [["Invested", inv, "#94a3b8"], ["Value", val, "#06b6d4"]], mode: "area" };
  };

  E.goal = function (v) {
    var yrs = Math.max(1, Math.round(v.y)), target = v.g * Math.pow(1 + v.i / 100, yrs), n = yrs * 12, r = v.r / 1200;
    var have = v.h * Math.pow(1 + v.r / 100, yrs), need = Math.max(0, target - have);
    var sip = need <= 0 ? 0 : (r ? need / (((Math.pow(1 + r, n) - 1) / r) * (1 + r)) : need / n);
    var labels = [], inv = [], val = [], y;
    for (y = 1; y <= yrs; y++) { labels.push("Y" + y); inv.push(v.h + sip * 12 * y); val.push(v.h * Math.pow(1 + v.r / 100, y) + sipFV(sip, v.r, y)); }
    return { stats: [["Goal cost after inflation", inr(target)], ["Existing savings grow to", inr(have)], ["Monthly SIP needed", inr(sip), 1], ["Total you will invest", inr(v.h + sip * n)]],
      labels: labels, series: [["Money put in", inv, "#94a3b8"], ["Projected value", val, "#10b981"]], mode: "area",
      note: need <= 0 ? "Your existing savings alone are projected to reach this goal at the assumed return." : "" };
  };

  E.emi = function (v) {
    var n = Math.max(1, Math.round(v.t * 12)), emi = emiOf(v.p, v.r, n), i = v.r / 1200, bal = v.p, ti = 0, rows = [], labels = [], prin = [], intr = [], y = 0, m = 0, yp = 0, yi = 0, months = 0, x = v.x || 0;
    while (bal > 0.5 && months < n + 1) {
      var it = bal * i, pr = Math.min(bal, emi - it + x);
      if (pr <= 0) break;
      bal -= pr; ti += it; yp += pr; yi += it; months++; m++;
      if (m === 12 || bal <= 0.5) { y++; labels.push("Y" + y); prin.push(yp); intr.push(yi); rows.push(["Year " + y, inr(yp), inr(yi), inr(Math.max(0, bal))]); yp = 0; yi = 0; m = 0; }
    }
    var base = emi * n - v.p, saved = Math.max(0, base - ti), totPay = v.p + ti;
    return { stats: [["Monthly EMI", inr(emi), 1], ["Total interest", inr(ti)], ["Total payment", inr(totPay)], [x > 0 ? "Interest saved" : "Interest share", x > 0 ? inr(saved) + " · " + Math.max(0, n - months) + " mo earlier" : pc(totPay > 0 ? ti / totPay * 100 : 0, 1)]],
      labels: labels, series: [["Principal", prin, "#10b981"], ["Interest", intr, "#f59e0b"]], mode: "stack",
      table: { head: ["Year", "Principal paid", "Interest paid", "Balance"], rows: rows } };
  };

  E.ppf = function (v) {
    var yrs = Math.max(1, Math.round(v.y)), bal = 0, labels = [], inv = [], val = [], y, rows = [];
    for (y = 1; y <= yrs; y++) { bal = (bal + v.p) * (1 + v.r / 100); labels.push("Y" + y); inv.push(v.p * y); val.push(bal); rows.push(["Year " + y, inr(v.p * y), inr(bal - v.p * y), inr(bal)]); }
    return { stats: [["Total deposited", inr(v.p * yrs)], ["Tax-free interest", inr(bal - v.p * yrs)], ["Maturity value", inr(bal), 1], ["Interest share of value", pc(bal > 0 ? (bal - v.p * yrs) / bal * 100 : 0, 1)]],
      labels: labels, series: [["Deposited", inv, "#94a3b8"], ["Balance", val, "#10b981"]], mode: "area",
      table: { head: ["Year", "Deposited", "Interest", "Balance"], rows: rows },
      note: "Assumes the full amount is deposited before the 5th of April each year and the rate stays constant. The government resets the rate every quarter." };
  };

  E.fd = function (v) {
    var q = v.f || 4, yrs = Math.max(0.1, v.y), mat = v.p * Math.pow(1 + v.r / 100 / q, q * yrs), labels = [], inv = [], val = [], y;
    for (y = 1; y <= Math.ceil(yrs); y++) { labels.push("Y" + y); inv.push(v.p); val.push(v.p * Math.pow(1 + v.r / 100 / q, q * Math.min(y, yrs))); }
    var gain = mat - v.p, tax = gain * v.tx / 100, net = gain - tax, netRate = v.p > 0 ? (Math.pow((v.p + net) / v.p, 1 / yrs) - 1) * 100 : 0;
    return { stats: [["Invested amount", inr(v.p)], ["Interest earned", inr(gain)], ["Maturity value", inr(mat), 1], ["Post-tax effective yield", pc(netRate) + " a year"]],
      labels: labels, series: [["Principal", inv, "#94a3b8"], ["Value", val, "#06b6d4"]], mode: "area",
      note: "Tax shown is an estimate at your slab rate (" + v.tx + "%) on total interest: about " + inr(tax) + ". Banks deduct TDS in some cases; check your Form 26AS." };
  };

  E.rd = function (v) {
    var yrs = Math.max(0.25, v.y), n = Math.max(1, Math.round(yrs * 12)), r = v.r / 100, mat = 0, k, labels = [], inv = [], val = [], y;
    for (k = 1; k <= n; k++) mat += v.p * Math.pow(1 + r / 4, 4 * (n - k + 1) / 12);
    for (y = 1; y <= Math.ceil(yrs); y++) {
      var nn = Math.min(n, y * 12), s = 0; for (k = 1; k <= nn; k++) s += v.p * Math.pow(1 + r / 4, 4 * (nn - k + 1) / 12);
      labels.push("Y" + y); inv.push(v.p * nn); val.push(s);
    }
    return { stats: [["Total deposited", inr(v.p * n)], ["Interest earned", inr(mat - v.p * n)], ["Maturity value", inr(mat), 1], ["Deposits", n + " months"]],
      labels: labels, series: [["Deposited", inv, "#94a3b8"], ["Value", val, "#10b981"]], mode: "area",
      note: "Indian banks compound RD interest quarterly; this tool follows that convention. Your bank's figure can differ by a few rupees." };
  };

  E.nps = function (v) {
    var yrs = Math.max(1, Math.round(v.ra - v.a)), fv = sipFV(v.p, v.r, yrs), inv = v.p * 12 * yrs;
    var ann = fv * v.an / 100, lump = fv - ann, pension = ann * v.ar / 100 / 12;
    var labels = [], iv = [], val = [], y;
    for (y = 1; y <= yrs; y++) { labels.push("Age " + (Math.round(v.a) + y)); iv.push(v.p * 12 * y); val.push(sipFV(v.p, v.r, y)); }
    return { stats: [["Total contribution", inr(inv)], ["Corpus at retirement", inr(fv), 1], ["Lump sum (tax-free portion)", inr(lump)], ["Estimated monthly pension", inr(pension)]],
      labels: labels, series: [["Contributed", iv, "#94a3b8"], ["Corpus", val, "#7c3aed"]], mode: "area",
      note: "At least 40% of the corpus must buy an annuity. Pension is taxable as income. Rules and annuity rates change; confirm with PFRDA or your point of presence." };
  };

  E.tax = function (v) {
    var n = newRegime(v.g, v.s === 1, v.n1), o = oldRegime(v.g, v.s === 1, { c80: v.c, d80: v.d, hl: v.h, nps: v.n2, hra: v.hra, other: v.o });
    var better = n.total <= o.total ? "New regime" : "Old regime", save = Math.abs(n.total - o.total);
    return { stats: [["New regime tax", inr(n.total), n.total <= o.total ? 1 : 0], ["Old regime tax", inr(o.total), o.total < n.total ? 1 : 0], ["Better for you", better], ["You save", inr(save)]],
      labels: ["New regime", "Old regime"], series: [["Total tax", [n.total, o.total], "#f59e0b"]], mode: "bars",
      table: { head: ["Item", "New regime", "Old regime"], rows: [["Taxable income", inr(n.taxable), inr(o.taxable)], ["Deductions used", inr(v.g - n.taxable), inr(o.ded)], ["Tax on slabs", inr(n.tax), inr(o.tax)], ["Surcharge", inr(n.sur), inr(o.sur)], ["Cess (4%)", inr(n.cess), inr(o.cess)], ["Total tax", inr(n.total), inr(o.total)], ["Monthly tax", inr(n.total / 12), inr(o.total / 12)]] },
      note: "Slabs used: new regime 0-4L nil, 4-8L 5%, 8-12L 10%, 12-16L 15%, 16-20L 20%, 20-24L 25%, above 24L 30% with rebate up to INR 12 lakh taxable income; old regime 0-2.5L nil, 2.5-5L 5%, 5-10L 20%, above 10L 30%. Capital gains and special-rate income are not included. Verify with the Income Tax Department before filing." };
  };

  E.retire = function (v) {
    var yrsTo = Math.max(1, Math.round(v.ra - v.a)), yrsIn = Math.max(1, Math.round(v.le - v.ra));
    var exp = v.e * 12 * Math.pow(1 + v.i / 100, yrsTo);
    var real = ((1 + v.rp / 100) / (1 + v.i / 100)) - 1, corpus;
    if (Math.abs(real) < 1e-9) corpus = exp * yrsIn; else corpus = exp * (1 - Math.pow(1 + real, -yrsIn)) / real * (1 + real);
    var have = v.h * Math.pow(1 + v.r / 100, yrsTo), gap = Math.max(0, corpus - have);
    var sip = gap <= 0 ? 0 : gap / ((sipFV(1, v.r, yrsTo)) || 1);
    var labels = [], val = [], need = [], y;
    for (y = 1; y <= yrsTo; y++) { labels.push("Age " + (Math.round(v.a) + y)); val.push(v.h * Math.pow(1 + v.r / 100, y) + sipFV(sip, v.r, y)); need.push(corpus); }
    return { stats: [["First-year expense at retirement", inr(exp) + " / yr"], ["Corpus needed", crore(corpus), 1], ["Existing savings grow to", crore(have)], ["Monthly SIP to close gap", inr(sip)]],
      labels: labels, series: [["Projected corpus", val, "#10b981"], ["Target corpus", need, "#f59e0b"]], mode: "line",
      note: "Assumes expenses rise with inflation every year, you withdraw at the start of each year and returns stay constant. Real life is bumpier, so keep a margin." };
  };

  E.swp = function (v) {
    var bal = v.p, r = v.r / 1200, paid = 0, m = 0, n = Math.max(1, Math.round(v.y * 12)), labels = [], val = [], w = v.w, rows = [], y;
    while (m < n && bal > 0) {
      bal *= 1 + r; var take = Math.min(w, bal); bal -= take; paid += take; m++;
      if (m % 12 === 0 || m === n || bal <= 0) { y = Math.ceil(m / 12); labels.push("Y" + y); val.push(bal); rows.push(["Year " + y, inr(paid), inr(bal)]); }
      if (v.g > 0 && m % 12 === 0) w *= 1 + v.g / 100;
    }
    var last = m >= n ? "Funded for the full " + Math.round(v.y) + " years" : "Corpus runs out in " + (m / 12).toFixed(1) + " years";
    return { stats: [["Total withdrawn", inr(paid)], ["Balance left", inr(bal), 1], ["Months funded", m + " of " + n], ["Result", last]],
      labels: labels, series: [["Balance", val, "#06b6d4"]], mode: "area", table: { head: ["Year", "Withdrawn so far", "Balance"], rows: rows },
      note: "Withdrawals from equity mutual funds attract capital gains tax. This tool ignores tax and exit loads." };
  };

  E.cagr = function (v) {
    var yrs = Math.max(0.5, v.y), init = Math.max(1, v.i), fin = Math.max(0, v.f);
    var c = (Math.pow(fin / init, 1 / yrs) - 1) * 100, abs = (fin / init - 1) * 100, labels = [], val = [], y;
    for (y = 0; y <= Math.ceil(yrs); y++) { labels.push("Y" + y); val.push(init * Math.pow(1 + c / 100, Math.min(y, yrs))); }
    return { stats: [["CAGR", pc(c), 1], ["Absolute return", pc(abs, 1)], ["Gain", inr(fin - init)], ["Doubling time", c > 0 ? (72 / c).toFixed(1) + " yrs" : "-"]],
      labels: labels, series: [["Smoothed growth", val, "#10b981"]], mode: "area" };
  };

  E.inflation = function (v) {
    var yrs = Math.max(1, Math.round(v.y)), labels = [], cost = [], pw = [], y;
    for (y = 0; y <= yrs; y++) { labels.push("Y" + y); cost.push(v.p * Math.pow(1 + v.i / 100, y)); pw.push(v.p / Math.pow(1 + v.i / 100, y)); }
    var f = v.p * Math.pow(1 + v.i / 100, yrs), p = v.p / Math.pow(1 + v.i / 100, yrs);
    return { stats: [["Same basket will cost", inr(f), 1], ["Price rise", pc(v.p > 0 ? (f / v.p - 1) * 100 : 0, 1)], ["Today's money buys only", inr(p)], ["Purchasing power lost", pc(v.p > 0 ? (1 - p / v.p) * 100 : 0, 1)]],
      labels: labels, series: [["Future cost", cost, "#f59e0b"], ["Purchasing power of today's amount", pw, "#06b6d4"]], mode: "line" };
  };

  window.LF_ENGINES = E;

  /* ---------- UI binding ---------- */
  var key = root.getAttribute("data-calc"), form = $("#calc-form"), out = $("#calc-out");
  if (!form || !out || !E[key]) return;
  form.noValidate = true;

  var fields = Array.prototype.slice.call(form.querySelectorAll("[data-f]"));

  /* Ensure every form control has unique id & name attributes to avoid DevTools autofill/id warnings */
  fields.forEach(function (f, idx) {
    var k = f.getAttribute("data-f") || ("f" + idx);
    var suffix = f.type === "range" ? "range" : (f.tagName === "SELECT" ? "sel" : "num");
    var baseId = "lf-" + key + "-" + k + "-" + suffix;
    if (!f.id) f.id = baseId;
    if (!f.name) f.name = k + "_" + suffix;
  });

  var DEFAULTS = {};
  var P = {};
  fields.forEach(function (f) {
    var k = f.getAttribute("data-f");
    var defVal = f.getAttribute("data-default");
    if (defVal === null || defVal === "") {
      defVal = f.tagName === "SELECT"
        ? (Array.prototype.find.call(f.options, function (o) { return o.defaultSelected; }) || f.options[0] || { value: "" }).value
        : (f.defaultValue !== "" ? f.defaultValue : f.value);
    }
    if (DEFAULTS[k] === undefined) DEFAULTS[k] = defVal;
    P[k] = P[k] || {};
    if (f.type === "range") P[k].range = f;
    else if (f.tagName === "SELECT") P[k].sel = f;
    else P[k].num = f;
  });

  /* ---------- currency: scale money fields' example sizes (display only, no conversion) ---------- */
  var money = fields.filter(function (f) { return f.hasAttribute("data-money"); });
  money.forEach(function (f) {
    ["min", "max", "step"].forEach(function (a) { if (!f.hasAttribute("data-base-" + a)) f.setAttribute("data-base-" + a, f.getAttribute(a)); });
  });
  function applyCurrency() {
    if (!LF || !money.length || inrRules) return;
    var seen = {};
    money.forEach(function (f) {
      var k = f.getAttribute("data-f"), b = function (a) { return parseFloat(f.getAttribute("data-base-" + a)); };
      var st = LF.scaleStep(b("step")), mn = b("min") ? Math.max(st, Math.ceil(LF.scaleAmount(b("min")) / st) * st) : 0, mx = Math.max(mn + st, Math.floor(LF.scaleAmount(b("max")) / st) * st);
      f.min = mn; f.max = mx; f.step = st;
      if (seen[k]) return;
      seen[k] = true;
      var base = parseFloat(f.getAttribute("data-base-default")), d = LF.scaleAmount(base);
      d = Math.round(d / st) * st; d = Math.min(mx, Math.max(mn, Number(d.toFixed(6))));
      var p = P[k], untouched = p.num && String(p.num.value) === String(DEFAULTS[k]);
      DEFAULTS[k] = String(d);
      if (untouched) { if (p.num) p.num.value = d; if (p.range) p.range.value = d; }
      else if (p.range && p.num) { var x = parseNum(p.num.value); if (isFinite(x)) p.range.value = clamp(p.range, x, false); }
    });
  }

  function parseNum(raw) {
    if (typeof raw === "number") return raw;
    if (LF) return LF.parse(raw);
    var clean = String(raw == null ? "" : raw).replace(/[\u20b9,\s]/g, "");
    var n = parseFloat(clean);
    return isFinite(n) ? n : NaN;
  }

  function clamp(f, x, snapStep) {
    var mn = parseFloat(f.min), mx = parseFloat(f.max), st = parseFloat(f.step);
    if (snapStep && isFinite(st) && st > 0) {
      var anchor = isFinite(mn) ? mn : 0;
      var dec = (String(st).split(".")[1] || "").length;
      x = anchor + Math.round((x - anchor) / st) * st;
      x = Number(x.toFixed(dec));
    }
    if (isFinite(mn) && x < mn) x = mn;
    if (isFinite(mx) && x > mx) x = mx;
    return x;
  }

  function read() {
    var v = {};
    Object.keys(P).forEach(function (k) {
      var p = P[k], x = NaN;
      if (p.sel) {
        x = parseNum(p.sel.value);
      } else {
        if (p.num && p.num.value !== "") x = parseNum(p.num.value);
        if (!isFinite(x) && p.range) x = parseNum(p.range.value);
        if (!isFinite(x)) x = parseNum(DEFAULTS[k]);
      }
      v[k] = isFinite(x) ? x : 0;
    });
    return v;
  }

  function syncFrom(k, from) {
    var p = P[k];
    if (!p || !p.num || !p.range) return;
    if (from === "range") {
      p.num.value = p.range.value;
    } else {
      var x = parseNum(p.num.value);
      if (isFinite(x)) {
        p.range.value = clamp(p.range, x, false);
      }
    }
  }

  function svgChart(res) {
    var W = 640, H = 300, pl = 58, pr = 14, pt = 14, pb = 34, L = res.labels.length, maxv = 0, i, s;
    res.series.forEach(function (se) { se[1].forEach(function (x) { if (x > maxv) maxv = x; }); });
    if (res.mode === "stack") { maxv = 0; for (i = 0; i < L; i++) maxv = Math.max(maxv, res.series[0][1][i] + res.series[1][1][i]); }
    if (!maxv) maxv = 1;
    var nice = Math.pow(10, Math.floor(Math.log10(maxv))), top = Math.ceil(maxv / nice * 2) / 2 * nice; if (top < maxv) top = maxv;
    pl = Math.max(pl, Math.min(104, Math.ceil(crore(top).length * 6.4) + 14));
    var iw = W - pl - pr, ih = H - pt - pb, g = "", ticks = 4, t;
    var X = function (k) { return res.mode === "bars" || res.mode === "stack" ? pl + iw * (k + .5) / L : pl + (L > 1 ? iw * k / (L - 1) : iw / 2); };
    var Y = function (x) { return pt + ih - ih * x / top; };
    for (t = 0; t <= ticks; t++) {
      var yv = top * t / ticks, yy = Y(yv);
      g += '<line x1="' + pl + '" x2="' + (W - pr) + '" y1="' + yy + '" y2="' + yy + '" stroke="currentColor" stroke-opacity=".12"/><text x="' + (pl - 8) + '" y="' + (yy + 4) + '" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".65">' + crore(yv).replace("₹", "") + "</text>";
    }
    var step = Math.max(1, Math.ceil(L / 8));
    for (i = 0; i < L; i += step) g += '<text x="' + X(i) + '" y="' + (H - 12) + '" text-anchor="middle" font-size="11" fill="currentColor" fill-opacity=".65">' + res.labels[i] + "</text>";
    if (res.mode === "bars") {
      var bw = Math.min(90, iw / L * .5);
      res.series[0][1].forEach(function (x, k) { g += '<rect x="' + (X(k) - bw / 2) + '" y="' + Y(x) + '" width="' + bw + '" height="' + (ih - (Y(x) - pt)) + '" rx="8" fill="' + (k ? "#f59e0b" : "#06b6d4") + '"><title>' + res.labels[k] + ": " + inr(x) + "</title></rect>"; });
    } else if (res.mode === "stack") {
      var bw2 = Math.min(26, iw / L * .7);
      for (i = 0; i < L; i++) {
        var a = res.series[0][1][i], b = res.series[1][1][i];
        g += '<rect x="' + (X(i) - bw2 / 2) + '" y="' + Y(a) + '" width="' + bw2 + '" height="' + (ih - (Y(a) - pt)) + '" fill="' + res.series[0][2] + '"><title>' + res.labels[i] + " principal " + inr(a) + "</title></rect>";
        g += '<rect x="' + (X(i) - bw2 / 2) + '" y="' + Y(a + b) + '" width="' + bw2 + '" height="' + (Y(a) - Y(a + b)) + '" fill="' + res.series[1][2] + '"><title>' + res.labels[i] + " interest " + inr(b) + "</title></rect>";
      }
    } else {
      res.series.forEach(function (se, k) {
        var d = "", pts = se[1];
        pts.forEach(function (x, j) { d += (j ? "L" : "M") + X(j).toFixed(1) + " " + Y(x).toFixed(1); });
        if (res.mode === "area" && k === res.series.length - 1)
          g += '<path d="' + d + "L" + X(pts.length - 1).toFixed(1) + " " + (pt + ih) + "L" + X(0).toFixed(1) + " " + (pt + ih) + 'Z" fill="' + se[2] + '" fill-opacity=".16"/>';
        g += '<path class="draw" d="' + d + '" fill="none" stroke="' + se[2] + '" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>';
      });
    }
    var lg = res.series.map(function (se) { return '<span><i style="background:' + se[2] + '"></i>' + se[0] + "</span>"; }).join("");
    s = '<svg class="chart" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Chart of ' + res.series.map(function (x) { return x[0]; }).join(" and ") + '">' + g + '</svg><div class="legend">' + lg + "</div>";
    return s;
  }

  function render() {
    var v = read(), res;
    try { res = E[key](v); } catch (e) { out.innerHTML = '<p class="error">Please check the values you entered.</p>'; return; }
    var html = '<div class="stats">' + res.stats.map(function (s) { return '<div class="stat' + (s[2] ? " big" : "") + '"><span>' + s[0] + "</span><strong>" + s[1] + "</strong></div>"; }).join("") + "</div>";
    html += svgChart(res);
    if (res.note) html += '<p class="note" style="margin-top:14px">' + res.note + "</p>";
    if (res.table) html += '<details style="margin-top:14px"><summary>Year-by-year table</summary><div class="table-wrap" style="margin-top:10px;max-height:340px;overflow:auto"><table><thead><tr>' + res.table.head.map(function (h) { return "<th>" + h + "</th>"; }).join("") + "</tr></thead><tbody>" + res.table.rows.map(function (r) { return "<tr>" + r.map(function (c) { return "<td>" + c + "</td>"; }).join("") + "</tr>"; }).join("") + "</tbody></table></div></details>";
    out.innerHTML = html;
    var u = new URLSearchParams();
    if (LF && !LF.locked) u.set("cur", LF.code);
    Object.keys(P).forEach(function (k) {
      var val = P[k].sel ? P[k].sel.value : (P[k].num && P[k].num.value !== "" ? P[k].num.value : (P[k].range ? P[k].range.value : DEFAULTS[k]));
      u.set(k, val);
    });
    try { history.replaceState(null, "", "?" + u.toString()); } catch (e) {}
  }

  var statusEl = $("#calc-status"), calcTimer = null;
  function calculate(explicit) {
    clearTimeout(calcTimer);
    if (explicit) {
      render();
      if (statusEl) { statusEl.hidden = false; statusEl.textContent = "Result updated with your values."; }
      return;
    }
    calcTimer = setTimeout(function () {
      render();
      if (statusEl) statusEl.hidden = true;
    }, 40);
  }

  fields.forEach(function (f) {
    var k = f.getAttribute("data-f"), isRange = f.type === "range", isSel = f.tagName === "SELECT";
    if (isSel) {
      f.addEventListener("change", function () { calculate(false); });
      return;
    }
    f.addEventListener("input", function () {
      syncFrom(k, isRange ? "range" : "num");
      calculate(false);
    });
    f.addEventListener("change", function () {
      if (!isRange) {
        var x = parseNum(f.value);
        if (!isFinite(x)) x = parseNum(DEFAULTS[k]);
        if (isFinite(x)) {
          f.value = x;
          syncFrom(k, "num");
        }
      } else {
        syncFrom(k, "range");
      }
      calculate(false);
    });
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    Object.keys(P).forEach(function (k) {
      var p = P[k];
      if (p.num) {
        var x = parseNum(p.num.value);
        if (!isFinite(x)) x = parseNum(DEFAULTS[k]);
        if (isFinite(x)) p.num.value = x;
        syncFrom(k, "num");
      }
    });
    calculate(true);
  });

  applyCurrency();
  var qs = new URLSearchParams(location.search);
  Object.keys(P).forEach(function (k) {
    var q = qs.get(k);
    if (q !== null && q !== "") {
      if (P[k].sel) {
        P[k].sel.value = q;
      } else if (isFinite(parseNum(q))) {
        var n = parseNum(q);
        if (P[k].num) P[k].num.value = n;
        if (P[k].range) P[k].range.value = clamp(P[k].range, n, false);
      }
    }
  });

  var sh = $("#calc-share");
  if (sh) sh.addEventListener("click", function () {
    var u = location.href;
    if (navigator.share) navigator.share({ title: document.title, url: u }).catch(function () {});
    else if (navigator.clipboard) navigator.clipboard.writeText(u).then(function () {
      sh.textContent = "Link copied";
      setTimeout(function () { sh.textContent = "Share"; }, 2000);
    });
  });

  var rs = $("#calc-reset");
  if (rs) rs.addEventListener("click", function () {
    Object.keys(P).forEach(function (k) {
      var p = P[k], d = DEFAULTS[k];
      if (p.sel) p.sel.value = d;
      if (p.num) p.num.value = d;
      if (p.range) p.range.value = d;
    });
    calculate(true);
    if (statusEl) { statusEl.hidden = false; statusEl.textContent = "Reset to default values."; }
  });

  if (LF) LF.onChange(function () { applyCurrency(); render(); });
  render();
})();
