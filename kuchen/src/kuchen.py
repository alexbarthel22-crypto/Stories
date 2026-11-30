"""Shelly und die Muscheltorte – 8 Stücke mit 3 Schnitten (Bäckerei Muscheltal)."""
import json, math, os, random, re
import cairo
from draw import *
from chars import shelly, NEIGHBOR_LOOK
import retro
from retro import P, SLAB, TYPE
from figs import man

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
NEW = json.load(open(f'{ROOT}/audio/vo_words.json'))


def _norm(w):
    w = re.sub(r"[^\wäöüß']", '', w.lower()).replace('ß', 'ss')
    return {'shelley': 'shelly', 'shellys': 'shellys', 'werst': 'wärst'}.get(w, w)


def nw(prefix, k=0, after=-1.0, end=False):
    hits = [w for w in NEW if _norm(w[0]) == prefix and w[1] > after]
    if len(hits) <= k:
        hits = [w for w in NEW if _norm(w[0]).startswith(prefix) and w[1] > after]
    return hits[k][2 if end else 1]


GAP_AT = nw('hörst', 0, end=True) + 0.1
GAP = 2.0
VO_END = NEW[-1][2] + 0.3


def gn(t):
    return t + (GAP if t >= GAP_AT else 0.0)


def TW(prefix, k=0, after=-1.0, end=False):
    return gn(nw(prefix, k, after, end))


END = gn(VO_END) + 1.6
blink = retro.blink
INK = hexc('#2A1B12')


# ---------------------------------------------------------------- Pop-Stil
HF, SUBF = 'Luckiest Guy', 'Fredoka'
_RETRO_SLAB = SLAB
SLAB = HF
HOT, YEL, TEAL, WHT, PINKP = hexc('#FF3355'), hexc('#FFD23F'), hexc('#14A3B5'), hexc('#FFFFFF'), hexc('#E8467C')


def ptext(ctx, s, x, y, size, col, font=HF, bold=False, outline=0, ocol=None, align='c'):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    e = ctx.text_extents(s)
    xx = x - e.x_advance / 2 if align == 'c' else x
    ctx.move_to(xx, y + size * (0.38 if font == HF else 0.34))
    ctx.text_path(s)
    if outline:
        ctx.set_line_width(outline)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        src(ctx, ocol or INK)
        ctx.stroke_preserve()
    src(ctx, col)
    ctx.fill()
    return e.x_advance


def ptw(ctx, s, size, font=HF, bold=False):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    return ctx.text_extents(s).x_advance


def pop_box(ctx, w, h, bg, r=34, lw=7, sh=12):
    fill_rrect(ctx, -w / 2 + sh * 0.4, -h / 2 + sh, w, h, r, INK)
    fill_rrect(ctx, -w / 2, -h / 2, w, h, r, bg)
    fill_rrect(ctx, -w / 2 + 14, -h / 2 + 10, w - 28, h * 0.3, r * 0.7, alpha(WHT, 0.22))
    rrect(ctx, -w / 2, -h / 2, w, h, r)
    ctx.set_line_width(lw)
    src(ctx, INK)
    ctx.stroke()


def pop_in(T, t0):
    d = T - t0
    k = back_out(T, t0, t0 + 0.3, 2.6)
    wob = math.sin(d * 18) * math.exp(-d * 6) * 7 if d > 0 else 0
    return k, wob


def _col(c):
    if c is P['red']:
        return HOT
    if c is P['ink']:
        return INK
    return c


def card(ctx, T, t0, lines, x=540, y=620, rot=-2.0, bg=None, w_min=0):
    """Pop-Karte: Überschriften weiß mit dicker Kontur auf farbiger Box, Unterzeilen als Pillen."""
    if not UI_ON[0] or T < t0:
        return
    k, wob = pop_in(T, t0)
    if k <= 0.01:
        return
    ctx.save()
    ctx.identity_matrix()
    rows = []
    for s_, sz, f, col in lines:
        sub = f != SLAB
        rows.append((s_.upper(), sz * (0.9 if sub else 1.18), sub, _col(col)))
    ws = [ptw(ctx, r_[0], r_[1], SUBF if r_[2] else HF, r_[2]) + (44 if r_[2] else 24) for r_ in rows]
    w = min(990, max(max(ws) + 90, w_min))
    h = sum(r_[1] * (1.3 if r_[2] else 1.12) for r_ in rows) + 60
    main_col = next((r_[3] for r_ in rows if not r_[2]), INK)
    if bg is None:
        bg = YEL if main_col is INK else WHT
    ctx.translate(x, y + math.sin(T * 2.2 + x) * 3)
    ctx.rotate(math.radians(rot + wob))
    ctx.scale(k, k)
    pop_box(ctx, w, h, bg, r=38, lw=7, sh=12)
    yy = -h / 2 + 30
    for s_, size, sub, col in rows:
        lh = size * (1.3 if sub else 1.12)
        cy = yy + lh / 2
        if sub:
            tw = ptw(ctx, s_, size, SUBF, True)
            pill = col if col is not INK else TEAL
            fill_rrect(ctx, -tw / 2 - 22, cy - size * 0.64, tw + 44, size * 1.28, size * 0.64, pill)
            ptext(ctx, s_, 0, cy, size, WHT, SUBF, True)
        else:
            if col is INK:
                ptext(ctx, s_, 0, cy, size, INK)
            else:
                ptext(ctx, s_, 0, cy, size, WHT if bg is not WHT else col, outline=size * 0.16 if bg is not WHT else 0)
                if bg is WHT:
                    pass
        yy += lh
    ctx.restore()


def sc_(k):
    return max(k, 0.01)


# ---------------------------------------------------------------- Effekte / UI
def red_glow(ctx, T, a):
    if a <= 0:
        return
    p = 0.65 + 0.35 * math.sin(T * 9)
    g = cairo.RadialGradient(W / 2, H / 2, 380, W / 2, H / 2, 1120)
    g.add_color_stop_rgba(0, 0.9, 0.05, 0.05, 0)
    g.add_color_stop_rgba(0.7, 0.9, 0.05, 0.05, 0.25 * a * p)
    g.add_color_stop_rgba(1, 1.0, 0.1, 0.1, 1.0 * a * p)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    for i in range(3):
        ctx.rectangle(10 + i * 10, 10 + i * 10, W - 20 - i * 20, H - 20 - i * 20)
        ctx.set_line_width(8)
        src(ctx, alpha(hexc('#FF2A2A'), (0.5 - i * 0.15) * a * p))
        ctx.stroke()


