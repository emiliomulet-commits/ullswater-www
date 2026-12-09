// Informe técnico 2026-12-09: capturas y medidas en vivo (solo lectura). Corre en una rama, no en main.
import { chromium } from "playwright";
import fs from "node:fs";
const OUT = process.env.OUT || "reports/informe-2026-12-09";
fs.mkdirSync(`${OUT}/img`, { recursive: true });
const W = "https://www.ullswaterinvestments.com", C = "https://calls.ullswaterinvestments.com", T = "https://tenders.ullswaterinvestments.com";
const PAGES = [
  ["www-home", `${W}/`], ["www-es", `${W}/es/`], ["www-it", `${W}/it/`], ["www-pt", `${W}/pt/`],
  ["www-about", `${W}/about/`], ["www-tender-readiness-es", `${W}/es/tender-readiness/`], ["www-fund-matching-es", `${W}/es/eu-fund-matching/`],
  ["www-ayudas-es", `${W}/es/ayudas/`], ["www-guide", `${W}/guides/horizon-europe-cluster-4-digital-industry-space/`],
  ["www-privacy", `${W}/privacy/`], ["www-legal", `${W}/legal/`], ["www-accessibility", `${W}/accessibility/`],
  ["www-404", `${W}/no-existe-informe/`], ["www-it-404", `${W}/it/no-existe-informe/`],
  ["www-it-ficha", `${W}/it/agevolazioni/incentivo/113827-regione-lombardia-piani-di-manutenzione-programmata-delle-aler-2026-20/`],
  ["calls-home", `${C}/`], ["calls-call", `${C}/call/sos2learndbs-46939903/`], ["calls-closing", `${C}/closing-soon/`], ["calls-spain", `${C}/spain/`],
  ["tenders-es", `${T}/es/`], ["tenders-espana", `${T}/es/espana/`], ["tenders-pt-ficha", `${T}/es/portugal/licitacion/461527/`],
  ["tenders-diagnostico", `${T}/es/espana/licitacion/21027501/diagnostico/`], ["tenders-italia", `${T}/es/italia/`],
  ["news-home", "https://news.ullswaterinvestments.com/"], ["events-home", "https://events.ullswaterinvestments.com/"],
  ["events-ficha", "https://events.ullswaterinvestments.com/events/innovation-fund-2026-sme-call-info-day/"],
  ["dataspaces-home", "https://dataspaces.ullswaterinvestments.com/"], ["benchmark-home", "https://benchmark.ullswaterinvestments.com/"],
  ["api-root", "https://api.ullswaterinvestments.com/"],
];
const DEV = { desk: { viewport: { width: 1440, height: 900 } }, mov: { viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true } };
const res = { paginas: [], extras: {} };
const browser = await chromium.launch();
for (const [dn, d] of Object.entries(DEV)) {
  const ctx = await browser.newContext({ ...d, deviceScaleFactor: dn === "desk" ? 1 : 2, locale: "es-ES" });
  for (const [id, url] of PAGES) {
    const page = await ctx.newPage();
    const errs = [], reqs = [], cons = [];
    page.on("pageerror", (e) => errs.push(e.message.split("\n")[0].slice(0, 160)));
    page.on("console", (m) => { if (m.type() === "error" || m.type() === "warning") cons.push(`${m.type()}: ${m.text().slice(0, 200)}`); });
    page.on("requestfinished", async (r) => { try { const s = await r.sizes(); const rp = await r.response(); reqs.push({ u: r.url().slice(0, 160), t: r.resourceType(), b: s.responseBodySize, st: rp ? rp.status() : 0 }); } catch {} });
    let st = 0, info = {}; const t0 = Date.now();
    try {
      const r = await page.goto(url, { waitUntil: "load", timeout: 60000 }); st = r ? r.status() : 0;
      await page.waitForTimeout(2000);
      info = await page.evaluate(() => {
        const q = (s) => [...document.querySelectorAll(s)];
        const sw = document.documentElement.scrollWidth, w = innerWidth;
        const wide = []; if (sw > w + 1) q("body *").forEach((el) => { const r = el.getBoundingClientRect(); if (r.width && r.right > w + 1 && getComputedStyle(el).position !== "fixed" && wide.length < 4) wide.push(el.tagName.toLowerCase() + "." + String(el.className).trim().split(/\s+/).join(".") + ` (${Math.round(r.right)}px)`); });
        const imgs = q("img");
        return {
          title: document.title, lang: document.documentElement.lang, h1: q("h1").map((h) => h.textContent.trim().slice(0, 100)),
          h: q("h1,h2,h3,h4,h5,h6").map((h) => h.tagName).join(","), desc: document.querySelector('meta[name=description]')?.content || "",
          canonical: document.querySelector('link[rel=canonical]')?.href || "", robots: document.querySelector('meta[name=robots]')?.content || "",
          og: q('meta[property^="og:"]').map((m) => m.getAttribute("property")), tw: q('meta[name^="twitter:"]').length,
          hreflang: q('link[rel=alternate][hreflang]').map((l) => l.hreflang), jsonld: q('script[type="application/ld+json"]').length,
          imgs: imgs.length, imgNoAlt: imgs.filter((i) => !i.hasAttribute("alt")).length, imgNoDim: imgs.filter((i) => !i.getAttribute("width") || !i.getAttribute("height")).length,
          imgLazy: imgs.filter((i) => i.loading === "lazy").length, scripts: q("script[src]").map((s) => s.src.slice(0, 120)), inlineScripts: q("script:not([src])").length,
          styles: q('link[rel=stylesheet]').map((s) => s.href.slice(0, 120)), inlineStyleAttr: q("[style]").length, preload: q('link[rel=preload],link[rel=preconnect]').map((l) => l.rel + ":" + l.href.slice(0, 80)),
          links: q("a[href]").length, blank: q('a[target=_blank]').length, blankNoRel: q('a[target=_blank]').filter((a) => !/noopener|noreferrer/.test(a.rel)).length,
          ext: [...new Set(q("a[href^=http]").map((a) => { try { return new URL(a.href).host } catch { return "" } }))].slice(0, 30),
          forms: q("form").map((f) => ({ action: f.getAttribute("action"), method: f.method, inputs: f.querySelectorAll("input,textarea,select").length, labels: f.querySelectorAll("label").length })),
          inputsNoLabel: q("input:not([type=hidden]),textarea,select").filter((i) => !(i.labels && i.labels.length) && !i.getAttribute("aria-label") && !i.getAttribute("aria-labelledby")).length,
          footerLegal: q("footer a").map((a) => a.textContent.trim()).filter((t) => /legal|privac|cookie|accesib|accessib|aviso|termin|terms/i.test(t)),
          skip: !!document.querySelector('a[href="#main"],a[href="#content"],.skip,.skip-link'), main: !!document.querySelector("main"),
          sw, w, wide, domNodes: document.getElementsByTagName("*").length, htmlBytes: document.documentElement.outerHTML.length,
          smallTargets: q("a,button").filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.height < 24 || r.width < 24); }).length,
          fontFamilies: [...new Set(q("h1,p,a,button").slice(0, 40).map((e) => getComputedStyle(e).fontFamily.split(",")[0]))],
          lcp: performance.getEntriesByType("largest-contentful-paint").slice(-1)[0]?.startTime || null,
          nav: (() => { const n = performance.getEntriesByType("navigation")[0]; return n ? { ttfb: Math.round(n.responseStart), dcl: Math.round(n.domContentLoadedEventEnd), load: Math.round(n.loadEventEnd), proto: n.nextHopProtocol, transfer: n.transferSize } : {} })(),
        };
      });
    } catch (e) { errs.push("load: " + e.message.split("\n")[0].slice(0, 160)); }
    const ms = Date.now() - t0;
    await page.screenshot({ path: `${OUT}/img/${dn}_${id}.jpg`, type: "jpeg", quality: 72 }).catch(() => {});
    if (dn === "desk" && /calls-home|news-home|events-home|www-home|tenders-es|dataspaces|benchmark/.test(id)) {
      await page.evaluate(() => scrollTo(0, document.body.scrollHeight)).catch(() => {}); await page.waitForTimeout(800);
      await page.screenshot({ path: `${OUT}/img/${dn}_${id}_pie.jpg`, type: "jpeg", quality: 72 }).catch(() => {});
    }
    if (dn === "mov" && id === "www-it-ficha") {
      await page.evaluate(() => { const t = document.querySelector("table"); if (t) t.scrollIntoView(); }).catch(() => {}); await page.waitForTimeout(600);
      await page.screenshot({ path: `${OUT}/img/${dn}_${id}_tabla.jpg`, type: "jpeg", quality: 72 }).catch(() => {});
    }
    if (dn === "mov" && /www-home|tenders-es|calls-home/.test(id)) await page.screenshot({ path: `${OUT}/img/${dn}_${id}_completa.jpg`, type: "jpeg", quality: 60, fullPage: true }).catch(() => {});
    if (dn === "desk" && /tenders-es|calls-call/.test(id)) {
      const b = page.locator("a", { hasText: /Preséntate con nuestro apoyo|Apply with our support|Get support/i }).first();
      if (await b.count()) { await b.scrollIntoViewIfNeeded(); await b.evaluate((e) => { e.style.outline = "4px solid #e11d48"; e.style.outlineOffset = "4px"; }); await page.waitForTimeout(400);
        await page.screenshot({ path: `${OUT}/img/${dn}_${id}_presentate.jpg`, type: "jpeg", quality: 72 }); res.extras[`presentate_${id}`] = await b.getAttribute("href"); }
    }
    if (dn === "desk" && id === "www-es") {
      const l = page.locator('[class*="ua-"], #ullswater-ai-launcher, button[aria-label*="sistente"], button[aria-label*="ssistant"]').first();
      try { if (await l.count()) { await l.click(); await page.waitForTimeout(2500); await page.screenshot({ path: `${OUT}/img/${dn}_asistente.jpg`, type: "jpeg", quality: 72 }); res.extras.asistente = "abierto"; } else res.extras.asistente = "lanzador no encontrado"; } catch (e) { res.extras.asistente = "error " + e.message.slice(0, 80); }
    }
    const tp = [...new Set(reqs.map((r) => { try { return new URL(r.u).host } catch { return "" } }))];
    res.paginas.push({ id, url, dev: dn, st, ms, errs, cons: cons.slice(0, 10), reqs: reqs.length, kb: Math.round(reqs.reduce((a, r) => a + (r.b || 0), 0) / 1024),
      porTipo: reqs.reduce((a, r) => { a[r.t] = (a[r.t] || 0) + Math.round((r.b || 0) / 1024); return a; }, {}), hosts: tp, fallidas: reqs.filter((r) => r.st >= 400).map((r) => `${r.st} ${r.u}`).slice(0, 10), ...info });
    await page.close();
  }
  await ctx.close();
}
await browser.close();
fs.writeFileSync(`${OUT}/paginas.json`, JSON.stringify(res, null, 1));
console.log("ok", res.paginas.length);
