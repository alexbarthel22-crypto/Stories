import sys, os, cairo, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
import kuchen as k
import retro
from retro import P, SLAB, TYPE
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
import draw as _d
_d.UI_ON[0] = False
k.sc_hook(c, 2.6, 0.0)
_d.UI_ON[0] = True
k.badge(c, 5, 'RÄTSEL', P['red'], 0)
k.slam(c, 5, 0, '8 STÜCKE', 330, 150, k.WHT, rot=-5)
k.slam(c, 5, 0, 'NUR 3 SCHNITTE?!', 1700, 112, k.HOT, rot=3)
k.label(c, 'BÄCKEREI MUSCHELTAL', 540, 1850, 46, k.WHT, k.TEAL)
for i in range(3):
    c.save(); c.translate(250 + i * 290, 1500); c.rotate(-0.6); k.knife(c, -60, 0, 1.0, 0); c.restore()
s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thumbnail.png'))
