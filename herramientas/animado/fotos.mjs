// Fotos de perfil (1024 × 1024) con la caricatura y los colores de Alvanta → foto-de-perfil/*.png
// Uso: node fotos.mjs (después de node extraer.mjs); la muestra en círculo la arma muestra.py
import { chromium } from '/Users/vladimiralvarado/Desktop/SistemasPersonales/portafolio/tests/navegador/node_modules/playwright-core/index.mjs';
import { readFileSync } from 'node:fs';
const car = JSON.parse(readFileSync(new URL('caricatura.json', import.meta.url)));
const A = 'data:image/png;base64,' + readFileSync(process.env.HOME + '/Desktop/Logos Alvanta/Solo la A/alvanta-a-blanco-transparente.png').toString('base64');
const SALIDA = new URL('../../foto-de-perfil/', import.meta.url).pathname;

// Cabeza y hombros: la cara queda un poco arriba del centro, que es donde la deja el recorte en círculo
const persona = (saluda, s = 0.98, ox = 500, oy = 395) => {
  const x = ox - car.centroOjos[0] * s, y = oy - car.centroOjos[1] * s;
  const svg = car.svg.replace('<svg class="caricatura gh" viewBox="0 0 1000 1200" overflow="visible">',
    `<svg x="${x}" y="${y}" width="${1000 * s}" height="${1200 * s}" viewBox="0 0 1000 1200" overflow="visible">`);
  // Sin saludo el brazo va abajo, fuera del cuadro
  return saluda ? svg : svg.replace('<g class="brazo">', '<g class="brazo" style="display:none">');
};
const FOTOS = {
  'marino': { fondo: '#011C3F', circulo: '#0A2A55' },
  'azul': { fondo: '#015ABC', circulo: '#1A6CCB' },
  'claro': { fondo: '#EEF3FA', circulo: '#DCE6F5' },
  'marino-con-la-a': { fondo: '#011C3F', a: true },
  'marino-saludando': { fondo: '#011C3F', circulo: '#0A2A55', saluda: true },
};
const nav = await chromium.launch({ channel: 'chrome' });
const p = await nav.newPage({ viewport: { width: 1024, height: 1024 } });
for (const [nombre, f] of Object.entries(FOTOS)) {
  const fondo = `<rect width="1000" height="1000" fill="${f.fondo}"/>` +
    (f.circulo ? `<circle cx="500" cy="560" r="400" fill="${f.circulo}"/>` : '') +
    (f.a ? `<image href="${A}" x="170" y="170" width="900" height="${900 * 472 / 656}" opacity=".09"/>` : '');
  await p.setContent(`<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1024" height="1024" style="display:block"><defs><clipPath id="c"><rect width="1000" height="1000"/></clipPath></defs><g clip-path="url(#c)">${fondo}${f.saluda ? persona(true, 0.74, 590, 400) : persona(false)}</g></svg></body>`);
  await p.screenshot({ path: `${SALIDA}vladimir-${nombre}.png` });
  console.log('vladimir-' + nombre + '.png');
}
await nav.close();
