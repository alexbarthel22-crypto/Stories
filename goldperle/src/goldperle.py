"""Shelly und die Goldperle – Weihnachts-Rätsel in Muscheltal (9 Geschenke, 2 Wiegungen)."""
from popbase import *
from popbase import _col  # noqa
import math, random
import cairo
from draw import *
from chars import shelly
from figs import man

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


def gift(ctx, x, y, s=1.0, col=None, rib=None, num=None, glow=0.0, xray=0.0, lid=0.0, T=0.0):
    """Geschenk, Unterkante Mitte (x, y)."""
    if s <= 0.01:
        return
    col = col or RED
    rib = rib or GOLD
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    if glow > 0:
        g = cairo.RadialGradient(0, -60, 10, 0, -60, 170)
        g.add_color_stop_rgba(0, 1, 0.85, 0.3, 0.7 * glow)
        g.add_color_stop_rgba(1, 1, 0.85, 0.3, 0)
        ctx.arc(0, -60, 170, 0, 2 * math.pi)
        ctx.set_source(g)
        ctx.fill()
    ellipse(ctx, 4, 4, 70, 10, alpha(C['shadow'], 0.25))
    body = mixc(col, C['white'], 0.55 * xray)
    fill_rrect(ctx, -60, -104, 120, 104, 8, alpha(body, 1 - 0.55 * xray))
    rect(ctx, -60, -104, 120, 14, alpha(mixc(col, INK, 0.15), 1 - 0.55 * xray))
    rect(ctx, -10, -104, 20, 104, alpha(rib, 1 - 0.5 * xray))
    if xray > 0:
        circle(ctx, 0, -48, 28 * xray, alpha(GOLD, xray))
        circle(ctx, -8, -56, 9 * xray, alpha(C['white'], 0.9 * xray))
        for i in range(8):
            a = i / 8 * 6.28 + T * 2
            line(ctx, math.cos(a) * 36, -48 + math.sin(a) * 36, math.cos(a) * 52, -48 + math.sin(a) * 52, 4, alpha(GOLD, xray))
    ctx.save()
    ctx.translate(0, -104 - lid * 90)
    ctx.rotate(-lid * 0.5)
    fill_rrect(ctx, -68, -26, 136, 30, 8, alpha(mixc(col, INK, 0.08), 1 - 0.5 * xray))
    rect(ctx, -10, -26, 20, 30, alpha(rib, 1 - 0.5 * xray))
    bow(ctx, 0, -26, 0.9, rib)
    ctx.restore()
    if num is not None:
        circle(ctx, 0, -50, 26, alpha(C['white'], 0.95))
        ctx.new_sub_path()
        ctx.arc(0, -50, 26, 0, 2 * math.pi)
        ctx.set_line_width(4)
        src(ctx, INK)
        ctx.stroke()
        ptext(ctx, str(num), 0, -50, 30, INK)
    ctx.restore()


def pearl(ctx, x, y, r, T, glow=1.0):
    g = cairo.RadialGradient(x, y, r * 0.2, x, y, r * 3.2)
    g.add_color_stop_rgba(0, 1, 0.9, 0.4, 0.8 * glow)
    g.add_color_stop_rgba(1, 1, 0.9, 0.4, 0)
    ctx.arc(x, y, r * 3.2, 0, 2 * math.pi)
    ctx.set_source(g)
    ctx.fill()
    g2 = cairo.RadialGradient(x - r * 0.35, y - r * 0.35, r * 0.1, x, y, r)
    g2.add_color_stop_rgba(0, 1, 0.98, 0.85, 1)
    g2.add_color_stop_rgba(0.6, 0.98, 0.78, 0.3, 1)
    g2.add_color_stop_rgba(1, 0.75, 0.55, 0.15, 1)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source(g2)
    ctx.fill()
    for i in range(6):
        a = i / 6 * 6.28 + T * 1.5
        sp = r * (1.5 + 0.2 * math.sin(T * 6 + i))
        star(ctx, x + math.cos(a) * sp, y + math.sin(a) * sp, r * 0.18, alpha(C['white'], 0.9))


