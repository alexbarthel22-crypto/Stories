"""Pop-Stil-Bausteine für Muscheltal-Videos (Karten, Boxen, Schrift, Bilder)."""
import json, math, os, random, re
import cairo
from draw import *
import retro
from retro import P, SLAB, TYPE

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
NEW = json.load(open(f'{ROOT}/audio/vo_words.json'))


def _norm(w):
    w = re.sub(r"[^\wäöüß']", '', w.lower()).replace('ß', 'ss')
    return {'3': 'drei', '2': 'zwei', '1': 'eins'}.get(w, w)


def nw(prefix, k=0, after=-1.0, end=False):
    hits = [w for w in NEW if _norm(w[0]) == prefix and w[1] > after]
    if len(hits) <= k:
        hits = [w for w in NEW if _norm(w[0]).startswith(prefix) and w[1] > after]
    return hits[k][2 if end else 1]


VO_END = NEW[-1][2] + 0.3
END = VO_END + 1.6


# ---------------------------------------------------------------- Pop-Stil (modern, poppig)
HF = 'Luckiest Guy'
SUBF = 'Fredoka'
INK, PINK, YEL, TEAL, WHITE = hexc('#2A1B12'), hexc('#E8467C'), hexc('#FFD23F'), hexc('#14A3B5'), hexc('#FFFFFF')
SLAB = HF


def ptext(ctx, s, x, y, size, col, font=HF, bold=False, outline=0, ocol=None, align='c'):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    e = ctx.text_extents(s)
    xx = x - e.x_advance / 2 if align == 'c' else x
    yy = y + size * (0.38 if font == HF else 0.34)
    ctx.move_to(xx, yy)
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
    fill_rrect(ctx, -w / 2 + 14, -h / 2 + 10, w - 28, h * 0.32, r * 0.7, alpha(WHITE, 0.22))
    rrect(ctx, -w / 2, -h / 2, w, h, r)
    ctx.set_line_width(lw)
    src(ctx, INK)
    ctx.stroke()


def pop_in(T, t0):
    """federnder Auftritt: Skala + kleine Drehung."""
    d = T - t0
    k = back_out(T, t0, t0 + 0.32, 2.4)
    wob = math.sin(d * 18) * math.exp(-d * 6) * 6 if d > 0 else 0
    return k, wob


COLMAP = None


def _col(c):
    if c is P['red']:
        return PINK
    if c is P['ink']:
        return INK
    return TEAL if abs(c[1] - c[0]) > 0.2 else c


def card(ctx, T, t0, lines, x=540, y=620, rot=-2.0, bg=None):
    if not UI_ON[0] or T < t0:
        return
    k, wob = pop_in(T, t0)
    if k <= 0.001:
        return
    ctx.save()
    ctx.identity_matrix()
    rows = []
    for s_, sz, f, col in lines:
        sub = f != SLAB
        size = sz * (0.95 if sub else 1.2)
        rows.append((s_.upper() if not sub else s_.upper(), size, sub, _col(col)))
    ws = [ptw(ctx, r_[0], r_[1], SUBF if r_[2] else HF, r_[2]) + (40 if r_[2] else 0) for r_ in rows]
    w = min(960, max(ws) + 96)
    h = sum(r_[1] * (1.25 if r_[2] else 1.12) for r_ in rows) + 64
    ctx.translate(x, y + math.sin(T * 2.2 + x) * 3)
    ctx.rotate(math.radians(rot * 0.8 + wob))
    ctx.scale(k, k)
    pop_box(ctx, w, h, bg or WHITE)
    yy = -h / 2 + 34
    for s_, size, sub, col in rows:
        lh = size * (1.25 if sub else 1.12)
        cy = yy + lh / 2
        if sub:
            tw = ptw(ctx, s_, size, SUBF, True)
            fill_rrect(ctx, -tw / 2 - 20, cy - size * 0.62, tw + 40, size * 1.24, size * 0.62, col if col is not INK else TEAL)
            ptext(ctx, s_, 0, cy, size, WHITE, SUBF, True)
        else:
            ptext(ctx, s_, 0, cy, size, col)
        yy += lh
    ctx.restore()


