// Captura de un solo sitio en celular. Uso: node herramientas/capturar_uno.mjs <nombre> <url>
import { chromium } from '/Users/vladimiralvarado/Desktop/SistemasPersonales/ComparadorMedicinas/node_modules/playwright/index.mjs';
const [n, u] = process.argv.slice(2), aqui = new URL('.', import.meta.url).pathname;
const b = await chromium.launch({ channel: 'chrome' });
const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, colorScheme: 'light', isMobile: true, hasTouch: true });
await p.goto(u, { waitUntil: 'networkidle' }).catch(() => {}); await p.waitForTimeout(+(process.argv[4] || 6000));
await p.screenshot({ path: `${aqui}capturas/${n}-cel.png` }); await b.close();
