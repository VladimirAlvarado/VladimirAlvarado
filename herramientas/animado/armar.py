"""Portada animada del perfil (assets/portada-animada-claro.svg y -oscuro.svg).

La caricatura sale de caricatura.json (node extraer.mjs). Todo va dentro del SVG (letras recortadas a lo que se usa,
logo en base64) porque GitHub muestra el README con <img> y ahí el SVG no puede cargar nada de afuera ni correr
JavaScript: el saludo, la cabeza y las cejas van con CSS, y el parpadeo con <animate> (CSS no puede cambiar la forma
de un trazo en Safari).

Uso: python3 armar.py
"""
import base64, io, json, math, re
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

AQUI = Path(__file__).parent
HERR = AQUI.parent
ASSETS = HERR.parent / 'assets'
LOGOS = Path.home() / 'Desktop/Logos Alvanta/Horizontal'

NOMBRE = 'Vladimir Alvarado'
ROL = 'Desarrollo aplicaciones web y móviles para El Salvador'
EMPRESA = 'Fundador de Alvanta Technologies'
LUGAR = 'San Salvador, El Salvador'

TEMAS = {
    'claro': dict(fondo='#FFFFFF', borde='#D0D7DE', tinta='#0B1B33', tinta2='#4A5668', tinta3='#6E7781',
                  barra='#011C3F', halo='#E9F0FA', aro='#C9D9F0', logo=LOGOS / 'alvanta-horizontal-color-transparente.png'),
    'oscuro': dict(fondo='#0D1117', borde='#30363D', tinta='#F0F6FC', tinta2='#B1BAC4', tinta3='#8B949E',
                   barra='#58A6FF', halo='#14233B', aro='#1F3A63', logo=LOGOS / 'alvanta-horizontal-blanco-transparente.png'),
}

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
    """Fotogramas de una animación (fn(t) con t de 0 a 1) para @keyframes, cada 100/n %."""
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


