"""Muscheltal.de vorstellen – Countdown, Karte, neueste Gebäude (max. 1 Minute)."""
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


def card(ctx, *a, **k):
    ctx.save()
    ctx.identity_matrix()
    retro.paper_card(ctx, *a, **k)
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
    ctx.select_font_face(SLAB, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    e = ctx.text_extents(s)
    ctx.move_to(-e.x_advance / 2, size * 0.36)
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
    circle(ctx, 0, 0, 78, P['red'])
    circle(ctx, 0, 0, 66, alpha(C['white'], 0.0))
    ctx.new_sub_path()
    ctx.arc(0, 0, 66, 0, 2 * math.pi)
    ctx.set_line_width(4)
    src(ctx, C['white'])
    ctx.stroke()
    text(ctx, 'NEU!', 0, 4, 52, C['white'], font=SLAB)
    ctx.restore()


def info(ctx, T, t0, title, sub, col=None, y=1520):
    card(ctx, T, t0, [(title, 66 if len(title) < 15 else 54, SLAB, P['ink']), (sub, 34, TYPE, col or P['red'])], 540, y, -2)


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
    tw = text_size(ctx, 'MUSCHELTAL', 92, SLAB)[0]
    w, h = tw + 210, 190
    fill_rrect(ctx, -w / 2 + 10, -h / 2 + 14, w, h, 40, alpha(C['shadow'], 0.45))
    fill_rrect(ctx, -w / 2, -h / 2, w, h, 40, hexc('#FFD23A'))
    ctx.set_line_width(7)
    rrect(ctx, -w / 2, -h / 2, w, h, 40)
    src(ctx, hexc('#2A1B12'))
    ctx.stroke()
    shell_icon(ctx, -w / 2 + 92, -14, 1.35)
    text(ctx, 'MUSCHELTAL', 62, 6, 92, hexc('#2A1B12'), font=SLAB)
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
    fill_rrect(ctx, -210 + 8, -110 + 12, 420, 220, 26, alpha(C['shadow'], 0.35))
    fill_rrect(ctx, -210, -110, 420, 220, 26, P['paper'])
    text(ctx, f'{v}' + ('+' if val >= 800 else ''), 0, -22, 110, col, font=SLAB)
    text(ctx, lab, 0, 62, 40, P['ink'], font=SLAB)
    ctx.restore()


def progress(ctx, T, t0, x, y):
    if T < t0 or not UI_ON[0]:
        return
    k = back_out(T, t0, t0 + 0.3, 1.8)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(2))
    ctx.scale(k, k)
    fill_rrect(ctx, -380 + 8, -95 + 12, 760, 190, 24, alpha(C['shadow'], 0.35))
    fill_rrect(ctx, -380, -95, 760, 190, 24, P['paper'])
    text(ctx, 'BAUFORTSCHRITT', 0, -54, 34, P['ink'], font=SLAB)
    fill_rrect(ctx, -330, -20, 660, 46, 23, hexc('#E9DCC0'))
    f = 1185 / 1750 * ease(T, t0 + 0.2, t0 + 1.4)
    fill_rrect(ctx, -330, -20, max(46, 660 * f), 46, 23, hexc('#2FA35A'))
    text(ctx, f'{int(1750 * f):,} VON 1.750 MUSCHELN'.replace(',', '.'), 0, 58, 32, P['ink'], font=SLAB)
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
    fill_rrect(ctx, -95, -305, 190, 58, 6, P['paper'])
    text(ctx, 'DEIN NAME', 0, -276, 30, P['ink'], font=SLAB)
    line(ctx, 0, -247, 0, -236, 6, P['gold'])
    ctx.restore()


# ---------------------------------------------------------------- Szenen
CD = [nw('drei'), nw('zwei'), nw('eins')]
T_WELC = nw('willkommen') - 0.1


