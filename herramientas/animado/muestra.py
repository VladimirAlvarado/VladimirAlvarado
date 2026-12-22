"""Hoja con las fotos de perfil recortadas en círculo, como se ven en GitHub y en las redes → salida/muestra-fotos.png"""
from pathlib import Path
from PIL import Image, ImageDraw
CARPETA = Path(__file__).parent.parent.parent / 'foto-de-perfil'
fotos = sorted(CARPETA.glob('vladimir-*.png'))
D, M = 240, 30
hoja = Image.new('RGB', (M + len(fotos) * (D + M), D + 2 * M), 'white')
mascara = Image.new('L', (D * 4, D * 4), 0); ImageDraw.Draw(mascara).ellipse((0, 0, D * 4 - 1, D * 4 - 1), fill=255)
mascara = mascara.resize((D, D), Image.LANCZOS)
for i, f in enumerate(fotos):
    hoja.paste(Image.open(f).convert('RGB').resize((D, D), Image.LANCZOS), (M + i * (D + M), M), mascara)
(Path(__file__).parent / 'salida').mkdir(exist_ok=True)
hoja.save(Path(__file__).parent / 'salida/muestra-fotos.png')
print([f.name for f in fotos])
