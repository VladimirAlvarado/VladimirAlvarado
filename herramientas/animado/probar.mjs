// Muestra las portadas animadas dentro de <img>, como las pone GitHub, y saca cuadros en varios momentos.
// Uso: node probar.mjs [salida]  → salida/cuadro-<tema>-<segundo>.png y errores de consola
import { chromium } from '/Users/vladimiralvarado/Desktop/SistemasPersonales/portafolio/tests/navegador/node_modules/playwright-core/index.mjs';
import { mkdirSync } from 'node:fs';
const sal = process.argv[2] || 'salida'; mkdirSync(sal, { recursive: true });
const nav = await chromium.launch({ channel: 'chrome' });
for (const tema of ['claro', 'oscuro']) {
  const p = await nav.newPage({ viewport: { width: 900, height: 260 }, deviceScaleFactor: 2 });
  const errores = []; p.on('console', (m) => m.type() === 'error' && errores.push(m.text()));
  const fondo = tema === 'oscuro' ? '#0d1117' : '#ffffff';
  await p.goto(`http://localhost:8097/herramientas/animado/vista.html?tema=${tema}`); await p.waitForLoadState("networkidle");
  const t0 = Date.now();
  for (const s of [0.2, 1.0, 1.8, 2.6, 3.4, 5.5, 8.0]) {
    await p.waitForTimeout(Math.max(0, s * 1000 - (Date.now() - t0)));
    await p.screenshot({ path: `${sal}/cuadro-${tema}-${String(s).replace('.', '_')}.png` });
  }
  console.log(tema, errores);
  await p.close();
}
await nav.close();