def sc_intro(ctx, T, t0):
    if T < T_WELC:
        shot(ctx, 'haupt_blur', T / T_WELC, 1.0, 1.06)
        rect(ctx, 0, 0, W, H, alpha(hexc('#07547A'), 0.35))
        cur = None
        for i, t in enumerate(CD):
            if T >= t - 0.05:
                cur = (3 - i, t)
        if cur and UI_ON[0]:
            n, t = cur
            k = lerp(2.0, 1.0, 1 - (1 - clamp((T - t + 0.05) / 0.2)) ** 3)
            big_num(ctx, str(n), 540, 880, 420, [C['white'], hexc('#FFD23A'), P['red']][3 - n], k)
            ctx.new_sub_path()
            ctx.arc(540, 880, 300, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp((T - t) / 0.55))
            ctx.set_line_width(14)
            src(ctx, alpha(C['white'], 0.8))
            ctx.stroke()
        card(ctx, 5.0, 0.0, [('GLEICH GEHT’S LOS …', 44, SLAB, P['ink'])], 540, 330, -2)
        return
    k = ease(T, T_WELC, T_WELC + 0.6)
    shot(ctx, 'haupt', ease(T, T_WELC, nw('das') - 0.1), 1.35, 1.0)
    rect(ctx, 0, 0, W, H, alpha(C['white'], 0.8 * (1 - k)))
    shade(ctx)
    confetti(ctx, T, T_WELC)
    card(ctx, T, T_WELC, [('WILLKOMMEN IN', 46, SLAB, P['ink'])], 540, 360, -2)
    url_card(ctx, T, T_WELC + 0.15, 540, 620)


def sc_world(ctx, T, t0):
    t_h = nw('jeder') - 0.1
    if T < t_h:
        shot(ctx, 'haupt', ease(T, t0, t_h), 1.0, 1.15)
        shade(ctx)
        card(ctx, T, t0 + 0.05, [('EINE INSEL-WELT', 62, SLAB, P['ink']), ('GEBAUT VON EUCH', 40, SLAB, P['red'])], 540, 330, -2)
        return
    shot(ctx, 'huetten', ease(T, t_h, t_h + 3.0), 1.0, 1.25, 0.5, 0.5)
    shade(ctx)
    ring_pulse(ctx, T, t_h + 0.4, 540, 1000, 160)
    card(ctx, T, t_h, [('JEDER FOLLOWER', 50, SLAB, P['ink']), ('BEKOMMT EINE HÜTTE', 46, SLAB, P['ink']),
                        ('MIT SEINEM NAMEN', 40, TYPE, P['red'])], 540, 340, -2)


def sc_vote(ctx, T, t0):
    shot(ctx, 'palast', ease(T, t0, t0 + 3.4), 1.12, 1.0, 0.5, 0.45)
    shade(ctx)
    card(ctx, T, t0 + 0.05, [('IHR ENTSCHEIDET,', 50, SLAB, P['ink']), ('WAS PASSIERT', 56, SLAB, P['red'])], 540, 330, -2)
    t_k = nw('kommentaren') - 0.2
    if T >= t_k and UI_ON[0]:
        k = back_out(T, t_k, t_k + 0.3, 1.8)
        ctx.save()
        ctx.translate(540, 1560)
        ctx.scale(k, k)
        fill_rrect(ctx, -300 + 6, -70 + 10, 600, 140, 40, alpha(C['shadow'], 0.35))
        fill_rrect(ctx, -300, -70, 600, 140, 40, C['white'])
        poly(ctx, [(-200, 60), (-150, 60), (-230, 120)], C['white'])
        for i in range(3):
            circle(ctx, -200 + i * 40, 0, 12, hexc('#B9C2CF'))
        text(ctx, 'IN DEN KOMMENTAREN', 70, 2, 40, P['ink'], font=SLAB)
        ctx.restore()


def sc_islands(ctx, T, t0):
    shot(ctx, 'beide', ease(T, t0, t0 + 4.6), 1.0, 1.1, 0.5, 0.5)
    shade(ctx)
    counter(ctx, T, nw('800') - 0.2, 812, 'BEWOHNER', 300, 1450, P['red'])
    counter(ctx, T, nw('zwei', 1) - 0.2, 2, 'INSELN', 780, 1450, hexc('#14869A'))
    t_b = nw('und', 0, after=nw('inseln')) - 0.1
    if T < t_b:
        card(ctx, T, t0 + 0.05, [('SCHON JETZT', 56, SLAB, P['ink'])], 540, 330, -2)
    else:
        card(ctx, T, t_b, [('ES WIRD STÄNDIG', 50, SLAB, P['ink']), ('GEBAUT!', 80, SLAB, P['red'])], 540, 340, 2)


