"""Weihnachts-Bausteine (aus Goldperle)."""
from popbase import *
from popbase import _col  # noqa
import math, random
import cairo
from draw import *
from chars import shelly
from figs import man
import nature

RED, GREEN, GOLD, GOLD2 = hexc('#E0313D'), hexc('#1E8C4E'), hexc('#F2C14E'), hexc('#C99A2E')
GRP = [hexc('#E0313D'), hexc('#1E8C4E'), hexc('#2F7FD6')]


# ---------------------------------------------------------------- Requisiten
def bow(ctx, x, y, s, col):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for sg in (-1, 1):
        ctx.move_to(0, 0)
        ctx.curve_to(sg * 30, -34, sg * 56, -10, sg * 40, 10)
        ctx.curve_to(sg * 26, 18, sg * 10, 8, 0, 0)
        src(ctx, col)
        ctx.fill()
        line(ctx, 0, 0, sg * 18, 30, 7, col)
    circle(ctx, 0, 0, 9, mixc(col, INK, 0.2))
    ctx.restore()


def star(ctx, x, y, s, col, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    poly(ctx, [(0, -s * 2), (s * 0.5, -s * 0.5), (s * 2, 0), (s * 0.5, s * 0.5), (0, s * 2), (-s * 0.5, s * 0.5), (-s * 2, 0),
               (-s * 0.5, -s * 0.5)], col)
    ctx.restore()


ctx_ = [None]


def santa_hat(ctx, x, y, s, rot=-0.2):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    ctx.move_to(-42, 0)
    ctx.curve_to(-30, -50, 10, -80, 60, -50)
    ctx.curve_to(30, -40, 30, -10, 42, 0)
    ctx.close_path()
    src(ctx, RED)
    ctx.fill()
    fill_rrect(ctx, -48, -10, 96, 22, 11, C['white'])
    circle(ctx, 62, -48, 13, C['white'])
    ctx.restore()


def shelly_x(ctx, T, x, y, s, expr='smile', arms=None, face=0.3, mirror=False):
    shelly(ctx, x, y, s, expr=expr, blink=retro.blink(T), arms=arms, face=face, mirror=mirror, shell=False)
    santa_hat(ctx, x + (face * 2 if not mirror else -face * 2) * s, y - 160 * s, s * 0.95, -0.15 if not mirror else 0.15)


def bert_x(ctx, T, x, y, s, face=1, arm=None):
    man(ctx, x, y, s, 'bert', face=face, T=T, cap_on=False, arm=arm)
    santa_hat(ctx, x + 2 * s * face, y - 142 * s, s * 0.7, -0.15 * face)


# ---------------------------------------------------------------- Kulisse: Heiligabend am Muschelplatz
def glitter(ctx, T, n=60, a=1.0):
    r = random.Random(4)
    for i in range(n):
        sp = r.uniform(60, 140)
        x = (r.uniform(0, W) + math.sin(T * 0.8 + i) * 30) % W
        y = (r.uniform(0, H) + T * sp) % H
        s = r.uniform(3, 7)
        star(ctx, x, y, s, alpha(hexc('#FFF1B8') if i % 3 else C['white'], (0.5 + 0.5 * math.sin(T * 4 + i)) * a), T + i)


def lights(ctx, pts, T, r=8):
    cols = [RED, GOLD, GREEN, hexc('#2F7FD6')]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(3)
    src(ctx, hexc('#2A2F3E'))
    ctx.stroke()
    for i, (x, y) in enumerate(pts):
        on = 0.55 + 0.45 * math.sin(T * 5 + i * 1.3)
        circle(ctx, x, y + 6, r * 2.2, alpha(cols[i % 4], 0.25 * on))
        circle(ctx, x, y + 6, r, mixc(cols[i % 4], C['white'], 0.3 * on))


def xmas_tree(ctx, x, y, s, T):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rect(ctx, -30, -80, 60, 80, hexc('#7A4E2E'))
    for i, (w, yy) in enumerate(((320, -60), (260, -230), (200, -390), (130, -530))):
        poly(ctx, [(-w, yy), (w, yy), (0, yy - 240)], hexc('#1E7A43') if i % 2 else hexc('#24914F'))
        poly(ctx, [(-w, yy), (0, yy - 240), (-w * 0.2, yy)], alpha(hexc('#155E33'), 0.35))
    r = random.Random(3)
    cols = [RED, GOLD, hexc('#2F7FD6'), hexc('#F28DB2')]
    for row, (w, yy) in enumerate(((300, -90), (240, -260), (180, -420), (110, -560))):
        pts = [(-w + t * 2 * w / 8, yy - 30 + abs(t - 4) * 4 - row * 3) for t in range(9)]
        lights(ctx, pts, T + row, 7)
        for k in range(3):
            ox = r.uniform(-w * 0.7, w * 0.7)
            oy = yy - r.uniform(60, 140)
            line(ctx, ox, oy - 26, ox, oy - 16, 2, INK)
            circle(ctx, ox, oy, 18, cols[(row + k) % 4])
            circle(ctx, ox - 6, oy - 6, 5, alpha(C['white'], 0.7))
    # Muschelstern
    ctx.save()
    ctx.translate(0, -800)
    g = cairo.RadialGradient(0, 0, 10, 0, 0, 160)
    g.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.6 + 0.2 * math.sin(T * 3))
    g.add_color_stop_rgba(1, 1, 0.9, 0.5, 0)
    ctx.arc(0, 0, 160, 0, 6.28)
    ctx.set_source(g)
    ctx.fill()
    ctx.move_to(0, 20)
    for j in range(10):
        a = math.radians(195 + j * 150 / 9)
        ctx.line_to(math.cos(a) * 60, math.sin(a) * 60 + 12)
    ctx.close_path()
    src(ctx, GOLD)
    ctx.fill_preserve()
    ctx.set_line_width(4)
    src(ctx, GOLD2)
    ctx.stroke()
    for j in range(1, 9):
        a = math.radians(195 + j * 150 / 9)
        line(ctx, 0, 18, math.cos(a) * 54, math.sin(a) * 54 + 12, 3, alpha(GOLD2, 0.8))
    ctx.restore()
    ctx.restore()


