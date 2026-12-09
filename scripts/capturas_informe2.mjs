// Informe técnico 2026-12-09, segunda pasada (solo lectura): asistente, desbordamientos, foco y fichas IT.
import { chromium } from "playwright";
import fs from "node:fs";
const OUT = "reports/informe-2026-12-09"; fs.mkdirSync(`${OUT}/img`, { recursive: true });
const R = {};
const b = await chromium.launch();
// 1) Asistente abierto con una pregunta real
{ const c = await b.newContext({ viewport: { width: 1440, height: 900 }, locale: "es-ES" }); const p = await c.newPage();
  await p.goto("https://www.ullswaterinvestments.com/es/", { waitUntil: "load" }); await p.waitForTimeout(2500);
  try { await p.click("#uaa-b"); await p.waitForTimeout(1200); await p.screenshot({ path: `${OUT}/img/desk_asistente_abierto.jpg`, type: "jpeg", quality: 75 });
    await p.fill("#uaa-i", "¿Qué ayudas hay para digitalizar una pyme en España?"); const t0 = Date.now(); await p.press("#uaa-i", "Enter");
    await p.waitForTimeout(15000); R.asistenteMs = Date.now() - t0; await p.screenshot({ path: `${OUT}/img/desk_asistente_respuesta.jpg`, type: "jpeg", quality: 75 });
    R.asistenteTexto = (await p.textContent("#uaa-m")).slice(0, 1500);
  } catch (e) { R.asistente = "error " + e.message.slice(0, 120); }
  // foco visible con teclado
  await p.goto("https://www.ullswaterinvestments.com/es/", { waitUntil: "load" }); await p.waitForTimeout(1500);
  const focos = []; for (let i = 0; i < 12; i++) { await p.keyboard.press("Tab"); focos.push(await p.evaluate(() => { const e = document.activeElement; const s = getComputedStyle(e); return `${e.tagName}${e.id ? "#" + e.id : ""} «${(e.textContent || e.getAttribute("aria-label") || "").trim().slice(0, 40)}» outline=${s.outlineStyle} ${s.outlineWidth} ${s.outlineColor} shadow=${s.boxShadow.slice(0, 40)}`; })); if (i === 4) await p.screenshot({ path: `${OUT}/img/desk_foco_teclado.jpg`, type: "jpeg", quality: 75 }); }
  R.focos = focos; await c.close(); }
// 2) Desbordamiento real a 360 px (sin zoom de móvil): fichas IT y páginas de tenders
{ const c = await b.newContext({ viewport: { width: 360, height: 740 }, deviceScaleFactor: 2 }); const p = await c.newPage();
  const sm = await (await fetch("https://www.ullswaterinvestments.com/sitemap.xml")).text();
  const it = [...sm.matchAll(/<loc>(https:\/\/www\.ullswaterinvestments\.com\/it\/agevolazioni\/incentivo\/[^<]+)<\/loc>/g)].map((m) => m[1]);
  const muestra = it.filter((_, i) => i % Math.max(1, Math.floor(it.length / 20)) === 0).slice(0, 20);
  const urls = [...muestra, "https://tenders.ullswaterinvestments.com/es/espana/", "https://tenders.ullswaterinvestments.com/es/italia/", "https://tenders.ullswaterinvestments.com/es/", "https://dataspaces.ullswaterinvestments.com/", "https://benchmark.ullswaterinvestments.com/", "https://calls.ullswaterinvestments.com/", "https://news.ullswaterinvestments.com/", "https://events.ullswaterinvestments.com/"];
  R.desborde = []; let shotIT = false;
  for (const u of urls) { try { await p.goto(u, { waitUntil: "load", timeout: 45000 }); await p.waitForTimeout(1200);
      const r = await p.evaluate(() => { const w = innerWidth, sw = document.documentElement.scrollWidth; const cul = []; if (sw > w + 1) document.querySelectorAll("body *").forEach((el) => { const b = el.getBoundingClientRect(); if (b.width && b.right > w + 1 && cul.length < 3 && getComputedStyle(el).position !== "fixed") cul.push(el.tagName.toLowerCase() + (el.className && typeof el.className === "string" ? "." + el.className.trim().split(/\s+/).slice(0, 2).join(".") : "") + " " + Math.round(b.right) + "px"); }); return { w, sw, cul }; });
      R.desborde.push({ u, ...r });
      if (r.sw > r.w + 1) { const id = u.includes("/agevolazioni/") ? (shotIT ? null : "it-ficha") : u.replace(/^https:\/\//, "").replace(/[^a-z0-9]+/gi, "_").slice(0, 40);
        if (id) { if (id === "it-ficha") { shotIT = true; await p.evaluate(() => { const t = document.querySelector("table"); if (t) t.scrollIntoView(); }); await p.evaluate(() => scrollBy(400, 0)); await p.waitForTimeout(300); }
          await p.screenshot({ path: `${OUT}/img/desborde_${id}.jpg`, type: "jpeg", quality: 70 }); } }
    } catch (e) { R.desborde.push({ u, error: e.message.slice(0, 80) }); } }
  await c.close(); }
// 3) Formulario de Google de «Preséntate»
{ const c = await b.newContext({ viewport: { width: 1280, height: 900 } }); const p = await c.newPage();
  try { await p.goto("https://docs.google.com/forms/d/e/1FAIpQLScK2yCvR62EAVc1pRxGHuv54TqkjV2zV7310pBoPqE0klQ94w/viewform", { waitUntil: "load", timeout: 45000 }); await p.waitForTimeout(2000); await p.screenshot({ path: `${OUT}/img/desk_google_form.jpg`, type: "jpeg", quality: 70 }); } catch (e) { R.gform = e.message.slice(0, 80); }
  await c.close(); }
await b.close();
for (const u of ["https://tenders.ullswaterinvestments.com/data/stats.json", "https://tenders.ullswaterinvestments.com/es/data/stats.json", "https://calls.ullswaterinvestments.com/data/stats.json", "https://calls.ullswaterinvestments.com/fichas/index.json"]) {
  try { const r = await fetch(u); R[u] = r.status + " " + (await r.text()).slice(0, 1500); } catch (e) { R[u] = "error " + e.message; } }
fs.writeFileSync(`${OUT}/pasada2.json`, JSON.stringify(R, null, 1)); console.log(JSON.stringify(R).slice(0, 3000));
