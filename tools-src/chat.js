/* Luumiya assistant. Paste your Worker URL below to switch on Gemini answers.
   NEVER put an API key in this file or anywhere in the website. */
(function () {
  "use strict";
  var CHAT_ENDPOINT = window.LF_CHAT_ENDPOINT || "https://luumiya-finance-chat.parvsk76.workers.dev";
  var history = [], busy = false;
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; }
  var name = CHAT_ENDPOINT ? "Luumiya AI" : "Luumiya Help";
  var fab = el("button", "chat-fab", "💬 " + (CHAT_ENDPOINT ? "Ask AI" : "Ask"));
  fab.type = "button"; fab.setAttribute("aria-expanded", "false");
  var box = el("section", "chat-box"); box.hidden = true; box.setAttribute("aria-label", name);
  box.innerHTML = '<div class="chat-head"><strong></strong><button type="button" aria-label="Close chat">✕</button></div><div class="chat-log" aria-live="polite"></div><div class="chat-chips"></div>' +
    '<form class="chat-form"><input id="lf-chat-q" name="question" maxlength="500" aria-label="Your question" placeholder="e.g. SIP kya hota hai?" autocomplete="off"><button class="btn">Send</button></form><p class="chat-legal">Education only, not investment advice. Answers can be wrong. Do not share personal or account details.</p>';
  box.querySelector("strong").textContent = name;
  document.body.appendChild(box); document.body.appendChild(fab);
  /* Inline !important beats any stylesheet rule, so an old cached or stale style.css can never hide the assistant. */
  function force(node, shown, mode) { node.style.setProperty("display", shown ? mode : "none", "important"); }
  force(fab, true, "inline-block"); force(box, false, "flex");
  var log = box.querySelector(".chat-log"), form = box.querySelector("form"), input = form.querySelector("input"), chips = box.querySelector(".chat-chips");

  function say(who, text, link) {
    var m = el("div", "msg " + who, text);
    if (link) { var a = el("a", "", "Open: " + link[0]); a.href = link[1]; m.appendChild(el("br")); m.appendChild(a); }
    log.appendChild(m); log.scrollTop = log.scrollHeight; return m;
  }
  function consented() { try { return sessionStorage.getItem("lf-ai-ok") === "1"; } catch (e) { return box.dataset.ok === "1"; } }
  function gate() {
    if (!CHAT_ENDPOINT || consented()) return false;
    if (log.querySelector(".gate")) return true;
    var m = say("bot", "Your messages are sent to Google's Gemini service through our relay. On the free service Google may use and review them to improve its products. ");
    var b = el("button", "btn gate", "I am 18 or older and agree"); b.type = "button";
    b.onclick = function () { box.dataset.ok = "1"; try { sessionStorage.setItem("lf-ai-ok", "1"); } catch (e) {} b.remove(); say("bot", "Thanks. Ask your question."); input.focus(); };
    m.appendChild(b); return true;
  }
  /* ---------- links to our own tools, guides and pages (shown under every answer) ---------- */
  var INDEX = window.LF_INDEX || [], PATHS = {}, TITLE = {};
  INDEX.forEach(function (r) { PATHS[r[1]] = 1; TITLE[r[1]] = r[0]; });
  var C = "/calculators/";
  var ALIAS = [
    [/\b(step.?up|increase.*sip|sip.*increase)\b/, [C + "stepup-sip-calculator", "/guide-sip-step-up"]],
    [/\b(sip|systematic|monthly invest|compound|corpus|mutual fund.*monthly)\b/, [C + "sip-calculator", "/guide-sip-step-up", C + "stepup-sip-calculator"]],
    [/\b(lump ?sum|one.?time invest)\b/, [C + "lumpsum-calculator"]],
    [/\b(goal|target|dream|education|shaadi|wedding|car|house.*save)\b/, [C + "goal-sip-calculator"]],
    [/\b(emi|loan|home loan|housing|car loan|borrow|karz|interest rate|prepay)\b/, [C + "emi-calculator", "/guide-home-loan", "/guide-credit-score"]],
    [/\b(credit score|cibil|credit card)\b/, ["/guide-credit-score"]],
    [/\b(ppf|provident)\b/, [C + "ppf-calculator", "/guide-ppf"]],
    [/\b(nps|pension|national pension)\b/, [C + "nps-calculator", "/guide-nps"]],
    [/\b(retire|retirement|retirement corpus|old age)\b/, [C + "retirement-calculator", "/guide-nps"]],
    [/\b(fd|fixed deposit|recurring|rd|bank deposit)\b/, [C + "fd-calculator", C + "rd-calculator"]],
    [/\b(swp|withdrawal|monthly income from)\b/, [C + "swp-calculator"]],
    [/\b(cagr|return|returns|xirr|growth rate)\b/, [C + "cagr-calculator"]],
    [/\b(inflation|mehngai|mahangai|purchasing power|real return)\b/, [C + "inflation-calculator", "/guide-multi-currency-financial-planning"]],
    [/\b(tax|itr|income tax|regime|80c|slab|deduction)\b/, [C + "income-tax-calculator", "/guide-new-tax-regime"]],
    [/\b(capital gain|ltcg|stcg)\b/, ["/guide-capital-gains-tax"]],
    [/\b(emergency|rainy day|safety net|job loss)\b/, ["/guide-emergency-fund"]],
    [/\b(insurance|bima|term plan|health cover|lic)\b/, ["/guide-insurance"]],
    [/\b(asset allocation|diversif|rebalanc|portfolio|risk)\b/, ["/portfolio-analyzer", "/guide-asset-allocation"]],
    [/\b(index fund|etf|active fund|expense ratio|direct plan|regular plan)\b/, ["/guide-index-vs-active", "/mutual-funds"]],
    [/\b(mutual fund|nav|amc|elss|fund)\b/, ["/mutual-funds", "/guide-mutual-fund-basics"]],
    [/\b(stock|share|equity|nse|bse|company|pe ratio|p\/e|eps|valuation|fundamental|demat|ipo)\b/, ["/stock-insight", "/stock-analyzer", "/guide-stock-market-beginners"]],
    [/\b(balance sheet|financial statement|annual report|roe)\b/, ["/guide-read-financials"]],
    [/\b(nifty|sensex|market|gold|dollar|index level)\b/, ["/markets"]],
    [/\b(currency|usd|aud|nzd|cad|eur|gbp|sgd|aed|jpy|dollar|euro|pound|dirham|yen|nri|abroad|expat|forex)\b/, ["/guide-multi-currency-financial-planning", "/calculators"]],
    [/\b(war|geopolit|oil|global)\b/, ["/guide-geopolitics"]],
    [/\b(scam|fraud|cheat|fake)\b/, ["/guide-avoid-scams"]],
    [/\b(news|rbi|pib|announcement)\b/, ["/news"]],
    [/\b(meaning|define|term|what does)\b/, ["/glossary"]]
  ];
  function words(t) { return (t || "").toLowerCase().replace(/[^a-z0-9 \/]/g, " "); }
  function relatedLinks(q, reply, wanted) {
    var out = [], seen = {};
    function add(p) { if (PATHS[p] && !seen[p] && out.length < 3) { seen[p] = 1; out.push(p); } }
    (wanted || []).forEach(add);                                     /* pages the model chose from our list */
    var qs = words(q), as = words(reply);
    ALIAS.forEach(function (a) { if (out.length < 3 && a[0].test(qs)) a[1].forEach(add); });   /* what the person asked */
    ALIAS.forEach(function (a) { if (out.length < 3 && a[0].test(as)) a[1].forEach(add); });   /* what the answer talks about */
    if (out.length < 3) {                                           /* keyword score against the site search index */
      var toks = (qs + " " + as).split(/\s+/).filter(function (w) { return w.length > 2; });
      INDEX.map(function (r) {
        var hay = " " + words(r[0] + " " + r[2]) + " ";
        return [r[1], toks.reduce(function (n, w) { return n + (hay.indexOf(" " + w) > -1 ? 1 : 0); }, 0)];
      }).sort(function (a, b) { return b[1] - a[1]; }).forEach(function (x) { if (x[1] > 1) add(x[0]); });
    }
    if (!out.length) ["/calculators", "/guides", "/faq"].forEach(add);
    return out.slice(0, 3);
  }
  function addLinks(m, paths) {
    if (!paths.length) return;
    var box2 = el("div", "chat-links"); box2.appendChild(el("strong", "", "Try on Luumiya Finance:"));
    paths.forEach(function (p) { var a = el("a", "", (TITLE[p] || p).replace(/\s*\|.*$/, "")); a.href = p; box2.appendChild(a); });
    m.appendChild(box2);
  }
  /* The model may end with "LINKS: /path, /path". Only paths that exist in our own index are ever used. */
  function splitLinks(reply) {
    var wanted = [], text = reply.replace(/\n?\s*LINKS?:\s*([^\n]*)\s*$/i, function (_, l) {
      (l.match(/\/[a-z0-9\-\/]*/gi) || []).forEach(function (p) { wanted.push(p.replace(/\/$/, "") || "/"); }); return "";
    });
    return { text: text.replace(/\*\*|^#+ /gm, "").trim(), wanted: wanted };
  }

  var STOP = /^(what|is|are|the|a|an|how|do|i|to|of|in|for|kya|hai|hota|kaise|ke|ka|ki|me|mein|my|can|should)$/;
  function localAnswer(q) {
    var words = q.toLowerCase().replace(/[^a-z0-9 ]/g, " ").split(/\s+/).filter(function (w) { return w.length > 1 && !STOP.test(w); });
    var best = null, score = 0;
    (window.LF_FAQ || []).forEach(function (f) {
      var question = " " + f[0].toLowerCase().replace(/[^a-z0-9]+/g, " ") + " ";
      var s = words.reduce(function (n, w) { return n + (question.indexOf(" " + w + " ") > -1 || question.indexOf(" " + w + "s ") > -1 ? 1 : 0); }, 0);
      if (s > score) { score = s; best = f; }
    });
    return best ? { text: best[1], link: [best[0], best[2]] } : { text: "I could not find that in our answers. Try words like SIP, tax, PPF, emergency fund or demat.", link: ["All common questions", "/faq"] };
  }
  function ask(q) {
    if (busy || !q) return;
    if (gate()) return;
    say("user", q); input.value = "";
    if (!CHAT_ENDPOINT) { var r = localAnswer(q); var lm = say("bot", r.text); addLinks(lm, relatedLinks(q, r.text, [r.link[1]])); return; }
    busy = true;
    var wait = say("bot", "Thinking…");
    history.push({ role: "user", text: q });
    fetch(CHAT_ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ messages: history.slice(-7) }) })
      .then(function (r) { return r.json().then(function (d) { if (!r.ok || !d.reply) throw new Error(d.error || ""); return d.reply; }); })
      .then(function (reply) {
        var sp = splitLinks(reply);
        wait.textContent = sp.text; history.push({ role: "model", text: sp.text });
        addLinks(wait, relatedLinks(q, sp.text, sp.wanted));
      })
      .catch(function (e) {
        history.pop(); var r = localAnswer(q);
        wait.textContent = (e.message || "The AI service is unavailable right now.") + " From our guides: " + r.text;
        addLinks(wait, relatedLinks(q, r.text, [r.link[1]]));
      })
      .then(function () { busy = false; log.scrollTop = log.scrollHeight; });
  }
  ["What is a SIP?", "How much emergency fund do I need?", "How are equity gains taxed?"].forEach(function (q) {
    var b = el("button", "", q); b.type = "button"; b.onclick = function () { ask(q); }; chips.appendChild(b);
  });
  function toggle(open) {
    box.hidden = !open; force(box, open, "flex"); fab.setAttribute("aria-expanded", String(open));
    if (open) { if (!log.children.length) say("bot", CHAT_ENDPOINT ? "Namaste! Ask me about saving, investing, tax or loans." : "Namaste! I search this site's answers. Ask about saving, investing, tax or loans."); gate(); input.focus(); }
  }
  fab.onclick = function () { toggle(box.hidden); };
  box.querySelector(".chat-head button").onclick = function () { toggle(false); fab.focus(); };
  box.addEventListener("keydown", function (e) { if (e.key === "Escape") { toggle(false); fab.focus(); } });
  form.addEventListener("submit", function (e) { e.preventDefault(); ask(input.value.trim()); });

  /* reading progress on guide pages */
  var bar = document.getElementById("progress");
  if (bar) window.addEventListener("scroll", function () {
    var h = document.documentElement.scrollHeight - innerHeight;
    bar.style.width = (h > 0 ? scrollY / h * 100 : 0) + "%";
  }, { passive: true });
})();
