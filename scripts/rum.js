/* rum — real-user measurement of Core Web Vitals (audit S-14). Built into /assets/rum.js after web-vitals 6.2.3.
   Sends LCP, INP, CLS, FCP and TTFB once per page, when the tab is hidden, to the ullswater-ai Worker (POST /vitals,
   sendBeacon, text/plain, no cookies and no personal data). Dimensions: template, language, device, navigation type,
   first visit and whether ulang.js redirected the visitor here. LCPX = LCP counted from the first navigation (the page
   ulang.js left), so the cost of the language redirect is visible. Report: GET /vitals?k=<key>&f=html on the Worker. */
(function (w, d) {
  var API = "https://api.ullswaterinvestments.com/vitals";
  if (!w.webVitals || !navigator.sendBeacon || /bot|crawl|spider|lighthouse|headless/i.test(navigator.userAgent || "") || navigator.webdriver) return;
  var red = null;
  try { red = JSON.parse(sessionStorage.getItem("ulang_redir") || "null"); sessionStorage.removeItem("ulang_redir"); } catch (e) {}
  function tpl(p) {
    p = p.replace(/^\/(es|it|pt)(?=\/)/, "");
    if (p === "/" || p === "/index.html") return "home";
    if (/^\/guides\/[^\/]+\//.test(p)) return "guide";
    if (/^\/guides\/$/.test(p)) return "guides";
    if (/^\/(ayudas|agevolazioni|apoios)\/((.*\/)?\d+\/)?$/.test(p)) return "grants-hub";  /* index and its pages /2/, /3/… */
    if (/^\/(ayudas|agevolazioni|apoios)\//.test(p)) return "grant";
    if (/^\/projects\/[^\/]+\//.test(p)) return "project";
    if (/^\/news\//.test(p)) return "news";
    if (/^\/(investment-readiness|eu-fund-matching|strategic-positioning|tender-readiness|horizon-europe-consultant|eic-accelerator-consultant|courses)\//.test(p)) return "service";
    return "other";
  }
  var nav = (performance.getEntriesByType && (performance.getEntriesByType("navigation")[0] || {}).type) || "navigate";
  var info = { site: "www", tpl: tpl(location.pathname), lang: (d.documentElement.getAttribute("lang") || "en").slice(0, 2),
    first: red ? (red.f ? 1 : 0) : (w.ULANG && w.ULANG.first ? 1 : 0), redir: red ? 1 : 0,
    dev: w.matchMedia && w.matchMedia("(max-width: 760px)").matches ? "m" : "d", nav: String(nav).slice(0, 12) };
  var q = [];
  function add(m) {
    var cls = m.name === "CLS", v = cls ? Math.round(m.value * 1000) / 1000 : Math.round(m.value);
    q.push({ n: m.name, v: v, r: m.rating });
    if (m.name === "LCP" && red && red.t) {
      var x = Math.round(performance.timeOrigin - red.t + m.value);
      if (x >= m.value && x < 120000) q.push({ n: "LCPX", v: x, r: x > 4000 ? "poor" : x > 2500 ? "needs-improvement" : "good" });
    }
  }
  function flush() {
    if (!q.length) return;
    try { if (sessionStorage.getItem("ulang_redir")) return; } catch (e) {}  /* this page is being left by the ulang redirect */
    var b = { m: q.splice(0, q.length) };
    for (var k in info) b[k] = info[k];
    try { navigator.sendBeacon(API, JSON.stringify(b)); } catch (e) {}
  }
  var V = w.webVitals;
  V.onLCP(add); V.onINP(add); V.onCLS(add); V.onFCP(add); V.onTTFB(add);
  d.addEventListener("visibilitychange", function () { if (d.visibilityState === "hidden") flush(); });
  w.addEventListener("pagehide", flush);
})(window, document);
