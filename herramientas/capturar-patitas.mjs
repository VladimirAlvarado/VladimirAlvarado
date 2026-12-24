// Captura de Patitas para su tarjeta, con mascotas de ejemplo en la copia local (npm run dev en ../Patitas).
import { webkit } from '/Users/vladimiralvarado/Desktop/SistemasPersonales/ComparadorMedicinas/node_modules/playwright/index.mjs';
import { readFileSync } from 'node:fs';
const B = 'http://localhost:8075', IMG = new URL('../../Patitas/diseno/img/', import.meta.url).pathname, b = await webkit.launch();
const cx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, locale: 'es-SV', timezoneId: 'America/El_Salvador' });
const api = async (r, d) => (await cx.request.post(B + r, { data: d, headers: { Origin: B } })).json();
const dia = n => new Date(Date.now() - 6 * 3600e3 + n * 864e5).toISOString().slice(0, 10);
const { url } = await api('/api/google/iniciar', { tipo: 'persona' }), u = new URL(url); u.searchParams.set('correo', `perfil${Date.now()}@ejemplo.com`); u.searchParams.set('nombre', 'Marta Rivas'); await cx.request.get(u.href); await api('/api/google/completar', {});
const foto = async f => (await (await cx.request.put(`${B}/api/archivos?nombre=foto`, { data: readFileSync(IMG + f), headers: { Origin: B, 'Content-Type': 'image/jpeg' } })).json()).archivo.id;
const canela = (await api('/api/mascotas/guardar', { nombre: 'Canela', especie: 'perro', raza: 'Mestiza', sexo: 'hembra', nacimiento: dia(-900), foto: await foto('canela.jpg') })).mascota, michi = (await api('/api/mascotas/guardar', { nombre: 'Milo', especie: 'gato', sexo: 'macho', nacimiento: dia(-500) })).mascota;
for (const [m, nombre, proxima] of [[canela, 'Antirrábica', 12], [michi, 'Triple felina', 30]]) await api('/api/registros/guardar', { mascota: m.id, tipo: 'vacuna', fecha: dia(proxima - 365), proxima: dia(proxima), datos: { nombre } });
const p = await cx.newPage(); await p.goto(B + '/'); await p.locator('.carga').waitFor({ state: 'detached', timeout: 20000 }); await p.waitForTimeout(1200);
await p.screenshot({ path: new URL('./capturas/patitas-cel.png', import.meta.url).pathname });
await api('/api/cuenta/cerrar', { confirmo: true }); // no deja nada en la base local
await b.close();
