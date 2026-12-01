"""Thumbnail – alles im mittleren 3:4-Bereich (TikTok-Raster)."""
import sys, os, cairo, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
import goldperle as g
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
g.ctx_[0] = c
g.rays(c, 0.3, 540, 960, hexc('#8E1B22'), hexc('#B3262F'))
g.glitter(c, 1.0, 60)
for i in range(9):
    r_, c_ = i // 3, i % 3
    g.gift(c, 540 + (c_ - 1) * 190, 1080 + (r_ - 1) * 180, 0.95, g.RED, g.GOLD, None, glow=1.0 if i == 4 else 0.0)
g.pearl(c, 540, 720, 60, 0.5)
g.scale(c, 880, 1560, 0.3, 0.6)
g.red_glow(c, 0.17, 1.0)
g.label(c, 'RÄTSEL', 540, 330, 50, g.WHT, g.HOT)
g.slam(c, 5, 0, '9 GESCHENKE', 470, 116, g.WHT, rot=-4)
g.slam(c, 5, 0, 'NUR 2x WIEGEN?!', 1470, 104, g.GOLD, rot=3)
g.label(c, 'WEIHNACHTEN IN MUSCHELTAL', 540, 1600, 38, g.WHT, g.GREEN)
s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thumbnail.png'))
