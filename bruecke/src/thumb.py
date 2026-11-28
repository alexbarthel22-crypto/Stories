import sys, os, cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
import bruecke as b
import retro
from retro import P, SLAB, TYPE
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
T = 2.0
b.side_world(c, T)
b.cast(c, T, expr={'sophia': 'o', 'laura': 'o'})
b.worker(c, 'shelly', 560, b.PATH_Y, 1.85, T, 'think', {'R': (8, -112)}, face=0.2)
b.dashed(c, 556, 1130, 556, b.RIV0 + 10, 9, C['white'])
b.label(c, '?? M', 690, b.RIV0 + 140, 70, C['white'], P['red'])
b.crosshair(c, b.PALM_X + 16, b.FAR_Y - 200, 70, 1.0)
b.badge(c, 5, 'RÄTSEL', P['red'], 0)
retro.paper_card(c, 5, 0, [('WIE BREIT IST', 60, SLAB, P['ink']), ('DER FLUSS?', 84, SLAB, P['red'])], 540, 330, -2)
retro.paper_card(c, 5, 0, [('OHNE INS WASSER', 44, SLAB, P['ink']), ('ZU GEHEN!', 52, SLAB, hexc('#2F8A4A'))], 540, 1690, 2)
s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thumbnail.png'))
