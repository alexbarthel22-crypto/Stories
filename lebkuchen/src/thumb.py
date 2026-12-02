"""Thumbnail – alles im mittleren 3:4-Bereich (TikTok-Raster, y 240..1680)."""
import sys, os, cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
import lebkuchen as g
from PIL import Image
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
g.rays(c, 0.3, 540, 960, hexc('#8E1B22'), hexc('#B3262F'))
g.glitter(c, 1.0, 60)
for i, who in enumerate(('laura', 'laura', 'mia', 'mia')):
    x = 165 + i * 250
    g.silhouette(c, 0.0, who, x, 1660, hexc('#2A0E12'), s=g.SCALE[who] * 1.2, face=0.2, mirror=i % 2 == 1)
    g.ptext(c, '?', x, 1660 - 150 * g.SCALE[who] * 1.2, 90, g.GOLD, outline=9)
for i in range(3):
    g.heart(c, 240 + i * 300, 870 + (40 if i == 1 else 0), 1.3, (i - 1) * 0.15, glow=1.0)
g.red_glow(c, 0.17, 1.0)
g.label(c, 'WEIHNACHTS-RÄTSEL', 540, 300, 46, g.WHT, g.HOT)
g.slam(c, 5, 0, '2 MÜTTER + 2 TÖCHTER', 450, 82, g.WHT, rot=-3)
g.slam(c, 5, 0, 'NUR 3 LEBKUCHEN?!', 1090, 96, g.GOLD, rot=3)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
s.write_to_png(f'{out}/thumbnail.png')
Image.open(f'{out}/thumbnail.png').convert('RGB').save(f'{out}/thumbnail.jpg', quality=90)
