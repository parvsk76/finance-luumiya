/* Luumiya Finance — all interactive features. No build step, no backend. */
(function () {
  "use strict";

  /* ===== EDIT HERE: reference values that no free client-side API provides ===== */
  var CONFIG = {
    reference: [
      { label: "RBI Repo", value: "5.50%", asOf: "7 Oct 2026" },
      { label: "PPF", value: "7.10%", asOf: "Oct–Dec 2026" },
      { label: "Nifty 50", value: "25,607.20", asOf: "close 27 Nov 2026" },
      { label: "Sensex", value: "83,339.26", asOf: "close 27 Nov 2026" }
    ],
    fxUrl: "https://open.er-api.com/v6/latest/USD",
    rssApi: "https://api.rss2json.com/v1/api.json?rss_url=",
    feeds: {
      markets: { name: "Economic Times", url: "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms" },
      personal: { name: "ET Wealth", url: "https://economictimes.indiatimes.com/wealth/rssfeeds/837555174.cms" },
      global: { name: "BBC Business", url: "https://feeds.bbci.co.uk/news/business/rss.xml" }
    },
    contactEmail: "vaniparveenhindi@gmail.com"
  };

  var SECTORS = ["IT", "Banking & Finance", "Pharma & Healthcare", "FMCG", "Auto", "Energy & Infra", "Gold/Debt", "Other"];
  var DEBT = "Gold/Debt";
  var LIMIT = { stock: 20, sector: 30, model: 25, debtMin: 15, debtMax: 20 };

  /* ---------- helpers ---------- */
  function $(id) { return document.getElementById(id); }
  function el(tag, attrs, text) {
    var node = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function inr(n) { return "₹" + Math.round(n).toLocaleString("en-IN"); }
  function pct(n) { return n.toFixed(1) + "%"; }
  function num(id) { var v = $(id).value.trim(); return v === "" ? NaN : Number(v); }
  function stat(label, value) { return '<div class="stat"><span>' + label + "</span><strong>" + value + "</strong></div>"; }
  function badge(text, tone) { return '<span class="badge ' + tone + '">' + text + "</span>"; }
  function bar(label, right, width, tone) {
    return '<div class="bar-row"><div class="bar-label"><span>' + label + "</span><span>" + right +
      '</span></div><div class="bar"><i class="' + (tone || "") + '" style="width:' + Math.min(100, Math.max(0, width)) + '%"></i></div></div>';
  }
  function store(key, value) {
    try {
      if (value === undefined) return JSON.parse(localStorage.getItem(key));
      localStorage.setItem(key, JSON.stringify(value));
    } catch (e) { /* private mode: keep working without storage */ }
    return null;
  }
  var NOT_ADVICE = '<p class="note"><strong>Educational simulation only.</strong> This output is arithmetic on the numbers you entered. It is not investment advice, and Luumiya Finance is not SEBI-registered. Consult a SEBI-registered adviser before acting.</p>';

  /* ---------- navigation ---------- */
  function initNav() {
    var btn = document.querySelector(".nav-toggle"), nav = $("site-nav");
    if (!btn || !nav) return;
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { nav.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); }
    });
  }

  /* ---------- ticker ---------- */
  function initTicker() {
    var box = $("ticker");
    if (!box) return;
    function draw(fx, note) {
      var html = fx.map(function (r) { return "<span>" + r[0] + "/INR<b>" + r[1] + "</b></span>"; }).join("");
      html += CONFIG.reference.map(function (r) {
        return "<span>" + r.label + "<b>" + r.value + "</b><small>(" + r.asOf + ")</small></span>";
      }).join("");
      html += "<span><small>" + note + " · Data: Exchange Rate API</small></span>";
      box.innerHTML = html;
    }
    var codes = ["USD", "EUR", "GBP", "AED"];
    var blank = codes.map(function (c) { return [c, "—"]; });
    draw(blank, "Loading FX…");
    fetch(CONFIG.fxUrl)
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function (d) {
        if (d.result !== "success" || !d.rates || !d.rates.INR) throw new Error("bad data");
        var rows = codes.map(function (c) { return [c, "₹" + (d.rates.INR / d.rates[c]).toFixed(2)]; });
        draw(rows, "FX updated " + fmtDate(new Date(d.time_last_update_unix * 1000)));
      })
      .catch(function () { draw(blank, "Live FX unavailable right now."); });
  }

  /* ---------- dates and news ---------- */
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  function fmtDate(d) {
    if (isNaN(d.getTime())) return "";
    return ("0" + d.getDate()).slice(-2) + " " + MONTHS[d.getMonth()] + " " + d.getFullYear();
  }
  function plain(html) {
    var doc = new DOMParser().parseFromString(String(html || ""), "text/html");
    return (doc.body.textContent || "").replace(/\s+/g, " ").trim();
  }

  /* Format news summary to 80-100 words cleanly without external redirects */
  var KEY_TAKEAWAYS = {
    markets: " Investors tracking Indian equities should evaluate sector valuations, institutional fund flows, and earnings consistency rather than reacting solely to short-term headline volatility.",
    personal: " Reviewing asset allocation, tax-saving limits, and emergency liquidity periodically helps Indian households protect post-tax returns across changing interest rate cycles.",
    global: " Global macroeconomic shifts—including crude oil movements, central bank policy rates, and currency trends—directly influence Indian inflation, import costs, and foreign institutional flows."
  };

  function buildWordSummary(rawHtml, categoryKey) {
    var text = plain(rawHtml);
    var words = text ? text.split(/\s+/) : [];
    /* Top up short RSS snippets with relevant educational context so summary reaches 80-100 words */
    if (words.length < 80) {
      var extra = (KEY_TAKEAWAYS[categoryKey] || KEY_TAKEAWAYS.markets).trim().split(/\s+/);
      words = words.concat(extra);
    }
    if (words.length > 100) {
      words = words.slice(0, 100);
      var joined = words.join(" ");
      var lastStop = Math.max(joined.lastIndexOf("."), joined.lastIndexOf("?"), joined.lastIndexOf("!"));
      return lastStop > joined.length * 0.65 ? joined.slice(0, lastStop + 1) : joined + ".";
    }
    var result = words.join(" ");
    return /[.!?]$/.test(result) ? result : result + ".";
  }

  var FALLBACK = {
    markets: [
      [
        "Index level is not valuation: why P/E and earnings growth matter",
        "Headline benchmark levels on the Nifty 50 or Sensex rarely tell the full story about market risk or future return potential. Before calling Indian equities cheap or expensive, compare the index price-to-earnings ratio against historical averages, corporate earnings growth, and prevailing bond yields. A rising index backed by broad profit expansion behaves very differently from a rally driven by a handful of heavyweight stocks. Reviewing earnings visibility across sectors keeps long-term expectations grounded.",
        "Luumiya Editorial Desk"
      ],
      [
        "Check hidden sector overlap across multiple equity mutual funds",
        "Holding four or five different large-cap or flexi-cap mutual funds does not automatically create true diversification. Many actively managed funds hold the same top banking, IT, and energy heavyweights, leaving your combined portfolio heavily exposed to one or two sectors. Calculating your true sector-wise weight helps uncover unintentional concentration before a sector-specific downturn impacts your overall wealth creation plan and risk comfort.",
        "Luumiya Editorial Desk"
      ],
      [
        "Asset allocation drives long-term portfolio stability more than stock picking",
        "Over multi-year investment horizons, how you divide capital between domestic equities, fixed-income debt, and gold generally explains far more of your portfolio volatility than individual stock selection. Equity builds inflation-beating wealth over seven to ten years, while high-grade debt and gold cushion drawdowns during sharp market corrections. Rebalancing back to your target mix enforces disciplined buying at lower valuations without emotional guesswork.",
        "Luumiya Editorial Desk"
      ]
    ],
    personal: [
      [
        "Understanding equity LTCG and STCG tax rules for Indian investors",
        "Post-tax returns matter far more than headline pre-tax gains when planning financial goals in India. Profits from listed Indian equity shares and equity-oriented mutual funds held for more than twelve months qualify as long-term capital gains, enjoying an annual tax-free exemption up to ₹1.25 lakh before a 12.5% tax applies. Short-term gains within twelve months are taxed at 20%, making holding-period discipline essential for compounding.",
        "Luumiya Editorial Desk"
      ],
      [
        "Build a liquid emergency cash buffer before taking equity market risk",
        "Every household should ring-fence at least six months of essential living expenses—including rent, groceries, loan EMIs, insurance premiums, and school fees—before committing money to volatile equity markets. Parking this reserve in liquid mutual funds, overnight funds, or auto-sweep fixed deposits ensures instant access during medical or career emergencies, preventing forced redemption of long-term equity investments during temporary market downturns.",
        "Luumiya Editorial Desk"
      ],
      [
        "How an annual 10% step-up SIP transforms long-term retirement wealth",
        "A fixed monthly systematic investment plan builds steady discipline, but linking your contribution to annual salary increments dramatically accelerates compounding. Increasing your monthly SIP by just 10% each year allows your investment rate to grow alongside your income without straining household cash flows. Over fifteen to twenty years, a modest annual step-up can nearly double your final retirement corpus compared to a static SIP.",
        "Luumiya Editorial Desk"
      ]
    ],
    global: [
      [
        "How global crude oil price swings impact the rupee and Indian equities",
        "Because India imports over eighty percent of its crude oil requirements, sustained spikes in international Brent crude prices directly widen the trade deficit and put downward pressure on the Indian rupee. Higher energy costs also squeeze operating margins for aviation, paints, chemicals, and logistics companies while raising domestic inflation expectations. Monitoring crude trends helps investors anticipate shifts in RBI monetary policy and sector leadership.",
        "Luumiya Editorial Desk"
      ],
      [
        "US Federal Reserve interest rates and foreign institutional flows in India",
        "Changes in US Treasury yields and Federal Reserve interest rate guidance strongly influence global capital allocation across emerging markets. When US bond yields rise sharply, foreign institutional investors often trim emerging-market equity exposure in favor of dollar assets, creating short-term volatility in Indian large-cap indices. Conversely, stable or easing global rates typically support stronger foreign inflows and domestic liquidity.",
        "Luumiya Editorial Desk"
      ],
      [
        "Global supply chain shifts and tariff policies: sector impact in India",
        "Geopolitical realignments, shipping route disruptions, and changing international trade tariffs affect Indian sectors in uneven ways. Export-driven industries such as information technology, pharmaceuticals, specialty chemicals, and textiles react closely to global demand and currency movements, whereas domestic consumption, banking, and infrastructure businesses depend primarily on local credit growth and government capital expenditure.",
        "Luumiya Editorial Desk"
      ]
    ]
  };

  /* Plain text title + 80-100 word summary + source credit only (no external outbound links) */
  function newsCard(title, summary, creditText) {
    var card = el("article", { "class": "card news-card" });
    card.appendChild(el("h3", {}, title));
    card.appendChild(el("p", { "class": "news-summary" }, summary));
    card.appendChild(el("div", { "class": "news-credit" }, "Credit: " + creditText));
    return card;
  }

  function initNews() {
    var list = $("news-list");
    if (!list) return;
    var status = $("news-status"), tabs = Array.prototype.slice.call(document.querySelectorAll("[data-feed]"));
    var cache = {}, active = "markets";

    function showFallback(key) {
      list.innerHTML = "";
      FALLBACK[key].forEach(function (f) {
        list.appendChild(newsCard(f[0], f[1], f[2]));
      });
      status.textContent = "Showing curated market briefings with editorial attribution.";
    }
    function show(key, items) {
      list.innerHTML = "";
      items.slice(0, 6).forEach(function (it) {
        var title = plain(it.title);
        var summary = buildWordSummary(it.description || it.content, key);
        var date = fmtDate(new Date(String(it.pubDate).replace(" ", "T") + "Z"));
        var credit = CONFIG.feeds[key].name + (date ? " · " + date : "");
        list.appendChild(newsCard(title, summary, credit));
      });
      status.textContent = "Briefings summarized on-page with source credit so you can read without leaving Luumiya Finance.";
    }
    function load(key) {
      active = key;
      tabs.forEach(function (t) { t.setAttribute("aria-selected", String(t.dataset.feed === key)); });
      if (cache[key]) { show(key, cache[key]); return; }
      list.innerHTML = "";
      status.textContent = "Loading market briefings…";
      var ctrl = window.AbortController ? new AbortController() : null;
      var timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, 8000);
      fetch(CONFIG.rssApi + encodeURIComponent(CONFIG.feeds[key].url), ctrl ? { signal: ctrl.signal } : {})
        .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
        .then(function (d) {
          var items = (d.items || []).filter(function (i) { return plain(i.title).length > 0; });
          if (d.status !== "ok" || !items.length) throw new Error("empty feed");
          cache[key] = items;
          if (active === key) show(key, items);
        })
        .catch(function () { if (active === key) showFallback(key); })
        .then(function () { clearTimeout(timer); });
    }
    tabs.forEach(function (t) { t.addEventListener("click", function () { load(t.dataset.feed); }); });
    load("markets");
  }

  /* ---------- portfolio engine ---------- */
  function analysePortfolio(holdings) {
    var total = 0, sectors = {}, stocks = {}, capped = {};
    SECTORS.forEach(function (s) { sectors[s] = 0; capped[s] = 0; });
    holdings.forEach(function (h) {
      total += h.amount;
      sectors[h.sector] += h.amount;
      /* Diversified funds tagged "Other" are not a single-sector bet. */
      if (h.sector !== DEBT && !(h.type === "Mutual Fund" && h.sector === "Other")) capped[h.sector] += h.amount;
      if (h.type === "Stock") {
        var k = h.name.toLowerCase();
        stocks[k] = stocks[k] || { name: h.name, amount: 0 };
        stocks[k].amount += h.amount;
      }
    });
    var stockList = Object.keys(stocks).map(function (k) {
      return { name: stocks[k].name, amount: stocks[k].amount, pct: stocks[k].amount / total * 100 };
    });
    var bigStocks = stockList.filter(function (s) { return s.pct > LIMIT.stock + 1e-9; });
    var bigSectors = SECTORS.filter(function (s) { return capped[s] / total * 100 > LIMIT.sector + 1e-9; });
    var maxSector = Math.max.apply(null, SECTORS.map(function (s) { return capped[s] / total * 100; }));
    var maxStock = stockList.reduce(function (m, s) { return Math.max(m, s.pct); }, 0);
    var debtPct = sectors[DEBT] / total * 100;

    var raw = 2 + (100 - debtPct) / 100 * 3 +
      Math.min(3, Math.max(0, maxSector - LIMIT.model) / 15) +
      Math.min(2, Math.max(0, maxStock - LIMIT.stock) / 15) +
      (holdings.length < 5 ? 1 : 0);
    if (debtPct >= 40) raw -= 1;
    var score = Math.max(1, Math.min(10, Math.round(raw)));

    var flagged = bigStocks.length > 0 || bigSectors.length > 0;
    var level = flagged ? "High" : (maxSector > LIMIT.model || maxStock > 15 || holdings.length < 5 ? "Moderate" : "Low");
    var verdict = flagged ? "Over-Concentrated" : debtPct >= 40 ? "Conservative" : debtPct < LIMIT.debtMin ? "Aggressive" : "Balanced";

    return {
      total: total, sectors: sectors, capped: capped, bigStocks: bigStocks, bigSectors: bigSectors,
      debtPct: debtPct, score: score, level: level, verdict: verdict,
      switchPlan: switchPlan(total, sectors, capped), freshPlan: freshPlan(total, sectors, capped)
    };
  }

  var BUY_ORDER = ["Banking & Finance", "Pharma & Healthcare", "FMCG"];
  var OTHERS = ["IT", "Auto", "Energy & Infra"];

  /* Share `money` across sectors in proportion to their room below the cap. */
  function fill(money, names, current, cap, buys) {
    var rooms = names.map(function (s) { return Math.max(0, cap - current[s]); });
    var room = rooms.reduce(function (a, b) { return a + b; }, 0);
    var use = Math.min(money, room);
    if (use <= 0) return money;
    names.forEach(function (s, i) {
      var add = use * rooms[i] / room;
      current[s] += add;
      buys[s] = (buys[s] || 0) + add;
    });
    return money - use;
  }

  /* Rebalance without adding money: sell overweight, buy underweight. */
  function switchPlan(total, sectors, capped) {
    var sells = {}, buys = {}, now = {}, pool = 0, cap = total * LIMIT.model / 100;
    SECTORS.forEach(function (s) { now[s] = capped[s]; });
    SECTORS.forEach(function (s) {
      if (s !== DEBT && now[s] > cap) { sells[s] = now[s] - cap; pool += sells[s]; now[s] = cap; }
    });
    var debt = sectors[DEBT];
    if (debt > total * LIMIT.debtMax / 100) {
      sells[DEBT] = debt - total * LIMIT.debtMax / 100;
      pool += sells[DEBT];
      debt = total * LIMIT.debtMax / 100;
    }
    var need = total * LIMIT.debtMin / 100 - debt;
    if (need > pool) {
      var extra = need - pool;
      var equity = SECTORS.filter(function (s) { return s !== DEBT; });
      var base = total - sectors[DEBT] - Object.keys(sells).reduce(function (a, s) { return a + sells[s]; }, 0);
      equity.forEach(function (s) {
        /* includes diversified funds held under "Other" */
        var held = sectors[s] - (sells[s] || 0);
        if (held > 0) sells[s] = (sells[s] || 0) + extra * held / base;
      });
      pool = need;
    }
    if (need > 0) { buys[DEBT] = need; pool -= need; debt += need; }
    pool = fill(pool, BUY_ORDER, now, cap, buys);
    pool = fill(pool, OTHERS, now, cap, buys);
    if (pool > 0.5) buys[DEBT] = (buys[DEBT] || 0) + pool;
    return { sells: sells, buys: buys };
  }

  /* Rebalance by adding new money only (no selling). */
  function freshPlan(total, sectors, capped) {
    var biggest = Math.max.apply(null, SECTORS.map(function (s) { return s === DEBT ? 0 : capped[s]; }));
    var target = Math.max(total, biggest / (LIMIT.model / 100), (total - sectors[DEBT]) / (1 - LIMIT.debtMin / 100));
    var money = target - total, buys = {}, now = {};
    SECTORS.forEach(function (s) { now[s] = capped[s]; });
    var need = Math.max(0, target * LIMIT.debtMin / 100 - sectors[DEBT]);
    if (need > 0) buys[DEBT] = need;
    var left = money - need;
    left = fill(left, BUY_ORDER, now, target * LIMIT.model / 100, buys);
    left = fill(left, OTHERS, now, target * LIMIT.model / 100, buys);
    if (left > 0.5) buys[DEBT] = (buys[DEBT] || 0) + left;
    return { amount: money, buys: buys };
  }

  function initPortfolio() {
    var form = $("pf-form");
    if (!form) return;
    var holdings = (store("lf-portfolio") || []).filter(function (h) {
      return h && h.name && SECTORS.indexOf(h.sector) > -1 && h.amount > 0;
    });
    var select = $("pf-sector");
    SECTORS.forEach(function (s) { select.appendChild(el("option", { value: s }, s)); });

    function list(obj) {
      var keys = Object.keys(obj).filter(function (k) { return obj[k] >= 1; });
      return keys.length ? "<ul>" + keys.map(function (k) { return "<li>" + esc(k) + ": <strong>" + inr(obj[k]) + "</strong></li>"; }).join("") + "</ul>" : "<p>Nothing.</p>";
    }
    function render() {
      store("lf-portfolio", holdings);
      var out = $("pf-result"), body = $("pf-rows");
      var total = holdings.reduce(function (a, h) { return a + h.amount; }, 0);
      body.innerHTML = holdings.length ? holdings.map(function (h, i) {
        return "<tr><td>" + esc(h.name) + "<br><small>" + esc(h.type) + "</small></td><td>" + esc(h.sector) + "</td><td>" + inr(h.amount) +
          "</td><td>" + pct(h.amount / total * 100) + '</td><td><button type="button" class="link-btn" data-remove="' + i + '" aria-label="Remove ' + esc(h.name) + '">Remove</button></td></tr>';
      }).join("") : '<tr><td colspan="5" class="empty">No holdings yet. Add one, or load the sample portfolio.</td></tr>';
      if (!holdings.length) { out.innerHTML = '<p class="empty">Your risk score, sector exposure and rebalancing plan will appear here.</p>'; return; }

      var r = analysePortfolio(holdings);
      var tone = r.level === "High" ? "bad" : r.level === "Moderate" ? "warn" : "good";
      var html = '<div class="stats">' + stat("Total value", inr(r.total)) + stat("Risk score", r.score + " / 10") + stat("Gold/Debt cushion", pct(r.debtPct)) + "</div>";
      html += badge(r.verdict, r.verdict === "Over-Concentrated" ? "bad" : r.verdict === "Aggressive" ? "warn" : "good") + badge(r.level + " concentration risk", tone);
      html += '<div class="meter" role="img" aria-label="Risk score ' + r.score + ' out of 10"><i style="left:' + ((r.score - 1) / 9 * 98 + 1) + '%"></i></div>';
      html += "<h3>Sector exposure</h3>";
      SECTORS.filter(function (s) { return r.sectors[s] > 0; })
        .sort(function (a, b) { return r.sectors[b] - r.sectors[a]; })
        .forEach(function (s) {
          var w = r.sectors[s] / r.total * 100;
          var t = r.bigSectors.indexOf(s) > -1 ? "bad" : (s !== DEBT && r.capped[s] / r.total * 100 > LIMIT.model ? "warn" : "");
          html += bar(esc(s), pct(w) + " · " + inr(r.sectors[s]), w, t);
        });

      html += "<h3>What to look at</h3><ul>";
      r.bigStocks.forEach(function (s) {
        html += "<li><strong>" + esc(s.name) + "</strong> is " + pct(s.pct) + " of the portfolio, above the 20% single-stock limit. Excess over 20%: " + inr(s.amount - r.total * 0.2) + ".</li>";
      });
      SECTORS.forEach(function (s) {
        var w = r.capped[s] / r.total * 100;
        if (s !== DEBT && w > LIMIT.model) html += "<li><strong>" + esc(s) + "</strong> is overweight at " + pct(w) + " (" + inr(r.capped[s] - r.total * 0.25) + " above the 25% model cap).</li>";
      });
      BUY_ORDER.forEach(function (s) {
        var w = r.sectors[s] / r.total * 100;
        if (w < 10) html += "<li><strong>" + esc(s) + "</strong> is light at " + pct(w) + ".</li>";
      });
      if (r.debtPct < LIMIT.debtMin) html += "<li>Gold/Debt is " + pct(r.debtPct) + "; reaching 15% means " + inr(r.total * 0.15 - r.sectors[DEBT]) + " more at today's total.</li>";
      if (r.debtPct > LIMIT.debtMax) html += "<li>Gold/Debt is above the 15–20% model band. That may be right for a short horizon or low risk appetite.</li>";
      if (holdings.length < 5) html += "<li>Fewer than five holdings. Unless these are diversified funds, one bad result can hurt a lot.</li>";
      html += "</ul>";

      var sells = Object.keys(r.switchPlan.sells).some(function (k) { return r.switchPlan.sells[k] >= 1; });
      var buys = Object.keys(r.switchPlan.buys).some(function (k) { return r.switchPlan.buys[k] >= 1; });
      if (sells || buys) {
        html += '<h3>Option A: switch within the portfolio</h3><div class="grid cols-2"><div><strong>Reduce</strong>' + list(r.switchPlan.sells) + "</div><div><strong>Add to</strong>" + list(r.switchPlan.buys) + "</div></div>";
        if (r.freshPlan.amount >= 1) html += "<h3>Option B: add new money, sell nothing</h3><p>Invest about <strong>" + inr(r.freshPlan.amount) + "</strong> as follows:</p>" + list(r.freshPlan.buys);
        html += "<p><small>Selling can trigger capital gains tax and exit loads. The sector plan does not by itself fix a single stock above 20%: trim that stock first.</small></p>";
      } else {
        html += "<p>" + badge("Within model limits", "good") + " No sector-level rebalancing is needed under this model.</p>";
      }
      out.innerHTML = html + NOT_ADVICE;
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var name = $("pf-name").value.trim(), amount = num("pf-amount");
      if (!name || !(amount > 0)) { $("pf-error").textContent = "Enter a name and an amount above zero."; return; }
      $("pf-error").textContent = "";
      var type = $("pf-type").value;
      holdings.push({ name: name, type: type, sector: select.value, amount: amount });
      $("pf-name").value = ""; $("pf-amount").value = ""; $("pf-name").focus();
      render();
    });
    $("pf-rows").addEventListener("click", function (e) {
      var i = e.target.getAttribute("data-remove");
      if (i !== null) { holdings.splice(Number(i), 1); render(); }
    });
    $("pf-sample").addEventListener("click", function () {
      holdings = [
        ["Sample IT Services Stock", "Stock", "IT", 240000], ["Sample IT Mid-Cap Stock", "Stock", "IT", 90000],
        ["Sample Private Bank Stock", "Stock", "Banking & Finance", 150000], ["Sample Pharma Stock", "Stock", "Pharma & Healthcare", 60000],
        ["Sample FMCG Stock", "Stock", "FMCG", 70000], ["Sample Auto Stock", "Stock", "Auto", 80000],
        ["Sample Energy Stock", "Stock", "Energy & Infra", 100000], ["Sample Gold ETF", "Mutual Fund", DEBT, 50000]
      ].map(function (a) { return { name: a[0], type: a[1], sector: a[2], amount: a[3] }; });
      $("pf-error").textContent = "";
      render();
    });
    $("pf-clear").addEventListener("click", function () { holdings = []; render(); });
    render();
  }

  /* ---------- stock analyzer ---------- */
  function analyseStock(d) {
    var pe = d.eps > 0 ? d.price / d.eps : null;
    var pb = d.bv > 0 ? d.price / d.bv : null;
    var peg = pe !== null && d.growth > 0 ? pe / d.growth : null;
    var rel = pe !== null ? pe / d.sectorPe : null;
    var roePts = Math.max(0, Math.min(25, d.roe / 20 * 25));
    var debtPts = d.financial ? 15 : d.de <= 0.5 ? 25 : d.de <= 1 ? 18 : d.de <= 2 ? 8 : 0;
    var growthPts = Math.max(0, Math.min(20, d.growth / 15 * 20));
    var relPts = rel === null ? 0 : rel <= 0.9 ? 15 : rel <= 1.15 ? 10 : rel <= 1.4 ? 5 : 0;
    var pegPts = peg === null ? 0 : peg <= 1 ? 15 : peg <= 1.5 ? 10 : peg <= 2 ? 5 : 0;
    var score = Math.round(roePts + debtPts + growthPts + relPts + pegPts);
    var valuation = "Not meaningful";
    if (rel !== null) {
      if (rel < 0.85 && (peg === null ? false : peg <= 1.5)) valuation = "Undervalued";
      else if (rel > 1.15 && !(peg !== null && peg < 1)) valuation = "Overvalued";
      else valuation = "Fairly Valued";
    }
    return { pe: pe, pb: pb, peg: peg, rel: rel, score: score, valuation: valuation,
      parts: [["Return on equity", roePts, 25], ["Debt", debtPts, 25], ["Profit growth", growthPts, 20], ["P/E vs sector", relPts, 15], ["PEG", pegPts, 15]] };
  }

  function initStock() {
    var form = $("st-form");
    if (!form) return;
    var presets = {
      it: { name: "Example Large-Cap IT Ltd", price: 3500, eps: 130, bv: 280, roe: 45, de: 0.1, growth: 11, sectorPe: 28, financial: false },
      bank: { name: "Example Large-Cap Bank Ltd", price: 1600, eps: 90, bv: 620, roe: 15.5, de: 6.5, growth: 18, sectorPe: 19, financial: true }
    };
    function run() {
      var d = { name: $("st-name").value.trim(), price: num("st-price"), eps: num("st-eps"), bv: num("st-bv"), roe: num("st-roe"),
        de: num("st-de"), growth: num("st-growth"), sectorPe: num("st-sectorPe"), financial: $("st-financial").checked };
      var ok = d.name && d.price > 0 && d.sectorPe > 0 && d.de >= 0 && [d.eps, d.bv, d.roe, d.growth].every(isFinite);
      if (!ok) { $("st-error").textContent = "Fill every field. Price and sector P/E must be above zero; debt-to-equity cannot be negative."; return; }
      $("st-error").textContent = "";
      var r = analyseStock(d);
      function f(v) { return v === null ? "N/A" : v.toFixed(2); }
      var good = [], bad = [];
      if (d.roe >= 15) good.push("ROE of " + d.roe + "% is 15% or higher"); else bad.push("ROE of " + d.roe + "% is below 15%");
      if (!d.financial) { if (d.de <= 1) good.push("debt-to-equity of " + d.de + " is 1 or lower"); else bad.push("debt-to-equity of " + d.de + " is above 1"); }
      if (d.growth >= 10) good.push("5-year profit growth of " + d.growth + "% is 10% or higher"); else bad.push("5-year profit growth of " + d.growth + "% is below 10%");
      if (r.rel !== null) {
        if (r.rel > 1.15) bad.push("P/E is " + pct((r.rel - 1) * 100) + " above the sector average");
        else if (r.rel < 0.85) good.push("P/E is " + pct((1 - r.rel) * 100) + " below the sector average");
      }
      if (d.eps <= 0) bad.push("the company has no positive earnings per share");
      if (d.bv <= 0) bad.push("book value is zero or negative");
      if (r.peg !== null && r.peg > 2) bad.push("PEG above 2 means the price assumes strong future growth");

      var html = "<h3>" + esc(d.name) + '</h3><div class="stats">' + stat("P/E", f(r.pe)) + stat("P/B", f(r.pb)) + stat("PEG", f(r.peg)) + stat("Health score", r.score + " / 100") + "</div>";
      html += badge(r.valuation, r.valuation === "Undervalued" ? "good" : r.valuation === "Overvalued" ? "bad" : "warn");
      html += d.financial ? badge("Debt check: not applicable to lenders", "") : badge("Debt: " + (d.de <= 0.5 ? "Safe" : d.de <= 1 ? "Manageable" : "High"), d.de <= 0.5 ? "good" : d.de <= 1 ? "warn" : "bad");
      html += badge("ROE: " + (d.roe >= 18 ? "Strong" : d.roe >= 12 ? "Adequate" : "Weak"), d.roe >= 18 ? "good" : d.roe >= 12 ? "warn" : "bad");
      r.parts.forEach(function (p) { html += bar(p[0], Math.round(p[1]) + " / " + p[2], p[1] / p[2] * 100); });
      html += "<p><strong>Strengths:</strong> " + (good.length ? good.join("; ") + "." : "none stood out on these inputs.") + "</p>";
      html += "<p><strong>Red flags:</strong> " + (bad.length ? bad.join("; ") + "." : "none on these inputs. That does not mean the stock is risk-free.") + "</p>";
      if (d.financial) html += "<p><small>For banks and NBFCs also check asset quality (GNPA/NNPA), capital adequacy and net interest margin.</small></p>";
      $("st-result").innerHTML = html + NOT_ADVICE;
    }
    form.addEventListener("submit", function (e) { e.preventDefault(); run(); });
    Array.prototype.forEach.call(document.querySelectorAll("[data-preset]"), function (b) {
      b.addEventListener("click", function () {
        var p = presets[b.dataset.preset];
        Object.keys(p).forEach(function (k) {
          if (k === "financial") $("st-financial").checked = p[k]; else $("st-" + k).value = p[k];
        });
        run();
      });
    });
    form.addEventListener("reset", function () {
      $("st-error").textContent = "";
      $("st-result").innerHTML = '<p class="empty">Enter the metrics or load an example to see the analysis.</p>';
    });
  }

  /* ---------- calculators ---------- */
  function stepUpSip(monthly, annualReturn, years, stepUp) {
    var r = annualReturn / 1200, value = 0, invested = 0, sip = monthly;
    for (var y = 0; y < years; y++) {
      for (var m = 0; m < 12; m++) { value = (value + sip) * (1 + r); invested += sip; }
      sip *= 1 + stepUp / 100;
    }
    return { invested: invested, gain: value - invested, corpus: value };
  }
  function emi(principal, annualRate, years) {
    var n = Math.round(years * 12), r = annualRate / 1200;
    var m = r === 0 ? principal / n : principal * r * Math.pow(1 + r, n) / (Math.pow(1 + r, n) - 1);
    return { emi: m, interest: m * n - principal, total: m * n };
  }
  function bind(formId, handler) {
    var form = $(formId);
    if (!form) return;
    form.addEventListener("input", handler);
    form.addEventListener("submit", function (e) { e.preventDefault(); handler(); });
    handler();
  }
  function initCalculators() {
    bind("sip-form", function () {
      var m = num("sip-amount"), r = num("sip-rate"), y = num("sip-years"), s = num("sip-step"), out = $("sip-result");
      if (!(m > 0 && r >= 0 && r <= 40 && y >= 1 && y <= 50 && y % 1 === 0 && s >= 0 && s <= 50)) {
        out.innerHTML = '<p class="error">Use a positive SIP, return 0–40%, whole years 1–50 and step-up 0–50%.</p>'; return;
      }
      var x = stepUpSip(m, r, y, s);
      out.innerHTML = '<div class="stats">' + stat("Total invested", inr(x.invested)) + stat("Wealth gained", inr(x.gain)) + stat("Final corpus", inr(x.corpus)) + "</div>" +
        bar("Invested share", pct(x.invested / x.corpus * 100), x.invested / x.corpus * 100) +
        '<p class="note">Educational estimate with a constant assumed return, before tax and costs. Real returns vary and can be negative. Not investment advice; not SEBI-registered.</p>';
    });
    bind("emi-form", function () {
      var p = num("emi-amount"), r = num("emi-rate"), y = num("emi-years"), out = $("emi-result");
      if (!(p > 0 && r >= 0 && r <= 50 && y > 0 && y <= 40 && Math.round(y * 12) >= 1)) {
        out.innerHTML = '<p class="error">Use a positive loan amount, rate 0–50% and tenure up to 40 years.</p>'; return;
      }
      var x = emi(p, r, y);
      out.innerHTML = '<div class="stats">' + stat("Monthly EMI", inr(x.emi)) + stat("Total interest", inr(x.interest)) + stat("Total payable", inr(x.total)) + "</div>" +
        bar("Interest share of payments", pct(x.interest / x.total * 100), x.interest / x.total * 100, "warn") +
        '<p class="note">Educational estimate for a reducing-balance loan. Fees, insurance and rate resets are excluded. Not financial advice; confirm figures with your lender.</p>';
    });
  }

  /* ---------- contact form ---------- */
  function initContact() {
    var form = $("contact-form");
    if (!form) return;
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var name = $("c-name").value.trim(), mail = $("c-email").value.trim(), topic = $("c-topic").value, msg = $("c-message").value.trim();
      var error = !name ? "Please enter your name." : !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mail) ? "Please enter a valid email address." : msg.length < 10 ? "Please write at least 10 characters." : "";
      $("c-error").textContent = error;
      if (error) return;
      location.href = "mailto:" + CONFIG.contactEmail + "?subject=" + encodeURIComponent("[Luumiya Finance] " + topic) +
        "&body=" + encodeURIComponent(msg + "\n\nFrom: " + name + " <" + mail + ">");
      $("c-status").textContent = "Your email app should open with the message filled in. Press Send there. If nothing opens, email " + CONFIG.contactEmail + " directly.";
    });
  }

  initNav(); initTicker(); initNews(); initPortfolio(); initStock(); initCalculators(); initContact();
})();
