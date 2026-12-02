"""Der Lebkuchen-Trick – Weihnachts-Rätsel in Muscheltal (2 Mütter, 2 Töchter, 3 Lebkuchen)."""
from popbase import *
import math, random
import cairo
from draw import *
from chars import shelly
from figs import man
import nature
from xmas import (RED, GREEN, GOLD, GOLD2, star, santa_hat, shelly_x, bert_x, glitter, lights, xmas_tree, plaza,
                  confettie, hut)

BROWN, BROWN2, ICING = hexc('#B5652E'), hexc('#7E3F18'), hexc('#FFF8EE')
MOM_C, DAU_C = hexc('#E8467C'), hexc('#2F7FD6')


# ---------------------------------------------------------------- Lebkuchenherz
def heart_path(ctx, s):
    ctx.move_to(0, 60 * s)
    ctx.curve_to(-30 * s, 30 * s, -86 * s, 6 * s, -86 * s, -30 * s)
    ctx.curve_to(-86 * s, -66 * s, -40 * s, -84 * s, 0, -46 * s)
    ctx.curve_to(40 * s, -84 * s, 86 * s, -66 * s, 86 * s, -30 * s)
    ctx.curve_to(86 * s, 6 * s, 30 * s, 30 * s, 0, 60 * s)
    ctx.close_path()


