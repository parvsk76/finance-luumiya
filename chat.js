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
    '<form class="chat-form"><input maxlength="500" aria-label="Your question" placeholder="e.g. SIP kya hota hai?" autocomplete="off"><button class="btn">Send</button></form><p class="chat-legal">Education only, not investment advice. Answers can be wrong. Do not share personal or account details.</p>';
  box.querySelector("strong").textContent = name;
  document.body.appendChild(box); document.body.appendChild(fab);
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
  var STOP = /^(what|is|are|the|a|an|how|do|i|to|of|in|for|kya|hai|hota|kaise|ke|ka|ki|me|mein|my|can|should)$/;
  function localAnswer(q) {
    var words = q.toLowerCase().replace(/[^a-z0-9 ]/g, " ").split(/\s+/).filter(function (w) { return w.length > 1 && !STOP.test(w); });
    var best = null, score = 0;
    (window.LF_FAQ || []).forEach(function (f) {
      var question = " " + f[0].toLowerCase().replace(/[^a-z0-9]+/g, " ") + " ";
      var s = words.reduce(function (n, w) { return n + (question.indexOf(" " + w + " ") > -1 || question.indexOf(" " + w + "s ") > -1 ? 1 : 0); }, 0);
      if (s > score) { score = s; best = f; }
    });
    return best ? { text: best[1], link: [best[0], best[2]] } : { text: "I could not find that in our answers. Try words like SIP, tax, PPF, emergency fund or demat.", link: ["All common questions", "faq.html"] };
  }
  function ask(q) {
    if (busy || !q) return;
    if (gate()) return;
    say("user", q); input.value = "";
    if (!CHAT_ENDPOINT) { var r = localAnswer(q); say("bot", r.text, r.link); return; }
    busy = true;
    var wait = say("bot", "Thinking…");
    history.push({ role: "user", text: q });
    fetch(CHAT_ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ messages: history.slice(-7) }) })
      .then(function (r) { return r.json().then(function (d) { if (!r.ok || !d.reply) throw new Error(d.error || ""); return d.reply; }); })
      .then(function (reply) { wait.textContent = reply.replace(/\*\*|^#+ /gm, ""); history.push({ role: "model", text: reply }); })
      .catch(function (e) { history.pop(); var r = localAnswer(q); wait.textContent = (e.message || "The AI service is unavailable right now.") + " From our guides: " + r.text; })
      .then(function () { busy = false; log.scrollTop = log.scrollHeight; });
  }
  ["What is a SIP?", "How much emergency fund do I need?", "How are equity gains taxed?"].forEach(function (q) {
    var b = el("button", "", q); b.type = "button"; b.onclick = function () { ask(q); }; chips.appendChild(b);
  });
  function toggle(open) {
    box.hidden = !open; fab.setAttribute("aria-expanded", String(open));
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
