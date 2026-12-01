"""Shelly und die Goldperle – Weihnachts-Rätsel (9 Geschenke, 2 Wiegungen) in Muscheltal."""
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


SAFE_TOP = 260


def safe_y(y):
    """Alles im oberen Bildbereich unter die TikTok-Leiste schieben."""
    return y + 125 if y < 720 else y


def card(ctx, T, t0, lines, x=540, y=620, rot=-2.0, bg=None, w_min=0):
    """Pop-Karte: Überschriften weiß mit dicker Kontur auf farbiger Box, Unterzeilen als Pillen."""
    y = safe_y(y)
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
    ctx.translate(540, SAFE_TOP + 40)
    ctx.rotate(math.radians(-2))
    ctx.scale(k, k)
    tw = ptw(ctx, lab, 46)
    w = tw + 110
    pop_box(ctx, w, 80, HOT if lab == 'RÄTSEL' else hexc('#2FBF71'), r=43, lw=6, sh=8)
    circle(ctx, -w / 2 + 44, 0, 24, WHT)
    ptext(ctx, '?' if lab == 'RÄTSEL' else '!', -w / 2 + 44, 0, 36, HOT if lab == 'RÄTSEL' else hexc('#2FBF71'))
    ptext(ctx, lab, 26, 0, 46, WHT, outline=7)
    ctx.restore()


def label(ctx, s, x, y, size, fg, bg, k=1.0):
    y = safe_y(y)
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




def slam(ctx, T, t0, s_, y, size, col, ocol=None, rot=-4, out=None):
    """Wort knallt ins Bild (groß -> normal) mit dicker Kontur."""
    y = safe_y(y)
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


