import sys, os, cairo, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
import truhe as t
import retro
from retro import P, SLAB, TYPE
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
T = 1.0


def extra():
    t.suitcase(c, 600, t.FLOOR + 10, 1.5)
    t.bert_fig(c, T, 380, 1, arm=(30, -120))
    t.shelly_fig(c, T, 900, 'o', {'R': (40, -150), 'L': (-40, -150)}, face=-0.4)
    t.food(c, 'pizza', 640, t.FLOOR - 520, 1.5)
    t.food(c, 'fisch', 820, t.FLOOR - 420, 1.3)


t.zoomed(c, 560, 1060, 0.98, lambda: t.world(c, T, lid=1.0, take=('fisch', 'pizza'), bin_lid=1.0, extra=extra))
t.badge(c, 5, 'RÄTSEL', P['red'], 0)
t.red_glow(c, 0.17, 1.0)
retro.paper_card(c, 5, 0, [('ER WIRFT', 50, SLAB, P['ink']), ('ALLES WEG!', 90, SLAB, P['red'])], 540, 340, -3)
for (nm, x, rot) in (('fisch', 230, -8), ('pizza', 540, 3), ('erbsen', 850, 7)):
    t.product_card(c, 5, 0, nm, x, 640, rot)
retro.paper_card(c, 5, 0, [('WARUM?!', 110, SLAB, P['red'])], 540, 1560, 3)
s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thumbnail.png'))
