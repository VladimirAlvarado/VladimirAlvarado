// Genera las imágenes del perfil en assets/ (una sola versión: llevan su propio fondo y sirven en claro y oscuro).
// Uso: node herramientas/generar.mjs   (antes, si cambiaron los sitios: node herramientas/capturar.mjs)
import { chromium } from '/Users/vladimiralvarado/Desktop/SistemasPersonales/ComparadorMedicinas/node_modules/playwright/index.mjs';
const aqui = new URL('.', import.meta.url).pathname;
const b = await chromium.launch({ channel: 'chrome' });
const p = await b.newPage({ viewport: { width: 1700, height: 700 }, deviceScaleFactor: 2 });
for (const que of ['cabecera', 'cabecera-movil', 'donemos', 'preciocabal', 'pisto', 'tipster', 'patitas']) {
  await p.goto(`file://${aqui}plantillas.html?que=${que}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.locator('.pieza').screenshot({ path: `${aqui}../assets/${que.startsWith('cabecera') ? que : 'proyecto-' + que}.png`, omitBackground: true });
}
await b.close();
console.log('listas las imágenes en assets/');
