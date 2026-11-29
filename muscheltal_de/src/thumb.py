import sys, os, cairo, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
import mt
import retro
from retro import P, SLAB, TYPE
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
mt.shot(c, 'haupt', 0.0, 1.05, 1.05)
rect(c, 0, 0, W, H, alpha(hexc('#07547A'), 0.18))
mt.shade(c)
mt.card(c, 5, 0, [('WILLKOMMEN IN', 40, TYPE, P['red']), ('UNSERER INSEL-WELT', 52, SLAB, P['ink'])], 540, 300, -2)
mt.url_card(c, 5, 0, 540, 530, 1.0)


def bubble(name, x, y, r, fx, fy, lab):
    c.save()
    circle(c, x + 8, y + 12, r + 12, alpha(C['shadow'], 0.4))
    circle(c, x, y, r + 14, mt.INK); circle(c, x, y, r + 9, C['white'])
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi); c.clip()
    im = mt.img(name)
    z = 2 * r / im.get_width() * 2.2
    c.translate(x, y); c.scale(z, z); c.translate(-im.get_width() * fx, -im.get_height() * fy)
    c.set_source_surface(im, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint()
    c.restore()
    mt.info(c, 5, 0, lab, '', y=y + r + 40) if False else None
    tw = text_size(c, lab, 34, SLAB)[0]
    c.save(); c.translate(x, y + r + 20); mt.pop_box(c, mt.ptw(c, lab, 40) + 50, 74, mt.PINK, r=37, lw=5, sh=8); mt.ptext(c, lab, 0, 0, 40, mt.WHITE, outline=6); c.restore()


bubble('cafemiau', 280, 1000, 190, 0.5, 0.5, 'CAFÉ MIAU')
bubble('gamelagoon', 800, 1040, 190, 0.5, 0.48, 'GAME LAGOON')
bubble('tierheim', 300, 1480, 170, 0.5, 0.48, 'TIERHEIM')
bubble('hotel', 790, 1500, 170, 0.55, 0.46, 'HOTEL SANDKORN')
mt.neu_stamp(c, 5, 0, 880, 800)
s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thumbnail.png'))
