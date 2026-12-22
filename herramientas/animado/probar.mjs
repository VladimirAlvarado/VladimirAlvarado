// Prueba la portada animada dentro de <img>, como la muestra GitHub, en Chrome y en Safari (WebKit), en escritorio
// (830 px, el ancho del README) y en celular (390 px, donde va la vertical). Graba unos segundos de cada una para revisar el saludo y el
// parpadeo en tiempo real (al detener el reloj, Chrome no vuelve a pintar el <animate>).
// Uso: node probar.mjs (con python3 -m http.server 8097 en la carpeta del perfil) → salida/<motor>-<ancho>-<tema>.webm/png
import { chromium, webkit } from '/Users/vladimiralvarado/Desktop/SistemasPersonales/PistoPWA/node_modules/playwright-core/index.mjs';
import { mkdirSync } from 'node:fs';
mkdirSync('salida', { recursive: true });
const casos = [['chrome', 830, 'claro'], ['chrome', 830, 'oscuro'], ['chrome', 358, 'oscuro'], ['webkit', 830, 'claro'], ['webkit', 358, 'claro']];
for (const [motor, ancho, tema] of casos) {
  const nav = motor === 'chrome' ? await chromium.launch({ channel: 'chrome' }) : await webkit.launch();
  const vp = { width: ancho + 32, height: Math.round(ancho * (ancho + 32 > 700 ? 520 / 1280 : 1048 / 800)) + 32 };
  const ctx = await nav.newContext({ viewport: vp, deviceScaleFactor: 2, recordVideo: { dir: 'salida/video', size: vp } });
  const p = await ctx.newPage();
  const errores = []; p.on('console', (m) => m.type() === 'error' && !/favicon/.test(m.text()) && errores.push(m.text()));
  await p.goto(`http://localhost:8097/herramientas/animado/vista.html?tema=${tema}&ancho=${ancho}`);
  await p.waitForTimeout(2000);
  await p.screenshot({ path: `salida/${motor}-${ancho}-${tema}.png` });
  await p.waitForTimeout(5000);
  const video = p.video(); await ctx.close(); await video.saveAs(`salida/${motor}-${ancho}-${tema}.webm`); await video.delete();
  console.log(motor, ancho, tema, errores.length ? errores : 'sin errores');
  await nav.close();
}
