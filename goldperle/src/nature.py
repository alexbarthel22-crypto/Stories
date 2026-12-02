"""Detaillierte Muscheltal-Kulisse bei Nacht (Weihnachten): Hütten, Meer, Strand, Palmen, Tiere."""
import math, random
import cairo
from draw import *

INK = hexc('#2A1B12')
_CACHE = {}


def jitter(r, a):
    return r.uniform(-a, a)


# ---------------------------------------------------------------- Himmel + Meer
def sky(ctx, T, top=0, bottom=1000):
    vgrad(ctx, 0, top, W, bottom - top, [(0, hexc('#0E1638')), (0.5, hexc('#23285E')), (0.85, hexc('#4A3A7A')), (1, hexc('#8A5A8A'))])


def stars(ctx, T, ymax=900, n=110):
    r = random.Random(1)
    for i in range(n):
        x, y = r.uniform(0, W), r.uniform(0, ymax)
        s = r.uniform(1.2, 3.4)
        a = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(T * r.uniform(1.5, 3.5) + i))
        circle(ctx, x, y, s, alpha(C['white'], a))
        if s > 3.0:
            line(ctx, x - s * 2.4, y, x + s * 2.4, y, 1.2, alpha(C['white'], a * 0.6))
            line(ctx, x, y - s * 2.4, x, y + s * 2.4, 1.2, alpha(C['white'], a * 0.6))


def moon(ctx, x, y, r):
    for k, a in ((3.2, 0.06), (2.2, 0.1), (1.5, 0.18)):
        circle(ctx, x, y, r * k, alpha(hexc('#FFF4D0'), a))
    circle(ctx, x, y, r, hexc('#FFF6DC'))
    for dx, dy, rr in ((-0.3, -0.2, 0.22), (0.25, 0.15, 0.16), (-0.1, 0.35, 0.12), (0.35, -0.35, 0.1)):
        circle(ctx, x + dx * r, y + dy * r, rr * r, alpha(hexc('#E8DDB8'), 0.7))


def sea(ctx, T, y0, y1, moon_x):
    vgrad(ctx, 0, y0, W, y1 - y0, [(0, hexc('#1A2458')), (1, hexc('#2C3C7A'))])
    # Mondspiegelung
    r = random.Random(7)
    for i in range(26):
        yy = y0 + 6 + i * (y1 - y0 - 10) / 26
        w = 14 + i * 3.2 + 10 * math.sin(T * 2 + i)
        xx = moon_x + math.sin(T * 1.3 + i * 0.7) * 8
        fill_rrect(ctx, xx - w, yy, 2 * w, 3, 1.5, alpha(hexc('#FFF1C8'), 0.55 - i * 0.012))
    for i in range(30):
        yy = r.uniform(y0 + 8, y1 - 4)
        xx = (r.uniform(0, W + 200) + T * 18 * (0.5 + (yy - y0) / (y1 - y0))) % (W + 200) - 100
        ln = r.uniform(20, 70)
        line(ctx, xx, yy, xx + ln, yy, 2, alpha(hexc('#9FB4F0'), 0.35))
    # ferne Insel mit Leuchtturm
    ctx.move_to(-20, y0 + 2)
    ctx.curve_to(60, y0 - 34, 180, y0 - 30, 260, y0 + 2)
    src(ctx, hexc('#141A3E'))
    ctx.fill()
    rect(ctx, 120, y0 - 96, 18, 70, hexc('#141A3E'))
    poly(ctx, [(114, y0 - 96), (144, y0 - 96), (129, y0 - 114)], hexc('#141A3E'))
    circle(ctx, 129, y0 - 90, 6, hexc('#FFE6A8'))
    a = T * 0.8
    ca = math.cos(a)
    if abs(ca) > 0.1:
        ctx.save()
        ctx.translate(129, y0 - 90)
        ctx.scale(ca, 1)
        g = cairo.LinearGradient(0, 0, 700, 0)
        g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.22)
        g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
        poly(ctx, [(0, -8), (700, -60), (700, 60), (0, 8)])
        ctx.set_source(g)
        ctx.fill()
        ctx.restore()


