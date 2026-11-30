"""Thumbnail – alle wichtigen Elemente im mittleren 3:4-Bereich (TikTok-Raster schneidet oben/unten ab)."""
import sys, os, cairo, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
import kuchen as k
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
k.rays(c, 0.4, 540, 960, hexc('#FFE3EC'), hexc('#FFC9DA'))
c.save(); c.translate(540, 990); c.scale(0.78, 0.78)
k.cake_top(c, 0, 0, 270, 0)
for i in range(8):
    a = i / 8 * math.pi * 2 - math.pi / 2
    px, py = math.cos(a) * 420, math.sin(a) * 420
    c.save(); c.translate(px, py)
    circle(c, 5, 8, 66, k.INK); circle(c, 0, 0, 66, k.WHT)
    c.new_sub_path(); c.arc(0, 0, 66, 0, 2 * math.pi); c.set_line_width(6); src(c, k.INK); c.stroke()
    k.ptext(c, '?', 0, 0, 64, k.HOT, outline=6)
    c.restore()
c.restore()
for i in range(3):
    c.save(); c.translate(300 + i * 240, 1330); c.rotate(-0.6); k.knife(c, -50, 0, 0.85, 0); c.restore()
k.red_glow(c, 0.17, 1.0)
k.slam(c, 5, 0, '8 STÜCKE', 470, 140, k.WHT, rot=-4)
k.slam(c, 5, 0, 'NUR 3 SCHNITTE?!', 1470, 104, k.HOT, rot=3)
k.label(c, 'RÄTSEL', 540, 330, 50, k.WHT, k.HOT)
k.label(c, 'BÄCKEREI MUSCHELTAL', 540, 1600, 42, k.WHT, k.TEAL)
s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thumbnail.png'))