def badge(ctx, T, lab, col, t0):
    if not UI_ON[0]:
        return
    k = back_out(T, t0, t0 + 0.3, 2.0) if T < t0 + 0.3 else 1.0
    if k <= 0.01:
        return
    ctx.save()
    ctx.translate(185, 175)
    ctx.rotate(math.radians(-5))
    ctx.scale(k, k)
    tw = ptw(ctx, lab, 46)
    w = tw + 110
    pop_box(ctx, w, 86, HOT if lab == 'RÄTSEL' else hexc('#2FBF71'), r=43, lw=6, sh=8)
    circle(ctx, -w / 2 + 44, 0, 24, WHT)
    ptext(ctx, '?' if lab == 'RÄTSEL' else '!', -w / 2 + 44, 0, 36, HOT if lab == 'RÄTSEL' else hexc('#2FBF71'))
    ptext(ctx, lab, 26, 0, 46, WHT, outline=7)
    ctx.restore()


def label(ctx, s, x, y, size, fg, bg, k=1.0):
    if k <= 0.01 or not UI_ON[0]:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    tw = ptw(ctx, s, size)
    pop_box(ctx, tw + 56, size * 1.55, bg, r=size * 0.75, lw=6, sh=9)
    ptext(ctx, s, 0, 0, size, WHT, outline=size * 0.14)
    ctx.restore()


def num_badge(ctx, n, x, y, k, col=None):
    if k <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    circle(ctx, 3, 5, 30, alpha(C['shadow'], 0.3))
    circle(ctx, 0, 0, 30, col or P['red'])
    circle(ctx, 0, 0, 30, alpha(C['white'], 0.0))
    ctx.new_sub_path()
    ctx.arc(0, 0, 30, 0, 2 * math.pi)
    ctx.set_line_width(4)
    src(ctx, C['white'])
    ctx.stroke()
    ctx.new_sub_path()
    ctx.arc(0, 0, 33, 0, 2 * math.pi)
    ctx.set_line_width(5)
    src(ctx, INK)
    ctx.stroke()
    ptext(ctx, str(n), 0, 0, 36, WHT, outline=5)
    ctx.restore()


def hourglass(ctx, x, y, k, sc):
    if sc <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(sc, sc)
    rect(ctx, -60, -110, 120, 14, P['wood2'])
    rect(ctx, -60, 96, 120, 14, P['wood2'])
    poly(ctx, [(-48, -96), (48, -96), (6, 0), (48, 96), (-48, 96), (-6, 0)], alpha(hexc('#DFF4FF'), 0.85))
    top = 1 - k
    poly(ctx, [(-40 * top, -90 + 80 * (1 - top)), (40 * top, -90 + 80 * (1 - top)), (4, -6), (-4, -6)], hexc('#E3C58A'))
    poly(ctx, [(-44, 92), (44, 92), (44 * k * 0.6, 92 - 60 * k), (-44 * k * 0.6, 92 - 60 * k)], hexc('#E3C58A'))
    ctx.restore()


_IMG = {}


