"""Portada animada del perfil (assets/portada-animada.svg): la misma portada de plantillas.html (azul de Alvanta en
los dos temas de GitHub) con la caricatura de Vladimir a la derecha, que saluda, parpadea y mueve la cabeza.

La caricatura sale de caricatura.json (node extraer.mjs). Todo va dentro del SVG (letras recortadas a lo que se usa,
logo en base64) porque GitHub muestra el README con <img> y ahí el SVG no puede cargar nada de afuera ni correr
JavaScript: el saludo, la cabeza y las cejas van con CSS, y el parpadeo con <animate> (CSS no puede cambiar la forma
de un trazo en Safari).

Si cambian los textos o las medidas de la portada en plantillas.html, hay que cambiarlos aquí también.
Uso: python3 armar.py
"""
import base64, io, json, math, re
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

AQUI = Path(__file__).parent
HERR = AQUI.parent
DESTINO = HERR.parent / 'assets' / 'portada-animada.svg'
DESTINO_MOVIL = HERR.parent / 'assets' / 'portada-animada-movil.svg'  # GitHub la muestra a ~350 px en el celular

MARCA = 'ALVANTA TECHNOLOGIES · EL SALVADOR'
NOMBRE = 'Vladimir Alvarado'
PROPUESTA = ['Desarrollo aplicaciones web y móviles que resuelven problemas', 'reales, de la idea a la publicación.']
HECHOS = [('4 productos en línea', 'Usados en El Salvador'), ('Primero el celular', 'Probado en iPhone y Android'),
          ('Seguridad desde el inicio', 'Roles, límites y datos protegidos')]

ANCHO, ALTO, LINEA = 1280, 520, 372  # LINEA: la raya que separa los tres datos; la caricatura se apoya en ella
ESC_MOVIL, CENTRO_MOVIL, HALO_MOVIL = 0.27, 640, 130
CICLO = 9.0  # segundos: sube el brazo, saluda unos 3 s, lo baja y descansa


def letra(archivo, texto):
    """woff2 en base64 con solo las letras que se usan."""
    f = TTFont(HERR / archivo)
    op = subset.Options(); op.flavor = 'woff2'; op.layout_features = ['kern', 'liga', 'calt']
    s = subset.Subsetter(op); s.populate(text=texto); s.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    return base64.b64encode(b.getvalue()).decode()


def imagen(ruta, ancho):
    im = Image.open(ruta).convert('RGBA'); im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return base64.b64encode(b.getvalue()).decode(), im.size


def pasos(fn, n=60):
    """Fotogramas de una animación (fn(t) con t de 0 a 1) para @keyframes."""
    return ''.join(f'{i * 100 / n:.2f}%{{transform:{fn(i / n)}}}' for i in range(n + 1))


def suave(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)


def saludo(t):
    """Brazo: sube en 0,6 s, saluda desde el codo ~0,9 vaivenes/s y baja; el resto del ciclo queda abajo."""
    s = t * CICLO
    sube, baja = suave(s / 0.6), suave((s - 4.0) / 0.6)
    animo = suave((s - 0.35) / 0.5) * (1 - baja)
    fuera = (1 - sube) + baja
    return f'translateY({fuera * 860:.1f}px) rotate({math.sin(2 * math.pi * 0.9 * s) * 7 * animo:.2f}deg)', animo, s


def caricatura(car, x, y, esc):
    svg = car['svg'].replace('<svg class="caricatura gh" viewBox="0 0 1000 1200" overflow="visible">',
                             f'<svg class="caricatura" x="{x:.1f}" y="{y:.1f}" width="{1000 * esc:.1f}" height="{1200 * esc:.1f}" viewBox="0 0 1000 1200" overflow="visible">')
    # Parpadeo con <animate>: abierto, a medio cerrar, cerrado y de vuelta (0,24 s). Uno simple y uno doble por vuelta.
    dur, abre, medio, cierra = 7.0, 0, 1, 2
    paso = 0.24 / dur / 4
    marcas = [(0.0, abre)]
    for ini in (0.22, 0.70, 0.76):
        marcas += [(ini, abre), (ini + paso, medio), (ini + 2 * paso, cierra), (ini + 3 * paso, medio), (ini + 4 * paso, abre)]
    marcas.append((1.0, abre))
    tiempos = ';'.join(f'{m[0]:.4f}' for m in marcas)
    for k, ojo in enumerate(car['ojos']):
        for parte, sel in (('borde', f'data-anim="parpado{k}"'), ('piel', f'class="parpado" data-ojo="{k}"')):
            valores = ';'.join(ojo[m[1]][parte] for m in marcas)
            anim = f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" keyTimes="{tiempos}" values="{valores}"/>'
            m = re.search(r'<path([^>]*?' + re.escape(sel) + r'[^>]*?)\s*/>', svg)
            assert m, f'no encontré {sel}'
            attrs = re.sub(r'\sd="[^"]*"', f' d="{ojo[abre][parte]}"', m.group(1))
            svg = svg[:m.start()] + f'<path{attrs}>{anim}</path>' + svg[m.end():]
    return re.sub(r'\s(data-d0|data-i|pathLength)="[^"]*"', '', svg)  # solo los usaba el video