_IMG = {}


def img(name):
    if name not in _IMG:
        _IMG[name] = cairo.ImageSurface.create_from_png(f'{ROOT}/shots/{name}.png')
    return _IMG[name]


def shot(ctx, name, k, z0=1.0, z1=1.12, fx=0.5, fy=0.5, dx=0.0, dy=0.0):
    """Bild füllend zeichnen, Ken-Burns-Zoom (k 0..1), Fokus (fx, fy) im Bild."""
    s = img(name)
    iw, ih = s.get_width(), s.get_height()
    base = max(W / iw, H / ih)
    z = base * lerp(z0, z1, k)
    mx, my = W / 2 / z / iw, H / 2 / z / ih
    fx = clamp(fx, mx, 1 - mx)
    fy = clamp(fy, my, 1 - my)
    ctx.save()
    ctx.translate(W / 2, H / 2)
    ctx.scale(z, z)
    ctx.translate(-iw * fx, -ih * fy)
    ctx.set_source_surface(s, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint()
    ctx.restore()


def shade(ctx, a=0.18):
    g = cairo.LinearGradient(0, 0, 0, 700)
    g.add_color_stop_rgba(0, 0.05, 0.1, 0.2, a * 2)
    g.add_color_stop_rgba(1, 0.05, 0.1, 0.2, 0)
    ctx.rectangle(0, 0, W, 700)
    ctx.set_source(g)
    ctx.fill()


def big_num(ctx, s, x, y, size, col, k):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    ctx.select_font_face(HF, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    e = ctx.text_extents(s)
    ctx.move_to(-e.x_advance / 2, size * 0.38)
    ctx.text_path(s)
    ctx.set_line_width(size * 0.12)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    src(ctx, P['ink'])
    ctx.stroke_preserve()
    src(ctx, col)
    ctx.fill()
    ctx.restore()


def shell_icon(ctx, x, y, s, col=None, col2=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    col = col or hexc('#FFB6C8')
    col2 = col2 or hexc('#E8467C')
    ctx.move_to(0, 22)
    n = 9
    for j in range(n + 1):
        a = math.radians(195 + j * 150 / n)
        ctx.line_to(math.cos(a) * 40, math.sin(a) * 40 + 14)
    ctx.close_path()
    src(ctx, col)
    ctx.fill_preserve()
    ctx.set_line_width(4)
    src(ctx, col2)
    ctx.stroke()
    for j in range(1, n):
        a = math.radians(195 + j * 150 / n)
        line(ctx, 0, 20, math.cos(a) * 36, math.sin(a) * 36 + 14, 3, alpha(col2, 0.7))
    poly(ctx, [(-12, 20), (12, 20), (6, 30), (-6, 30)], col2)
    ctx.restore()


def neu_stamp(ctx, T, t0, x, y):
    if T < t0 or not UI_ON[0]:
        return
    k = back_out(T, t0, t0 + 0.3, 2.2)
    if k <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(-12) + 0.05 * math.sin(T * 6))
    ctx.scale(k * 1.6 if T < t0 + 0.12 else k, k * 1.6 if T < t0 + 0.12 else k)
    for i in range(16):
        a = i * math.pi / 8
        poly(ctx, [(0, 0), (math.cos(a - 0.12) * 96, math.sin(a - 0.12) * 96), (math.cos(a + 0.12) * 96, math.sin(a + 0.12) * 96)],
             hexc('#FFD23A'))
    circle(ctx, 4, 8, 78, alpha(C['shadow'], 0.35))
    circle(ctx, 0, 0, 78, PINK)
    ctx.new_sub_path()
    ctx.arc(0, 0, 78, 0, 2 * math.pi)
    ctx.set_line_width(7)
    src(ctx, INK)
    ctx.stroke()
    circle(ctx, 0, 0, 66, alpha(C['white'], 0.0))
    ctx.new_sub_path()
    ctx.arc(0, 0, 66, 0, 2 * math.pi)
    ctx.set_line_width(4)
    src(ctx, C['white'])
    ctx.stroke()
    ptext(ctx, 'NEU!', 0, 2, 56, WHITE, outline=6)
    ctx.restore()


def info(ctx, T, t0, title, sub, col=None, y=1520):
    card(ctx, T, t0, [(title, 70 if len(title) < 15 else 56, SLAB, P['ink']), (sub, 34, TYPE, col or P['red'])], 540, y, -2, bg=YEL)


def url_card(ctx, T, t0, x, y, s=1.0):
    if T < t0 or not UI_ON[0]:
        return
    k = back_out(T, t0, t0 + 0.4, 2.0)
    if k <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(-3))
    ctx.scale(k * s, k * s)
    tw = ptw(ctx, 'MUSCHELTAL', 110)
    w, h = tw + 220, 200
    pop_box(ctx, w, h, YEL, r=46, lw=8, sh=16)
    shell_icon(ctx, -w / 2 + 96, -14, 1.4)
    ptext(ctx, 'MUSCHELTAL', 62, 4, 110, WHITE, outline=12)
    ctx.restore()


def confetti(ctx, T, t0, n=90):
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
        y = 760 + math.sin(a) * v * d + 900 * d * d
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(d * r.uniform(-8, 8))
        rect(ctx, -9, -5, 18, 10, alpha(hexc(r.choice(['#FFD23A', '#E8467C', '#14B3C2', '#7BC67E', '#FFFFFF'])), max(0, 1 - d / 3)))
        ctx.restore()


def counter(ctx, T, t0, val, lab, x, y, col):
    if T < t0 or not UI_ON[0]:
        return
    k = back_out(T, t0, t0 + 0.3, 1.8)
    v = int(val * ease(T, t0, t0 + 1.0))
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(-3 if x < 540 else 3))
    ctx.scale(k, k)
    pop_box(ctx, 420, 230, WHITE, r=40)
    ptext(ctx, f'{v}' + ('+' if val >= 800 else ''), 0, -26, 120, col, outline=10)
    tw = ptw(ctx, lab, 38, SUBF, True)
    fill_rrect(ctx, -tw / 2 - 22, 40, tw + 44, 56, 28, INK)
    ptext(ctx, lab, 0, 68, 38, WHITE, SUBF, True)
    ctx.restore()