def shot(ctx, name, k, z0=1.0, z1=1.12, fx=0.5, fy=0.5):
    if name not in _IMG:
        _IMG[name] = cairo.ImageSurface.create_from_png(f'{ROOT}/shots/{name}.png')
    s = _IMG[name]
    iw, ih = s.get_width(), s.get_height()
    z = max(W / iw, H / ih) * lerp(z0, z1, k)
    mx, my = W / 2 / z / iw, H / 2 / z / ih
    fx, fy = clamp(fx, mx, 1 - mx), clamp(fy, my, 1 - my)
    ctx.save()
    ctx.translate(W / 2, H / 2)
    ctx.scale(z, z)
    ctx.translate(-iw * fx, -ih * fy)
    ctx.set_source_surface(s, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint()
    ctx.restore()


# ---------------------------------------------------------------- Torte
PINK, PINK2, CREAM, SPONGE, SPONGE2 = hexc('#FFB6C8'), hexc('#F28DB2'), hexc('#FFF4E6'), hexc('#F2C27A'), hexc('#D9A35A')


def mini_shell(ctx, x, y, s, rot=0.0, col=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    ctx.move_to(0, 8)
    for j in range(8):
        a = math.radians(200 + j * 140 / 7)
        ctx.line_to(math.cos(a) * 18, math.sin(a) * 18 + 4)
    ctx.close_path()
    src(ctx, col or hexc('#FFF1F5'))
    ctx.fill_preserve()
    ctx.set_line_width(2)
    src(ctx, PINK2)
    ctx.stroke()
    for j in range(1, 7):
        a = math.radians(200 + j * 140 / 7)
        line(ctx, 0, 7, math.cos(a) * 15, math.sin(a) * 15 + 4, 1.4, alpha(PINK2, 0.8))
    ctx.restore()


def cake_top(ctx, x, y, R, T=0.0):
    """Torte von oben."""
    circle(ctx, x + 10, y + 16, R + 30, alpha(C['shadow'], 0.2))
    circle(ctx, x, y, R + 30, hexc('#F7F2EA'))
    circle(ctx, x, y, R + 24, hexc('#E8E0D2'))
    circle(ctx, x, y, R, PINK2)
    circle(ctx, x, y, R * 0.94, PINK)
    for i in range(24):
        a = i / 24 * math.pi * 2
        circle(ctx, x + math.cos(a) * R * 0.9, y + math.sin(a) * R * 0.9, R * 0.055, CREAM)
    for i in range(8):
        a = i / 8 * math.pi * 2 + math.pi / 8
        mini_shell(ctx, x + math.cos(a) * R * 0.62, y + math.sin(a) * R * 0.62, R / 180, a + math.pi / 2)
    circle(ctx, x, y, R * 0.18, hexc('#FFF1F5'))
    circle(ctx, x - R * 0.05, y - R * 0.05, R * 0.06, C['white'])


def cut_line(ctx, x0, y0, x1, y1, k, col=None, w=8):
    if k <= 0:
        return
    xe, ye = lerp(x0, x1, k), lerp(y0, y1, k)
    line(ctx, x0, y0, xe, ye, w + 6, alpha(C['white'], 0.9))
    line(ctx, x0, y0, xe, ye, w, col or INK)
    if k < 1:
        knife(ctx, xe, ye, 0.8, math.atan2(y1 - y0, x1 - x0))


def knife(ctx, x, y, s, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    poly(ctx, [(-10, -16), (150, -6), (170, 0), (-10, 16)], hexc('#DDE3EA'))
    line(ctx, -10, 0, 160, 0, 2, alpha(C['white'], 0.8))
    fill_rrect(ctx, -110, -18, 100, 36, 14, hexc('#8A5A3A'))
    for i in range(3):
        circle(ctx, -90 + i * 30, 0, 5, hexc('#D9C49A'))
    ctx.restore()


E = 0.42


def wedge(ctx, cx, cy, R, h, a0, a1, layer, dx=0, dy=0):
    """Tortenstück im Schrägbild (nur sichtbare Flächen). layer 'top'|'bottom'|'full'."""
    def pt(a, z):
        return (cx + dx + math.cos(a) * R, cy + dy + math.sin(a) * R * E - z)
    top_z, bot_z = (h, h / 2) if layer == 'top' else ((h / 2, 0) if layer == 'bottom' else (h, 0))
    side = SPONGE if layer != 'top' else hexc('#F7D7A0')
    stripe = PINK if layer != 'bottom' else CREAM
    c = (cx + dx, cy + dy)
    full = (a1 - a0) >= 2 * math.pi - 1e-6
    # radiale Schnittflächen: sichtbar, wenn ihre Normale zum Betrachter (unten) zeigt
    if not full:
        for a, nrm in ((a0, a0 - math.pi / 2), (a1, a1 + math.pi / 2)):
            if math.sin(nrm) > 0.02:
                p1, p2 = pt(a, top_z), pt(a, bot_z)
                poly(ctx, [(c[0], c[1] - top_z), p1, p2, (c[0], c[1] - bot_z)], mixc(side, INK, 0.1))
                line(ctx, c[0], c[1] - (top_z + bot_z) / 2, (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, 7, stripe)
    # Außenseite: nur der vordere Teil (sin > 0)
    lo, hi = max(a0, 0.0), min(a1, math.pi)
    for off in (0.0, 2 * math.pi):
        l2, h2 = max(a0, off), min(a1, off + math.pi)
        if h2 > l2:
            n = 24
            pts_t = [pt(lerp(l2, h2, i / n), top_z) for i in range(n + 1)]
            pts_b = [pt(lerp(l2, h2, i / n), bot_z) for i in range(n + 1)]
            poly(ctx, pts_t + pts_b[::-1], side)
            mid = [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) for p, q in zip(pts_t, pts_b)]
            ctx.move_to(*mid[0])
            for p in mid[1:]:
                ctx.line_to(*p)
            ctx.set_line_width(8)
            src(ctx, stripe)
            ctx.stroke()
    # Oberseite
    n = 36
    ctx.move_to(c[0], c[1] - top_z)
    for i in range(n + 1):
        ctx.line_to(*pt(lerp(a0, a1, i / n), top_z))
    ctx.close_path()
    src(ctx, PINK if layer != 'bottom' else CREAM)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    src(ctx, alpha(PINK2 if layer != 'bottom' else SPONGE2, 0.8))
    ctx.stroke()
    if layer != 'bottom':
        steps = 3 if not full else 12
        for i in range(steps):
            am = lerp(a0, a1, (i + 0.5) / steps)
            p = pt(am, top_z)
            mini_shell(ctx, lerp(c[0], p[0], 0.7), lerp(c[1] - top_z, p[1], 0.7), R / 300)


def cake_3d(ctx, cx, cy, R, h, T, split=0.0, lift=0.0, quarters=True, cut_h=0.0, lines=0.0):
    """Torte im Schrägbild. split = Viertel auseinander, lift = obere Lage anheben, lines = Schnittlinien oben."""
    ellipse(ctx, cx + 8, cy + 14, R * 1.25, R * E * 1.25, alpha(C['shadow'], 0.2))
    if split <= 0.01:
        ellipse(ctx, cx, cy, R * 1.22, R * E * 1.22, hexc('#F7F2EA'))
        ellipse(ctx, cx, cy, R * 1.16, R * E * 1.16, hexc('#E8E0D2'))
    qs = [(i * math.pi / 2 - math.pi / 2, i * math.pi / 2) for i in range(4)] if quarters and split > 0 else [(0, 2 * math.pi)]
    order = sorted(qs, key=lambda q: math.sin((q[0] + q[1]) / 2))
    two = cut_h > 0 or lift > 0
    offs = {}
    for a0, a1 in order:
        am = (a0 + a1) / 2
        offs[(a0, a1)] = (math.cos(am) * split * R * 0.35, math.sin(am) * split * R * 0.35 * 0.8) if len(qs) > 1 else (0, 0)
    for a0, a1 in order:
        dx, dy = offs[(a0, a1)]
        wedge(ctx, cx, cy, R, h, a0, a1, 'bottom' if two else 'full', dx, dy)
        if two and len(qs) > 1:
            wedge(ctx, cx, cy, R, h, a0, a1, 'top', dx, dy - lift * 120)
    if two and len(qs) == 1:
        for a0, a1 in order:
            dx, dy = offs[(a0, a1)]
            wedge(ctx, cx, cy, R, h, a0, a1, 'top', dx, dy - lift * 120)
    if lines > 0 and split <= 0:
        for a in (0, math.pi / 2, math.pi, 1.5 * math.pi):
            ex, ey = cx + math.cos(a) * R * lines, cy + math.sin(a) * R * E * lines - h
            line(ctx, cx, cy - h, ex, ey, 6, INK)
        for a in (math.pi / 2,):
            pass
        line(ctx, cx + R, cy - h, cx + R, cy, 5, INK)
        line(ctx, cx, cy + R * E - h, cx, cy + R * E, 5, INK)
        line(ctx, cx - R, cy - h, cx - R, cy, 5, INK)


# ---------------------------------------------------------------- Figuren
GUEST_PAL = [dict(hair='#2E2A33', hair2='#1E1B22', pink='#4FA3E8', pink2='#2F7FC4'),
             dict(hair='#E7B65A', hair2='#C9953A', pink='#7BC67E', pink2='#4FA65A'),
             dict(hair='#B5482E', hair2='#8A3420', pink='#9A7AE0', pink2='#7A5AC0'),
             dict(hair='#6E3820', hair2='#4A2410', pink='#F2A65A', pink2='#D9843A'),
             dict(hair='#1E1B22', hair2='#0E0B12', pink='#E86A6A', pink2='#C84A4A'),
             dict(hair='#D9C49A', hair2='#B9A47A', pink='#14A3B5', pink2='#0E7A8A')]


def girl(ctx, T, x, y, s, pal, expr='smile', arms=None, face=0.3, mirror=False, seed=0):
    old = {k: C[k] for k in pal}
    for k, v in pal.items():
        C[k] = hexc(v)
    try:
        shelly(ctx, x, y, s, shell=False, long_hair=True, expr=expr, blink=blink(T, seed * 0.37), arms=arms, face=face, mirror=mirror)
    finally:
        C.update(old)


def baker(ctx, T, x, y, s, expr='smile', arms=None, face=0.3):
    shelly(ctx, x, y, s, expr=expr, blink=blink(T), arms=arms, face=face, shell=False)
    ctx.save()
    ctx.translate(x + face * 7 * 0.3 * s, y - 168 * s)
    ctx.scale(s, s)
    rect(ctx, -30, -6, 60, 18, C['white'])
    for dx, r in ((-22, 20), (0, 26), (22, 20)):
        circle(ctx, dx, -18, r, C['white'])
    line(ctx, -30, 12, 30, 12, 3, hexc('#E8E0D2'))
    ctx.restore()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    poly(ctx, [(-18, -92), (18, -92), (26, -40), (-26, -40)], alpha(C['white'], 0.95))
    ctx.restore()


# ---------------------------------------------------------------- Bäckerei innen
COUNTER_Y = 1300


def bread(ctx, kind, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    if kind == 'brezel':
        ctx.set_line_width(14)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        src(ctx, hexc('#A9632E'))
        ctx.new_sub_path(); ctx.arc(-16, -6, 22, 0.4, 4.5); ctx.stroke()
        ctx.new_sub_path(); ctx.arc(16, -6, 22, -1.4, 2.7); ctx.stroke()
        line(ctx, -30, 18, 30, 18, 12, hexc('#A9632E'))
        for i in range(5):
            circle(ctx, -20 + i * 10, -18 + (i % 2) * 20, 2.5, C['white'])
    elif kind == 'croissant':
        for i, (dx, r) in enumerate(((-34, 14), (-18, 18), (0, 22), (18, 18), (34, 14))):
            ellipse(ctx, dx, abs(dx) * 0.25, r, r * 0.8, hexc('#E0A050') if i % 2 else hexc('#C9843A'))
    elif kind == 'donut':
        circle(ctx, 0, 0, 30, hexc('#E0A050'))
        circle(ctx, 0, -2, 26, PINK)
        circle(ctx, 0, -2, 10, hexc('#F7F2EA'))
        for i in range(8):
            a = i / 8 * 6.28
            rect(ctx, math.cos(a) * 18 - 3, math.sin(a) * 18 - 4, 6, 3, [hexc('#4FA3E8'), hexc('#FFD23F'), C['white']][i % 3])
    ctx.restore()


def sold_tag(ctx, x, y, k):
    if k <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(-0.25)
    ctx.scale(k, k)
    fill_rrect(ctx, -110, -28, 220, 56, 10, P['red'])
    text(ctx, 'AUSVERKAUFT', 0, 2, 28, C['white'], font=SLAB)
    ctx.restore()


def bakery(ctx, T, sold=(0, 0, 0), cake=True, cake_glow=0.0, guests=0, guest_expr='smile', plates=0.0):
    # Wand
    vgrad(ctx, 0, 0, W, COUNTER_Y, [(0, hexc('#F7E3C2')), (1, hexc('#EBC99A'))])
    for j in range(0, COUNTER_Y, 60):
        for i in range(-1, 12):
            off = 50 if (j // 60) % 2 else 0
            rect(ctx, i * 100 + off + 2, j + 2, 96, 56, alpha(hexc('#E0B884'), 0.35))
    # Ofen
    fill_rrect(ctx, 40, 360, 360, 420, 160, hexc('#C9643A'))
    fill_rrect(ctx, 60, 380, 320, 400, 150, hexc('#D9744A'))
    for i in range(6):
        for j in range(5):
            rect(ctx, 70 + i * 52 + (j % 2) * 20, 400 + j * 70, 46, 30, alpha(hexc('#B8542A'), 0.5))
    fill_rrect(ctx, 140, 560, 160, 150, 75, hexc('#2A1B12'))
    for i in range(5):
        fl = 0.8 + 0.2 * math.sin(T * 12 + i)
        poly(ctx, [(170 + i * 25, 700), (182 + i * 25, 700 - 70 * fl), (194 + i * 25, 700)], hexc('#FF9A3A') if i % 2 else hexc('#FFD23F'))
    circle(ctx, 220, 650, 120, alpha(hexc('#FFB347'), 0.15 + 0.05 * math.sin(T * 8)))
    # Schild
    fill_rrect(ctx, 480, 230, 520, 140, 24, hexc('#7A4E2E'))
    fill_rrect(ctx, 494, 244, 492, 112, 18, hexc('#FFF4E6'))
    text(ctx, 'BÄCKEREI', 740, 290, 60, hexc('#7A4E2E'), font=SLAB)
    text(ctx, 'MUSCHELTAL', 740, 336, 30, P['red'], font=SLAB)
    line(ctx, 560, 150, 560, 230, 4, INK)
    line(ctx, 920, 150, 920, 230, 4, INK)
    # Regal mit Backwaren
    for r, (kind, yy) in enumerate((('brezel', 520), ('croissant', 680), ('donut', 840))):
        rect(ctx, 470, yy + 40, 560, 20, hexc('#8A5A3A'))
        k_left = 1 - sold[r]
        n = int(round(4 * k_left))
        for i in range(n):
            bread(ctx, kind, 530 + i * 120, yy, 1.1)
    for r, yy in enumerate((520, 680, 840)):
        if sold[r] > 0:
            sold_tag(ctx, 760, yy, back_out(sold[r], 0, 0.35, 2.0) if sold[r] < 1 else 1)
    # Theke
    rect(ctx, 0, COUNTER_Y - 160, W, 40, hexc('#8A5A3A'))
    vgrad(ctx, 0, COUNTER_Y - 120, W, 520, [(0, hexc('#C98B5A')), (1, hexc('#A96E43'))])
    for i in range(0, W, 90):
        line(ctx, i, COUNTER_Y - 120, i, COUNTER_Y + 400, 3, alpha(hexc('#7A4E2E'), 0.5))
    rect(ctx, 0, COUNTER_Y + 400, W, H, hexc('#B9B2A6'))
    # Bäckerin hinter der Theke
    baker(ctx, T, 860, COUNTER_Y - 110, 2.2, 'smile', {'R': (50, -100)} if cake else None, -0.3)
    if cake:
        if cake_glow > 0:
            circle(ctx, 420, COUNTER_Y - 260, 260 * cake_glow, alpha(hexc('#FFF1A8'), 0.35 * cake_glow))
        cake_3d(ctx, 420, COUNTER_Y - 200, 210, 120, T, quarters=False)
    # Gäste vorne (Rücken zur Kamera, angedeutet als Köpfe / Figuren)
    for i in range(guests):
        gx = 90 + i * 128
        gy = H - 40 + (i % 2) * 40
        k = back_out(T, -1, -0.7, 2) if True else 1
        if i == 0:
            man(ctx, gx, gy, 2.1, 'bert', face=1, T=T, cap_on=False)
        else:
            girl(ctx, T, gx, gy, 1.9, GUEST_PAL[(i - 1) % 6], guest_expr, face=0.2, seed=i)
        num_badge(ctx, i + 1, gx, gy - 420, 1.0)


# ---------------------------------------------------------------- Szenen
def slam(ctx, T, t0, s_, y, size, col, ocol=None, rot=-4, out=None):
    """Wort knallt ins Bild (groß -> normal) mit dicker Kontur."""
    if T < t0 or not UI_ON[0]:
        return
    d = T - t0
    k = 1.0 + 1.6 * math.exp(-d * 14) if d < 0.5 else 1.0
    a_ = clamp(d / 0.06)
    if out is not None and T > out:
        a_ = max(0, 1 - (T - out) / 0.15)
    if a_ <= 0:
        return
    ctx.save()
    ctx.translate(540, y)
    ctx.rotate(math.radians(rot + math.sin(T * 7) * 1.2))
    ctx.scale(k, k)
    ctx.push_group()
    ptext(ctx, s_, 6, 12, size, INK, outline=size * 0.2, ocol=INK)
    ptext(ctx, s_, 0, 0, size, col, outline=size * 0.2, ocol=ocol or INK)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a_)
    ctx.restore()


def rays(ctx, T, cx, cy, col1, col2):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(T * 0.35)
    for i in range(24):
        a0 = i / 24 * math.pi * 2
        ctx.move_to(0, 0)
        ctx.arc(0, 0, 2400, a0, a0 + math.pi * 2 / 24)
        ctx.close_path()
        src(ctx, col1 if i % 2 else col2)
        ctx.fill()
    ctx.restore()


def slash(ctx, T, t0, y, ang):
    d = T - t0
    if d < 0 or d > 0.35:
        return
    k = ease(d, 0, 0.18)
    a_ = 1 - clamp((d - 0.18) / 0.17)
    ctx.save()
    ctx.translate(540, y)
    ctx.rotate(ang)
    x0, x1 = -900, lerp(-900, 900, k)
    poly(ctx, [(x0, -4), (x1, -22), (x1 + 40, 0), (x1, 22), (x0, 4)], alpha(WHT, 0.95 * a_))
    line(ctx, x0, 0, x1, 0, 6, alpha(HOT, a_))
    ctx.restore()


def sc_hook(ctx, T, t0):
    t_k = nw('kuchen') - 0.25
    t_d = nw('dreimal') - 0.25
    rays(ctx, T, 540, 1080, hexc('#FFE3EC'), hexc('#FFC9DA'))
    # Kamera-Punch am Anfang + Schläge
    z = 1.0 + 0.9 * math.exp(-T * 6)
    sh = 0.0
    for tt in (0.0, t_k, t_d):
        if 0 <= T - tt < 0.3:
            sh = max(sh, 1 - (T - tt) / 0.3)
    ctx.save()
    ctx.translate(540 + math.sin(T * 80) * 22 * sh, 1120 + math.cos(T * 70) * 16 * sh)
    ctx.scale(z, z)
    ctx.rotate(-0.35 * math.exp(-T * 5))
    cake_top(ctx, 0, 0, 270, T)
    for i in range(8):
        a = i / 8 * math.pi * 2 - math.pi / 2 + T * 0.4
        px, py = math.cos(a) * 420, math.sin(a) * 420
        kk = back_out(T, 0.25 + i * 0.06, 0.55 + i * 0.06, 2.4)
        if kk > 0.01:
            ctx.save()
            ctx.translate(px, py)
            ctx.scale(kk, kk)
            circle(ctx, 5, 8, 66, INK)
            circle(ctx, 0, 0, 66, WHT)
            ctx.new_sub_path()
            ctx.arc(0, 0, 66, 0, 2 * math.pi)
            ctx.set_line_width(6)
            src(ctx, INK)
            ctx.stroke()
            ptext(ctx, '?', 0, 0, 64, HOT, outline=6)
            ctx.restore()
    ctx.restore()
    # Messer-Schnitte über den Screen
    for i in range(3):
        slash(ctx, T, t_d + i * 0.18, 980 + (i - 1) * 140, -0.35 + i * 0.35)
    if 0 <= T < 0.12:
        rect(ctx, 0, 0, W, H, alpha(WHT, 0.8 * (1 - T / 0.12)))
    for tt in (t_k, t_d):
        if 0 <= T - tt < 0.1:
            rect(ctx, 0, 0, W, H, alpha(WHT, 0.5 * (1 - (T - tt) / 0.1)))
    red_glow(ctx, T, 1.0)
    slam(ctx, T, 0.05, '8 GÄSTE', 300, 130, WHT, rot=-5)
    slam(ctx, T, t_k, '1 KUCHEN', 470, 110, YEL, rot=4)
    if T >= t_d:
        slam(ctx, T, t_d, 'NUR 3', 1680, 150, HOT, rot=-4)
        slam(ctx, T, t_d + 0.2, 'SCHNITTE!', 1830, 120, WHT, rot=3)
        for i in range(3):
            kk = pop(T, t_d + 0.3 + i * 0.12)
            if kk > 0.01:
                ctx.save()
                ctx.translate(250 + i * 290, 1500)
                ctx.rotate(-0.6)
                ctx.scale(kk, kk)
                knife(ctx, -60, 0, 1.0, 0)
                ctx.restore()


def sc_map(ctx, T, t0):
    t1 = nw('kuchen', 1) - 0.3
    shot(ctx, 'baeckerei2', ease(T, t0, t0 + 2.4), 1.0, 1.6, 0.5, 0.5)
    g = cairo.LinearGradient(0, 0, 0, 700)
    g.add_color_stop_rgba(0, 0.05, 0.1, 0.2, 0.35)
    g.add_color_stop_rgba(1, 0.05, 0.1, 0.2, 0)
    ctx.rectangle(0, 0, W, 700)
    ctx.set_source(g)
    ctx.fill()
    card(ctx, T, t0 + 0.05, [('DIE BÄCKEREI VON', 40, TYPE, P['ink']), ('MUSCHELTAL', 76, SLAB, P['red'])], 540, 330, -2)
    if T >= t1:
        card(ctx, T, t1, [('HEUTE:', 30, TYPE, P['ink']), ('KUCHEN DES TAGES', 52, SLAB, hexc('#C8507E'))], 540, 1560, 2)


def sc_shop(ctx, T, t0):
    sold = tuple(ease(T, nw(w) - 0.1, nw(w) + 0.25) for w in ('brezeln', 'croissants', 'donuts'))
    bakery(ctx, T, sold, cake=True, cake_glow=ease(T, t0, t0 + 0.6))
    card(ctx, T, t0 + 0.05, [('EINE RIESIGE', 40, SLAB, P['ink']), ('MUSCHELTORTE', 66, SLAB, hexc('#C8507E'))], 540, 1720, -2)


def sc_guests(ctx, T, t0):
    bakery(ctx, T, (1, 1, 1), cake=True, guests=min(8, int((T - t0) / 0.18) + 1))
    card(ctx, T, t0 + 0.05, [('8 BEWOHNER', 62, SLAB, P['ink'])], 540, 980, -2)
    t_g = nw('alle') - 0.1
    if T >= t_g:
        card(ctx, T, t_g, [('ALLE GENAU', 40, SLAB, P['ink']), ('GLEICH GROSS!', 60, SLAB, P['red'])], 540, 1160, 2)


def sc_knife(ctx, T, t0):
    vgrad(ctx, 0, 0, W, H, [(0, hexc('#FFE9F0')), (1, hexc('#F7C9D8'))])
    wob = math.sin(T * 14) * 0.08 * (1 - ease(T, t0 + 1.4, t0 + 2.0))
    knife(ctx, 470, 760, 3.2, -0.15 + wob)
    t_s = nw('stumpf') - 0.3
    if T >= t_s:
        for i in range(5):
            circle(ctx, 640 + i * 70, 800 + (i % 2) * 20, 8, alpha(hexc('#9AA4B0'), 0.6))
        label(ctx, 'FAST STUMPF', 740, 960, 48, C['white'], hexc('#7A8596'), pop(T, t_s))
    t_3 = nw('drei', 0, after=nw('schafft')) - 0.2
    if T >= t_3:
        for i in range(3):
            kk = pop(T, t_3 + i * 0.18)
            if kk > 0.01:
                ctx.save()
                ctx.translate(290 + i * 250, 1240)
                ctx.scale(kk, kk)
                circle(ctx, 0, 0, 90, P['red'])
                text(ctx, str(i + 1), 0, 0, 90, C['white'], font=SLAB)
                ctx.restore()
        label(ctx, 'NUR NOCH 3 SCHNITTE', 540, 1420, 52, C['white'], P['red'], pop(T, t_3 + 0.5))
    t_r = nw('und', 0, after=nw('schnitte')) - 0.1
    if T >= t_r:
        for i, lab in enumerate(('NICHT VERSCHIEBEN', 'NICHT STAPELN')):
            kk = pop(T, t_r + 0.5 + i * 0.6)
            if kk > 0.01:
                ctx.save()
                ctx.translate(540, 1580 + i * 130)
                ctx.scale(kk, kk)
                fill_rrect(ctx, -330, -50, 660, 100, 20, C['white'])
                text(ctx, lab, 40, 2, 46, INK, font=SLAB)
                circle(ctx, -270, 0, 34, P['red'])
                line(ctx, -288, -18, -252, 18, 8, C['white'])
                line(ctx, -288, 18, -252, -18, 8, C['white'])
                ctx.restore()
    card(ctx, T, t0 + 0.05, [('DAS PROBLEM:', 60, SLAB, P['ink'])], 540, 300, -2)


def table_bg(ctx):
    vgrad(ctx, 0, 0, W, H, [(0, hexc('#C98B5A')), (1, hexc('#A96E43'))])
    for i in range(0, W, 120):
        line(ctx, i, 0, i, H, 4, alpha(hexc('#7A4E2E'), 0.5))
    r = random.Random(2)
    for i in range(40):
        y = r.uniform(0, H)
        x = r.uniform(0, W)
        line(ctx, x, y, x + r.uniform(40, 120), y + r.uniform(-4, 4), 2, alpha(hexc('#7A4E2E'), 0.3))


CX, CY, CR = 540, 1050, 340


def sc_bert(ctx, T, t0):
    table_bg(ctx)
    cake_top(ctx, CX, CY, CR, T)
    t_q, t_l, t_s = nw('quer') - 0.3, nw('längs') - 0.3, nw('schräg') - 0.3
    cut_line(ctx, CX - CR - 20, CY + 60, CX + CR + 20, CY + 40, ease(T, t_q, t_q + 0.5))
    cut_line(ctx, CX - 80, CY - CR - 20, CX - 40, CY + CR + 20, ease(T, t_l, t_l + 0.5))
    cut_line(ctx, CX - CR + 10, CY - 210, CX + CR - 60, CY + 280, ease(T, t_s, t_s + 0.5))
    t_x = nw('aber', 0, after=nw('schräg')) - 0.1
    if T >= t_x:
        pos = [(-220, -120), (60, -230), (230, -100), (-250, 190), (-110, 230), (90, 200), (250, 140)]
        for i, (px, py) in enumerate(pos):
            num_badge(ctx, i + 1, CX + px, CY + py, pop(T, t_x + i * 0.1))
        k = pop(T, nw('ungleiche') - 0.1)
        if k > 0.01:
            ctx.save()
            ctx.translate(CX, CY)
            ctx.scale(k, k)
            line(ctx, -220, -220, 220, 220, 34, alpha(P['red'], 0.9))
            line(ctx, -220, 220, 220, -220, 34, alpha(P['red'], 0.9))
            ctx.restore()
    if UI_ON[0]:
        k = back_out(T, t0 + 0.2, t0 + 0.5, 1.8)
        if k > 0.01:
            ctx.save()
            ctx.translate(190, 1620)
            ctx.scale(k, k)
            circle(ctx, 0, 0, 150, C['white'])
            ctx.new_sub_path()
            ctx.arc(0, 0, 140, 0, 2 * math.pi)
            ctx.clip()
            vgrad(ctx, -150, -150, 300, 300, [(0, hexc('#F7E3C2')), (1, hexc('#EBC99A'))])
            man(ctx, 0, 250, 1.5, 'bert', face=1, T=T, cap_on=False, arm=(20, -150))
            ctx.restore()
    card(ctx, T, t0 + 0.05, [('MUSCHELBERTS IDEE:', 50, SLAB, P['ink'])], 540, 300, -2)
    if T >= t_x:
        card(ctx, T, t_x, [('NUR 7 UNGLEICHE', 48, SLAB, P['red']), ('STÜCKE!', 70, SLAB, P['red'])], 540, 1640, 2)


def sc_question(ctx, T, t0):
    bakery(ctx, T, (1, 1, 1), cake=True, guests=8, guest_expr='think')
    card(ctx, T, t0 + 0.05, [('3 SCHNITTE =', 50, SLAB, P['ink']), ('8 GLEICHE STÜCKE?', 56, SLAB, P['red'])], 540, 990, -2)
    t_k = nw('schreib') - 0.1
    if T >= t_k:
        card(ctx, T, t_k, [('IN DIE KOMMENTARE!', 40, SLAB, P['red'])], 540, 1170, 2)
    if T >= GAP_AT:
        hourglass(ctx, 160, 1000, clamp((T - GAP_AT) / GAP), pop(T, GAP_AT))


def sc_top(ctx, T, t0):
    table_bg(ctx)
    t1 = TW('erste') - 0.2
    t2 = TW('zweite') - 0.2
    t4 = TW('vier') - 0.2
    cake_top(ctx, CX, CY, CR, T)
    k1 = ease(T, t1 + 0.4, t1 + 1.0)
    k2 = ease(T, t2 + 0.4, t2 + 1.0)
    cut_line(ctx, CX - CR - 30, CY, CX + CR + 30, CY, k1)
    cut_line(ctx, CX, CY - CR - 30, CX, CY + CR + 30, k2)
    if T >= t2 + 1.0:
        ctx.rectangle(CX, CY - 46, 46, 46)
        ctx.set_line_width(5)
        src(ctx, C['white'])
        ctx.stroke()
    if T >= t4:
        cols = [hexc('#FFD23F'), hexc('#14A3B5'), hexc('#7BC67E'), hexc('#9A7AE0')]
        for i in range(4):
            kk = ease(T, t4 + i * 0.12, t4 + i * 0.12 + 0.3)
            a0 = i * math.pi / 2
            ctx.move_to(CX, CY)
            ctx.arc(CX, CY, CR, a0, a0 + math.pi / 2)
            ctx.close_path()
            src(ctx, alpha(cols[i], 0.35 * kk))
            ctx.fill()
            am = a0 + math.pi / 4
            num_badge(ctx, i + 1, CX + math.cos(am) * CR * 0.55, CY + math.sin(am) * CR * 0.55, pop(T, t4 + i * 0.12), cols[i])
    if T < t2:
        card(ctx, T, t1, [('SCHNITT 1:', 40, TYPE, P['ink']), ('DURCH DIE MITTE', 54, SLAB, P['ink'])], 540, 320, -2)
    elif T < t4:
        card(ctx, T, t2, [('SCHNITT 2:', 40, TYPE, P['ink']), ('IM RECHTEN WINKEL', 54, SLAB, P['ink'])], 540, 320, 2)
    else:
        card(ctx, T, t4, [('4 GLEICHE VIERTEL', 60, SLAB, hexc('#2F8A4A'))], 540, 320, -2)
    knife_counter(ctx, T, [t1 + 0.4, t2 + 0.4])


def knife_counter(ctx, T, used):
    if not UI_ON[0]:
        return
    fill_rrect(ctx, 290, 1640, 500, 120, 60, alpha(C['white'], 0.92))
    for i in range(3):
        on = i < sum(1 for t in used if T >= t)
        ctx.save()
        ctx.translate(390 + i * 150, 1700)
        if on:
            knife(ctx, -40, 0, 0.45, 0)
            line(ctx, -60, -30, 60, 30, 8, P['red'])
        else:
            knife(ctx, -40, 0, 0.45, 0)
        ctx.restore()


def sc_trick(ctx, T, t0):
    table_bg(ctx)
    t_w = TW('waagerecht') - 0.3
    t_m = TW('mitten') - 0.2
    kc = ease(T, t_m, TW('tortenboden') + 0.2)
    rot = ease(T, t0, t0 + 1.0)
    R, h = 330, 200
    cy = 1150
    cake_3d(ctx, CX, cy, R, h, T, split=0.0, quarters=True, cut_h=kc, lines=1.0)
    if kc > 0:
        x0 = CX - R * 1.3
        x1 = lerp(x0, CX + R * 1.3, kc)
        ym = cy - h / 2
        ctx.move_to(CX - R, ym)
        ctx.curve_to(CX - R * 0.5, ym + R * E * 0.9, CX + R * 0.5, ym + R * E * 0.9, CX + R, ym)
        ctx.set_line_width(10)
        src(ctx, alpha(P['red'], 0.9 if kc >= 1 else 0.5))
        ctx.save()
        ctx.rectangle(0, 0, x1, H)
        ctx.clip()
        ctx.stroke()
        ctx.restore()
        if kc < 1:
            knife(ctx, x1 - 60, ym + 20, 1.4, 0)
    card(ctx, T, t0 + 0.05, [('UND JETZT', 40, TYPE, P['ink']), ('DER TRICK!', 76, SLAB, P['red'])], 540, 330, -2)
    if T >= t_w:
        label(ctx, 'WAAGERECHT!', 540, 620, 64, C['white'], P['red'], pop(T, t_w))
    if T >= TW('tortenboden') - 0.3:
        label(ctx, 'WIE EIN TORTENBODEN', 540, 1600, 44, C['white'], hexc('#C8507E'), pop(T, TW('tortenboden') - 0.3))
    knife_counter(ctx, T, [-1, -1, t_m])


def sc_explode(ctx, T, t0):
    table_bg(ctx)
    R, h = 270, 170
    cy = 1150
    sp = 1.6 * ease(T, t0 + 0.2, t0 + 1.4)
    lf = 1.4 * ease(T, t0 + 0.8, t0 + 2.0)
    cake_3d(ctx, CX, cy, R, h, T, split=max(sp, 0.001), lift=lf, quarters=True, cut_h=1)
    t4 = TW('vier', 1) - 0.2
    if T >= t4:
        pos = []
        order = sorted(range(4), key=lambda i: -math.sin(i * math.pi / 2 - math.pi / 4))
        for i in order:
            am = i * math.pi / 2 - math.pi / 4
            dx, dy = math.cos(am) * sp * R * 0.35, math.sin(am) * sp * R * 0.35 * 0.8
            bx = CX + dx + math.cos(am) * R * 0.5
            by = cy + dy + math.sin(am) * R * E * 0.5
            pos.append((bx, by - h * 0.75 - lf * 120))
            pos.append((bx, by - h * 0.25))
        for i, (px, py) in enumerate(pos):
            num_badge(ctx, i + 1, px, py, pop(T, t4 + i * 0.13), hexc('#2F8A4A'))
    card(ctx, T, t0 + 0.05, [('OBEN + UNTEN', 60, SLAB, P['ink'])], 540, 330, -2)
    if T >= t4:
        card(ctx, T, t4, [('4 × 2 = 8', 90, SLAB, hexc('#2F8A4A'))], 540, 1680, 2)


def sc_you(ctx, T, t0):
    bakery(ctx, T, (1, 1, 1), cake=False, guests=8, guest_expr='open')
    card(ctx, T, t0 + 0.05, [('WÄRST DU', 50, SLAB, P['ink']), ('DRAUFGEKOMMEN?', 60, SLAB, P['red'])], 540, 990, -2)
    if T >= TW("schreib's") - 0.1:
        card(ctx, T, TW("schreib's") - 0.1, [('IN DIE KOMMENTARE!', 36, SLAB, P['red'])], 540, 1170, 2)


def cake_piece_plate(ctx, x, y):
    ellipse(ctx, x, y, 60, 20, C['white'])
    wedge(ctx, x - 30, y + 6, 70, 50, -math.pi / 2 - 0.3, -math.pi / 2 + 0.9, 'top', 0, 20)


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
    fill_rrect(ctx, -30, -100, 60, 100, 10, hexc('#7FC8C2'))
    fill_rrect(ctx, -95, -305, 190, 58, 6, P['paper'])
    text(ctx, 'DEIN NAME', 0, -276, 30, P['ink'], font=SLAB)
    line(ctx, 0, -247, 0, -236, 6, P['gold'])
    ctx.restore()


def sc_outro(ctx, T, t0):
    shot(ctx, 'baeckerei', ease(T, t0, END), 1.0, 1.15)
    card(ctx, T, TW('wohnst') - 0.6, [('WOHNST DU SCHON IN', 34, TYPE, P['ink']), ('MUSCHELTAL?', 80, SLAB, P['ink'])], 540, 300, -2)
    tf = TW('folge') - 0.05
    tap = TW('namen') + 0.4
    if UI_ON[0] and T >= tf:
        k = back_out(T, tf, tf + 0.3, 2.0)
        ctx.save()
        ctx.translate(540, 530)
        ctx.scale(sc_(k), sc_(k))
        on = T >= tap
        fill_rrect(ctx, -170 + 6, -50 + 10, 340, 100, 14, alpha(C['shadow'], 0.35))
        fill_rrect(ctx, -170, -50, 340, 100, 14, C['green'] if on else P['red'])
        text(ctx, 'GEFOLGT' if on else 'FOLGEN', -24 if on else 0, 0, 48, C['white'], font=SLAB)
        if on:
            tick_mark(ctx, 120, 0, 34, C['white'])
        ctx.restore()
    hut(ctx, T, TW('hütte') - 0.2, 800, 1400)


SC = [
    ('hook', 0.0, sc_hook),
    ('map', nw('in') - 0.1, sc_map),
    ('shop', nw('eine') - 0.1, sc_shop),
    ('guests', nw('acht', 1) - 0.1, sc_guests),
    ('knife', nw('doch') - 0.1, sc_knife),
    ('bert', nw('muschelbert') - 0.1, sc_bert),
    ('question', nw('wie') - 0.1, sc_question),
    ('top', TW('hier') - 0.1, sc_top),
    ('trick', TW('und', 0, after=nw('viertel')) - 0.1, sc_trick),
    ('explode', TW('so') - 0.1, sc_explode),
    ('you', TW('wer', 0, after=nw('stücke', 3)) - 0.1, sc_you),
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