def waves_shore(ctx, T, y):
    for k in range(3):
        yy = y + k * 10 + math.sin(T * 1.2 + k) * 4
        ctx.move_to(-20, yy)
        for x in range(-20, W + 40, 40):
            ctx.line_to(x, yy + math.sin(x * 0.04 + T * 2 + k) * 4)
        ctx.set_line_width(5 - k)
        src(ctx, alpha(hexc('#E8F2FF'), 0.55 - k * 0.15))
        ctx.stroke()


# ---------------------------------------------------------------- Hütten
def hut(ctx, x, base, w, h, wall, roof, seed=0, wreath=True):
    r = random.Random(seed)
    wall_c, roof_c = hexc(wall), hexc(roof)
    # Pfähle + Veranda
    for px in (x + 10, x + w - 18):
        rect(ctx, px, base - 24, 10, 26, mixc(hexc('#6E4630'), INK, 0.2))
    rect(ctx, x - 12, base - 30, w + 24, 10, hexc('#8A5A3A'))
    for i in range(int((w + 24) / 14)):
        line(ctx, x - 12 + i * 14, base - 30, x - 12 + i * 14, base - 20, 1, alpha(INK, 0.35))
    # Wand aus Brettern
    wb = base - 30
    rect(ctx, x, wb - h, w, h, wall_c)
    n = int(h / 14)
    for i in range(n + 1):
        yy = wb - h + i * 14
        line(ctx, x, yy, x + w, yy, 1.6, alpha(mixc(wall_c, INK, 0.5), 0.55))
        for j in range(2):
            nx = x + r.uniform(8, w - 8)
            circle(ctx, nx, yy + 7, 1.2, alpha(INK, 0.35))
    rect(ctx, x, wb - h, 8, h, alpha(INK, 0.12))
    rect(ctx, x + w - 12, wb - h, 12, h, alpha(INK, 0.22))
    # Dach (Schilf)
    rt = wb - h
    peak = rt - w * 0.42
    poly(ctx, [(x - 22, rt + 6), (x + w / 2, peak), (x + w + 22, rt + 6)], roof_c)
    for i in range(int(w / 5) + 10):
        t = i / (w / 5 + 10)
        bx = lerp(x - 22, x + w + 22, t)
        by = rt + 6
        ty = lerp(by, peak, 1 - abs(t - 0.5) * 2)
        tx = lerp(bx, x + w / 2, 0.15)
        line(ctx, bx + jitter(r, 2), by + r.uniform(0, 6), lerp(bx, tx, 0.7), lerp(by, ty, 0.7), 1.6,
             alpha(mixc(roof_c, INK, r.uniform(0.1, 0.4)), 0.7))
    line(ctx, x - 22, rt + 6, x + w / 2, peak, 3, alpha(INK, 0.35))
    line(ctx, x + w / 2, peak, x + w + 22, rt + 6, 3, alpha(INK, 0.35))
    # Fenster mit warmem Licht
    wx, wy, ww, wh = x + w * 0.12, wb - h * 0.75, w * 0.32, h * 0.38
    rect(ctx, wx - 4, wy - 4, ww + 8, wh + 8, hexc('#5A3A22'))
    g = cairo.RadialGradient(wx + ww / 2, wy + wh / 2, 2, wx + ww / 2, wy + wh / 2, ww)
    g.add_color_stop_rgba(0, 1, 0.92, 0.6, 1)
    g.add_color_stop_rgba(1, 1, 0.7, 0.35, 1)
    ctx.rectangle(wx, wy, ww, wh)
    ctx.set_source(g)
    ctx.fill()
    line(ctx, wx + ww / 2, wy, wx + ww / 2, wy + wh, 2.5, hexc('#5A3A22'))
    line(ctx, wx, wy + wh / 2, wx + ww, wy + wh / 2, 2.5, hexc('#5A3A22'))
    poly(ctx, [(wx, wy), (wx + ww * 0.3, wy), (wx, wy + wh * 0.8)], alpha(hexc('#D8302E'), 0.75))
    poly(ctx, [(wx + ww, wy), (wx + ww * 0.7, wy), (wx + ww, wy + wh * 0.8)], alpha(hexc('#D8302E'), 0.75))
    rect(ctx, wx - 8, wy + wh + 2, ww + 16, 6, hexc('#7A4E2E'))
    circle(ctx, wx + ww / 2, wy + wh / 2, ww * 1.1, alpha(hexc('#FFC870'), 0.12))
    # Tür mit Kranz
    dx, dw, dh = x + w * 0.58, w * 0.26, h * 0.62
    rect(ctx, dx, wb - dh, dw, dh, hexc('#6E4630'))
    for i in range(3):
        line(ctx, dx + dw * (i + 1) / 4, wb - dh, dx + dw * (i + 1) / 4, wb, 1.4, alpha(INK, 0.4))
    circle(ctx, dx + dw * 0.8, wb - dh * 0.45, 2.5, hexc('#F2C14E'))
    if wreath:
        cx_, cy_ = dx + dw / 2, wb - dh * 0.72
        ctx.new_sub_path()
        ctx.arc(cx_, cy_, dw * 0.26, 0, 2 * math.pi)
        ctx.set_line_width(dw * 0.12)
        src(ctx, hexc('#1E7A43'))
        ctx.stroke()
        for k in range(6):
            a = k / 6 * 6.28
            circle(ctx, cx_ + math.cos(a) * dw * 0.26, cy_ + math.sin(a) * dw * 0.26, dw * 0.035, hexc('#E0313D'))
        poly(ctx, [(cx_ - 6, cy_ + dw * 0.22), (cx_ + 6, cy_ + dw * 0.22), (cx_, cy_ + dw * 0.32)], hexc('#E0313D'))
    # Laterne
    lx = dx - 14
    line(ctx, lx, wb - dh * 0.9, lx - 10, wb - dh * 0.9, 2, INK)
    fill_rrect(ctx, lx - 18, wb - dh * 0.9, 14, 20, 3, hexc('#2A2F3E'))
    rect(ctx, lx - 15, wb - dh * 0.9 + 3, 8, 13, hexc('#FFD98A'))
    circle(ctx, lx - 11, wb - dh * 0.9 + 10, 22, alpha(hexc('#FFC870'), 0.18))
    return [(x - 22 + t * (w + 44) / 10, lerp(rt + 6, peak, 1 - abs(t / 10 - 0.5) * 2) + 4) for t in range(11)]


