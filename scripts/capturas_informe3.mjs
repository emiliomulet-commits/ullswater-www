// Informe técnico 2026-12-09, tercera pasada: asistente abierto con una pregunta real (escritorio y móvil).
import { chromium } from "playwright";
import fs from "node:fs";
const OUT = "reports/informe-2026-12-09"; const R = {};
const b = await chromium.launch();
for (const [n, o] of [["desk", { viewport: { width: 1440, height: 900 } }], ["mov", { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }]]) {
  const c = await b.newContext({ ...o, locale: "es-ES" }); const p = await c.newPage();
  try {
    await p.goto("https://www.ullswaterinvestments.com/es/", { waitUntil: "networkidle", timeout: 60000 }); await p.waitForTimeout(3000);
    R[n + "_boton"] = await p.evaluate(() => { const e = document.getElementById("uaa-b"); if (!e) return "no existe"; const r = e.getBoundingClientRect(); const s = getComputedStyle(e); const top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return { r: [r.x, r.y, r.width, r.height], vis: s.visibility, disp: s.display, encima: top ? top.id || top.className || top.tagName : null }; });
    await p.evaluate(() => document.getElementById("uaa-b").click()); await p.waitForTimeout(1500);
    await p.screenshot({ path: `${OUT}/img/${n}_asistente_abierto.jpg`, type: "jpeg", quality: 75 });
    await p.evaluate(() => { const i = document.getElementById("uaa-i"); i.value = "¿Qué ayudas hay para digitalizar una pyme en España?"; document.getElementById("uaa-f").requestSubmit(); });
    const t0 = Date.now(); await p.waitForTimeout(18000); R[n + "_ms"] = Date.now() - t0;
    await p.screenshot({ path: `${OUT}/img/${n}_asistente_respuesta.jpg`, type: "jpeg", quality: 75 });
    R[n + "_texto"] = (await p.textContent("#uaa-m")).slice(0, 1200);
  } catch (e) { R[n + "_error"] = e.message.slice(0, 200); }
  await c.close();
}
await b.close();
fs.writeFileSync(`${OUT}/pasada3.json`, JSON.stringify(R, null, 1)); console.log(JSON.stringify(R));