def progress(ctx, T, t0, x, y):
    if T < t0 or not UI_ON[0]:
        return
    k = back_out(T, t0, t0 + 0.3, 1.8)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(2))
    ctx.scale(k, k)
    pop_box(ctx, 760, 200, WHITE, r=36)
    ptext(ctx, 'BAUFORTSCHRITT', 0, -56, 40, INK)
    fill_rrect(ctx, -330, -24, 660, 50, 25, hexc('#F2E6CC'))
    f = 1185 / 1750 * ease(T, t0 + 0.2, t0 + 1.4)
    fill_rrect(ctx, -330, -24, max(50, 660 * f), 50, 25, TEAL)
    for i in range(int(660 * f / 40)):
        line(ctx, -320 + i * 40, 22, -300 + i * 40, -20, 8, alpha(WHITE, 0.25))
    rrect(ctx, -330, -24, 660, 50, 25)
    ctx.set_line_width(5)
    src(ctx, INK)
    ctx.stroke()
    ptext(ctx, f'{int(1750 * f):,} VON 1.750 MUSCHELN'.replace(',', '.'), 0, 62, 34, INK, SUBF, True)
    ctx.restore()


def ring_pulse(ctx, T, t0, x, y, r):
    if T < t0:
        return
    k = ease(T, t0, t0 + 0.5)
    for j in range(2):
        ph = ((T - t0) * 1.2 + j * 0.5) % 1.0
        ctx.new_sub_path()
        ctx.arc(x, y, r * (0.8 + 0.5 * ph), 0, 2 * math.pi)
        ctx.set_line_width(8)
        src(ctx, alpha(hexc('#FFD23A'), k * (1 - ph)))
        ctx.stroke()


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
    ctx.save()
    ctx.translate(0, -276)
    pop_box(ctx, 230, 70, YEL, r=20, lw=5, sh=7)
    ptext(ctx, 'DEIN NAME', 0, 0, 36, INK)
    ctx.restore()
    line(ctx, 0, -247, 0, -236, 6, P['gold'])
    ctx.restore()