# ---------------------------------------------------------------- Strand-Deko
def starfish(ctx, x, y, s, col, rot):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    ctx.move_to(0, -22)
    for i in range(5):
        a1 = -math.pi / 2 + i * 2 * math.pi / 5
        a2 = a1 + math.pi / 5
        ctx.line_to(math.cos(a1) * 22, math.sin(a1) * 22)
        ctx.line_to(math.cos(a2) * 9, math.sin(a2) * 9)
    ctx.close_path()
    src(ctx, col)
    ctx.fill()
    for i in range(5):
        a1 = -math.pi / 2 + i * 2 * math.pi / 5
        for k in range(3):
            circle(ctx, math.cos(a1) * (5 + k * 5), math.sin(a1) * (5 + k * 5), 1.3, alpha(C['white'], 0.6))
    ctx.restore()


def shell(ctx, x, y, s, col, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    ctx.move_to(0, 6)
    for j in range(8):
        a = math.radians(200 + j * 140 / 7)
        ctx.line_to(math.cos(a) * 14, math.sin(a) * 14 + 3)
    ctx.close_path()
    src(ctx, col)
    ctx.fill()
    for j in range(1, 7):
        a = math.radians(200 + j * 140 / 7)
        line(ctx, 0, 5, math.cos(a) * 12, math.sin(a) * 12 + 3, 1, alpha(INK, 0.25))
    ctx.restore()


def rock(ctx, x, y, w, h, seed):
    r = random.Random(seed)
    pts = []
    for i in range(10):
        a = math.pi + i / 9 * math.pi
        pts.append((x + math.cos(a) * w * r.uniform(0.85, 1.05), y + math.sin(a) * h * r.uniform(0.8, 1.05)))
    poly(ctx, pts + [(x + w, y), (x - w, y)], hexc('#5E6470'))
    poly(ctx, [(x - w * 0.6, y - h * 0.6), (x - w * 0.1, y - h * 0.95), (x + w * 0.2, y - h * 0.6)], alpha(hexc('#9AA2B0'), 0.55))
    ellipse(ctx, x, y + 2, w * 1.05, h * 0.18, alpha(C['shadow'], 0.25))


def grass(ctx, x, y, s, T, seed):
    r = random.Random(seed)
    for i in range(9):
        a = math.radians(-90 + r.uniform(-40, 40))
        L = r.uniform(40, 80) * s
        sw = math.sin(T * 1.5 + seed + i) * 4
        ex, ey = x + math.cos(a) * L + sw, y + math.sin(a) * L
        ctx.move_to(x - 3, y)
        ctx.curve_to(x + (ex - x) * 0.3, y + (ey - y) * 0.5, ex - 4, ey + 10, ex, ey)
        ctx.curve_to(ex + 2, ey + 10, x + (ex - x) * 0.4, y + (ey - y) * 0.5, x + 3, y)
        src(ctx, hexc('#4E7A3A') if i % 2 else hexc('#6E9A4A'))
        ctx.fill()


def sand_static(ctx, y0):
    vgrad(ctx, 0, y0, W, H - y0, [(0, hexc('#CDB384')), (0.3, hexc('#DCC294')), (1, hexc('#C6A876'))])
    r = random.Random(11)
    for i in range(2600):
        x, y = r.uniform(0, W), r.uniform(y0, H)
        circle(ctx, x, y, r.uniform(0.6, 1.8), alpha(hexc('#A88C5E') if i % 3 else hexc('#F2E2BE'), 0.5))
    for i in range(7):
        yy = y0 + 60 + i * 110
        ctx.move_to(0, yy)
        ctx.curve_to(W * 0.3, yy - 18, W * 0.7, yy + 18, W, yy - 6)
        ctx.set_line_width(3)
        src(ctx, alpha(hexc('#B89A68'), 0.35))
        ctx.stroke()
    # Fußspuren
    for i in range(10):
        fx = 240 + i * 62
        fy = H - 120 - i * 46 + (i % 2) * 14
        ellipse(ctx, fx, fy, 9, 15, alpha(hexc('#A88C5E'), 0.5))
    for k, (sx, sy, sc, col, rot) in enumerate([(120, 1700, 1.3, '#F7E6E0', 0.2), (430, 1840, 1.1, '#F28DB2', -0.4), (700, 1780, 1.2, '#FFD8B0', 0.6),
                                                (980, 1880, 1.0, '#F7E6E0', 0.1), (300, 1620, 0.9, '#FFC0C8', 1.0), (860, 1660, 1.0, '#F7E6E0', -0.8)]):
        shell(ctx, sx, sy, sc, hexc(col), rot)
    starfish(ctx, 560, 1880, 1.5, hexc('#F28C5A'), 0.3)
    starfish(ctx, 60, 1560, 1.1, hexc('#E86A6A'), -0.4)
    rock(ctx, 1010, 1260, 60, 36, 3)
    rock(ctx, 960, 1270, 34, 22, 4)
    rock(ctx, 40, 1290, 46, 28, 5)
    # Treibholz
    ctx.move_to(640, 1290)
    ctx.curve_to(700, 1280, 760, 1300, 820, 1288)
    ctx.set_line_width(14)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    src(ctx, hexc('#9A8268'))
    ctx.stroke()
    line(ctx, 700, 1286, 730, 1262, 8, hexc('#9A8268'))


# ---------------------------------------------------------------- Palme
def palm(ctx, x, y, h, T, s=1.0, lean=0.12, lit=True):
    tx, ty = x + h * lean, y - h
    # Stamm mit Ringen
    n = 16
    pts = []
    for i in range(n + 1):
        t = i / n
        px = x + (tx - x) * t + math.sin(t * math.pi) * h * 0.06
        pts.append((px, y - h * t))
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        wdt = lerp(16, 10, i / n) * s
        poly(ctx, [(x0 - wdt, y0), (x0 + wdt, y0), (x1 + wdt * 0.92, y1), (x1 - wdt * 0.92, y1)],
             hexc('#8A6440') if i % 2 else hexc('#7A5636'))
        ctx.move_to(x1 - wdt, y1)
        ctx.curve_to(x1 - wdt * 0.5, y1 + 6, x1 + wdt * 0.5, y1 + 6, x1 + wdt, y1)
        ctx.set_line_width(2)
        src(ctx, alpha(INK, 0.4))
        ctx.stroke()
        line(ctx, x0 + wdt * 0.5, y0, x1 + wdt * 0.45, y1, 3, alpha(INK, 0.15))
    if lit:
        cols = [hexc('#E0313D'), hexc('#F2C14E'), hexc('#1E8C4E'), hexc('#2F7FD6')]
        for i in range(1, n, 1):
            px, py = pts[i]
            on = 0.55 + 0.45 * math.sin(T * 5 + i * 1.3)
            off = (8 if i % 2 else -8) * s
            circle(ctx, px + off, py, 13 * s, alpha(cols[i % 4], 0.22 * on))
            circle(ctx, px + off, py, 5 * s, mixc(cols[i % 4], C['white'], 0.3 * on))
    # Kokosnüsse
    for dx, dy in ((-10, 12), (8, 16), (0, 24)):
        circle(ctx, tx + dx * s, ty + dy * s, 11 * s, hexc('#5A3A22'))
        circle(ctx, tx + dx * s - 3, ty + dy * s - 3, 3 * s, alpha(C['white'], 0.25))
    # Wedel mit Fiederblättern
    for i in range(9):
        base = math.radians(-180 + i * 22.5) + math.sin(T * 1.3 + i) * 0.05
        L = (150 + (i % 3) * 25) * s
        droop = 0.55 + 0.15 * (i % 2)
        midpts = []
        for k in range(13):
            t = k / 12
            ang = base + t * droop * (1 if math.cos(base) >= 0 else -1) * 0.9
            px = tx + math.cos(base) * L * t
            py = ty + math.sin(base) * L * t * 0.55 + (t ** 2) * L * droop * 0.8
            midpts.append((px, py))
        dark = hexc('#1F5E3A')
        light = hexc('#2F8F58')
        for k in range(1, 12):
            (ax, ay), (bx, by) = midpts[k - 1], midpts[k + 1]
            dxx, dyy = bx - ax, by - ay
            ln = math.hypot(dxx, dyy) or 1
            nx, ny = -dyy / ln, dxx / ln
            px, py = midpts[k]
            lf = (30 - k * 1.8) * s
            for sg, col in ((1, light), (-1, dark)):
                tipx, tipy = px + nx * lf * sg + dxx / ln * lf * 0.6, py + ny * lf * sg + dyy / ln * lf * 0.6 + lf * 0.3
                poly(ctx, [(px - dxx / ln * 4, py - dyy / ln * 4), (tipx, tipy), (px + dxx / ln * 6, py + dyy / ln * 6)], col)
        ctx.move_to(*midpts[0])
        for p in midpts[1:]:
            ctx.line_to(*p)
        ctx.set_line_width(3 * s)
        src(ctx, hexc('#2A4A2A'))
        ctx.stroke()


# ---------------------------------------------------------------- Tiere
def crab(ctx, x, y, s, T, phase=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ellipse(ctx, 0, 14, 34, 7, alpha(C['shadow'], 0.25))
    for sg in (-1, 1):
        for k in range(3):
            lg = math.sin(T * 14 + k + phase) * 5
            line(ctx, sg * 16, 0 + k * 4, sg * (34 + k * 3), 10 + k * 3 + lg, 4, hexc('#C8321E'))
        line(ctx, sg * 18, -8, sg * 34, -22, 6, hexc('#D8402E'))
        ctx.save()
        ctx.translate(sg * 38, -26)
        ctx.rotate(sg * (0.3 + 0.2 * math.sin(T * 6 + phase)))
        ellipse(ctx, 0, 0, 12, 9, hexc('#E8402E'))
        poly(ctx, [(sg * 2, -2), (sg * 14, -10), (sg * 10, 2)], hexc('#F2E2D2'))
        ctx.restore()
    ellipse(ctx, 0, 0, 26, 18, hexc('#E8402E'))
    ellipse(ctx, -6, -6, 10, 5, alpha(C['white'], 0.3))
    for sg in (-1, 1):
        line(ctx, sg * 7, -14, sg * 9, -26, 3, hexc('#C8321E'))
        circle(ctx, sg * 9, -28, 5, C['white'])
        circle(ctx, sg * 9.5, -28, 2.5, INK)
    ctx.restore()


def gull(ctx, x, y, s, T, standing=True, face=1):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * face, s)
    if standing:
        line(ctx, -4, 0, -6, -22, 3, hexc('#F2A23A'))
        line(ctx, 6, 0, 6, -22, 3, hexc('#F2A23A'))
        ellipse(ctx, 0, -40, 30, 20, hexc('#F4F6FA'))
        ctx.move_to(-28, -46)
        ctx.curve_to(-10, -62, 20, -60, 26, -44)
        ctx.curve_to(10, -36, -10, -34, -28, -46)
        src(ctx, hexc('#9AA4B4'))
        ctx.fill()
        poly(ctx, [(-28, -46), (-44, -40), (-30, -36)], hexc('#2A2F3E'))
        circle(ctx, 22, -60, 13, hexc('#F4F6FA'))
        circle(ctx, 26, -63, 2.5, INK)
        poly(ctx, [(32, -60), (46, -57), (32, -54)], hexc('#F2A23A'))
    else:
        fl = math.sin(T * 9)
        ctx.move_to(-30, -10 * fl)
        ctx.curve_to(-16, -18 - 8 * fl, -6, -6, 0, 0)
        ctx.curve_to(6, -6, 16, -18 - 8 * fl, 30, -10 * fl)
        ctx.set_line_width(4)
        src(ctx, hexc('#E8ECF4'))
        ctx.stroke()
    ctx.restore()


def turtle(ctx, x, y, s, T):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ellipse(ctx, 0, 10, 46, 8, alpha(C['shadow'], 0.25))
    for sx, sy in ((-30, 4), (30, 4), (-22, -4), (22, -4)):
        ellipse(ctx, sx + math.sin(T * 3 + sx) * 3, sy + 6, 12, 6, hexc('#7FA86A'))
    circle(ctx, 46 + math.sin(T * 1.5) * 3, -2, 12, hexc('#8FB87A'))
    circle(ctx, 51, -5, 2.4, INK)
    ctx.move_to(-38, 4)
    ctx.curve_to(-34, -34, 34, -34, 38, 4)
    ctx.close_path()
    src(ctx, hexc('#5A7A3A'))
    ctx.fill()
    for hx, hy in ((0, -14), (-18, -8), (18, -8)):
        poly(ctx, [(hx + math.cos(a) * 9, hy + math.sin(a) * 7) for a in [i * math.pi / 3 for i in range(6)]], hexc('#7A9A4A'))
    ctx.restore()


def fish_jump(ctx, T, period, off, x, y):
    d = ((T + off) % period)
    if d > 1.0:
        return
    k = d
    px = x + k * 120
    py = y - math.sin(k * math.pi) * 90
    ctx.save()
    ctx.translate(px, py)
    ctx.rotate(-1.0 + k * 2.0)
    ellipse(ctx, 0, 0, 22, 9, hexc('#9FB4F0'))
    poly(ctx, [(-18, 0), (-32, -10), (-32, 10)], hexc('#7F94D0'))
    ctx.restore()
    for kk, t0 in ((0, 0.0), (1, 0.95)):
        dd = abs(k - t0)
        if dd < 0.2:
            for i in range(6):
                a = i / 6 * math.pi
                circle(ctx, x + kk * 120 + math.cos(a) * 20 * (dd + 0.3), y - math.sin(a) * 14 * (dd + 0.3), 3, alpha(C['white'], 0.8 - dd * 3))


def post_with_gull(ctx, x, y, T):
    rect(ctx, x - 9, y - 90, 18, 100, hexc('#6E5236'))
    for i in range(3):
        line(ctx, x - 9, y - 80 + i * 26, x + 9, y - 76 + i * 26, 2, alpha(INK, 0.3))
    ellipse(ctx, x, y - 90, 10, 4, hexc('#8A6A46'))
    gull(ctx, x, y - 90, 0.9, T, True, -1)


# ---------------------------------------------------------------- Komplettszenen
def _static_plaza():
    if 'plaza' in _CACHE:
        return _CACHE['plaza']
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    sand_static(c, 1110)
    roofs = []
    for i, (hx, hw, hh, wall, roof) in enumerate([(-30, 170, 120, '#F2D7A8', '#B8924E'), (170, 150, 110, '#BFE3E0', '#A88446'),
                                                  (350, 160, 116, '#F7C8D0', '#B8924E'), (560, 150, 108, '#FFF0C8', '#A88446'),
                                                  (740, 160, 118, '#CFE0F7', '#B8924E'), (930, 170, 112, '#F2D7A8', '#A88446')]):
        roofs.append(hut(c, hx, 1150, hw, hh, wall, roof, seed=i))
    _CACHE['plaza'] = (s, roofs)
    return _CACHE['plaza']


def lights_line(ctx, pts, T, r=6):
    cols = [hexc('#E0313D'), hexc('#F2C14E'), hexc('#1E8C4E'), hexc('#2F7FD6')]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(2)
    src(ctx, hexc('#2A2F3E'))
    ctx.stroke()
    for i, (x, y) in enumerate(pts):
        on = 0.55 + 0.45 * math.sin(T * 5 + i * 1.3)
        circle(ctx, x, y + 5, r * 2.2, alpha(cols[i % 4], 0.25 * on))
        circle(ctx, x, y + 5, r, mixc(cols[i % 4], C['white'], 0.3 * on))


def night_beach(ctx, T, foreground=None):
    sky(ctx, T, 0, 1000)
    stars(ctx, T, 860)
    moon(ctx, 840, 250, 52)
    for i in range(3):
        gx = (T * 40 + i * 420) % (W + 300) - 150
        gull(ctx, gx, 520 + i * 70 + math.sin(T + i) * 10, 0.9 - i * 0.15, T + i, False)
    sea(ctx, T, 960, 1130, 840)
    fish_jump(ctx, T, 5.5, 0.0, 300, 1060)
    fish_jump(ctx, T, 7.0, 3.0, 760, 1090)
    waves_shore(ctx, T, 1112)
    s, roofs = _static_plaza()
    ctx.set_source_surface(s, 0, 0)
    ctx.paint()
    for i, pts in enumerate(roofs):
        lights_line(ctx, pts, T + i, 4)
    post_with_gull(ctx, 1040, 1190, T)
    palm(ctx, 70, 1300, 600, T, 1.05, 0.1)
    palm(ctx, 1010, 1300, 560, T + 1, 1.0, -0.12)
    if foreground:
        foreground(ctx)
    for i, (sp, y0, ph) in enumerate(((60, 1700, 0.0), (45, 1820, 2.0))):
        cx = (T * sp + i * 520) % (W + 240) - 120
        crab(ctx, cx, y0, 0.9, T, ph)
    turtle(ctx, 180 + (T * 6) % 400, 1640, 0.9, T)
    for gx, gy, sd in ((40, 1300, 1), (300, 1300, 2), (760, 1305, 3), (1050, 1320, 4), (500, 1310, 5)):
        grass(ctx, gx, gy, 1.0, T, sd)


def _static_room():
    if 'room' in _CACHE:
        return _CACHE['room']
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    r = random.Random(2)
    vgrad(c, 0, 0, W, 1500, [(0, hexc('#5A3A22')), (1, hexc('#7A4E2E'))])
    for i in range(0, W, 90):
        rect(c, i, 0, 4, 1500, alpha(INK, 0.35))
        for k in range(6):
            yy = r.uniform(0, 1500)
            c.move_to(i + 10, yy)
            c.curve_to(i + 30, yy + 20, i + 60, yy - 10, i + 80, yy + 12)
            c.set_line_width(1.5)
            src(c, alpha(hexc('#3A2414'), 0.35))
            c.stroke()
        circle(c, i + 45, 60, 3, alpha(INK, 0.5))
        circle(c, i + 45, 1440, 3, alpha(INK, 0.5))
    # Tisch
    vgrad(c, 0, 1500, W, 420, [(0, hexc('#A9744A')), (1, hexc('#7A4E2E'))])
    rect(c, 0, 1500, W, 18, hexc('#C98B5A'))
    for k in range(30):
        yy = r.uniform(1530, H)
        c.move_to(0, yy)
        c.curve_to(W * 0.3, yy + r.uniform(-8, 8), W * 0.6, yy + r.uniform(-8, 8), W, yy + r.uniform(-6, 6))
        c.set_line_width(1.5)
        src(c, alpha(hexc('#5A3A22'), 0.4))
        c.stroke()
    _CACHE['room'] = s
    return s


def window_night(ctx, T, x, y, w, h):
    fill_rrect(ctx, x - 16, y - 16, w + 32, h + 32, 10, hexc('#3A2414'))
    ctx.save()
    ctx.rectangle(x, y, w, h)
    ctx.clip()
    ctx.translate(x, y)
    ctx.scale(w / W, h / 1300)
    sky(ctx, T, 0, 1000)
    stars(ctx, T, 860, 60)
    moon(ctx, 760, 300, 80)
    sea(ctx, T, 900, 1300, 760)
    palm(ctx, 160, 1300, 700, T, 1.3, 0.1, lit=True)
    ctx.restore()
    line(ctx, x + w / 2, y, x + w / 2, y + h, 10, hexc('#3A2414'))
    line(ctx, x, y + h / 2, x + w, y + h / 2, 10, hexc('#3A2414'))
    rect(ctx, x - 26, y + h + 10, w + 52, 20, hexc('#5A3A22'))


def candle(ctx, x, y, h, T):
    rect(ctx, x - 14, y - h, 28, h, hexc('#F7EBD8'))
    rect(ctx, x - 14, y - h, 8, h, alpha(C['white'], 0.5))
    fl = 1 + 0.12 * math.sin(T * 14 + x)
    circle(ctx, x, y - h - 16, 40, alpha(hexc('#FFC870'), 0.2))
    ctx.move_to(x, y - h - 34 * fl)
    ctx.curve_to(x + 12, y - h - 14, x + 8, y - h, x, y - h)
    ctx.curve_to(x - 8, y - h, x - 12, y - h - 14, x, y - h - 34 * fl)
    src(ctx, hexc('#FFB43A'))
    ctx.fill()
    line(ctx, x, y - h, x, y - h - 8, 2, INK)


def wreath(ctx, x, y, r, T):
    for i in range(40):
        a = i / 40 * 6.28
        ellipse(ctx, x + math.cos(a) * r, y + math.sin(a) * r, 22, 10, hexc('#1E7A43') if i % 2 else hexc('#2F8F58'))
    for i in range(8):
        a = i / 8 * 6.28 + 0.2
        circle(ctx, x + math.cos(a) * r, y + math.sin(a) * r, 9, hexc('#E0313D'))
        circle(ctx, x + math.cos(a) * r - 3, y + math.sin(a) * r - 3, 3, alpha(C['white'], 0.6))
    poly(ctx, [(x - 30, y + r - 10), (x + 30, y + r - 10), (x, y + r + 30)], hexc('#E0313D'))


def cozy_room(ctx, T):
    ctx.set_source_surface(_static_room(), 0, 0)
    ctx.paint()
    window_night(ctx, T, 590, 300, 420, 520)
    wreath(ctx, 250, 520, 110, T)
    pts = [(x, 150 + math.sin(x * 0.012) * 40) for x in range(-20, W + 60, 60)]
    lights_line(ctx, pts, T, 9)
    for i in range(0, W + 80, 80):
        ellipse(ctx, i, 140 + math.sin(i * 0.012) * 40, 46, 16, hexc('#1E7A43'))
    candle(ctx, 120, 1515, 120, T)
    candle(ctx, 960, 1515, 90, T + 1)
    g = cairo.RadialGradient(540, 1500, 50, 540, 1500, 800)
    g.add_color_stop_rgba(0, 1, 0.8, 0.5, 0.12)
    g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