def building(name, title, sub, col=None, fx=0.5, fy=0.48, ring=None):
    def sc(ctx, T, t0):
        nxt = next((s[1] for s in SC if s[1] > t0 + 0.01), END)
        shot(ctx, name, ease(T, t0, nxt), 1.22, 1.0, fx, fy)
        shade(ctx)
        if ring:
            ring_pulse(ctx, T, t0 + 0.5, *ring)
        card(ctx, T, t0 + 0.05, [('DIE NEUESTEN GEBÄUDE', 40, SLAB, P['ink'])], 540, 300, -2)
        info(ctx, T, t0 + 0.25, title, sub, col)
        neu_stamp(ctx, T, t0 + 0.45, 860, 520)
    return sc


def sc_hotel(ctx, T, t0):
    shot(ctx, 'hotel', ease(T, t0, nw('und', 0, after=nw('weiter')) - 0.1), 1.25, 1.0, 0.55, 0.47)
    shade(ctx)
    card(ctx, T, t0 + 0.05, [('GERADE IM BAU', 50, SLAB, P['red'])], 540, 300, -2)
    info(ctx, T, t0 + 0.25, 'HOTEL SANDKORN', 'AUF DER HAUPT-INSEL', y=1300)
    progress(ctx, T, nw('mit', 0, after=nw('sandkorn')) - 0.2, 540, 1600)


def sc_outro(ctx, T, t0):
    shot(ctx, 'haupt', ease(T, t0, END), 1.0, 1.12)
    rect(ctx, 0, 0, W, H, alpha(hexc('#07547A'), 0.15))
    shade(ctx)
    card(ctx, T, nw('wohnst') - 0.6, [('WOHNST DU SCHON IN', 34, TYPE, P['ink']), ('MUSCHELTAL?', 80, SLAB, P['ink'])], 540, 300, -2)
    tf = nw('folge') - 0.05
    tap = nw('namen', 1) + 0.4
    if UI_ON[0] and T >= tf:
        k = back_out(T, tf, tf + 0.3, 2.0)
        ctx.save()
        ctx.translate(540, 530)
        ctx.scale(max(k, 0.01), max(k, 0.01))
        on = T >= tap
        fill_rrect(ctx, -170 + 6, -50 + 10, 340, 100, 14, alpha(C['shadow'], 0.35))
        fill_rrect(ctx, -170, -50, 340, 100, 14, C['green'] if on else P['red'])
        text(ctx, 'GEFOLGT' if on else 'FOLGEN', -24 if on else 0, 0, 48, C['white'], font=SLAB)
        if on:
            tick_mark(ctx, 120, 0, 34, C['white'])
        ctx.restore()
    hut(ctx, T, nw('hütte', 1) - 0.2, 780, 1250)


SC = [
    ('intro', 0.0, sc_intro),
    ('world', nw('das') - 0.1, sc_world),
    ('vote', nw('und', 0) - 0.1, sc_vote),
    ('islands', nw('schon') - 0.1, sc_islands),
    ('cafe', nw('ganz') - 0.1, building('cafemiau', 'CAFÉ MIAU', 'KATZENCAFÉ · KOKOS-KÜSTE')),
    ('anleger', nw('von') - 0.1, building('anleger', 'ANLEGESTELLE', 'MIT DER FÄHRE „SEESTERN“', fx=0.5, fy=0.5)),
    ('tierheim', nw('im') - 0.1, building('tierheim', 'TIERHEIM PFOTENKUSS', 'JEDEN TAG TIERE ADOPTIEREN')),
    ('game', nw('in', 0, after=nw('adoptieren')) - 0.1, building('gamelagoon', 'GAME LAGOON', 'GAMING-LADEN · KOKOS-KÜSTE')),
    ('kino', nw('und', 0, after=nw('gezockt')) - 0.05, building('kino', 'FREILUFTKINO', 'FR + SA · 20 BIS 22 UHR')),
    ('hotel', nw('und', 0, after=nw('himmel')) - 0.1, sc_hotel),
    ('outro', nw('und', 0, after=nw('weiter')) - 0.1, sc_outro),
]


def frame(ctx, T):
    cur = SC[0]
    for s_ in SC:
        if T >= s_[1]:
            cur = s_
    cur[2](ctx, T, cur[1])
    for s_ in SC[1:]:
        if 0 <= T - s_[1] < 0.1:
            rect(ctx, 0, 0, W, H, alpha(C['white'], 0.45 * (1 - (T - s_[1]) / 0.1)))
