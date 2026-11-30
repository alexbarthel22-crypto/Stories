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
retro.paper_card(c, 5, 0, [('ALLES GEFROREN –', 50, SLAB, P['ink']), ('TROTZDEM IN', 50, SLAB, P['ink']), ('DEN MÜLL?', 84, SLAB, P['red'])], 540, 380, -2)
# Becher-Lupe mit Muschel oben
c.save(); c.translate(800, 700); c.scale(0.85, 0.85)
circle(c, 6, 10, 190, alpha(C['shadow'], 0.35)); circle(c, 0, 0, 190, C['white'])
c.new_sub_path(); c.arc(0, 0, 178, 0, 2 * math.pi); c.clip()
vgrad(c, -190, -190, 380, 380, [(0, hexc('#EAF6FF')), (1, hexc('#B9D6E8'))])
t.cup(c, 0, 150, 1.0, 0.72, 1.0, 1.0)
c.restore()
t.tag(c, '?', 650, 560, P['red'], 1.0, left=False)
s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thumbnail.png'))
