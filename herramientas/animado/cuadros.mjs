// Cuadros en momentos exactos (abre el SVG directo para poder detener las animaciones CSS y el <animate>).
// Uso: node cuadros.mjs tema seg1 seg2 …  → salida/exacto-<tema>-<seg>.png
import { chromium } from '/Users/vladimiralvarado/Desktop/SistemasPersonales/portafolio/tests/navegador/node_modules/playwright-core/index.mjs';
const [tema, ...segs] = process.argv.slice(2);
const nav = await chromium.launch({ channel: 'chrome' });
const p = await nav.newPage({ viewport: { width: 1280, height: 340 } });
await p.goto(`http://localhost:8097/assets/portada-animada-${tema}.svg`);
await p.waitForTimeout(800);
for (const s of segs) {
  await p.evaluate((t) => {
    document.documentElement.pauseAnimations(); document.documentElement.setCurrentTime(t);
    document.getAnimations().forEach((a) => { a.pause(); a.currentTime = t * 1000; });
  }, +s);
  await p.screenshot({ path: `salida/exacto-${tema}-${s}.png`, clip: { x: 900, y: 0, width: 380, height: 340 } });
}
await nav.close();
