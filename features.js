/* Luumiya Finance: markets, funds, calculators, search, theme, PWA */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var all = function (q) { return Array.prototype.slice.call(document.querySelectorAll(q)); };
  var inr = function (n) { return "₹" + Math.round(n).toLocaleString("en-IN"); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var stat = function (l, v) { return '<div class="stat"><span>' + l + "</span><strong>" + v + "</strong></div>"; };
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function read(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }
  function dark() { return document.documentElement.getAttribute("data-theme") === "dark"; }

  /* ---------- theme ---------- */
  var themeBtn = $("theme-toggle");
  if (themeBtn) themeBtn.addEventListener("click", function () {
    var next = dark() ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    try { localStorage.setItem("lf-theme", next); } catch (e) {}
    widgets();
  });

  /* ---------- TradingView widgets (loaded when near the screen) ---------- */
  function mount(box) {
    var cfg = JSON.parse(box.getAttribute("data-config"));
    cfg.colorTheme = box.dataset.tv === "ticker-tape" ? "dark" : dark() ? "dark" : "light";
    cfg.locale = "in";
    box.innerHTML = '<div class="tradingview-widget-container"><div class="tradingview-widget-container__widget"></div></div>' +
      '<p class="credit"><a href="https://www.tradingview.com/" target="_blank" rel="nofollow noopener">Market widget by TradingView</a></p>';
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://s3.tradingview.com/external-embedding/embed-widget-" + box.dataset.tv + ".js";
    s.text = JSON.stringify(cfg);
    s.onerror = function () { box.innerHTML = '<p class="empty">Market widget could not load. Check your connection or content blocker.</p>'; };
    box.firstChild.appendChild(s);
    box.dataset.mounted = "1";
  }
  function widgets() {
    all("[data-tv]").forEach(function (box) {
      if (box.dataset.mounted) { mount(box); return; }
      if (!window.IntersectionObserver) { mount(box); return; }
      var io = new IntersectionObserver(function (e) { if (e[0].isIntersecting) { io.disconnect(); mount(box); } }, { rootMargin: "300px" });
      io.observe(box);
    });
  }
  widgets();

  /* ---------- delayed Indian indices from data/market.json ---------- */
  function indices() {
    var box = $("indices");
    if (!box) return;
    fetch("/api/market").then(function (r) { if (!r.ok) throw 0; return r; }).catch(function () { return fetch("/api/market").then(function (r) { if (!r.ok) throw 0; return r; }).catch(function () { return fetch("/api/market").then(function (r) { if (!r.ok) throw 0; return r; }).catch(function () { return fetch("/data/market.json?v=" + Date.now(), { cache: "no-store" }); }); }); })
      .then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (d) {
        var age = Date.now() - Date.parse(d.updated);
        if (!d.indices || !d.indices.length || !(age < 5 * 864e5)) throw 0;
        box.innerHTML = d.indices.map(function (i) {
          var diff = i.price - i.prevClose, up = diff >= 0;
          var time = new Date(i.time * 1000).toLocaleString("en-IN", { timeZone: "Asia/Kolkata", day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });
          return '<div class="card quote"><span>' + esc(i.name) + "</span><strong>" + i.price.toLocaleString("en-IN", { maximumFractionDigits: 2 }) +
            '</strong><em class="' + (up ? "up" : "down") + '">' + (up ? "▲ +" : "▼ ") + diff.toFixed(2) + " (" + (diff / i.prevClose * 100).toFixed(2) + "%)</em><small>Delayed · as of " + time + " IST</small></div>";
        }).join("");
        box.hidden = false;
      }).catch(function () { box.hidden = true; });
  }
  indices();
  if ($("indices")) setInterval(indices, 5 * 60 * 1000);

  /* ---------- session clock ---------- */
  var session = $("session");
  if (session) {
    var ist = new Date(Date.now() + 330 * 60000), day = ist.getUTCDay(), mins = ist.getUTCHours() * 60 + ist.getUTCMinutes();
    var open = day > 0 && day < 6 && mins >= 555 && mins < 930;
    session.textContent = open ? "Within NSE/BSE regular trading hours (holidays not checked)" : "Outside NSE/BSE regular trading hours";
    session.className = "badge " + (open ? "good" : "warn");
  }

  /* ---------- upcoming dates: past ones disappear on their own ---------- */
  all("[data-date]").forEach(function (li) { if (Date.parse(li.dataset.date + "T23:59:59+05:30") < Date.now()) li.remove(); });

  /* ---------- mutual fund explorer ---------- */
  var MF = "https://api.mfapi.in/mf";
  function mfDate(s) { var p = s.split("-"); return Date.UTC(+p[2], +p[1] - 1, +p[0]); }
  function returnsFor(data, years) {
    var latest = data[0], target = new Date(latest.t);
    target.setUTCMonth(target.getUTCMonth() - Math.round(years * 12));
    for (var i = 0; i < data.length; i++) if (data[i].t <= target.getTime()) {
      if (target.getTime() - data[i].t > 15 * 864e5) return null;
      var g = latest.v / data[i].v;
      return (years > 1 ? Math.pow(g, 1 / years) - 1 : g - 1) * 100;
    }
    return null;
  }
  function chart(data) {
    var from = data[0].t - 365 * 864e5, pts = data.filter(function (d) { return d.t >= from; }).reverse();
    if (pts.length < 2) return "";
    var v = pts.map(function (p) { return p.v; }), lo = Math.min.apply(null, v), hi = Math.max.apply(null, v);
    var t0 = pts[0].t, span = pts[pts.length - 1].t - t0 || 1;
    var line = pts.map(function (p) { return ((p.t - t0) / span * 600).toFixed(1) + "," + (190 - (p.v - lo) / ((hi - lo) || 1) * 180).toFixed(1); }).join(" ");
    return '<svg class="nav-chart" viewBox="0 0 600 200" preserveAspectRatio="none" role="img" aria-label="NAV over the last year, low ' + lo.toFixed(2) + ", high " + hi.toFixed(2) + '"><polyline points="' + line + '"/></svg><p><small>Last 12 months · low ₹' + lo.toFixed(2) + " · high ₹" + hi.toFixed(2) + "</small></p>";
  }
  var mfForm = $("mf-form");
  if (mfForm) {
    var watch = read("lf-watch") || [], status = $("mf-status"), results = $("mf-results"), detail = $("mf-detail");
    var getJson = function (u) { return fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }); };
    var showFund = function (code) {
      detail.innerHTML = '<p class="empty">Loading NAV history…</p>';
      getJson(MF + "/" + encodeURIComponent(code)).then(function (d) {
        var data = (d.data || []).map(function (x) { return { t: mfDate(x.date), v: parseFloat(x.nav), d: x.date }; }).filter(function (x) { return x.v > 0; });
        if (!data.length) throw 0;
        var m = d.meta, saved = watch.some(function (w) { return w.code === String(code); });
        var cells = [["1 month", 1 / 12], ["6 months", 0.5], ["1 year", 1], ["3 years (CAGR)", 3], ["5 years (CAGR)", 5]].map(function (p) {
          var r = returnsFor(data, p[1]); return stat(p[0], r === null ? "N/A" : '<span class="' + (r >= 0 ? "up" : "down") + '">' + r.toFixed(2) + "%</span>");
        }).join("");
        var stale = Date.now() - data[0].t > 10 * 864e5;
        detail.innerHTML = "<h3>" + esc(m.scheme_name) + "</h3><p><small>" + esc(m.fund_house) + " · " + esc(m.scheme_category) + "</small></p>" +
          '<div class="stats">' + stat("Latest NAV", "₹" + data[0].v.toFixed(4)) + stat("NAV date", data[0].d) + "</div>" +
          (stale ? '<p class="note">This NAV is more than 10 days old. The scheme may be closed or merged.</p>' : "") +
          '<div class="stats">' + cells + "</div>" + chart(data) +
          '<button type="button" class="btn" id="mf-save">' + (saved ? "Remove from watchlist" : "Add to watchlist") + "</button>" +
          '<p class="note">NAV data from mfapi.in. Past performance does not indicate future returns. Verify on the AMC or AMFI website. Not a recommendation.</p>';
        $("mf-save").onclick = function () {
          if (saved) watch = watch.filter(function (w) { return w.code !== String(code); });
          else watch.push({ code: String(code), name: m.scheme_name });
          save("lf-watch", watch); drawWatch(); showFund(code);
        };
      }).catch(function () { detail.innerHTML = '<p class="empty">NAV data is unavailable right now. Please try again later.</p>'; });
    };
    var buttons = function (box, list) {
      box.innerHTML = "";
      list.forEach(function (f) {
        var b = document.createElement("button"); b.type = "button"; b.className = "pick"; b.textContent = f.name;
        b.onclick = function () { showFund(f.code); if (window.innerWidth < 940) detail.scrollIntoView(); };
        box.appendChild(b);
      });
    };
    var drawWatch = function () {
      if (watch.length) buttons($("mf-watch"), watch); else $("mf-watch").innerHTML = "<p><small>No saved funds yet.</small></p>";
    };
    mfForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var q = $("mf-q").value.trim();
      if (q.length < 3) { status.textContent = "Type at least 3 characters."; return; }
      status.textContent = "Searching…"; results.innerHTML = "";
      getJson(MF + "/search?q=" + encodeURIComponent(q)).then(function (list) {
        status.textContent = list.length ? "Showing " + Math.min(list.length, 25) + " of " + list.length + " schemes. Check Direct/Regular and Growth/IDCW." : "No scheme found.";
        buttons(results, list.slice(0, 25).map(function (f) { return { code: String(f.schemeCode), name: f.schemeName }; }));
      }).catch(function () { status.textContent = "Fund search is unavailable right now."; });
    });
    drawWatch();
  }

  /* ---------- calculators ---------- */
  var SLABS = [[400000, 0], [800000, 0.05], [1200000, 0.10], [1600000, 0.15], [2000000, 0.20], [2400000, 0.25], [Infinity, 0.30]];
  function incomeTax(gross, salaried) {
    var taxable = Math.max(0, gross - (salaried ? 75000 : 0)), tax = 0, prev = 0;
    SLABS.forEach(function (s) { if (taxable > prev) tax += (Math.min(taxable, s[0]) - prev) * s[1]; prev = s[0]; });
    if (taxable <= 1200000) tax = 0; else tax = Math.min(tax, taxable - 1200000);
    return { taxable: taxable, tax: tax, cess: tax * 0.04, total: tax * 1.04 };
  }
  var CALC = {
    lumpsum: function (v) { var f = v.p * Math.pow(1 + v.r / 100, v.y); return [["Invested", v.p], ["Gain", f - v.p], ["Future value", f]]; },
    goal: function (v) {
      var target = v.g * Math.pow(1 + v.i / 100, v.y), n = v.y * 12, r = v.r / 1200;
      var sip = r ? target / ((Math.pow(1 + r, n) - 1) / r * (1 + r)) : target / n;
      return [["Goal after inflation", target], ["Monthly SIP needed", sip], ["You would invest", sip * n]];
    },
    swp: function (v) {
      var bal = v.p, r = v.r / 1200, paid = 0, m = 0, n = v.y * 12;
      while (m < n && bal > 0) { bal *= 1 + r; var w = Math.min(v.w, bal); bal -= w; paid += w; m++; }
      return [["Total withdrawn", paid], ["Balance left", bal], ["Months funded", String(m) + " of " + n]];
    },
    ppf: function (v) {
      var bal = 0; for (var i = 0; i < v.y; i++) bal = (bal + v.p) * (1 + v.r / 100);
      return [["Deposited", v.p * v.y], ["Interest", bal - v.p * v.y], ["Maturity value", bal]];
    },
    fd: function (v) { var f = v.p * Math.pow(1 + v.r / 400, v.y * 4); return [["Deposit", v.p], ["Interest (before tax)", f - v.p], ["Maturity value", f]]; },
    rd: function (v) {
      var n = v.y * 12, f = 0; for (var m = 0; m < n; m++) f += v.p * Math.pow(1 + v.r / 400, (n - m) / 3);
      return [["Deposited", v.p * n], ["Interest (before tax)", f - v.p * n], ["Maturity value", f]];
    },
    retire: function (v) {
      var years = v.ra - v.age, expense = v.e * 12 * Math.pow(1 + v.i / 100, years), real = (1 + v.r / 100) / (1 + v.i / 100) - 1;
      var corpus = Math.abs(real) < 1e-9 ? expense * v.d : expense * (1 - Math.pow(1 + real, -v.d)) / real * (1 + real);
      return [["Monthly expense at retirement", expense / 12], ["Corpus needed", corpus], ["Years to retire", String(years)]];
    },
    cagr: function (v) { return [["CAGR", ((Math.pow(v.f / v.p, 1 / v.y) - 1) * 100).toFixed(2) + "%"], ["Total return", ((v.f / v.p - 1) * 100).toFixed(2) + "%"], ["Gain", v.f - v.p]]; },
    tax: function (v) {
      var t = incomeTax(v.p, v.s === 1);
      return [["Taxable income", t.taxable], ["Tax before cess", t.tax], ["Cess 4%", t.cess], ["Total tax", t.total], ["Average monthly", t.total / 12]];
    }
  };
  all("form[data-calc]").forEach(function (form) {
    var out = form.parentNode.querySelector(".calc-out");
    function run() {
      var v = {}, ok = true;
      all("#" + form.id + " [name]").forEach(function (f) {
        v[f.name] = Number(f.value);
        if (f.value === "" || !(v[f.name] >= Number(f.min || 0)) || (f.max && v[f.name] > Number(f.max)) || (f.step === "1" && v[f.name] % 1 !== 0)) ok = false;
      });
      if (form.dataset.calc === "retire" && !(v.ra > v.age)) ok = false;
      if (!ok) { out.innerHTML = '<p class="error">Check the values: ' + esc(form.dataset.help) + "</p>"; return; }
      out.innerHTML = '<div class="stats">' + CALC[form.dataset.calc](v).map(function (r) { return stat(r[0], typeof r[1] === "number" ? inr(r[1]) : r[1]); }).join("") + "</div>";
    }
    form.addEventListener("input", run);
    form.addEventListener("submit", function (e) { e.preventDefault(); run(); });
    run();
  });
  window.LuumiyaCalc = { calc: CALC, incomeTax: incomeTax, returnsFor: returnsFor };

  /* ---------- money health check ---------- */
  var health = $("health-form");
  if (health) health.addEventListener("change", function () {
    var boxes = all("#health-form input"), done = boxes.filter(function (b) { return b.checked; }).length;
    var todo = boxes.filter(function (b) { return !b.checked; })[0];
    $("health-out").innerHTML = '<div class="stats">' + stat("Money health", Math.round(done / boxes.length * 100) + " / 100") + '</div><div class="bar"><i style="width:' + done / boxes.length * 100 + '%"></i></div><p>' +
      (todo ? 'Next step: <a href="' + todo.dataset.link + '">' + esc(todo.parentNode.textContent.trim()) + "</a>" : "All basics ticked. Review them once a year.") + "</p>";
    save("lf-health", boxes.map(function (b) { return b.checked; }));
  });
  if (health) { (read("lf-health") || []).forEach(function (c, i) { var b = all("#health-form input")[i]; if (b) b.checked = c; }); health.dispatchEvent(new Event("change")); }

  /* ---------- official economy & finance news ---------- */
  var newsList = $("news-list");
  if (newsList) {
    var newsStatus = $("news-status");
    fetch("/data/news.json?v=" + Date.now(), { cache: "no-store" })
      .then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (d) {
        var items = Array.isArray(d && d.items) ? d.items : [];
        if (!items.length) {
          if (newsStatus) newsStatus.textContent = "No official updates available right now.";
          return;
        }
        if (newsStatus) {
          newsStatus.textContent = "Showing " + items.length + " updates" + (d.updatedAt ? " · Last updated: " + d.updatedAt : "");
        }
        newsList.innerHTML = items.map(function (it) {
          return '<article class="card">' +
            '<p><small>' + esc(it.category || "Economy & Markets") +
            (it.source ? " · " + esc(it.source) : "") +
            (it.publishedAt ? " · " + esc(it.publishedAt) : "") +
            "</small></p>" +
            "<h2>" + esc(it.title || "") + "</h2>" +
            "<p>" + esc(it.summary || "") + "</p>" +
            "</article>";
        }).join("");
      })
      .catch(function () {
        if (newsStatus) newsStatus.textContent = "Could not load official updates right now.";
      });
  }

  /* ---------- search and glossary filter ---------- */
  var q = $("site-search");
  if (q && window.LF_INDEX) q.addEventListener("input", function () {
    var t = q.value.trim().toLowerCase(), box = $("search-results");
    var hits = t.length < 2 ? [] : window.LF_INDEX.filter(function (i) { return (i[0] + " " + i[2]).toLowerCase().indexOf(t) > -1; }).slice(0, 7);
    box.innerHTML = hits.map(function (i) { return '<a href="' + i[1] + '">' + esc(i[0]) + "</a>"; }).join("") || (t.length > 1 ? "<span>No match</span>" : "");
  });
  var gq = $("gloss-q");
  if (gq) gq.addEventListener("input", function () {
    all(".term").forEach(function (el) { el.hidden = el.textContent.toLowerCase().indexOf(gq.value.toLowerCase()) < 0; });
    all(".gloss-group").forEach(function (g) { g.hidden = !g.querySelector(".term:not([hidden])"); });
  });

  /* ---------- share ---------- */
  var share = $("share-btn");
  if (share) share.addEventListener("click", function () {
    if (navigator.share) navigator.share({ title: document.title, url: location.href }).catch(function () {});
    else if (navigator.clipboard) navigator.clipboard.writeText(location.href).then(function () { share.textContent = "Link copied"; });
  });

  /* ---------- PWA ---------- */
  if ("serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("/sw.js");
})();