def star(ctx, x, y, s, col, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    poly(ctx, [(0, -s * 2), (s * 0.5, -s * 0.5), (s * 2, 0), (s * 0.5, s * 0.5), (0, s * 2), (-s * 0.5, s * 0.5), (-s * 2, 0),
               (-s * 0.5, -s * 0.5)], col)
    ctx.restore()


def scale(ctx, x, y, s, tilt, left=(), right=(), T=0.0):
    """Balkenwaage (deutlich: Konturen, Zeiger, Skala). Fuß bei (x, y). tilt > 0: linke Seite tiefer."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    brass, brass2, hi = hexc('#F2BE45'), hexc('#B9822A'), hexc('#FFE39A')
    ink = INK
    lw = 7

    def outline(draw):
        draw()
        ctx.set_line_width(lw)
        src(ctx, ink)
        ctx.stroke()
    # Fuß
    rrect(ctx, -130, -34, 260, 34, 14)
    src(ctx, brass2)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    src(ctx, ink)
    ctx.stroke()
    rrect(ctx, -96, -54, 192, 24, 12)
    src(ctx, brass)
    ctx.fill_preserve()
    src(ctx, ink)
    ctx.stroke()
    # Säule
    rrect(ctx, -16, -430, 32, 380, 10)
    src(ctx, brass)
    ctx.fill_preserve()
    src(ctx, ink)
    ctx.stroke()
    rect(ctx, -6, -420, 8, 360, alpha(hi, 0.8))
    # Skala + Zeiger
    ctx.new_sub_path()
    ctx.arc(0, -330, 70, math.radians(200), math.radians(340))
    ctx.set_line_width(14)
    src(ctx, hexc('#FFF4D0'))
    ctx.stroke()
    for i in range(-3, 4):
        aa = math.radians(270 + i * 20)
        line(ctx, math.cos(aa) * 60, -330 + math.sin(aa) * 60, math.cos(aa) * 80, -330 + math.sin(aa) * 80, 4 if i else 7, ink)
    a = tilt * 0.22
    pa = math.radians(270) - a * 2.2
    line(ctx, 0, -330, math.cos(pa) * 74, -330 + math.sin(pa) * 74, 6, hexc('#E0313D'))
    circle(ctx, 0, -330, 9, ink)
    # Balken
    L = 300
    lx, ly = -math.cos(a) * L, -430 + math.sin(a) * L
    rx, ry = math.cos(a) * L, -430 - math.sin(a) * L
    line(ctx, lx, ly, rx, ry, 30, ink)
    line(ctx, lx, ly, rx, ry, 20, brass)
    line(ctx, lx, ly - 5, rx, ry - 5, 5, alpha(hi, 0.9))
    circle(ctx, 0, -430, 26, ink)
    circle(ctx, 0, -430, 20, brass2)
    poly(ctx, [(0, -480), (-16, -440), (16, -440)], ink)
    for px, py, items in ((lx, ly, left), (rx, ry, right)):
        circle(ctx, px, py, 14, ink)
        circle(ctx, px, py, 9, brass2)
        pan_y = py + 220
        line(ctx, px, py, px - 130, pan_y, 6, ink)
        line(ctx, px, py, px + 130, pan_y, 6, ink)
        for f in items:
            f(px, pan_y)
        ctx.move_to(px - 160, pan_y)
        ctx.curve_to(px - 125, pan_y + 56, px + 125, pan_y + 56, px + 160, pan_y)
        ctx.close_path()
        src(ctx, brass)
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        src(ctx, ink)
        ctx.stroke()
        line(ctx, px - 120, pan_y + 12, px + 60, pan_y + 12, 5, alpha(hi, 0.9))
    ctx.restore()


def gifts_on_pan(nums, cols, s=0.62, pearl_num=None, T=0.0):
    def f(px, py):
        n = len(nums)
        for i, (nm, col) in enumerate(zip(nums, cols)):
            dx = (i - (n - 1) / 2) * 92 * s / 0.62
            gift(ctx_[0], px + dx, py, s, col, GOLD, nm)
    return f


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
    vgrad(ctx, 0, 0, W, 1250, [(0, hexc('#16204F')), (0.55, hexc('#3B2E73')), (1, hexc('#B05A7A'))])
    r = random.Random(1)
    for i in range(70):
        circle(ctx, r.uniform(0, W), r.uniform(0, 800), r.uniform(1.5, 3.5), alpha(C['white'], 0.5 + 0.5 * math.sin(T * 2 + i)))
    circle(ctx, 860, 260, 70, alpha(hexc('#FFF6D6'), 0.25))
    circle(ctx, 860, 260, 46, hexc('#FFF4CC'))
    vgrad(ctx, 0, 1050, W, 120, [(0, hexc('#2E3577')), (1, hexc('#4A4F98'))])
    for i in range(6):
        hx = -40 + i * 200
        rect(ctx, hx, 1000, 150, 110, hexc('#3A2F5E'))
        poly(ctx, [(hx - 10, 1000), (hx + 75, 940), (hx + 160, 1000)], hexc('#2A2148'))
        rect(ctx, hx + 55, 1040, 40, 40, alpha(hexc('#FFE6A8'), 0.9))
        lights(ctx, [(hx - 10 + t * 17, 1000 - abs(t - 5) * -0 - (5 - abs(t - 5)) * 11) for t in range(11)], T + i, 5)
    vgrad(ctx, 0, 1150, W, H - 1150, [(0, hexc('#E9D3A8')), (1, hexc('#D8BC8A'))])
    for i in range(0, W, 140):
        ellipse(ctx, i + 70, 1500, 60, 16, alpha(hexc('#C9A86E'), 0.4))
    palm_lit(ctx, 90, 1250, 560, T, 1.1)
    palm_lit(ctx, 990, 1250, 520, T + 1, 1.0)
    if tree:
        xmas_tree(ctx, 540, 1240, 0.95, T)
    sandman(ctx, 930, 1560, 0.9, T)


# ---------------------------------------------------------------- Szenen
def gift_grid(ctx, T, cx, cy, s, t_in, nums=False, glow_i=None, glow=0.0, cols=None, gap=210, xray_i=None, xray=0.0):
    for i in range(9):
        r_, c_ = i // 3, i % 3
        x, y = cx + (c_ - 1) * gap, cy + (r_ - 1) * gap * 0.95
        k = back_out(T, t_in + i * 0.07, t_in + i * 0.07 + 0.3, 2.4)
        if k <= 0.01:
            continue
        col = cols[i] if cols else RED
        gift(ctx, x, y, s * k, col, GOLD, (i + 1) if nums else None, glow if i == glow_i else 0.0, xray if i == xray_i else 0.0, T=T)


def sc_hook(ctx, T, t0):
    t_g = nw('goldperle') - 0.3
    t_w = nw('zweimal') - 0.3
    rays(ctx, T, 540, 1000, hexc('#8E1B22'), hexc('#B3262F'))
    glitter(ctx, T, 50)
    sh = 0.0
    for tt in (0.0, t_g, t_w):
        if 0 <= T - tt < 0.3:
            sh = max(sh, 1 - (T - tt) / 0.3)
    ctx.save()
    ctx.translate(math.sin(T * 80) * 20 * sh, math.cos(T * 70) * 14 * sh)
    # Reihe mit 9 Geschenken, Glanz wandert
    hop = int(T * 7) % 9
    for i in range(9):
        x = 540 + (i - 4) * 112
        k = back_out(T, 0.1 + i * 0.06, 0.4 + i * 0.06, 2.4)
        if k <= 0.01:
            continue
        gl = 1.0 if (T >= t_g and i == hop) else 0.0
        gift(ctx, x, 810 - (16 if gl else 0), 0.56 * k, RED, GOLD, None, glow=gl)
        if T >= t_g and i == hop:
            ptext(ctx, '?', x, 680, 60, GOLD, outline=7)
    # Große Waage, wiegt schon
    ks = back_out(T, 0.5, 0.9, 2.0)
    if ks > 0.01:
        tilt = math.sin(T * 3.2) * 0.8
        scale(ctx, 540, 1720, max(0.95 * ks, 0.01), tilt,
              [lambda px, py: [gift(ctx, px + (j - 1) * 96, py, 0.6, RED, GOLD) for j in range(3)]],
              [lambda px, py: [gift(ctx, px + (j - 1) * 96, py, 0.6, RED, GOLD) for j in range(3)]], T)
    ctx.restore()
    for tt in (0.0, t_g, t_w):
        if 0 <= T - tt < 0.1:
            rect(ctx, 0, 0, W, H, alpha(WHT, 0.6 * (1 - (T - tt) / 0.1)))
    red_glow(ctx, T, 1.0)
    slam(ctx, T, 0.05, '9 GESCHENKE', 290, 118, WHT, rot=-4)
    slam(ctx, T, nw('einem') - 0.2, '1 GOLDPERLE', 430, 100, GOLD, rot=3)
    if T >= t_g:
        pearl(ctx, 915, 560, 34 * pop(T, t_g) + 0.01, T)
    if T >= t_w:
        slam(ctx, T, t_w, 'NUR 2x WIEGEN!', 960, 112, HOT, rot=-3)
        for i in range(2):
            kk = pop(T, t_w + 0.3 + i * 0.15)
            if kk > 0.01:
                ctx.save()
                ctx.translate(430 + i * 220, 1110)
                ctx.scale(kk, kk)
                pop_box(ctx, 170, 90, WHT, r=45, lw=6, sh=8)
                ptext(ctx, f'{i + 1}x', 0, 0, 56, GREEN, outline=6)
                ctx.restore()


def sc_plaza(ctx, T, t0):
    t_n = nw('neun', 1) - 0.2
    t_a = nw('alle') - 0.1
    z = lerp(1.25, 1.0, ease(T, t0, t0 + 2.0))
    ctx.save()
    ctx.translate(540, 1300)
    ctx.scale(z, z)
    ctx.translate(-540, -1300)
    plaza(ctx, T)
    for i in range(9):
        x = 170 + (i % 5) * 185 + (i // 5) * 92
        y = 1420 + (i // 5) * 140
        k = back_out(T, t_n + i * 0.08, t_n + i * 0.08 + 0.3, 2.2) if T >= t_n else (1.0 if T >= t0 + 1.0 else 0.0)
        if k > 0.01:
            gift(ctx, x, y, 0.85 * k, RED, GOLD, (i + 1) if T >= t_n else None)
    shelly_x(ctx, T, 170, 1830, 1.9, 'open', face=0.4)
    bert_x(ctx, T, 910, 1850, 2.0, -1)
    ctx.restore()
    glitter(ctx, T, 40, 0.8)
    card(ctx, T, t0 + 0.05, [('HEILIGABEND IN', 40, TYPE, P['red']), ('MUSCHELTAL', 76, SLAB, P['ink'])], 540, 330, -2)
    if T >= t_a:
        card(ctx, T, t_a, [('ALLE GLEICH!', 64, SLAB, P['red'])], 540, 560, 2)


def sc_pearl(ctx, T, t0):
    t_s = nw('weihnachtsmann') - 0.4
    t_p = nw('goldperle', 1) - 0.3
    t_w = nw('winziges') - 0.2
    plaza(ctx, T, tree=False)
    rect(ctx, 0, 0, W, H, alpha(hexc('#0B0E24'), 0.35))
    # Schlitten über den Himmel
    if T >= t_s:
        k = ease(T, t_s, t_s + 2.2)
        sx, sy = lerp(-200, 1300, k), 420 - math.sin(k * math.pi) * 160
        for i in range(12):
            d = i * 0.04
            star(ctx, sx - 60 - i * 26, sy + 20 + i * 5, 6 * (1 - i / 12), alpha(GOLD, 1 - i / 12), T * 4 + i)
        ctx.save()
        ctx.translate(sx, sy)
        ctx.rotate(-0.12)
        ctx.move_to(-70, 0)
        ctx.curve_to(-70, 30, 50, 30, 80, 10)
        ctx.line_to(60, -30)
        ctx.line_to(-50, -30)
        ctx.close_path()
        src(ctx, RED)
        ctx.fill()
        line(ctx, -80, 24, 90, 24, 6, GOLD)
        circle(ctx, 0, -50, 22, RED)
        circle(ctx, 0, -62, 14, hexc('#F7C9A4'))
        santa_hat(ctx, 0, -70, 0.5, -0.2)
        for j in range(2):
            ellipse(ctx, 150 + j * 70, -10, 28, 14, hexc('#8A5A3A'))
            line(ctx, 160 + j * 70, -22, 170 + j * 70, -40, 4, hexc('#6E4630'))
        line(ctx, 80, -10, 140, -10, 3, GOLD2)
        ctx.restore()
    for i in range(9):
        x = 170 + (i % 5) * 185 + (i // 5) * 92
        y = 1420 + (i // 5) * 140
        xr = ease(T, t_p, t_p + 0.6) if i == 6 else 0.0
        gift(ctx, x, y, 0.85, RED, GOLD, i + 1, glow=xr, xray=xr, T=T)
    glitter(ctx, T, 40, 0.8)
    card(ctx, T, t0 + 0.05, [('DOCH IN EINEM …', 56, SLAB, P['ink'])], 540, 330, -2)
    if T >= t_p:
        card(ctx, T, t_p, [('… STECKT EINE', 40, TYPE, P['red']), ('ECHTE GOLDPERLE!', 64, SLAB, P['ink'])], 540, 560, 2, bg=GOLD)
    if T >= t_w:
        label(ctx, 'NUR WINZIG SCHWERER!', 540, 1100, 48, WHT, HOT, pop(T, t_w))


def sc_rules(ctx, T, t0):
    t_b = nw('balkenwaage') - 0.3
    t_2 = nw('zweimal', 1) - 0.3
    plaza(ctx, T)
    rect(ctx, 0, 0, W, H, alpha(hexc('#0B0E24'), 0.25))
    for i in range(9):
        gift(ctx, 140 + i * 100, 1500, 0.6, RED, GOLD, i + 1)
    k = back_out(T, t_b, t_b + 0.4, 2.0)
    if k > 0.01:
        scale(ctx, 560, 1830, max(0.62 * k, 0.01), math.sin(T * 2) * 0.2)
    shelly_x(ctx, T, 170, 1900, 1.9, 'smile', {'R': (50, -110)}, 0.4)
    glitter(ctx, T, 40, 0.8)
    card(ctx, T, t0 + 0.05, [('WER SIE FINDET,', 50, SLAB, P['ink']), ('DARF SIE BEHALTEN!', 34, TYPE, GREEN)], 540, 330, -2)
    if T >= t_b:
        card(ctx, T, t_b, [('DIE BALKENWAAGE', 50, SLAB, P['ink']), ('AUS DER BÄCKEREI', 32, TYPE, P['red'])], 540, 580, 2)
    if T >= t_2:
        label(ctx, 'NUR 2x WIEGEN!', 540, 800, 62, WHT, HOT, pop(T, t_2))


def sc_bert(ctx, T, t0):
    t_v = nw('vier') - 0.3
    t_x = nw('versuche') - 0.1
    plaza(ctx, T, tree=False)
    rect(ctx, 0, 0, W, H, alpha(hexc('#0B0E24'), 0.35))
    rounds = [(1, 2), (3, 4), (5, 6), (7, 8)]
    t_r0 = t0 + 0.6
    dt = max(0.6, (t_v - t_r0) / 4)
    i = min(3, max(0, int((T - t_r0) / dt)))
    a, b = rounds[i]
    ctx_[0] = ctx
    tilt = 0.9 * ease(T, t_r0 + i * dt + dt * 0.4, t_r0 + i * dt + dt * 0.8) if i == 3 else 0.0
    scale(ctx, 540, 1650, 0.95, tilt, [lambda px, py, a=a: gift(ctx, px, py, 0.62, RED, GOLD, a)],
          [lambda px, py, b=b: gift(ctx, px, py, 0.62, RED, GOLD, b)])
    bert_x(ctx, T, 930, 1900, 1.8, -1, (20, -150))
    if UI_ON[0]:
        for j in range(4):
            on = T >= t_r0 + j * dt
            cx = 300 + j * 160
            circle(ctx, cx, 900, 56, HOT if on else alpha(WHT, 0.3))
            ctx.new_sub_path()
            ctx.arc(cx, 900, 56, 0, 6.28)
            ctx.set_line_width(6)
            src(ctx, INK)
            ctx.stroke()
            ptext(ctx, str(j + 1), cx, 900, 60, WHT, outline=6)
    glitter(ctx, T, 30, 0.6)
    card(ctx, T, t0 + 0.05, [('MUSCHELBERTS PLAN:', 44, SLAB, P['ink']), ('IMMER 2 GEGENEINANDER', 30, TYPE, P['red'])], 540, 330, -2)
    if T >= t_x:
        card(ctx, T, t_x, [('BIS ZU 4 VERSUCHE!', 60, SLAB, P['red'])], 540, 580, 2)


def sc_question(ctx, T, t0):
    plaza(ctx, T)
    for i in range(9):
        x = 170 + (i % 5) * 185 + (i // 5) * 92
        y = 1420 + (i // 5) * 140
        gift(ctx, x, y, 0.85, RED, GOLD, i + 1)
    shelly_x(ctx, T, 170, 1830, 1.9, 'think', {'R': (8, -112)}, 0.4)
    bert_x(ctx, T, 910, 1850, 2.0, -1)
    glitter(ctx, T, 40, 0.8)
    card(ctx, T, t0 + 0.05, [('GOLDPERLE MIT NUR', 44, SLAB, P['ink']), ('2 WIEGUNGEN?', 76, SLAB, P['red'])], 540, 330, -2)
    t_k = nw('schreibt') - 0.1
    if T >= t_k:
        card(ctx, T, t_k, [('IN DIE KOMMENTARE!', 44, SLAB, P['red'])], 540, 580, 2)
    if T >= GAP_AT:
        hourglass(ctx, 900, 800, clamp((T - GAP_AT) / GAP), pop(T, GAP_AT))


def table(ctx, T):
    vgrad(ctx, 0, 0, W, H, [(0, hexc('#1E1A3A')), (1, hexc('#3B2E73'))])
    r = random.Random(5)
    for i in range(40):
        circle(ctx, r.uniform(0, W), r.uniform(0, H * 0.6), r.uniform(1.5, 3.5), alpha(C['white'], 0.4 + 0.4 * math.sin(T * 2 + i)))
    lights(ctx, [(x, 140 + math.sin(x * 0.01) * 30 + 40) for x in range(-20, W + 60, 70)], T, 9)
    vgrad(ctx, 0, 1500, W, 420, [(0, hexc('#8A5A3A')), (1, hexc('#6E4630'))])
    rect(ctx, 0, 1500, W, 18, hexc('#A9744A'))
    glitter(ctx, T, 30, 0.6)


def sc_groups(ctx, T, t0):
    table(ctx, T)
    t_g = nw('gruppen') - 0.2
    cols = [GRP[i // 3] for i in range(9)] if T >= t_g else None
    for i in range(9):
        g = i // 3
        k = ease(T, t_g, t_g + 0.8)
        x0 = 140 + i * 100
        x1 = 190 + g * 350 + (i % 3) * 105 - 105 + 60
        y0, y1 = 1490, 1490
        gift(ctx, lerp(x0, x1, k), lerp(y0, y1, k) - math.sin(k * math.pi) * 120, 0.8 if k >= 1 else 0.62, cols[i] if cols else RED, GOLD, i + 1)
    if T >= t_g + 0.8:
        for g in range(3):
            label(ctx, f'GRUPPE {g + 1}', 190 + g * 350 + 60, 1640, 38, WHT, GRP[g], pop(T, t_g + 0.8 + g * 0.15))
    card(ctx, T, t0 + 0.05, [('DIE LÖSUNG', 84, SLAB, P['ink'])], 540, 330, -2)
    if T >= t_g:
        card(ctx, T, t_g, [('3 GRUPPEN', 70, SLAB, P['ink']), ('MIT JE 3 GESCHENKEN', 32, TYPE, GREEN)], 540, 600, 2)


def counter2(ctx, T, used):
    if not UI_ON[0]:
        return
    ctx.save()
    ctx.translate(540, 1780)
    pop_box(ctx, 520, 120, WHT, r=60, lw=6, sh=8)
    ptext(ctx, 'WIEGUNG', -110, 0, 44, INK)
    for i in range(2):
        on = i < used
        circle(ctx, 90 + i * 100, 0, 38, GREEN if on else alpha(INK, 0.15))
        ptext(ctx, str(i + 1), 90 + i * 100, 0, 44, WHT if on else alpha(INK, 0.4), outline=5 if on else 0)
    ctx.restore()


def sc_w1(ctx, T, t0):
    table(ctx, T)
    ctx_[0] = ctx
    t_l = nw('links') - 0.2
    t_r = nw('rechts') - 0.2
    t_s = nw('senkt') - 0.2
    t_g = nw('bleibt') - 0.2
    on_l = T >= t_l
    on_r = T >= t_r
    tilt = 0.0
    if t_s <= T < t_g:
        tilt = 0.9 * ease(T, t_s, t_s + 0.5) * (1 - ease(T, t_g - 0.5, t_g))
    left = [lambda px, py: [gift(ctx, px + (j - 1) * 92, py, 0.6, GRP[0], GOLD, j + 1) for j in range(3)]] if on_l else []
    right = [lambda px, py: [gift(ctx, px + (j - 1) * 92, py, 0.6, GRP[1], GOLD, j + 4) for j in range(3)]] if on_r else []
    scale(ctx, 540, 1430, 1.15, tilt, left, right, T)
    for j in range(3):
        hl = ease(T, t_g + 0.3, t_g + 0.8)
        gift(ctx, 420 + j * 120, 1700, 0.55, GRP[2], GOLD, j + 7, glow=hl)
    card(ctx, T, t0 + 0.05, [('1. WIEGUNG', 70, SLAB, P['ink']), ('GRUPPE 1 GEGEN GRUPPE 2', 30, TYPE, P['red'])], 540, 330, -2)
    if t_s <= T < t_g:
        label(ctx, 'SENKT SICH? DORT IST SIE!', 540, 560, 44, WHT, HOT, pop(T, t_s))
    if T >= t_g:
        card(ctx, T, t_g, [('BLEIBT GERADE?', 56, SLAB, P['ink']), ('PERLE IN GRUPPE 3!', 34, TYPE, hexc('#2F7FD6'))], 540, 580, 2)
    counter2(ctx, T, 1 if T >= t_l else 0)


def sc_w2(ctx, T, t0):
    table(ctx, T)
    ctx_[0] = ctx
    t_l = nw('links', 1) - 0.2
    t_r = nw('rechts', 1) - 0.2
    t_h = nw('schwerere') - 0.3
    t_g = nw('bleibt', 1) - 0.2
    tilt = 1.0 * ease(T, t_h, t_h + 0.6)
    left = [lambda px, py: gift(ctx, px, py, 0.75, GRP[2], GOLD, 7)] if T >= t_l else []
    right = [lambda px, py: gift(ctx, px, py, 0.75, GRP[2], GOLD, 8)] if T >= t_r else []
    scale(ctx, 540, 1430, 1.15, tilt, left, right, T)
    gift(ctx, 900, 1700, 0.6, GRP[2], GOLD, 9)
    if T < t_l:
        for j in range(2):
            gift(ctx, 300 + j * 150, 1700, 0.6, GRP[2], GOLD, 7 + j)
    card(ctx, T, t0 + 0.05, [('NUR NOCH 3 ÜBRIG', 56, SLAB, P['ink'])], 540, 330, -2)
    if T >= nw('zweite') - 0.2:
        card(ctx, T, nw('zweite') - 0.2, [('2. WIEGUNG', 70, SLAB, P['ink']), ('7 GEGEN 8', 32, TYPE, P['red'])], 540, 560, 2)
    if T >= t_h:
        label(ctx, 'SCHWERER = PERLE!', 300, 820, 46, WHT, GREEN, pop(T, t_h + 0.3))
    if T >= t_g:
        label(ctx, 'GERADE? DANN NR. 9!', 700, 1000, 40, WHT, hexc('#2F7FD6'), pop(T, t_g))
    counter2(ctx, T, 2 if T >= t_l else 1)


def sc_reveal(ctx, T, t0):
    rays(ctx, T, 540, 1000, hexc('#B3262F'), hexc('#8E1B22'))
    glitter(ctx, T, 70)
    lid = ease(T, t0 + 0.2, t0 + 0.8)
    gift(ctx, 540, 1500, 2.0, GRP[2], GOLD, None, glow=lid, lid=lid, T=T)
    py = lerp(1350, 900, ease(T, t0 + 0.5, t0 + 1.4))
    if T >= t0 + 0.5:
        pearl(ctx, 540, py, 90, T)
    confettie(ctx, T, t0 + 0.8)
    slam(ctx, T, t0 + 0.3, 'GOLDPERLE', 330, 130, GOLD, rot=-4)
    slam(ctx, T, t0 + 0.6, 'GEFUNDEN!', 480, 110, WHT, rot=3)
    counter2(ctx, T, 2)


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


def sc_outro(ctx, T, t0):
    plaza(ctx, T)
    shelly_x(ctx, T, 170, 1830, 1.9, 'open', {'R': (40, -150 + math.sin(T * 8) * 10)}, 0.4)
    bert_x(ctx, T, 910, 1850, 2.0, -1, (20, -150 + math.sin(T * 8) * 10))
    glitter(ctx, T, 40, 0.8)
    card(ctx, T, TW('wohnst') - 0.6, [('WOHNST DU SCHON IN', 34, TYPE, P['red']), ('MUSCHELTAL?', 84, SLAB, P['ink'])], 540, 330, -2)
    tf = TW('folge') - 0.05
    tap = TW('namen') + 0.4
    if UI_ON[0] and T >= tf:
        k = back_out(T, tf, tf + 0.3, 2.0)
        ctx.save()
        ctx.translate(540, 700)
        ctx.scale(sc_(k), sc_(k))
        on = T >= tap
        pop_box(ctx, 400, 120, GREEN if on else HOT, r=60)
        ptext(ctx, 'GEFOLGT ✓' if False else ('GEFOLGT' if on else 'FOLGEN'), 0, 0, 58, WHT, outline=8)
        ctx.restore()
    hut(ctx, T, TW('hütte') - 0.2, 780, 1100)


SC = [
    ('hook', 0.0, sc_hook),
    ('plaza', nw('es') - 0.1, sc_plaza),
    ('pearl', nw('doch') - 0.1, sc_pearl),
    ('rules', nw('wer') - 0.1, sc_rules),
    ('bert', nw('muschelbert') - 0.1, sc_bert),
    ('question', nw('wie') - 0.1, sc_question),
    ('groups', TW('hier') - 0.1, sc_groups),
    ('w1', TW('erste') - 0.1, sc_w1),
    ('w2', TW('jetzt') - 0.1, sc_w2),
    ('reveal', TW('und', 0, after=nw('dritte')) - 0.1, sc_reveal),
    ('you', TW('wärst') - 0.1, sc_you),
    ('outro', TW('und', 0, after=nw('kommentare', 1)) - 0.1, sc_outro),
]


def frame(ctx, T):
    ctx_[0] = ctx
    cur = SC[0]
    for s_ in SC:
        if T >= s_[1]:
            cur = s_
    cur[2](ctx, T, cur[1])
    for s_ in SC[1:]:
        if 0 <= T - s_[1] < 0.08:
            rect(ctx, 0, 0, W, H, alpha(C['white'], 0.3 * (1 - (T - s_[1]) / 0.08)))
    t_sol = TW('hier') - 0.1
    if T < t_sol:
        badge(ctx, T, 'RÄTSEL', P['red'], -1.0)
    elif T < SC[-2][1]:
        badge(ctx, T, 'LÖSUNG', hexc('#2F8A4A'), t_sol)
