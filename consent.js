/* Luumiya Finance - cookie consent with Google Consent Mode v2 defaults (everything denied until the visitor chooses).
   Ads/analytics scripts must only be added after consent. For EEA/UK personalised ads use a Google-certified CMP. */
(function () {
  "use strict";
  var KEY = "lf_consent_v1", CFG = window.LF_CONFIG || {};
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;
  gtag("consent", "default", {
    ad_storage: "denied",
    ad_user_data: "denied",
    ad_personalization: "denied",
    analytics_storage: "denied",
    wait_for_update: 500
  });

  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (!raw) return null;
      var parsed = JSON.parse(raw);
      return parsed && typeof parsed === "object" ? parsed : null;
    } catch (e) {
      return null;
    }
  }

  function save(v) {
    try {
      localStorage.setItem(KEY, JSON.stringify({
        ads: !!v.ads,
        analytics: !!v.analytics,
        ts: Date.now(),
        v: 1
      }));
    } catch (e) {}
  }

  function nearControls(h) {
    var sel = "button, input, select, textarea, form, a.btn, [data-cur-bar], .calc-wrap";
    var n = h ? h.previousElementSibling : null;
    var k;
    for (k = 0; k < 3 && n; k++, n = n.previousElementSibling) {
      if ((n.matches && n.matches(sel)) || (n.querySelector && n.querySelector(sel))) return true;
    }
    for (n = h ? h.nextElementSibling : null, k = 0; k < 2 && n; k++, n = n.nextElementSibling) {
      if ((n.matches && n.matches(sel)) || (n.querySelector && n.querySelector(sel))) return true;
    }
    return false;
  }

  /* Optional labelled in-article unit (only when adSlot is set). Placed inside long article text, never near buttons or inputs. */
  function placeSlots() {
    if (!CFG.adSlot || !CFG.adsenseClient || !document.body || document.body.hasAttribute("data-noads")) return;
    if (document.querySelector(".ad-wrap")) return;
    var box = document.querySelector("main article.prose, main .prose.card");
    if (!box) return;
    var hs = box.querySelectorAll("h2");
    if (hs.length < 5) return;

    [2, Math.min(hs.length - 1, 6)].forEach(function (i, k) {
      if (k && hs.length < 8) return;
      if (!hs[i] || !hs[i].parentNode || nearControls(hs[i])) return;
      var w = document.createElement("div");
      w.className = "ad-wrap";
      w.setAttribute("aria-label", "Advertisement");
      w.innerHTML = '<small>Advertisement</small><ins class="adsbygoogle" style="display:block" data-ad-client="' +
        CFG.adsenseClient + '" data-ad-slot="' + CFG.adSlot + '" data-ad-format="auto" data-full-width-responsive="true"></ins>';
      hs[i].parentNode.insertBefore(w, hs[i]);
      try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
    });
  }

  function apply(s) {
    var safe = { ads: !!(s && s.ads), analytics: !!(s && s.analytics) };
    gtag("consent", "update", {
      ad_storage: safe.ads ? "granted" : "denied",
      ad_user_data: safe.ads ? "granted" : "denied",
      ad_personalization: safe.ads ? "granted" : "denied",
      analytics_storage: safe.analytics ? "granted" : "denied"
    });

    if (CFG.adsenseClient && document.body && !document.body.hasAttribute("data-noads")) {
      (window.adsbygoogle = window.adsbygoogle || []).requestNonPersonalizedAds = safe.ads ? 0 : 1;
      if (!document.querySelector('meta[name="google-adsense-account"]')) {
        var mt = document.createElement("meta");
        mt.name = "google-adsense-account";
        mt.content = CFG.adsenseClient;
        document.head.appendChild(mt);
      }
      if (!document.getElementById("lf-adsense")) {
        var sc = document.createElement("script");
        sc.id = "lf-adsense";
        sc.async = true;
        sc.crossOrigin = "anonymous";
        sc.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + encodeURIComponent(CFG.adsenseClient);
        sc.onload = placeSlots;
        document.head.appendChild(sc);
      } else {
        placeSlots();
      }
    }

    window.dispatchEvent(new CustomEvent("lf:consent", { detail: safe }));
  }

  function close() {
    var b = document.querySelector(".lf-consent");
    var m = document.querySelector(".lf-modal");
    if (b) b.remove();
    if (m) m.remove();
  }

  function choose(v) {
    save(v);
    apply(v);
    close();
  }

  function modal() {
    if (!document.body) return;
    close();
    var cur = load() || {};
    var m = document.createElement("div");
    m.className = "lf-modal";
    m.setAttribute("role", "dialog");
    m.setAttribute("aria-modal", "true");
    m.setAttribute("aria-label", "Cookie settings");
    m.innerHTML = '<div><h2>Cookie settings</h2><p>Choose which optional cookies we may use. Essential storage (theme, saved watchlist and calculator preferences) is always on because the site needs it.</p>' +
      '<label><input type="checkbox" id="lf-c-ads" name="consent_ads"' + (cur.ads ? " checked" : "") + '><span>Advertising cookies<small>Lets Google AdSense show personalised ads. If off, only non-personalised ads may be shown.</small></span></label>' +
      '<label><input type="checkbox" id="lf-c-an" name="consent_analytics"' + (cur.analytics ? " checked" : "") + '><span>Analytics cookies<small>Helps us understand which pages and tools are useful.</small></span></label>' +
      '<div class="btn-row"><button class="btn" type="button" id="lf-c-save">Save choices</button><button class="btn ghost" type="button" id="lf-c-x">Cancel</button></div>' +
      '<p style="margin-top:14px"><small>Read the <a href="/cookie-policy">Cookie Policy</a> and <a href="/privacy-policy">Privacy Policy</a>.</small></p></div>';
    document.body.appendChild(m);

    var saveBtn = m.querySelector("#lf-c-save");
    var cancelBtn = m.querySelector("#lf-c-x");

    saveBtn.onclick = function () {
      choose({
        ads: !!m.querySelector("#lf-c-ads").checked,
        analytics: !!m.querySelector("#lf-c-an").checked
      });
    };

    function onCancel() {
      m.remove();
      if (!load() && !document.body.hasAttribute("data-noconsent")) banner();
    }

    cancelBtn.onclick = onCancel;
    m.addEventListener("click", function (ev) {
      if (ev.target === m) onCancel();
    });
    saveBtn.focus();
  }

  function banner() {
    if (!document.body || document.body.hasAttribute("data-noconsent")) return;
    if (document.querySelector(".lf-consent")) return;
    var b = document.createElement("div");
    b.className = "lf-consent";
    b.setAttribute("role", "region");
    b.setAttribute("aria-label", "Cookie consent");
    b.innerHTML = '<p><strong>Your privacy choices.</strong> We use essential storage to run the site. With your permission we also use cookies for advertising and analytics. You can accept, reject or customise at any time. See our <a href="/cookie-policy">Cookie Policy</a>.</p>' +
      '<div class="btn-row"><button class="btn" type="button" id="lf-acc">Accept all</button><button class="btn ghost" type="button" id="lf-rej" style="color:#fff;border-color:#4a5f99">Reject non-essential</button><button class="btn ghost" type="button" id="lf-cus" style="color:#fff;border-color:#4a5f99">Customize</button></div>';
    document.body.appendChild(b);

    b.querySelector("#lf-acc").onclick = function () { choose({ ads: true, analytics: true }); };
    b.querySelector("#lf-rej").onclick = function () { choose({ ads: false, analytics: false }); };
    b.querySelector("#lf-cus").onclick = function () { modal(); };
  }

  document.addEventListener("click", function (e) {
    if (e.target && e.target.closest && e.target.closest("[data-cookie-settings]")) {
      e.preventDefault();
      modal();
    }
  }, true);

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && document.querySelector(".lf-modal")) {
      var m = document.querySelector(".lf-modal");
      if (m) {
        m.remove();
        if (!load() && !document.body.hasAttribute("data-noconsent")) banner();
      }
    }
  });

  window.LFConsent = { get: load, open: modal };

  function init() {
    var st = load();
    if (st) apply(st);
    else if (!document.body.hasAttribute("data-noconsent")) banner();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
