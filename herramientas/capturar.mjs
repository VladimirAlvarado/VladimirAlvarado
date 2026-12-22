// Toma capturas de los proyectos en línea para las tarjetas del perfil. Uso: node herramientas/capturar.mjs
import { chromium } from '/Users/vladimiralvarado/Desktop/SistemasPersonales/ComparadorMedicinas/node_modules/playwright/index.mjs';
const aqui = new URL('.', import.meta.url).pathname;
const sitios = { donemos: 'https://donemos.alvantatechnologies.com/', preciocabal: 'https://preciocabal.com/', pisto: 'https://pistofinanzas.com/', alvanta: 'https://alvantatechnologies.com/' };
const b = await chromium.launch({ channel: 'chrome' });
for (const [n, u] of Object.entries(sitios)) {
  for (const [modo, vp] of [['pc', { width: 1440, height: 900 }], ['cel', { width: 390, height: 844 }]]) {
    const p = await b.newPage({ viewport: vp, deviceScaleFactor: 2, colorScheme: 'light' });
    await p.goto(u, { waitUntil: 'networkidle' }).catch(() => {}); await p.waitForTimeout(6000);
    await p.screenshot({ path: `${aqui}capturas/${n}-${modo}.png` }); await p.close();
    console.log('captura', n, modo);
  }
}
await b.close();
