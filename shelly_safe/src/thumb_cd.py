import sys, os, cairo, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
import safe as s_
import retro
from retro import P, SLAB, TYPE
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
c.save(); c.translate(540, 1300); c.scale(1.4, 1.4); c.translate(-540, -1300)
s_.room(c, 2.0, 'night'); s_.bed(c); s_.desk(c)
s_.safe(c, 300, 1240, 1.0, 1.0, 'open', [lambda cc: s_.shoe(cc, 0, 50, 1.4)])
s_.shoe(c, 600, 1480, 1.6)
s_.shelly_x(c, 0.5, 470, 1480, 1.9, mirror=True, shoes=(False, False), expr='think', arms={'R': (8, -112)})
c.restore()
rect(c, 0, 0, W, H, alpha(hexc('#0B0E24'), 0.15))
# RÄTSEL-Stempel
c.save(); c.translate(540, 260); c.rotate(math.radians(-4)); c.scale(1.7, 1.7)
tw = text_size(c, 'RÄTSEL', 44, SLAB)[0]; w = tw + 96
fill_rrect(c, -w / 2 + 5, -40 + 8, w, 80, 14, alpha(C['shadow'], 0.35))
fill_rrect(c, -w / 2, -40, w, 80, 14, P['red'])
circle(c, -w / 2 + 38, 0, 20, C['white'])
text(c, '?', -w / 2 + 38, 1, 30, P['red'], font=SLAB)
text(c, 'RÄTSEL', 24, 2, 44, C['white'], font=SLAB)
c.restore()
retro.paper_card(c, 5, 0, [('HOTEL SANDKORN', 34, TYPE, P['red']), ('WARUM SCHLIESST', 54, SLAB, P['ink']),
                           ('SHELLY 1 SCHUH', 54, SLAB, P['ink']), ('IM SAFE EIN?', 66, SLAB, P['red'])], 540, 560, -2)
# Countdown
s_.big_num(c, '3', 850, 870, 230, C['white'], 1.0)
fill_rrect(c, 140, 1010, 800, 30, 15, alpha(C['ink'], 0.5))
fill_rrect(c, 140, 1010, 520, 30, 15, mixc(C['green'], P['red'], 0.35))
retro.paper_card(c, 5, 0, [('DU HAST 3 SEKUNDEN!', 44, SLAB, P['ink'])], 450, 870, 2)
s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thumbnail_countdown.png'))