def fuentes():
    t = letra('InterVariable.woff2', MARCA + ''.join(h[1] for h in HECHOS))
    n = letra('InterDisplay-ExtraBold.woff2', NOMBRE)
    p = letra('InterDisplay-SemiBold.woff2', ''.join(PROPUESTA))
    h = letra('InterDisplay-Bold.woff2', ''.join(h[0] for h in HECHOS))
    return f"""@font-face{{font-family:T;src:url(data:font/woff2;base64,{t}) format("woff2");font-weight:100 900}}
@font-face{{font-family:N;src:url(data:font/woff2;base64,{n}) format("woff2");font-weight:800}}
@font-face{{font-family:P;src:url(data:font/woff2;base64,{p}) format("woff2");font-weight:600}}
@font-face{{font-family:H;src:url(data:font/woff2;base64,{h}) format("woff2");font-weight:700}}"""


def movimiento(car):
    """Saludo, mirada, cabeza, cejas y entrada: iguales en las dos portadas."""
    def mirada(t):
        _, animo, _ = saludo(t); return f'translate({-3.5 * animo:.2f}px,{-1 * animo:.2f}px)'

    def palma(t):
        _, animo, s = saludo(t); return f'rotate({math.sin(2 * math.pi * 0.9 * s - 0.7) * 6 * animo:.2f}deg)'

    return f'''.caricatura .brazo{{transform-box:view-box;transform-origin:{car['codo'][0]}px {car['codo'][1]}px;animation:saludo {CICLO}s linear infinite}}
.caricatura .palma{{transform-box:view-box;transform-origin:{car['muneca'][0]}px {car['muneca'][1]}px;animation:palma {CICLO}s linear infinite}}
.caricatura .ojo{{animation:mirada {CICLO}s linear infinite}}
.caricatura .cabeza{{transform-box:view-box;transform-origin:{car['cuello'][0]:.1f}px {car['cuello'][1]:.1f}px;animation:cabeza 4s ease-in-out infinite}}
.caricatura [data-parte="cejas"]{{animation:cejas 6s ease-in-out infinite}}
.sube{{animation:sube .8s cubic-bezier(.22,1,.36,1) both}}
.d1{{animation-delay:.1s}}.d2{{animation-delay:.2s}}.d3{{animation-delay:.3s}}
@keyframes saludo{{{pasos(lambda t: saludo(t)[0], 90)}}}
@keyframes palma{{{pasos(palma, 90)}}}
@keyframes mirada{{{pasos(mirada, 45)}}}
@keyframes cabeza{{0%,100%{{transform:rotate(0)}}25%{{transform:rotate(2deg)}}75%{{transform:rotate(-2deg)}}}}
@keyframes cejas{{0%,62%,78%,100%{{transform:translateY(0)}}68%,72%{{transform:translateY(-9px)}}}}
@keyframes sube{{from{{opacity:0;transform:translateY(14px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
'''


def armar(car):
    logo, (lw, lh) = imagen(HERR / 'logo-blanco.png', 500)

    # Caricatura: de busto, apoyada en la raya, entre el final de la frase (x ≈ 968) y el borde derecho
    esc, centro = 0.22, 1124
    cx, cy = centro - 500 * esc, LINEA - 1200 * esc + 6
    halo = (centro, LINEA + 4, 108)

    css = fuentes() + f'''
.marca{{font:600 20px T,sans-serif;letter-spacing:.4px;fill:#9FB3CF}}
.nombre{{font:800 84px N,sans-serif;letter-spacing:-2.94px;fill:#fff}}
.propuesta{{font:600 32px P,sans-serif;letter-spacing:-.38px;fill:#D6E2F2}}
.hecho{{font:700 30px H,sans-serif;letter-spacing:-.45px;fill:#fff}}
.detalle{{font:400 19px T,sans-serif;fill:#9FB3CF}}
{movimiento(car)}'''
    columnas = [72, 451, 829]
    hechos = ''.join(f'<text x="{x}" y="430" class="hecho">{b}</text><text x="{x}" y="459" class="detalle">{s}</text>'
                     for x, (b, s) in zip(columnas, HECHOS))
    alt = f'{NOMBRE}, {MARCA.title()}. {" ".join(PROPUESTA)} ' + '. '.join(h[0] for h in HECHOS) + '.'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ANCHO} {ALTO}" width="{ANCHO}" height="{ALTO}" role="img" aria-label="{alt}">