def armar(tema, car):
    T = TEMAS[tema]
    d_nombre = letra('InterDisplay-ExtraBold.woff2', NOMBRE)
    d_rol = letra('InterDisplay-SemiBold.woff2', ROL)
    d_datos = letra('InterVariable.woff2', EMPRESA + LUGAR)
    logo, (lw, lh) = imagen(T['logo'], 360)

    # Caricatura: 0,29 de su tamaño, apoyada en el borde de abajo, del lado derecho
    esc = 0.29
    cw, ch = 1000 * esc, 1200 * esc
    cx, cy = 1078 - cw / 2, 340 - ch + 4
    svg_car = car['svg'].replace('<svg class="caricatura gh" viewBox="0 0 1000 1200" overflow="visible">',
                                 f'<svg class="caricatura" x="{cx:.1f}" y="{cy:.1f}" width="{cw:.1f}" height="{ch:.1f}" viewBox="0 0 1000 1200" overflow="visible">')

    # Parpadeo con <animate>: abierto, a medio cerrar, cerrado y de vuelta. Uno simple y uno doble en cada vuelta.
    dur = 7.0
    abre, medio, cierra = 0, 1, 2
    marcas = [(0.0, abre)]
    for ini in (0.22, 0.70, 0.76):
        paso = 0.24 / dur / 4
        marcas += [(ini, abre), (ini + paso, medio), (ini + 2 * paso, cierra), (ini + 3 * paso, medio), (ini + 4 * paso, abre)]
    marcas.append((1.0, abre))
    tiempos = ';'.join(f'{m[0]:.4f}' for m in marcas)
    for k, ojo in enumerate(car['ojos']):
        for parte, sel in (('borde', f'data-anim="parpado{k}"'), ('piel', f'class="parpado" data-ojo="{k}"')):
            valores = ';'.join(ojo[m[1]][parte] for m in marcas)
            anim = f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" keyTimes="{tiempos}" values="{valores}"/>'
            # El elemento original trae su d y se cierra solo (<path .../>): se le pone el abierto y la animación adentro
            patron = re.compile(r'<path([^>]*?' + re.escape(sel) + r'[^>]*?)\s*/>')
            m = patron.search(svg_car)
            assert m, f'no encontré {sel}'
            attrs = re.sub(r'\sd="[^"]*"', f' d="{ojo[abre][parte]}"', m.group(1))
            svg_car = svg_car[:m.start()] + f'<path{attrs}>{anim}</path>' + svg_car[m.end():]
    # Quita los atributos que solo usaba el video
    svg_car = re.sub(r'\s(data-d0|data-i|pathLength)="[^"]*"', '', svg_car)

    # Mirada hacia la mano mientras saluda (las pupilas se corren un poco a la izquierda)
    def mirada(t):
        _, animo, _ = saludo(t); return f'translate({-3.5 * animo:.2f}px,{-1 * animo:.2f}px)'
    def palma(t):
        _, animo, s = saludo(t); return f'rotate({math.sin(2 * math.pi * 0.9 * s - 0.7) * 6 * animo:.2f}deg)'

    css = f'''
@font-face{{font-family:N;src:url(data:font/woff2;base64,{d_nombre}) format("woff2");font-weight:800}}
@font-face{{font-family:R;src:url(data:font/woff2;base64,{d_rol}) format("woff2");font-weight:600}}
@font-face{{font-family:T;src:url(data:font/woff2;base64,{d_datos}) format("woff2");font-weight:100 900}}
.nombre{{font:800 76px N,sans-serif;letter-spacing:-2.66px;fill:{T['tinta']}}}
.rol{{font:600 30px R,sans-serif;letter-spacing:-.3px;fill:{T['tinta2']}}}
.empresa{{font:600 20px T,sans-serif;fill:{T['tinta']}}}
.lugar{{font:400 20px T,sans-serif;fill:{T['tinta3']}}}
.caricatura .brazo{{transform-box:view-box;transform-origin:{car['codo'][0]}px {car['codo'][1]}px;animation:saludo {CICLO}s linear infinite}}
.caricatura .palma{{transform-box:view-box;transform-origin:{car['muneca'][0]}px {car['muneca'][1]}px;animation:palma {CICLO}s linear infinite}}
.caricatura .ojo{{animation:mirada {CICLO}s linear infinite}}
.caricatura .cabeza{{transform-box:view-box;transform-origin:{car['cuello'][0]:.1f}px {car['cuello'][1]:.1f}px;animation:cabeza 4s ease-in-out infinite}}
.caricatura [data-parte="cejas"]{{animation:cejas 6s ease-in-out infinite}}
.entra{{animation:entra .7s cubic-bezier(.22,1,.36,1) both}}
.entra.d1{{animation-delay:.08s}}.entra.d2{{animation-delay:.16s}}.entra.d3{{animation-delay:.24s}}
@keyframes saludo{{{pasos(lambda t: saludo(t)[0], 90)}}}
@keyframes palma{{{pasos(palma, 90)}}}
@keyframes mirada{{{pasos(mirada, 45)}}}
@keyframes cabeza{{0%,100%{{transform:rotate(0)}}25%{{transform:rotate(2deg)}}75%{{transform:rotate(-2deg)}}}}
@keyframes cejas{{0%,62%,78%,100%{{transform:translateY(0)}}68%,72%{{transform:translateY(-9px)}}}}
@keyframes entra{{from{{opacity:0;transform:translateY(10px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 340" width="1280" height="340" role="img" aria-label="{NOMBRE}. {ROL}. {EMPRESA}.">
<title>{NOMBRE} · {EMPRESA}</title>
<style>{css}</style>
<defs><clipPath id="tarjeta"><rect x="0.5" y="0.5" width="1279" height="339" rx="20"/></clipPath></defs>
<rect x="0.5" y="0.5" width="1279" height="339" rx="20" fill="{T['fondo']}" stroke="{T['borde']}"/>
<g clip-path="url(#tarjeta)">
  <circle cx="1078" cy="228" r="150" fill="{T['halo']}"/>
  <circle cx="1078" cy="228" r="150" fill="none" stroke="{T['aro']}" stroke-width="2"/>
  <rect x="64" y="334" width="1152" height="6" rx="3" fill="{T['barra']}"/>
  {svg_car}
</g>
<image class="entra" x="64" y="42" width="{lw / 2.25:.1f}" height="{lh / 2.25:.1f}" href="data:image/png;base64,{logo}"/>
<text class="nombre entra d1" x="60" y="170">{NOMBRE}</text>
<text class="rol entra d2" x="64" y="224">{ROL}</text>
<text class="entra d3" x="64" y="272"><tspan class="empresa">{EMPRESA}</tspan><tspan class="lugar" dx="22">{LUGAR}</tspan></text>
</svg>
'''


if __name__ == '__main__':
    car = json.loads((AQUI / 'caricatura.json').read_text())
    for tema in TEMAS:
        destino = ASSETS / f'portada-animada-{tema}.svg'
        destino.write_text(armar(tema, car))
        print(destino.name, f'{destino.stat().st_size / 1024:.0f} KB')
