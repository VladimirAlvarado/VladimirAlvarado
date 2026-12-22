// Genera las imágenes del perfil (portada, tarjetas de proyecto y botones), en claro y oscuro, en assets/.
// Uso: node herramientas/generar.mjs   (antes, si cambiaron los sitios: node herramientas/capturar.mjs)
import { chromium } from '/Users/vladimiralvarado/Desktop/SistemasPersonales/ComparadorMedicinas/node_modules/playwright/index.mjs';
const aqui = new URL('.', import.meta.url).pathname;
const b = await chromium.launch({ channel: 'chrome' });
const p = await b.newPage({ viewport: { width: 1400, height: 700 }, deviceScaleFactor: 2 });
for (const que of ['portada', 'portada-movil', 'servicio-web', 'servicio-movil', 'servicio-auto', 'boton-sitio', 'boton-correo', 'boton-redes', 'stack', 'stack-movil', 'donemos', 'preciocabal', 'pisto', 'tipster']) {
  for (const tema of ['claro', 'oscuro']) {
    await p.goto(`file://${aqui}plantillas.html?que=${que}&tema=${tema}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.locator('.pieza').screenshot({ path: `${aqui}../assets/${que}-${tema}.png`, omitBackground: true });
  }
}
await b.close();
console.log('listas las imágenes en assets/');