<title>{NOMBRE} · Alvanta Technologies</title>
<style>{css}</style>
<defs>
  <clipPath id="tarjeta"><rect width="{ANCHO}" height="{ALTO}" rx="24"/></clipPath>
  <clipPath id="sobre-la-raya"><rect x="0" y="0" width="{ANCHO}" height="{LINEA}"/></clipPath>
</defs>
<g clip-path="url(#tarjeta)">
  <rect width="{ANCHO}" height="{ALTO}" fill="#011C3F"/>
  <g clip-path="url(#sobre-la-raya)">
    <circle cx="{halo[0]}" cy="{halo[1]}" r="{halo[2]}" fill="#0A2A55"/>
    {caricatura(car, cx, cy, esc)}
  </g>
  <rect x="72" y="{LINEA}" width="1136" height="1" fill="#FFFFFF" fill-opacity=".14"/>
</g>
<g class="sube"><text x="72" y="91" class="marca">{MARCA}</text>
<image x="{1208 - lw / 2:.1f}" y="64" width="{lw / 2:.1f}" height="{lh / 2:.1f}" opacity=".95" href="data:image/png;base64,{logo}"/></g>
<text x="68" y="214" class="nombre sube d1">{NOMBRE}</text>
<g class="sube d2"><text x="72" y="280" class="propuesta">{PROPUESTA[0]}</text><text x="72" y="320" class="propuesta">{PROPUESTA[1]}</text></g>
<g class="sube d3">{hechos}</g>
</svg>
'''


def armar_movil(car):
    """La misma portada apilada (como .portada-movil de plantillas.html), con la caricatura junto al nombre."""
    W, H, PISO = 800, 1048, 392  # PISO: debajo de «Alvarado»; la caricatura se corta ahí
    logo, (lw, lh) = imagen(HERR / 'logo-blanco.png', 560)
    esc, centro = ESC_MOVIL, CENTRO_MOVIL
    cx, cy = centro - 500 * esc, PISO - 1200 * esc + 6
    css = fuentes() + f'''
.marca{{font:600 24px T,sans-serif;letter-spacing:.96px;fill:#9FB3CF}}
.nombre{{font:800 96px N,sans-serif;letter-spacing:-3.36px;fill:#fff}}
.propuesta{{font:600 42px P,sans-serif;letter-spacing:-.4px;fill:#D6E2F2}}
.hecho{{font:700 40px H,sans-serif;letter-spacing:-.6px;fill:#fff}}
.detalle{{font:400 28px T,sans-serif;fill:#9FB3CF}}
{movimiento(car)}'''
    lineas = ['Desarrollo aplicaciones web y', 'móviles que resuelven problemas', 'reales, de la idea a la publicación.']
    propuesta = ''.join(f'<text x="56" y="{450 + 52.5 * i:.1f}" class="propuesta">{l}</text>' for i, l in enumerate(lineas))
    hechos = ''
    for i, (b, d) in enumerate(HECHOS):
        y = 605 + 138 * i
        hechos += (f'<rect x="56" y="{y}" width="{W - 112}" height="1" fill="#FFFFFF" fill-opacity="{.16 if i == 0 else .10}"/>'
                   f'<text x="56" y="{y + 63}" class="hecho">{b}</text><text x="56" y="{y + 107}" class="detalle">{d}</text>')
    alt = f'{NOMBRE}, {MARCA.title()}. {" ".join(PROPUESTA)} ' + '. '.join(h[0] for h in HECHOS) + '.'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}">
<title>{NOMBRE} · Alvanta Technologies</title>
<style>{css}</style>
<defs>
  <clipPath id="tarjeta"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <clipPath id="sobre-el-piso"><rect x="0" y="0" width="{W}" height="{PISO}"/></clipPath>
</defs>
<g clip-path="url(#tarjeta)">
  <rect width="{W}" height="{H}" fill="#011C3F"/>
  <g clip-path="url(#sobre-el-piso)">
    <circle cx="{centro}" cy="{PISO + 4}" r="{HALO_MOVIL}" fill="#0A2A55"/>
    {caricatura(car, cx, cy, esc)}
  </g>
</g>
<g class="sube"><image x="56" y="56" width="{lw / 2:.1f}" height="{lh / 2:.1f}" href="data:image/png;base64,{logo}"/>
<text x="56" y="176" class="marca">{MARCA}</text></g>
<g class="nombre sube d1"><text x="52" y="277">Vladimir</text><text x="52" y="372">Alvarado</text></g>
<g class="sube d2">{propuesta}</g>
<g class="sube d3">{hechos}</g>
</svg>
'''


if __name__ == '__main__':
    car = json.loads((AQUI / 'caricatura.json').read_text())
    DESTINO.write_text(armar(car))
    DESTINO_MOVIL.write_text(armar_movil(car))
    for d in (DESTINO, DESTINO_MOVIL):
        print(d.name, f'{d.stat().st_size / 1024:.0f} KB')