def palm_lit(ctx, x, y, h, T, s=1.0):
    tx, ty = x + 16 * s, y - h
    ctx.move_to(x - 12 * s, y)
    ctx.curve_to(x - 6 * s, y - h * 0.5, tx - 8 * s, ty + 20, tx - 6 * s, ty)
    ctx.line_to(tx + 6 * s, ty)
    ctx.curve_to(tx + 6 * s, ty + 20, x + 6 * s, y - h * 0.5, x + 12 * s, y)
    ctx.close_path()
    src(ctx, hexc('#8A5A3A'))
    ctx.fill()
    pts = [(x + math.sin(i * 0.9) * 10 * s + (tx - x) * i / 10, y - h * i / 10) for i in range(11)]
    lights(ctx, pts, T, 6 * s)
    for i in range(8):
        a = math.radians(-178 + i * 27) + math.sin(T * 1.5 + i) * 0.05
        lx, ly = tx + math.cos(a) * 120 * s, ty + math.sin(a) * 50 * s + 44 * s
        ctx.move_to(tx, ty)
        ctx.curve_to(tx + math.cos(a) * 50 * s, ty - 36 * s + math.sin(a) * 12 * s, lx, ly - 20 * s, lx, ly)
        ctx.curve_to(lx - math.cos(a) * 32 * s, ly - 6 * s, tx + math.cos(a) * 38 * s, ty - 6 * s, tx, ty)
        src(ctx, hexc('#2F8F58') if i % 2 else hexc('#3DAA6A'))
        ctx.fill()


def sandman(ctx, x, y, s, T):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    sand = hexc('#E8C88A')
    circle(ctx, 0, -60, 70, sand)
    circle(ctx, 0, -170, 52, sand)
    circle(ctx, 0, -250, 38, sand)
    for yy in (-150, -180, -200):
        circle(ctx, 0, yy, 5, hexc('#C8507E'))
    circle(ctx, -12, -258, 5, INK)
    circle(ctx, 12, -258, 5, INK)
    poly(ctx, [(0, -248), (34, -244), (0, -238)], hexc('#F28C28'))
    ctx.restore()
    santa_hat(ctx, x, y - 280 * s, s * 0.8, -0.1)


def plaza(ctx, T, tree=True):
    def fg(c):
        if tree:
            xmas_tree(c, 540, 1240, 0.95, T)
        sandman(c, 930, 1560, 0.9, T)
    nature.night_beach(ctx, T, fg)


def confettie(ctx, T, t0, n=110):
    if T < t0 or not UI_ON[0]:
        return
    d = T - t0
    if d > 3.0:
        return
    r = random.Random(4)
    for i in range(n):
        a = r.uniform(0, 2 * math.pi)
        v = r.uniform(500, 1300)
        x = 540 + math.cos(a) * v * d
        y = 900 + math.sin(a) * v * d + 900 * d * d
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(d * r.uniform(-8, 8))
        rect(ctx, -9, -5, 18, 10, alpha(r.choice([RED, GOLD, GREEN, WHT]), max(0, 1 - d / 3)))
        ctx.restore()


def sc_you(ctx, T, t0):
    plaza(ctx, T)
    shelly_x(ctx, T, 170, 1830, 1.9, 'open', {'R': (40, -150 + math.sin(T * 8) * 10)}, 0.4)
    pearl(ctx, 290, 1430 + math.sin(T * 3) * 8, 34, T)
    bert_x(ctx, T, 910, 1850, 2.0, -1, (20, -150))
    glitter(ctx, T, 40, 0.8)
    card(ctx, T, t0 + 0.05, [('WÄRST DU', 54, SLAB, P['ink']), ('DRAUFGEKOMMEN?', 66, SLAB, P['red'])], 540, 330, -2)
    t_k = TW('schreib', 0, after=nw('draufgekommen')) - 0.1
    if T >= t_k:
        card(ctx, T, t_k, [('IN DIE KOMMENTARE!', 44, SLAB, P['red'])], 540, 590, 2)


def hut(ctx, T, t0, x, y):
    if T < t0:
        return
    k = back_out(T, t0, t0 + 0.35, 2.0)
    if k <= 0.001:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    rect(ctx, -95, -150, 190, 150, hexc('#E9B77A'))
    for i in range(6):
        line(ctx, -95, -128 + i * 24, 95, -128 + i * 24, 3, alpha(hexc('#B8864E'), 0.7))
    poly(ctx, [(-125, -140), (0, -235), (125, -140)], C['pink2'])
    poly(ctx, [(-105, -146), (0, -222), (105, -146)], C['pink'])
    lights(ctx, [(-125 + i * 25, -140 - (5 - abs(i - 5)) * 19) for i in range(11)], T, 6)
    fill_rrect(ctx, -30, -100, 60, 100, 10, hexc('#7FC8C2'))
    ctx.save()
    ctx.translate(0, -282)
    pop_box(ctx, 230, 70, GOLD, r=20, lw=5, sh=7)
    ptext(ctx, 'DEIN NAME', 0, 0, 36, INK)
    ctx.restore()
    ctx.restore()


