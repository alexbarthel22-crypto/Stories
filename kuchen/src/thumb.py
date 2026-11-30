import sys, os, cairo, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
import kuchen as k
import retro
from retro import P, SLAB, TYPE
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
import draw as _d
_d.UI_ON[0] = False
k.sc_hook(c, 4.3, 0.0)
_d.UI_ON[0] = True
k.badge(c, 5, 'RÄTSEL', P['red'], 0)
retro.paper_card(c, 5, 0, [('8 STÜCKE', 90, SLAB, P['ink']), ('MIT NUR 3 SCHNITTEN?', 50, SLAB, P['red'])], 540, 380, -3)
retro.paper_card(c, 5, 0, [('BÄCKEREI MUSCHELTAL', 40, SLAB, hexc('#C8507E'))], 540, 1830, 2)
s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thumbnail.png'))
