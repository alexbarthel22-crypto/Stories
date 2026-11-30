import sys, os, cairo, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
import live as L
from pop import *
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
L.shot(c, 'palast', 0.3, 1.2, 1.2, 0.5, 0.42)
rect(c, 0, 0, W, H, alpha(hexc('#2A1B12'), 0.3))
L.shade(c)
L.live_badge(c, 1.0, 540, 200)
L.card(c, 5, 0, [('LIVE-AUSLOSUNG!', 86, SLAB, P['red'])], 540, 370, -3)
L.reel(c, 5, 0, 1, 540, 760, 'BÜRGERMEISTER/IN', PINK)
L.reel(c, 5, 0, 1, 540, 1150, 'PALAST-LEITUNG', TEAL)
L.card(c, 5, 0, [('JEDEN MONTAG', 72, SLAB, P['ink']), ('WIRST DU GEZOGEN?', 34, TYPE, P['red'])], 540, 1530, 2, bg=YEL)
L.confetti(c, 0.35, 0.0, 120)
s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thumbnail.png'))
