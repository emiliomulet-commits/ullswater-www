// Audit item 30: open the key pages of the three sites on a small Android phone, an iPhone and a tablet
// after every www publication (and once a day) and check what visitors see first.
// Checks: page answers 200, has an h1, no horizontal scroll, no JavaScript errors. Screenshots go to the run's artifact.
// Local test: BASE_MAP='{"https://www.ullswaterinvestments.com":"http://localhost:8000"}' node scripts/mobile_check.mjs
import { chromium } from "playwright";
import fs from "node:fs";

const PAGES = [
  "https://www.ullswaterinvestments.com/",
  "https://www.ullswaterinvestments.com/es/",
  "https://www.ullswaterinvestments.com/it/",
  "https://www.ullswaterinvestments.com/pt/",
  "https://www.ullswaterinvestments.com/es/eu-fund-matching/",
  "https://www.ullswaterinvestments.com/es/ayudas/",
  "https://www.ullswaterinvestments.com/es/strategic-positioning/",
  "https://calls.ullswaterinvestments.com/",
  "https://calls.ullswaterinvestments.com/spain/",
  "https://tenders.ullswaterinvestments.com/es/",
  "https://tenders.ullswaterinvestments.com/es/espana/",
];
// Plus some call pages of each country, taken from the listings on every run: they come and go, so their addresses cannot be fixed here.
// Long file names and tables overflowed on half of the Italian and Portuguese ones without any check opening them (weekly audit A05-1, A05-6).
const LISTINGS = [
  ["https://www.ullswaterinvestments.com/it/agevolazioni/", /href="(\/it\/agevolazioni\/incentivo\/[^"]+\/)"/g],
  ["https://www.ullswaterinvestments.com/pt/apoios/", /href="(\/pt\/apoios\/aviso\/[^"]+\/)"/g],
  ["https://www.ullswaterinvestments.com/es/ayudas/", /href="(\/es\/ayudas\/convocatoria\/[^"]+\/)"/g],
];
const PER_LISTING = 4;
const DEVICES = [
  { name: "android-360", viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true },
  { name: "iphone-390", viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true },
  { name: "tablet-768", viewport: { width: 768, height: 1024 }, isMobile: true, hasTouch: true },
  { name: "tablet-1024", viewport: { width: 1024, height: 768 }, isMobile: true, hasTouch: true },
];
const map = JSON.parse(process.env.BASE_MAP || "{}");
const only = process.env.ONLY_HOST || "";
const local = (u) => Object.entries(map).reduce((x, [a, b]) => x.replace(a, b), u);
const out = "mobile-check";
fs.mkdirSync(out, { recursive: true });

for (const [url, re] of LISTINGS.filter(([u]) => u.includes(only))) {
  try {
    const html = await (await fetch(local(url), { signal: AbortSignal.timeout(30000) })).text();
    const found = [...new Set([...html.matchAll(re)].map((m) => m[1]))];
    const step = Math.max(1, Math.floor(found.length / PER_LISTING));
    PAGES.push(...found.filter((_, i) => i % step === 0).slice(0, PER_LISTING).map((p) => new URL(p, url).href));
  } catch (e) { console.log(`listing ${url} not read: ${e.message}`); }
}

const browser = await chromium.launch();
const rows = [];
let bad = 0;
for (const d of DEVICES) {
  const ctx = await browser.newContext({ viewport: d.viewport, isMobile: d.isMobile, hasTouch: d.hasTouch, deviceScaleFactor: 1 });
  for (const url of PAGES.filter((u) => u.includes(only))) {
    const page = await ctx.newPage();
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message.split("\n")[0].slice(0, 120)));
    let status = 0, info = {};
    try {
      const r = await page.goto(local(url), { waitUntil: "load", timeout: 45000 });
      status = r ? r.status() : 0;
      await page.waitForTimeout(1500);
      // The width asked for, not window.innerWidth: on a mobile device the browser widens innerWidth to fit an overflowing page
      info = await page.evaluate((w) => {
        const sw = document.documentElement.scrollWidth;
        const wide = [];
        if (sw > w + 1) document.querySelectorAll("body *").forEach((el) => {
          const r = el.getBoundingClientRect();
          if (r.width && r.right > w + 1 && getComputedStyle(el).position !== "fixed" && wide.length < 3)
            wide.push(el.tagName.toLowerCase() + (el.className && typeof el.className === "string" ? "." + el.className.trim().split(/\s+/).join(".") : ""));
        });
        return { sw, w, h1: !!document.querySelector("h1"), wide };
      }, d.viewport.width);
    } catch (e) {
      errors.push("load: " + e.message.split("\n")[0].slice(0, 120));
    }
    const shot = `${out}/${d.name}_${url.replace(/^https:\/\//, "").replace(/[^a-z0-9]+/gi, "_").replace(/_$/, "")}.png`;
    await page.screenshot({ path: shot }).catch(() => {});
    const problems = [];
    if (status !== 200) problems.push(`status ${status}`);
    if (info.sw > info.w + 1) problems.push(`horizontal scroll ${info.sw}px > ${info.w}px (${(info.wide || []).join(", ")})`);
    if (info.h1 === false) problems.push("no h1");
    if (errors.length) problems.push("JS: " + errors.join(" | "));
    if (problems.length) bad++;
    rows.push(`| ${d.name} | ${url} | ${problems.length ? "❌ " + problems.join("; ") : "✅"} |`);
    await page.close();
  }
  await ctx.close();
}
await browser.close();
const report = `## Prueba en móvil y tableta\n\n${bad ? `**${bad} comprobaciones con problemas.**` : "Todo bien."}\n\n| Dispositivo | Página | Resultado |\n|---|---|---|\n${rows.join("\n")}\n`;
fs.writeFileSync(`${out}/informe.md`, report);
console.log(report);
process.exit(bad ? 1 : 0);
