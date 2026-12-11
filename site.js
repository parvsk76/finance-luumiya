/* Luumiya Finance - site-wide UI: scroll reveal, count-up numbers, back-to-top, hero search, reading progress. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var all = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* reveal on scroll */
  var els = all(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (en) {
      en.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    els.forEach(function (e) { io.observe(e); });
  } else els.forEach(function (e) { e.classList.add("in"); });

  /* count-up */
  all("[data-count]").forEach(function (n) {
    var end = parseFloat(n.getAttribute("data-count")), suffix = n.getAttribute("data-suffix") || "";
    if (!window.IntersectionObserver || matchMedia("(prefers-reduced-motion: reduce)").matches) { n.textContent = end + suffix; return; }
    var o = new IntersectionObserver(function (en) {
      if (!en[0].isIntersecting) return; o.disconnect();
      var t0 = performance.now();
      (function step(t) {
        var p = Math.min(1, (t - t0) / 1200), v = Math.round(end * (1 - Math.pow(1 - p, 3)));
        n.textContent = v + suffix; if (p < 1) requestAnimationFrame(step);
      })(t0);
    });
    o.observe(n);
  });

  /* back to top */
  var top = $("#totop");
  if (top) {
    window.addEventListener("scroll", function () { top.classList.toggle("show", window.scrollY > 700); }, { passive: true });
    top.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: "smooth" }); });
  }

  /* reading progress (guides) */
  var pr = $("#progress");
  if (pr) window.addEventListener("scroll", function () {
    var h = document.documentElement.scrollHeight - innerHeight;
    pr.style.width = (h > 0 ? Math.min(100, scrollY / h * 100) : 0) + "%";
  }, { passive: true });

  /* hero stock search -> Stock Insight */
  var hf = $("#hero-search");
  if (hf) hf.addEventListener("submit", function (e) {
    e.preventDefault();
    var q = hf.querySelector("input").value.trim();
    location.href = "/stock-insight" + (q ? "?q=" + encodeURIComponent(q) : "");
  });
})();