def heart(ctx, x, y, s=1.0, rot=0.0, glow=0.0, ribbon=True, T=0.0, name=None):
    """Lebkuchenherz, Mitte (x, y)."""
    if s <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    if glow > 0:
        g = cairo.RadialGradient(0, 0, 10, 0, 0, 190 * s)
        g.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.7 * glow)
        g.add_color_stop_rgba(1, 1, 0.85, 0.4, 0)
        ctx.arc(0, 0, 190 * s, 0, 2 * math.pi)
        ctx.set_source(g)
        ctx.fill()
    if ribbon:
        ctx.move_to(-22 * s, -58 * s)
        ctx.curve_to(-30 * s, -130 * s, 30 * s, -130 * s, 22 * s, -58 * s)
        ctx.set_line_width(7 * s)
        src(ctx, RED)
        ctx.stroke()
    ctx.save()
    ctx.translate(5 * s, 8 * s)
    heart_path(ctx, s)
    src(ctx, alpha(INK, 0.35))
    ctx.fill()
    ctx.restore()
    heart_path(ctx, s)
    g = cairo.LinearGradient(-60 * s, -70 * s, 50 * s, 60 * s)
    g.add_color_stop_rgb(0, 0.82, 0.48, 0.24)
    g.add_color_stop_rgb(1, 0.55, 0.27, 0.10)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(5 * s)
    src(ctx, BROWN2)
    ctx.stroke()
    # Mandeln / Krümel
    r = random.Random(7)
    for i in range(7):
        a = r.uniform(0, 6.28)
        d = r.uniform(20, 50) * s
        ellipse(ctx, math.cos(a) * d, math.sin(a) * d * 0.7 - 10 * s, 2.5 * s, 1.6 * s, alpha(hexc('#5A2A0E'), 0.5))
    # Zuckerguss-Rand (Wellen)
    ctx.save()
    ctx.scale(0.8, 0.8)
    heart_path(ctx, s)
    ctx.restore()
    ctx.set_dash([10 * s, 7 * s])
    ctx.set_line_width(6 * s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    src(ctx, ICING)
    ctx.stroke()
    ctx.set_dash([])
    # Zuckerguss-Muschel + Punkte
    ctx.save()
    ctx.translate(0, -8 * s)
    ctx.move_to(0, 18 * s)
    for j in range(8):
        a = math.radians(200 + j * 140 / 7)
        ctx.line_to(math.cos(a) * 28 * s, math.sin(a) * 28 * s + 6 * s)
    ctx.close_path()
    src(ctx, ICING)
    ctx.fill()
    for j in range(1, 7):
        a = math.radians(200 + j * 140 / 7)
        line(ctx, 0, 16 * s, math.cos(a) * 22 * s, math.sin(a) * 22 * s + 6 * s, 2 * s, alpha(hexc('#E8B98A'), 0.9))
    ctx.restore()
    for dx in (-44, 44):
        circle(ctx, dx * s, -28 * s, 6 * s, RED)
        circle(ctx, dx * s - 2 * s, -30 * s, 2 * s, alpha(WHT, 0.7))
    circle(ctx, 0, 38 * s, 5 * s, GREEN)
    # Glanz
    ctx.save()
    ctx.translate(-48 * s, -46 * s)
    ctx.rotate(-0.6)
    ellipse(ctx, 0, 0, 16 * s, 6 * s, alpha(WHT, 0.25))
    ctx.restore()
    if name:
        ptext(ctx, name, 0, 32 * s, 20 * s, ICING)
    ctx.restore()


def gingerman(ctx, x, y, s, col=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    c = col or BROWN
    circle(ctx, 0, -40, 16, c)
    fill_rrect(ctx, -14, -28, 28, 34, 10, c)
    line(ctx, -12, -20, -28, -6, 11, c)
    line(ctx, 12, -20, 28, -6, 11, c)
    line(ctx, -8, 2, -14, 24, 12, c)
    line(ctx, 8, 2, 14, 24, 12, c)
    circle(ctx, -5, -43, 2.2, ICING)
    circle(ctx, 5, -43, 2.2, ICING)
    for yy in (-20, -10, 0):
        circle(ctx, 0, yy, 2.4, ICING)
    ctx.restore()


def cookie_star(ctx, x, y, s):
    star(ctx, x, y, 14 * s, hexc('#E3A35A'))
    star(ctx, x, y, 8 * s, alpha(ICING, 0.9))


# ---------------------------------------------------------------- Figuren
PAL = {
    'oma': dict(hair='#D9D9E0', hair2='#9C9CA8', pink='#8E5BB5', pink2='#6E3F95'),
    'laura': dict(hair='#7A3E1E', hair2='#4E2410', pink='#2F9E68', pink2='#1E7A4C'),
    'mia': dict(hair='#F0C35A', hair2='#C99A2E', pink='#E0313D', pink2='#B3262F'),
}
SCALE = {'oma': 1.85, 'laura': 1.95, 'mia': 1.45}


def person(ctx, T, who, x, y, s=None, expr='smile', arms=None, face=0.3, mirror=False):
    s = s or SCALE[who]
    pal = PAL[who]
    old = {k: C[k] for k in pal}
    for k, v in pal.items():
        C[k] = hexc(v)
    try:
        shelly(ctx, x, y, s, shell=False, long_hair=(who != 'oma'), expr=expr,
               blink=blink(T, {'oma': 0.3, 'laura': 0.9, 'mia': 1.7}[who]), arms=arms, face=face, mirror=mirror)
    finally:
        C.update(old)
    sg = -1 if mirror else 1
    fx = face * 7
    hx = x + sg * fx * 0.3 * s
    if who == 'oma':
        # Dutt + Brille
        circle(ctx, hx - sg * 4 * s, y - 172 * s, 15 * s, hexc(pal['hair']))
        circle(ctx, hx - sg * 8 * s, y - 176 * s, 5 * s, alpha(WHT, 0.4))
        ex = x + sg * (fx * 0.3 + fx) * s
        ey = y - 134 * s
        for side in (-1, 1):
            ctx.new_sub_path()
            ctx.arc(ex + side * 10.5 * s, ey, 8.5 * s, 0, 2 * math.pi)
            ctx.set_line_width(2.2 * s)
            src(ctx, hexc('#5A3A22'))
            ctx.stroke()
        line(ctx, ex - 2 * s, ey - 1 * s, ex + 2 * s, ey - 1 * s, 2 * s, hexc('#5A3A22'))
        # Schal
        fill_rrect(ctx, x - 22 * s, y - 112 * s, 44 * s, 12 * s, 6 * s, hexc('#E0313D'))
    elif who == 'mia':
        santa_hat(ctx, hx + sg * fx * 0.7 * s, y - 160 * s, s * 0.95, -0.15 * sg)
    else:
        # Mütze (Strick)
        ctx.save()
        ctx.translate(hx, y - 158 * s)
        ctx.scale(s, s)
        ctx.move_to(-31, 6)
        ctx.curve_to(-30, -30, 30, -30, 31, 6)
        ctx.close_path()
        src(ctx, hexc('#F2C14E'))
        ctx.fill()
        fill_rrect(ctx, -33, 0, 66, 12, 6, hexc('#E0A030'))
        circle(ctx, 0, -26, 9, WHT)
        ctx.restore()


def silhouette(ctx, T, who, x, y, col, s=None, face=0.3, mirror=False, arms=None):
    ctx.push_group()
    person(ctx, T, who, x, y, s, face=face, mirror=mirror, arms=arms)
    pat = ctx.pop_group()
    src(ctx, col)
    ctx.mask(pat)


def portrait(ctx, T, who, x, y, R, ring, k=1.0, expr='smile'):
    if k <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    circle(ctx, 6, 10, R + 8, INK)
    circle(ctx, 0, 0, R + 8, INK)
    circle(ctx, 0, 0, R, hexc('#FFF1DC'))
    ctx.save()
    ctx.arc(0, 0, R, 0, 2 * math.pi)
    ctx.clip()
    s = R / 52.0 * (0.95 if who != 'mia' else 1.0)
    person(ctx, T, who, 0, 150 * s - 5, s, expr=expr, face=0.15)
    ctx.restore()
    ctx.new_sub_path()
    ctx.arc(0, 0, R + 3, 0, 2 * math.pi)
    ctx.set_line_width(10)
    src(ctx, ring)
    ctx.stroke()
    ctx.restore()


def baker_shelly(ctx, T, x, y, s, expr='smile', arms=None, face=0.3):
    shelly_x(ctx, T, x, y, s, expr, arms, face)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    poly(ctx, [(-18, -92), (18, -92), (26, -40), (-26, -40)], alpha(WHT, 0.95))
    circle(ctx, 0, -66, 6, RED)
    ctx.restore()


# ---------------------------------------------------------------- Weihnachtsbäckerei innen
COUNTER_Y = 1240
_BK = {}


def _bakery_static():
    if 'bk' in _BK:
        return _BK['bk']
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    r = random.Random(5)
    # Putzwand oben, Ziegel unten
    vgrad(c, 0, 0, W, COUNTER_Y, [(0, hexc('#F3DDB8')), (1, hexc('#E6C38F'))])
    for k in range(260):
        x, y = r.uniform(0, W), r.uniform(0, COUNTER_Y)
        circle(c, x, y, r.uniform(1, 3), alpha(hexc('#C9A06A'), 0.25))
    for j in range(860, COUNTER_Y, 46):
        for i in range(-1, 12):
            off = 48 if (j // 46) % 2 else 0
            sh = r.uniform(-0.06, 0.06)
            fill_rrect(c, i * 96 + off + 3, j + 3, 90, 40, 5, mixc(hexc('#B8643A'), hexc('#8E4524'), 0.4 + sh))
            rect(c, i * 96 + off + 8, j + 6, 70, 5, alpha(WHT, 0.12))
    # Holzbalken
    for bx in (0, W - 40):
        vgrad(c, bx, 0, 40, COUNTER_Y, [(0, hexc('#6E4630')), (1, hexc('#5A3A22'))])
    rect(c, 0, 120, W, 36, hexc('#6E4630'))
    rect(c, 0, 150, W, 6, alpha(INK, 0.3))
    # Regale
    for yy in (560, 760):
        rect(c, 470, yy, 540, 22, hexc('#8A5A3A'))
        rect(c, 470, yy + 22, 540, 8, alpha(INK, 0.3))
        for bx in (490, 990):
            poly(c, [(bx - 6, yy + 22), (bx + 6, yy + 22), (bx, yy + 60)], hexc('#6E4630'))
    # Gläser mit Plätzchen (fast leer)
    for i, (gx, fill) in enumerate(((540, 0.15), (660, 0.0), (900, 0.25))):
        fill_rrect(c, gx - 46, 440, 92, 120, 16, alpha(hexc('#DFF4FF'), 0.45))
        rect(c, gx - 40, 560 - 110 * fill, 80, 110 * fill - 6, alpha(hexc('#D99A55'), 0.8))
        fill_rrect(c, gx - 50, 426, 100, 22, 8, hexc('#E0313D'))
        rrect(c, gx - 46, 440, 92, 120, 16)
        c.set_line_width(3)
        src(c, alpha(WHT, 0.6))
        c.stroke()
    # Krümel auf leeren Regalen
    for k in range(40):
        circle(c, r.uniform(480, 1000), r.choice((556, 756)) - r.uniform(0, 4), r.uniform(2, 4), alpha(hexc('#B5652E'), 0.7))
    # Theke
    rect(c, 0, COUNTER_Y - 150, W, 34, hexc('#7A4E2E'))
    rect(c, 0, COUNTER_Y - 150, W, 8, alpha(WHT, 0.2))
    vgrad(c, 0, COUNTER_Y - 116, W, 560, [(0, hexc('#C98B5A')), (1, hexc('#9A6238'))])
    for i in range(0, W, 120):
        fill_rrect(c, i + 14, COUNTER_Y - 90, 92, 380, 10, alpha(hexc('#7A4E2E'), 0.35))
        rrect(c, i + 14, COUNTER_Y - 90, 92, 380, 10)
        c.set_line_width(3)
        src(c, alpha(hexc('#5A3A22'), 0.5))
        c.stroke()
    vgrad(c, 0, COUNTER_Y + 444, W, H - COUNTER_Y - 444, [(0, hexc('#8E8478')), (1, hexc('#6E655A'))])
    _BK['bk'] = s
    return s


def oven(ctx, T):
    fill_rrect(ctx, 50, 380, 360, 420, 160, hexc('#B8542A'))
    fill_rrect(ctx, 66, 396, 328, 400, 150, hexc('#C9643A'))
    for i in range(6):
        for j in range(5):
            rect(ctx, 76 + i * 52 + (j % 2) * 20, 420 + j * 70, 46, 30, alpha(hexc('#A8441F'), 0.5))
    fill_rrect(ctx, 150, 580, 160, 150, 75, hexc('#2A1B12'))
    for i in range(5):
        fl = 0.8 + 0.2 * math.sin(T * 12 + i)
        poly(ctx, [(180 + i * 25, 720), (192 + i * 25, 720 - 70 * fl), (204 + i * 25, 720)],
             hexc('#FF9A3A') if i % 2 else hexc('#FFD23F'))
    g = cairo.RadialGradient(230, 670, 20, 230, 670, 260)
    g.add_color_stop_rgba(0, 1, 0.7, 0.3, 0.35 + 0.08 * math.sin(T * 8))
    g.add_color_stop_rgba(1, 1, 0.7, 0.3, 0)
    ctx.arc(230, 670, 260, 0, 6.28)
    ctx.set_source(g)
    ctx.fill()
    # Backblech mit Lebkuchenmännern auf dem Ofen
    rect(ctx, 90, 362, 280, 12, hexc('#9AA0A8'))
    for i in range(4):
        gingerman(ctx, 125 + i * 70, 350, 0.75)


def sign(ctx, T):
    fill_rrect(ctx, 480, 230, 520, 150, 24, hexc('#7A4E2E'))
    fill_rrect(ctx, 494, 244, 492, 122, 18, hexc('#FFF4E6'))
    text(ctx, 'BÄCKEREI', 740, 296, 62, hexc('#7A4E2E'), font=HF)
    text(ctx, 'MUSCHELTAL', 740, 344, 32, RED, font=HF)
    line(ctx, 560, 156, 560, 230, 4, INK)
    line(ctx, 920, 156, 920, 230, 4, INK)
    # Tannenzweige auf dem Schild
    for i in range(14):
        a = i / 13
        ellipse(ctx, 486 + a * 508, 232 + math.sin(a * math.pi) * -10, 34, 12, hexc('#1E7A43') if i % 2 else hexc('#2F8F58'))
    for i in range(5):
        circle(ctx, 530 + i * 105, 238, 10, [RED, GOLD][i % 2])


def garland(ctx, T, y=150):
    pts = [(x, y + 10 + math.sin(x * 0.012) * 30) for x in range(-20, W + 60, 60)]
    for i in range(0, W + 80, 50):
        ellipse(ctx, i, y + math.sin(i * 0.012) * 30, 40, 15, hexc('#1E7A43') if (i // 50) % 2 else hexc('#2F8F58'))
    nature.lights_line(ctx, pts, T, 9)


def xmas_bakery(ctx, T, hearts=3, glow=0.0, shelly_on=True, shelly_expr='smile', dim=0.0, tray=True):
    ctx.set_source_surface(_bakery_static(), 0, 0)
    ctx.paint()
    oven(ctx, T)
    sign(ctx, T)
    nature.window_night(ctx, T, 1040, 420, 0, 0) if False else None
    # Regale: nur noch Reste
    gingerman(ctx, 520, 548, 0.9)
    cookie_star(ctx, 960, 540, 1.1)
    for i in range(3):
        heart(ctx, 560 + i * 170, 700, 0.42, 0.1 * (i - 1), ribbon=True) if False else None
    ctx.save()
    ctx.translate(800, 742)
    ctx.rotate(-0.2)
    fill_rrect(ctx, -110, -26, 220, 52, 10, RED)
    text(ctx, 'AUSVERKAUFT', 0, 2, 28, WHT, font=HF)
    ctx.restore()
    garland(ctx, T)
    nature.wreath(ctx, 920, 1000, 70, T)
    if shelly_on:
        baker_shelly(ctx, T, 830, COUNTER_Y - 100, 2.1, shelly_expr, {'R': (50, -100)}, -0.3)
    # Kerzen auf der Theke
    nature.candle(ctx, 80, COUNTER_Y - 150, 90, T)
    nature.candle(ctx, 1010, COUNTER_Y - 150, 70, T + 1)
    if tray:
        ellipse(ctx, 420, COUNTER_Y - 150, 300, 38, hexc('#9AA0A8'))
        ellipse(ctx, 420, COUNTER_Y - 156, 290, 32, hexc('#C9CED4'))
        for i in range(hearts):
            heart(ctx, 230 + i * 190, COUNTER_Y - 230, 1.0, (i - 1) * 0.08, glow=glow, T=T)
    if dim > 0:
        rect(ctx, 0, 0, W, H, alpha(hexc('#1A0E06'), dim))


# ---------------------------------------------------------------- Szenen
def sc_hook(ctx, T, t0):
    t_t = nw('töchter') - 0.2
    t_l = nw('lebkuchen') - 0.25
    t_g = nw('trotzdem') - 0.1
    rays(ctx, T, 540, 1050, hexc('#8E1B22'), hexc('#B3262F'))
    glitter(ctx, T, 50)
    z = 1.0 + 0.6 * math.exp(-T * 6)
    sh = 0.0
    for tt in (0.0, t_l, t_g):
        if 0 <= T - tt < 0.3:
            sh = max(sh, 1 - (T - tt) / 0.3)
    ctx.save()
    ctx.translate(540 + math.sin(T * 80) * 20 * sh, 1100 + math.cos(T * 70) * 14 * sh)
    ctx.scale(z, z)
    ctx.translate(-540, -1100)
    # 4 Rätsel-Silhouetten (2 Mütter, 2 Töchter)
    for i, (who, t_in, lab) in enumerate((('laura', 0.1, 'MUTTER'), ('laura', 0.25, 'MUTTER'),
                                          ('mia', t_t, 'TOCHTER'), ('mia', t_t + 0.15, 'TOCHTER'))):
        k = back_out(T, t_in, t_in + 0.3, 2.4)
        if k <= 0.01:
            continue
        x = 165 + i * 250
        ctx.save()
        ctx.translate(x, 1820)
        ctx.scale(k, k)
        silhouette(ctx, T, who, 0, 0, hexc('#2A0E12'), s=SCALE[who] * 1.3, face=0.2, mirror=i % 2 == 1)
        ptext(ctx, '?', 0, -150 * SCALE[who] * 1.3, 90, GOLD, outline=9)
        ctx.restore()
        if UI_ON[0]:
            ctx.save()
            ctx.translate(x, 1560 if who == 'laura' else 1640)
            ctx.scale(k, k)
            col = MOM_C if lab == 'MUTTER' else DAU_C
            pop_box(ctx, ptw(ctx, lab, 42) + 40, 70, col, r=35, lw=5, sh=7)
            ptext(ctx, lab, 0, 0, 42, WHT, outline=6)
            ctx.restore()
    # 3 Lebkuchen
    for i in range(3):
        k = back_out(T, t_l + i * 0.12, t_l + i * 0.12 + 0.3, 2.4)
        if k > 0.01:
            heart(ctx, 240 + i * 300, 1080 + (40 if i == 1 else 0), 1.25 * k, (i - 1) * 0.15,
                  glow=0.6 + 0.4 * math.sin(T * 6 + i), T=T)
            num_badge(ctx, i + 1, 240 + i * 300 + 90, 980 + (40 if i == 1 else 0), k)
    ctx.restore()
    for tt in (0.0, t_l, t_g):
        if 0 <= T - tt < 0.1:
            rect(ctx, 0, 0, W, H, alpha(WHT, 0.6 * (1 - (T - tt) / 0.1)))
    red_glow(ctx, T, 1.0)
    slam(ctx, T, 0.05, '2 MÜTTER', 300, 116, WHT, rot=-4)
    slam(ctx, T, t_t, '2 TÖCHTER', 440, 106, hexc('#9FD4FF'), rot=3)
    if T >= t_l:
        slam(ctx, T, t_l, 'NUR 3 LEBKUCHEN!', 600, 92, GOLD, rot=-3)
    if T >= t_g:
        label(ctx, 'JEDE BEKOMMT EINEN GANZEN?!', 540, 1330, 50, WHT, HOT, pop(T, t_g))


def sc_intro(ctx, T, t0):
    t_b = nw('bäckerei') - 0.2
    t_bk = nw('backt') - 0.1
    t_3 = nw('genau') - 0.1
    if T < t_b:
        z = lerp(1.25, 1.0, ease(T, t0, t0 + 2.0))
        ctx.save()
        ctx.translate(540, 1300)
        ctx.scale(z, z)
        ctx.translate(-540, -1300)
        plaza(ctx, T)
        ctx.restore()
        glitter(ctx, T, 40, 0.8)
        card(ctx, T, t0 + 0.05, [('ADVENT IN', 40, TYPE, P['red']), ('MUSCHELTAL', 76, SLAB, P['ink'])], 540, 330, -2)
        return
    if T < t_bk:
        shot(ctx, 'baeckerei2', ease(T, t_b, t_bk + 0.5), 1.0, 1.35, 0.5, 0.5)
        rect(ctx, 0, 0, W, H, alpha(hexc('#0B0E40'), 0.3))
        garland(ctx, T, 40)
        glitter(ctx, T, 50, 0.9)
        card(ctx, T, t_b, [('DIE BÄCKEREI VON', 40, TYPE, P['ink']), ('MUSCHELTAL', 76, SLAB, P['red'])], 540, 330, -2)
        return
    xmas_bakery(ctx, T, 3, glow=ease(T, t_3, t_3 + 0.5) * (0.6 + 0.4 * math.sin(T * 5)))
    glitter(ctx, T, 20, 0.5)
    card(ctx, T, t_bk, [('DIE ALLERLETZTEN', 40, TYPE, P['ink']), ('LEBKUCHENHERZEN', 62, SLAB, BROWN)], 540, 330, -2)
    if T >= t_3:
        for i in range(3):
            num_badge(ctx, i + 1, 230 + i * 190, COUNTER_Y - 350, pop(T, t_3 + i * 0.12))
        label(ctx, 'NUR NOCH 3!', 540, 1480, 70, WHT, HOT, pop(T, t_3 + 0.3))


def door(ctx, T, x, y, w, h, open_=0.0):
    fill_rrect(ctx, x - 16, y - 16, w + 32, h + 16, 14, hexc('#5A3A22'))
    # warmes Gegenlicht draußen (Nacht mit Laterne)
    g = cairo.RadialGradient(x + w / 2, y + h * 0.35, 20, x + w / 2, y + h * 0.35, h)
    g.add_color_stop_rgb(0, 1.0, 0.86, 0.6)
    g.add_color_stop_rgb(1, 0.95, 0.55, 0.3)
    ctx.rectangle(x, y, w, h)
    ctx.set_source(g)
    ctx.fill()


def sc_guests(ctx, T, t0):
    t_j = nw('jede', 0, after=nw('herein')) - 0.1
    xmas_bakery(ctx, T, 3, shelly_on=True, shelly_expr='open', dim=0.15)
    # Milchglas-Tür mit Schatten vorne
    dx, dy, dw, dh = 200, 900, 680, 1020
    k = ease(T, t0, t0 + 0.5)
    ctx.save()
    ctx.translate(0, (1 - k) * 900)
    fill_rrect(ctx, dx - 40, dy - 40, dw + 80, dh + 80, 20, hexc('#5A3A22'))
    fill_rrect(ctx, dx - 24, dy - 24, dw + 48, dh + 48, 14, hexc('#7A4E2E'))
    g = cairo.LinearGradient(0, dy, 0, dy + dh)
    g.add_color_stop_rgb(0, 1.0, 0.9, 0.7)
    g.add_color_stop_rgb(1, 0.98, 0.7, 0.42)
    ctx.rectangle(dx, dy, dw, dh)
    ctx.set_source(g)
    ctx.fill()
    ctx.save()
    ctx.rectangle(dx, dy, dw, dh)
    ctx.clip()
    walk = ease(T, t0 + 0.2, t0 + 1.4)
    shadow = alpha(hexc('#3A1E14'), 0.78)
    silhouette(ctx, T, 'oma', dx + 150 + 60 * walk, dy + dh + 30, shadow, s=2.9, face=0.1)
    silhouette(ctx, T, 'laura', dx + 360 + 40 * walk, dy + dh + 30, shadow, s=3.0, face=0.1)
    silhouette(ctx, T, 'mia', dx + 540 + 20 * walk, dy + dh + 30, shadow, s=2.2, face=0.1)
    # Milchglas
    for i in range(0, dh, 18):
        rect(ctx, dx, dy + i, dw, 8, alpha(WHT, 0.12))
    rect(ctx, dx, dy, dw, dh, alpha(WHT, 0.18))
    ctx.restore()
    line(ctx, dx + dw / 2, dy, dx + dw / 2, dy + dh, 12, hexc('#7A4E2E'))
    line(ctx, dx, dy + dh * 0.42, dx + dw, dy + dh * 0.42, 12, hexc('#7A4E2E'))
    nature.wreath(ctx, dx + dw / 2, dy + 160, 90, T)
    text(ctx, 'OFFEN', dx + dw / 2, dy + dh * 0.42 + 60, 40, RED, font=HF) if False else None
    ctx.restore()
    # Glöckchen
    bx = dx + dw / 2
    sw = math.sin(T * 14) * 0.4 * math.exp(-(T - t0) * 2)
    ctx.save()
    ctx.translate(bx, 760)
    ctx.rotate(sw)
    line(ctx, 0, -40, 0, 0, 4, INK)
    poly(ctx, [(-26, 40), (-18, 4), (18, 4), (26, 40)], GOLD)
    circle(ctx, 0, 0, 16, GOLD)
    circle(ctx, 0, 44, 8, GOLD2)
    ctx.restore()
    card(ctx, T, t0 + 0.05, [('2 MÜTTER MIT', 46, SLAB, MOM_C), ('IHREN TÖCHTERN', 46, SLAB, DAU_C)], 540, 330, -2)
    if T >= t_j:
        card(ctx, T, t_j, [('JEDE WILL EIN', 36, TYPE, P['ink']), ('GANZES HERZ!', 64, SLAB, P['red'])], 540, 560, 2)


def rule_row(ctx, T, t0, s_, y):
    k = pop(T, t0)
    if k <= 0.01 or not UI_ON[0]:
        return
    ctx.save()
    ctx.translate(540, y)
    ctx.scale(k, k)
    w = ptw(ctx, s_, 50) + 170
    pop_box(ctx, w, 96, WHT, r=48, lw=6, sh=8)
    cx = -w / 2 + 56
    circle(ctx, cx, 0, 30, HOT)
    line(ctx, cx - 13, -13, cx + 13, 13, 8, WHT)
    line(ctx, cx - 13, 13, cx + 13, -13, 8, WHT)
    ptext(ctx, s_, 40, 0, 50, INK)
    ctx.restore()


def knife(ctx, x, y, s, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    poly(ctx, [(-10, -16), (150, -6), (170, 0), (-10, 16)], hexc('#DDE3EA'))
    line(ctx, -10, 0, 160, 0, 2, alpha(WHT, 0.8))
    fill_rrect(ctx, -110, -18, 100, 36, 14, hexc('#8A5A3A'))
    ctx.restore()


def sc_rules(ctx, T, t0):
    t_h = nw('halbiert') - 0.3
    t_n = nw('neues') - 0.5
    xmas_bakery(ctx, T, 3, dim=0.35, shelly_expr='think')
    # Messer nähert sich, wird verboten
    k = ease(T, t0, t0 + 0.6)
    knife(ctx, lerp(1200, 560, k), COUNTER_Y - 320, 1.3, -0.5)
    if T >= t0 + 0.6:
        circle(ctx, 560, COUNTER_Y - 290, 120 * pop(T, t0 + 0.6), alpha(HOT, 0.0))
        kk = pop(T, t0 + 0.6)
        if kk > 0.01:
            ctx.save()
            ctx.translate(560, COUNTER_Y - 290)
            ctx.scale(kk, kk)
            ctx.new_sub_path()
            ctx.arc(0, 0, 110, 0, 6.28)
            ctx.set_line_width(22)
            src(ctx, HOT)
            ctx.stroke()
            line(ctx, -78, -78, 78, 78, 22, HOT)
            ctx.restore()
    rule_row(ctx, T, t0 + 0.1, 'NICHT TEILEN', 420)
    rule_row(ctx, T, t_h, 'NICHT HALBIEREN', 560)
    rule_row(ctx, T, t_n, 'KEIN NEUES BACKEN', 700)


def walker(ctx, T, who, x, y, s, ph):
    ctx.push_group()
    pal = PAL[who]
    old = {k: C[k] for k in pal}
    for k, v in pal.items():
        C[k] = hexc(v)
    try:
        shelly(ctx, x, y, s, shell=False, long_hair=(who != 'oma'), walk=T * 7 + ph, arms={'R': (34, -96)}, face=0.6)
    finally:
        C.update(old)
    pat = ctx.pop_group()
    src(ctx, hexc('#120A1E'))
    ctx.mask(pat)
    heart(ctx, x + 40 * s, y - 104 * s, 0.32 * s, 0.2, glow=1.0, ribbon=False, T=T)


def sc_home(ctx, T, t0):
    nature.night_beach(ctx, T, None)
    rect(ctx, 0, 0, W, H, alpha(hexc('#0B0E24'), 0.2))
    p = (T - t0) * 120
    for i, (who, s) in enumerate((('oma', 1.6), ('laura', 1.7), ('mia', 1.25))):
        walker(ctx, T, who, 120 + i * 230 + p, 1640 + i * 25, s, i * 1.7)
    glitter(ctx, T, 40, 0.8)
    card(ctx, T, t0 + 0.05, [('UND TROTZDEM:', 40, TYPE, P['ink']), ('JEDE EIN GANZES!', 62, SLAB, P['red'])], 540, 330, -2)
    t_g = nw('glücklich') - 0.1
    if T >= t_g:
        label(ctx, 'GLÜCKLICH NACH HAUSE', 540, 900, 50, WHT, GREEN, pop(T, t_g))


def chalk(ctx, s_, x, y, size, col=None, k=1.0):
    if k <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    ptext(ctx, s_, 0, 0, size, col or hexc('#F4F1E8'))
    ctx.restore()


def mini_person_icon(ctx, x, y, col, s=1.0):
    circle(ctx, x, y - 34 * s, 16 * s, col)
    fill_rrect(ctx, x - 22 * s, y - 14 * s, 44 * s, 44 * s, 18 * s, col)


def sc_bert(ctx, T, t0):
    t_2 = nw('zwei', 0, after=nw('nach', 0)) - 0.1
    t_p = nw('plus') - 0.1
    t_4 = nw('vier') - 0.15
    t_f = nw('fehlt') - 0.2
    xmas_bakery(ctx, T, 3, dim=0.45, shelly_on=False)
    # Tafel
    bx, by, bw, bh = 90, 720, 900, 520
    fill_rrect(ctx, bx - 22, by - 22, bw + 44, bh + 44, 16, hexc('#8A5A3A'))
    fill_rrect(ctx, bx, by, bw, bh, 8, hexc('#24403A'))
    for i in range(30):
        r = random.Random(i)
        line(ctx, bx + r.uniform(0, bw), by + r.uniform(0, bh), bx + r.uniform(0, bw), by + r.uniform(0, bh), 1, alpha(WHT, 0.04))
    # Personen-Icons
    for i in range(4):
        t_i = (t_2 + i * 0.15) if i < 2 else (t_p + 0.3 + (i - 2) * 0.15)
        k = pop(T, t_i)
        if k > 0.01:
            mini_person_icon(ctx, bx + 120 + i * 130 + (60 if i >= 2 else 0), by + 150, MOM_C if i < 2 else DAU_C, 1.4 * k)
    chalk(ctx, '+', bx + 120 + 1.5 * 130 + 30, by + 150, 70, k=pop(T, t_p))
    chalk(ctx, '= 4', bx + 770, by + 150, 70, GOLD, pop(T, t_4))
    # Herzen-Reihe
    if T >= t_4:
        for i in range(4):
            k = pop(T, t_4 + 0.3 + i * 0.15)
            hx = bx + 120 + i * 130 + (60 if i >= 2 else 0)
            if i < 3:
                heart(ctx, hx, by + 380, 0.55 * k, 0, ribbon=False)
            elif k > 0.01:
                chalk(ctx, '?', hx, by + 380, 110, HOT, k)
    bert_x(ctx, T, 900, 1900, 2.7, -1, (20, -150 + math.sin(T * 6) * 8))
    card(ctx, T, t0 + 0.05, [('MUSCHELBERT', 60, SLAB, P['ink']), ('RECHNET NACH …', 34, TYPE, P['red'])], 540, 330, -2)
    if T >= t_f:
        label(ctx, 'DA FEHLT EINER?!', 470, 1360, 64, WHT, HOT, pop(T, t_f))


def sc_question(ctx, T, t0):
    xmas_bakery(ctx, T, 3, glow=0.4, shelly_expr='think')
    # 4 Rätsel-Silhouetten vorne
    for i, who in enumerate(('laura', 'laura', 'mia', 'mia')):
        silhouette(ctx, T, who, 150 + i * 260, 1900, alpha(hexc('#1A0E12'), 0.92), face=0.2, mirror=i % 2 == 1)
        ptext(ctx, '?', 150 + i * 260, 1900 - 150 * SCALE[who] - 20, 70, GOLD, outline=8)
    glitter(ctx, T, 30, 0.6)
    card(ctx, T, t0 + 0.05, [('WIE IST DAS', 50, SLAB, P['ink']), ('MÖGLICH?', 84, SLAB, P['red'])], 540, 330, -2)
    t_k = nw('schreib') - 0.1
    if T >= t_k:
        card(ctx, T, t_k, [('IN DIE KOMMENTARE!', 44, SLAB, P['red'])], 540, 590, 2)
    if T >= GAP_AT:
        hourglass(ctx, 900, 1000, clamp((T - GAP_AT) / GAP), pop(T, GAP_AT))


def name_tag(ctx, T, t0, s_, x, y, col):
    label(ctx, s_, x, y, 40, WHT, col, pop(T, t0))


def sc_solution(ctx, T, t0):
    t_p = TW('personen') - 0.2
    t_o = TW('oma') - 0.1
    t_la = TW('laura') - 0.1
    t_m = TW('mia') - 0.1
    xmas_bakery(ctx, T, 3, shelly_on=True, dim=0.1)
    for who, x, t_in in (('oma', 220, t_o), ('laura', 540, t_la), ('mia', 860, t_m)):
        k = back_out(T, t_in, t_in + 0.35, 2.2)
        if k > 0.01:
            person(ctx, T, who, x, 1900, SCALE[who] * 1.55 * k, 'open' if T < t_in + 1.0 else 'smile', face=0.2)
    if T >= t_o:
        name_tag(ctx, T, t_o + 0.1, 'OMA LOTTE', 220, 1360, hexc('#8E5BB5'))
    if T >= t_la:
        name_tag(ctx, T, t_la + 0.1, 'LAURA', 540, 1320, hexc('#2F9E68'))
    if T >= t_m:
        name_tag(ctx, T, t_m + 0.1, 'MIA', 860, 1500, RED)
    card(ctx, T, t0 + 0.05, [('DIE LÖSUNG', 84, SLAB, P['ink'])], 540, 330, -2)
    if T >= t_p:
        card(ctx, T, t_p, [('NUR 3', 76, SLAB, P['red']), ('PERSONEN!', 60, SLAB, P['ink'])], 540, 600, 2)


def role_pill(ctx, s_, x, y, col, k):
    if k <= 0.01 or not UI_ON[0]:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    pop_box(ctx, ptw(ctx, s_, 40) + 44, 66, col, r=33, lw=5, sh=7)
    ptext(ctx, s_, 0, 0, 40, WHT, outline=6)
    ctx.restore()


def arrow_down(ctx, x, y0, y1, k):
    if k <= 0.01:
        return
    ye = lerp(y0, y1, k)
    line(ctx, x, y0, x, ye, 16, INK)
    line(ctx, x, y0, x, ye, 8, GOLD)
    poly(ctx, [(x - 26, ye - 20), (x + 26, ye - 20), (x, ye + 14)], INK)
    poly(ctx, [(x - 16, ye - 16), (x + 16, ye - 16), (x, ye + 4)], GOLD)


def sc_tree(ctx, T, t0):
    t_g = TW('gleichzeitig') - 0.2
    t_m = TW('mütter', 0, after=nw('gleichzeitig')) - 0.2
    t_d = TW('töchter', 0, after=nw('gleichzeitig')) - 0.2
    rays(ctx, T, 540, 1150, hexc('#2A6B48'), hexc('#1E5A3A'))
    glitter(ctx, T, 40, 0.6)
    X = 380
    rows = (('oma', 820, 'OMA LOTTE'), ('laura', 1200, 'LAURA'), ('mia', 1580, 'MIA'))
    for j, (who, y, nm) in enumerate(rows):
        k = back_out(T, t0 + j * 0.15, t0 + j * 0.15 + 0.35, 2.2)
        hl_m = (who in ('oma', 'laura')) and t_m <= T < t_d
        hl_d = (who in ('laura', 'mia')) and T >= t_d
        ring = MOM_C if hl_m else (DAU_C if hl_d else WHT)
        if who == 'laura' and t_g <= T < t_m:
            ring = GOLD
        portrait(ctx, T, who, X, y, 130, ring, k * (1.08 if (hl_m or hl_d) else 1.0))
        if k > 0.01:
            label(ctx, nm, X, y + 150, 34, WHT, INK, k)
    arrow_down(ctx, X, 820 + 185, 1200 - 140, ease(T, t0 + 0.5, t0 + 0.9))
    arrow_down(ctx, X, 1200 + 185, 1580 - 140, ease(T, t0 + 0.7, t0 + 1.1))
    # Rollen rechts
    PX = 780
    role_pill(ctx, 'MUTTER', PX, 820, MOM_C, pop(T, t0 + 0.9))
    role_pill(ctx, 'TOCHTER', PX, 1560, DAU_C, pop(T, t0 + 1.1))
    if T >= t0 + 0.2:
        role_pill(ctx, 'MUTTER', PX, 1160, MOM_C, pop(T, t0 + 0.3))
        role_pill(ctx, 'TOCHTER', PX, 1250, DAU_C, pop(T, t0 + 0.5))
    if T >= t_g:
        kk = pop(T, t_g)
        if kk > 0.01 and UI_ON[0]:
            ctx.save()
            ctx.translate(PX, 1205)
            ctx.scale(kk, kk)
            rrect(ctx, -170, -110, 340, 220, 30)
            ctx.set_line_width(10)
            src(ctx, GOLD)
            ctx.stroke()
            ctx.restore()
            label(ctx, 'BEIDES!', PX + 40, 1060, 44, INK, GOLD, kk)
    card(ctx, T, t0 + 0.05, [('LAURA IST', 50, SLAB, P['ink']), ('MUTTER & TOCHTER!', 56, SLAB, P['red'])], 540, 330, -2)
    if T >= t_m:
        k2 = pop(T, t_m)
        if T < t_d:
            label(ctx, '2 MÜTTER: OMA + LAURA', 540, 1790, 46, WHT, MOM_C, k2)
        else:
            label(ctx, '2 TÖCHTER: LAURA + MIA', 540, 1790, 46, WHT, DAU_C, pop(T, t_d))


def sc_solved(ctx, T, t0):
    xmas_bakery(ctx, T, 0, shelly_on=True, shelly_expr='open', dim=0.05)
    for i, (who, x) in enumerate((('oma', 220), ('laura', 540), ('mia', 860))):
        s = SCALE[who] * 1.55
        y = 1880 - abs(math.sin(T * 5 + i)) * 14
        person(ctx, T, who, x, y, s, 'open', {'R': (36, -104)}, face=0.2)
        k = back_out(T, t0 + 0.1 + i * 0.15, t0 + 0.5 + i * 0.15, 2.2)
        sx, sy = 230 + i * 190, COUNTER_Y - 230
        tx, ty = x + 36 * s, y - 104 * s
        kk = ease(T, t0 + 0.1 + i * 0.15, t0 + 0.7 + i * 0.15)
        heart(ctx, lerp(sx, tx, kk), lerp(sy, ty, kk) - math.sin(kk * math.pi) * 200, lerp(1.0, 0.5, kk), 0.2 * kk,
              glow=1.0, T=T)
    confettie(ctx, T, t0 + 0.7)
    slam(ctx, T, t0 + 0.05, '3 PERSONEN', 320, 120, WHT, rot=-4)
    slam(ctx, T, t0 + 0.4, '= 3 LEBKUCHEN!', 470, 100, GOLD, rot=3)
    t_a = TW('geht', 0, after=nw('mia', 1)) - 0.1
    if T >= t_a:
        label(ctx, 'GEHT PERFEKT AUF!', 540, 1100, 60, WHT, GREEN, pop(T, t_a))


def sc_you(ctx, T, t0):
    plaza(ctx, T)
    shelly_x(ctx, T, 170, 1830, 1.9, 'open', {'R': (40, -150 + math.sin(T * 8) * 10)}, 0.4)
    heart(ctx, 300, 1450 + math.sin(T * 3) * 8, 0.6, 0.1, glow=0.6, T=T)
    bert_x(ctx, T, 910, 1850, 2.0, -1, (20, -150))
    glitter(ctx, T, 40, 0.8)
    card(ctx, T, t0 + 0.05, [('WÄRST DU', 54, SLAB, P['ink']), ('DRAUFGEKOMMEN?', 66, SLAB, P['red'])], 540, 330, -2)
    t_k = TW('schreib', 0, after=nw('drauf')) - 0.1
    if T >= t_k:
        card(ctx, T, t_k, [('IN DIE KOMMENTARE!', 44, SLAB, P['red'])], 540, 590, 2)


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
        ptext(ctx, 'GEFOLGT' if on else 'FOLGEN', 0, 0, 58, WHT, outline=8)
        ctx.restore()
    hut(ctx, T, TW('hütte') - 0.2, 780, 1100)


SC = [
    ('hook', 0.0, sc_hook),
    ('intro', nw('es') - 0.1, sc_intro),
    ('guests', nw('da') - 0.1, sc_guests),
    ('rules', nw('keins') - 0.1, sc_rules),
    ('home', nw('und', 0, after=nw('neues')) - 0.1, sc_home),
    ('bert', nw('muschelbert') - 0.1, sc_bert),
    ('question', nw('wie') - 0.1, sc_question),
    ('solution', TW('hier') - 0.1, sc_solution),
    ('tree', TW('laura', 0, after=nw('mia')) - 0.1, sc_tree),
    ('solved', TW('drei', 0, after=nw('mia', 1)) - 0.1, sc_solved),
    ('you', TW('wärst') - 0.1, sc_you),
    ('outro', TW('und', 0, after=nw('kommentare', 1)) - 0.1, sc_outro),
]


def frame(ctx, T):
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
