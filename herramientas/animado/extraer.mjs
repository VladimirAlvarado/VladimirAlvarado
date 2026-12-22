// Saca la caricatura de la presentación del fundador (portafolio/redes/presentacion) como SVG suelto, con las curvas
// del párpado abierto y cerrado para animar el parpadeo sin JavaScript. Uso: node extraer.mjs → caricatura.json
import { chromium } from '/Users/vladimiralvarado/Desktop/SistemasPersonales/portafolio/tests/navegador/node_modules/playwright-core/index.mjs';
import { writeFileSync } from 'node:fs';
const nav = await chromium.launch({ channel: 'chrome' });
const p = await nav.newPage();
await p.goto('file:///Users/vladimiralvarado/Desktop/SistemasPersonales/portafolio/redes/presentacion/presentacion.html');
await p.waitForTimeout(500);
const datos = await p.evaluate(() => {
  const svg = caricaturaSvg('gh');
  // Párpado: borde y piel para c = 0 (abierto), 0.5 y 1 (cerrado), con la misma cuenta que vida()
  const ojos = R.ojos.map((ojo) => [0, 0.5, 1].map((c) => {
    const e = ojo.arribaPts.map((p, i) => [p[0] + (ojo.cerradoPts[i][0] - p[0]) * c, p[1] + (ojo.cerradoPts[i][1] - p[1]) * c]);
    const borde = curvaAbierta(e);
    const ancho = ojo.arribaPts[ojo.arribaPts.length - 1][0] - ojo.arribaPts[0][0], sale = Math.sign(ancho) * 6;
    const fondo = e.map((p, i) => [p[0], p[1] + (ojo.abajoPts[i][1] + 5 - p[1]) * c * c]);
    const arriba = ojo.arribaPts.map((p) => [p[0], p[1] - 10]);
    arriba[0][0] -= sale; arriba[arriba.length - 1][0] += sale; fondo[0][0] -= sale; fondo[fondo.length - 1][0] += sale;
    const piel = curvaAbierta(arriba) + ' L ' + fondo[fondo.length - 1].map((v) => v.toFixed(1)).join(' ') + ' ' + curvaAbierta([...fondo].reverse()).replace(/^M [^C]+/, '') + ' Z';
    return { borde, piel };
  }));
  return { svg, ojos, cuello: R.cuello, codo: SAL.codo, muneca: SAL.muneca, centroOjos: R.centroOjos };
});
writeFileSync('caricatura.json', JSON.stringify(datos));
console.log('caricatura', (datos.svg.length / 1024).toFixed(0), 'KB; codo', datos.codo, 'muñeca', datos.muneca, 'cuello', datos.cuello);
await nav.close();
