"""Shelly und die Brücke – Fluss-Rätsel (45°-Dreieck) in Muscheltal."""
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
    return {'shelley': 'shelly', 'werst': 'wärst', 'weckerissen': 'weggerissen', '25': 'fünfundzwanzig', '45': 'fünfundvierzig'}.get(w, w)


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


def card(ctx, *a, **k):
    ctx.save()
    ctx.identity_matrix()
    retro.paper_card(ctx, *a, **k)
    ctx.restore()


# ---------------------------------------------------------------- Figuren mit Bauhelm + Warnweste
VEST = dict(pink='#F28C28', pink2='#C8641A')


def helmet(ctx, hx, hy, r, col):
    ctx.new_path()
    ctx.arc(hx, hy, r, math.pi, 2 * math.pi)
    ctx.close_path()
    src(ctx, col)
    ctx.fill()
    fill_rrect(ctx, hx - r * 1.25, hy - r * 0.18, r * 2.5, r * 0.32, r * 0.15, mixc(col, C['ink'], 0.15))
    rect(ctx, hx - r * 0.12, hy - r, r * 0.24, r * 0.85, mixc(col, C['white'], 0.3))
    ellipse(ctx, hx - r * 0.4, hy - r * 0.6, r * 0.2, r * 0.12, alpha(C['white'], 0.45))


def stripes(ctx, x, y, s, mirror=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * (-1 if mirror else 1), s)
    for yy, w in ((-62, 21), (-46, 28)):
        rect(ctx, -w, yy, 2 * w, 5, hexc('#E8EDF2'))
    ctx.restore()


def worker(ctx, who, x, y, s, T, expr='smile', arms=None, face=0.6, walk=None, mirror=False, hcol=None, look=(0, 0)):
    """who: shelly | sophia | laura – mit Weste und Helm."""
    if isinstance(arms, tuple):
        arms = {'R': arms}
    pal = dict(VEST)
    if who != 'shelly':
        pal.update({k: v for k, v in NEIGHBOR_LOOK[who].items() if k not in ('pink', 'pink2')})
    old = {k: C[k] for k in pal}
    for k, v in pal.items():
        C[k] = hexc(v)
    try:
        shelly(ctx, x, y, s, shell=False, long_hair=(who != 'shelly'), expr=expr, blink=blink(T, 0.0 if who == 'shelly' else 0.4),
               arms=arms, face=face, walk=walk, mirror=mirror, look=look)
        stripes(ctx, x, y, s, mirror)
        fx = face * 7 * 0.3 * (-1 if mirror else 1)
        helmet(ctx, x + fx * s, y - 152 * s, 33 * s, hcol or (hexc('#FFD23A') if who == 'shelly' else C['white']))
    finally:
        C.update(old)


def bert(ctx, x, y, s, T, face=1, walk=None, arm=None, wave=0.0):
    man(ctx, x, y, s, 'bert', walk=walk, face=face, T=T, cap_on=False, arm=arm, wave=wave)
    helmet(ctx, x + 2 * s * face, y - 140 * s, 24 * s, C['white'])


# ---------------------------------------------------------------- Seitenansicht (Fluss quer, anderes Ufer oben)
FAR_Y, RIV0, RIV1, PATH_Y = 840, 880, 1320, 1500
SH = FAR_Y - 600
PALM_X = 540


def palm(ctx, x, y, h, T, s=1.0):
    tx, ty = x + 14 * s, y - h
    ctx.move_to(x - 9 * s, y)
    ctx.curve_to(x - 4 * s, y - h * 0.5, tx - 6 * s, ty + 20, tx - 4 * s, ty)
    ctx.line_to(tx + 4 * s, ty)
    ctx.curve_to(tx + 4 * s, ty + 20, x + 4 * s, y - h * 0.5, x + 9 * s, y)
    ctx.close_path()
    src(ctx, hexc('#A9744A'))
    ctx.fill()
    for i in range(4):
        line(ctx, x - 8 * s + i * 1.0, y - h * (0.2 + i * 0.2), x + 8 * s, y - h * (0.2 + i * 0.2) - 4, 2 * s, alpha(hexc('#7A4E2E'), 0.6))
    for i in range(8):
        a = math.radians(-178 + i * 27) + math.sin(T * 1.6 + i) * 0.06
        lx, ly = tx + math.cos(a) * 95 * s, ty + math.sin(a) * 40 * s + 34 * s
        ctx.move_to(tx, ty)
        ctx.curve_to(tx + math.cos(a) * 40 * s, ty - 28 * s + math.sin(a) * 10 * s, lx, ly - 16 * s, lx, ly)
        ctx.curve_to(lx - math.cos(a) * 26 * s, ly - 5 * s, tx + math.cos(a) * 30 * s, ty - 5 * s, tx, ty)
        src(ctx, hexc('#3DAA6A') if i % 2 else hexc('#2F8F58'))
        ctx.fill()
    for dx in (-6, 6):
        circle(ctx, tx + dx * s, ty + 8 * s, 6 * s, hexc('#8A5A2E'))


def hut_side(ctx, x, y, w, h, wall, roof):
    rect(ctx, x, y - h, w, h, hexc(wall))
    poly(ctx, [(x - 8, y - h), (x + w / 2, y - h - w * 0.45), (x + w + 8, y - h)], hexc(roof))
    rect(ctx, x + w * 0.35, y - h * 0.6, w * 0.3, h * 0.6, hexc('#7FC8C2'))


def clinic(ctx, x, y, glow=0.0):
    if glow > 0:
        circle(ctx, x + 90, y - 80, 150 * glow, alpha(hexc('#FFF2A8'), 0.35 * glow))
    rect(ctx, x, y - 150, 180, 150, hexc('#F7F4EE'))
    rect(ctx, x - 6, y - 160, 192, 14, hexc('#B9C2CF'))
    for i in range(3):
        for j in range(2):
            rect(ctx, x + 18 + i * 56, y - 130 + j * 50, 34, 30, hexc('#7FB6D8'))
    rect(ctx, x + 72, y - 40, 36, 40, hexc('#7FB6D8'))
    rect(ctx, x + 70, y - 214, 40, 40, C['white'])
    rect(ctx, x + 84, y - 210, 12, 32, hexc('#D8302E'))
    rect(ctx, x + 74, y - 200, 32, 12, hexc('#D8302E'))


def bridge(ctx, state, k=1.0, T=0.0):
    """state: 'whole' | 'broken' | 'build' (k = Baufortschritt)."""
    nx0, nx1, ny = 720, 960, RIV1 + 20
    fx0, fx1, fy = 830, 900, RIV0 - 4

    def edge(t):
        return lerp(nx0, fx0, t), lerp(nx1, fx1, t), lerp(ny, fy, t)

    def seg(a, b, col):
        x0a, x1a, ya = edge(a)
        x0b, x1b, yb = edge(b)
        poly(ctx, [(x0a, ya), (x1a, ya), (x1b, yb), (x0b, yb)], col)
        n = max(1, int((b - a) * 24))
        for i in range(n + 1):
            x0, x1, yy = edge(lerp(a, b, i / n))
            line(ctx, x0, yy, x1, yy, 2, alpha(P['wood3'], 0.6))
        for t in (a, b):
            pass
        x0a, x1a, ya = edge(a)
        x0b, x1b, yb = edge(b)
        line(ctx, x0a, ya - 30 * (1 - a * 0.7), x0b, yb - 30 * (1 - b * 0.7), 4, P['wood2'])
        line(ctx, x1a, ya - 30 * (1 - a * 0.7), x1b, yb - 30 * (1 - b * 0.7), 4, P['wood2'])
    wood = hexc('#B98250')
    for t in (0.0, 0.35, 0.7, 1.0):
        x0, x1, yy = edge(t)
        for xx in (x0, x1):
            rect(ctx, xx - 4, yy - 34 * (1 - t * 0.7), 8, 60 * (1 - t * 0.6), P['wood3'])
    if state == 'whole':
        seg(0, 1, wood)
    elif state == 'broken':
        seg(0, 0.16, mixc(wood, C['ink'], 0.15))
        seg(0.84, 1, mixc(wood, C['ink'], 0.15))
        for t, d in ((0.16, 1), (0.84, -1)):
            x0, x1, yy = edge(t)
            for i in range(4):
                xx = lerp(x0, x1, (i + 0.5) / 4)
                line(ctx, xx, yy, xx + d * 6 + i * 3, yy + d * (22 + i * 9), 6, mixc(wood, C['ink'], 0.2))
    else:
        seg(0, 0.16, wood)
        seg(0.84, 1, wood)
        if k > 0:
            seg(0.16, lerp(0.16, 0.84, k), hexc('#D9A66E'))


def side_world(ctx, T, tod='day', br='broken', bk=1.0, clinic_glow=0.0, storm=0.0):
    night = tod == 'night'
    sky = [(0, '#4E5FB0'), (1, '#9AA8E0')] if night else [(0, '#7EC8F0'), (0.7, '#BFE6F7'), (1, '#FFE9C2')]
    if night:
        sky = [(0, '#141A45'), (1, '#3A3F7A')]
    vgrad(ctx, 0, -200, W, FAR_Y + 200, [(o, hexc(c)) for o, c in sky])
    ctx.save()
    ctx.translate(0, SH)
    if not night:
        circle(ctx, 860, 180, 70, alpha(hexc('#FFF3B0'), 0.6))
        circle(ctx, 860, 180, 48, hexc('#FFE27A'))
        for i, (cx, cy, s_) in enumerate([(160, 160, 54), (520, 110, 44), (940, 300, 40)]):
            cloud_shape(ctx, cx + (T * 8 * (1 + i * 0.3)) % 120, cy, s_, alpha(C['white'], 0.85))
    else:
        for i in range(6):
            cx = (i * 230 + T * 40) % (W + 300) - 150
            for dx, dy, r in ((-90, 20, 90), (0, -20, 120), (100, 10, 100)):
                circle(ctx, cx + dx, (i % 2) * 80 + dy, r, alpha(hexc('#0E1230'), 0.85))
    # Dünen + Leuchtturm hinten
    dune = '#C9B5E0' if not night else '#2A2F5E'
    ctx.move_to(0, 520)
    ctx.curve_to(200, 420, 380, 470, 560, 450)
    ctx.curve_to(760, 430, 900, 480, W, 440)
    ctx.line_to(W, 600)
    ctx.line_to(0, 600)
    ctx.close_path()
    src(ctx, hexc(dune))
    ctx.fill()
    rect(ctx, 960, 300, 34, 170, hexc('#E7DCF2') if not night else hexc('#3A3F7A'))
    for i in range(3):
        rect(ctx, 960, 330 + i * 50, 34, 18, hexc('#E39A9A') if not night else hexc('#4A3F6A'))
    poly(ctx, [(952, 300), (1002, 300), (977, 270)], hexc('#C8322E') if not night else hexc('#4A3F6A'))
    ctx.restore()
    # anderes Ufer
    bank = '#9BCB6A' if not night else '#3E5A3A'
    rect(ctx, 0, FAR_Y - 40, W, RIV0 - FAR_Y + 40, hexc(bank))
    for hx, w_, h_, wall, roof in ((10, 90, 70, '#F7E3B5', '#E86A6A'), (120, 80, 60, '#FFD7E0', '#7A9BE0'),
                                   (220, 100, 80, '#E6F2D8', '#F2A65A'), (360, 70, 56, '#FFF1C9', '#D86AA8'),
                                   (960, 90, 66, '#E3ECFF', '#E86A6A')):
        hut_side(ctx, hx, FAR_Y - 10, w_, h_, wall if not night else '#5A5A7A', roof if not night else '#3A3A5A')
    clinic(ctx, 640, FAR_Y - 10, clinic_glow)
    palm(ctx, PALM_X, FAR_Y + 10, 200, T, 1.2)
    rect(ctx, 0, RIV0 - 12, W, 16, hexc('#E9D3A0') if not night else hexc('#6A6050'))
    # Fluss
    vgrad(ctx, 0, RIV0, W, RIV1 - RIV0, [(0, hexc('#3FA6C8' if not night else '#1E3A6A')), (1, hexc('#2C7FB0' if not night else '#142A50'))])
    r = random.Random(5)
    spd = 420 * (1 + storm)
    for i in range(46):
        yy = r.uniform(RIV0 + 20, RIV1 - 20)
        ln = r.uniform(40, 120)
        xx = (r.uniform(0, W + 300) + T * spd * (0.6 + (yy - RIV0) / (RIV1 - RIV0))) % (W + 300) - 150
        line(ctx, xx, yy, xx + ln, yy, 4, alpha(C['white'], 0.35))
    for i in range(8):
        yy = RIV0 + 40 + i * 64
        ctx.move_to(0, yy)
        for xx in range(0, W + 60, 60):
            ctx.line_to(xx, yy + math.sin(xx * 0.03 + T * 6 + i) * 6)
        ctx.set_line_width(3)
        src(ctx, alpha(hexc('#BFEFFF'), 0.25))
        ctx.stroke()
    bridge(ctx, br, bk, T)
    # unser Ufer
    sand = '#EBD39A' if not night else '#7A6A50'
    rect(ctx, 0, RIV1, W, H - RIV1, hexc(sand))
    rect(ctx, 0, RIV1, W, 26, hexc('#D9BE82') if not night else hexc('#5A4E3A'))
    rect(ctx, 0, PATH_Y - 70, W, 110, hexc('#F3E2B6') if not night else hexc('#8A7A5E'))
    r = random.Random(9)
    for i in range(30):
        sx, sy = r.uniform(0, W), r.uniform(PATH_Y + 60, H)
        ellipse(ctx, sx, sy, 11, 6, r.choice([C['pink3'], C['cream'], hexc('#F9B6A0')]))
    for gx in range(0, W + 40, 46):
        for kk in range(4):
            line(ctx, gx, PATH_Y + 140 + (gx % 3) * 30, gx - 12 + kk * 8, PATH_Y + 96 + (gx % 3) * 30 - kk * 4 + math.sin(T * 2 + gx) * 3, 4,
                 hexc('#6E9A5A') if not night else hexc('#3E5A3A'))
    for cx, cy, rr in ((-20, 1820, 140), (120, 1880, 110), (1060, 1800, 150), (930, 1890, 110)):
        circle(ctx, cx, cy, rr, hexc('#3B9A5A') if not night else hexc('#24462E'))
        circle(ctx, cx - rr * 0.3, cy - rr * 0.3, rr * 0.5, alpha(hexc('#6FCB7A'), 0.6))
        circle(ctx, cx + rr * 0.2, cy - rr * 0.5, 14, hexc('#F28DB2'))


def zoomed(ctx, cx, cy, z, draw):
    ctx.save()
    ctx.translate(W / 2, H / 2)
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)
    draw()
    ctx.restore()


def inset(ctx, x, y, r, k, draw, border=None):
    if k <= 0.001:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    circle(ctx, 6, 10, r + 10, alpha(C['shadow'], 0.35))
    circle(ctx, 0, 0, r + 10, border or C['white'])
    ctx.new_sub_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.clip()
    draw(ctx, r)
    ctx.restore()


def dashed(ctx, x0, y0, x1, y1, w, col, k=1.0, dash=(18, 12)):
    if k <= 0:
        return
    ctx.set_dash(list(dash))
    line(ctx, x0, y0, lerp(x0, x1, k), lerp(y0, y1, k), w, col)
    ctx.set_dash([])


def label(ctx, s, x, y, size, fg, bg, k=1.0, rot=0.0):
    if k <= 0.001 or not UI_ON[0]:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(k, k)
    tw = text_size(ctx, s, size, SLAB)[0]
    fill_rrect(ctx, -tw / 2 - 18 + 4, -size * 0.75 + 6, tw + 36, size * 1.5, 12, alpha(C['shadow'], 0.3))
    fill_rrect(ctx, -tw / 2 - 18, -size * 0.75, tw + 36, size * 1.5, 12, bg)
    text(ctx, s, 0, 2, size, fg, font=SLAB)
    ctx.restore()


def crosshair(ctx, x, y, r, k, col=None):
    if k <= 0:
        return
    col = col or C['white']
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate((1 - k) * 1.5)
    rr = r * (1.6 - 0.6 * k)
    ctx.new_sub_path()
    ctx.arc(0, 0, rr, 0, 2 * math.pi)
    ctx.set_line_width(7)
    src(ctx, alpha(col, k))
    ctx.stroke()
    for a in range(4):
        ca, sa = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
        line(ctx, ca * rr * 0.6, sa * rr * 0.6, ca * rr * 1.3, sa * rr * 1.3, 7, alpha(col, k))
    ctx.restore()


def speech(ctx, T, t0, s, x, y, tail, col=None):
    if T < t0 or not UI_ON[0]:
        return
    k = back_out(T, t0, t0 + 0.3, 1.8)
    tw = text_size(ctx, s, 46, SLAB)[0]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    w, h = tw + 60, 100
    poly(ctx, [(-20, h / 2 - 10), (20, h / 2 - 10), (tail[0] - x, tail[1] - y)], C['white'])
    fill_rrect(ctx, -w / 2 + 5, -h / 2 + 8, w, h, 30, alpha(C['shadow'], 0.25))
    fill_rrect(ctx, -w / 2, -h / 2, w, h, 30, C['white'])
    text(ctx, s, 0, 2, 46, col or P['ink'], font=SLAB)
    ctx.restore()


def hourglass(ctx, x, y, k, sc):
    if sc <= 0:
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


def tape(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    fill_rrect(ctx, -50, -50, 100, 100, 22, hexc('#FFD23A'))
    circle(ctx, 0, 0, 26, hexc('#3A3F4F'))
    circle(ctx, 0, 0, 10, hexc('#FFD23A'))
    rect(ctx, 40, 30, 90, 18, hexc('#F7E27A'))
    for i in range(9):
        line(ctx, 46 + i * 9, 30, 46 + i * 9, 38 if i % 2 else 44, 2, C['ink'])
    ctx.restore()


def note(ctx, x, y, s=1.0, fold=0.0, rot=0.0, angle_mark=False):
    """quadratischer Zettel; fold 0..1 klappt die obere rechte Hälfte über die Diagonale."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    a = 80
    yel, yel2 = hexc('#FFE27A'), hexc('#F2C94A')
    poly(ctx, [(-a, -a), (-a, a), (a, a)], yel)
    if fold < 0.5:
        k = 1 - fold * 2            # Spiegelung an der Diagonale (-a,-a)-(a,a)
        p = (a, -a)
        q = (lerp(-a, a, 0.5) + (p[0] - 0) * k, lerp(-a, a, 0.5) + (p[1] - 0) * k)
        poly(ctx, [(-a, -a), q, (a, a)], yel)
    else:
        k = (fold - 0.5) * 2
        q = (-a * k, a * k)
        poly(ctx, [(-a, -a), q, (a, a)], yel2)
    line(ctx, -a, -a, a, a, 3, alpha(hexc('#B88A2A'), 0.8))
    if angle_mark:
        ctx.new_sub_path()
        ctx.arc(a, a, 60, math.radians(180), math.radians(225))
        ctx.set_line_width(5)
        src(ctx, P['red'])
        ctx.stroke()
        text(ctx, '45°', a - 92, a - 26, 30, P['red'], font=SLAB)
    ctx.restore()


def shell_marker(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(0, 10)
    for j in range(9):
        aa = math.radians(200 + j * 140 / 8)
        ctx.line_to(math.cos(aa) * 26, math.sin(aa) * 26 + 6)
    ctx.close_path()
    src(ctx, C['pink3'])
    ctx.fill_preserve()
    ctx.set_line_width(3)
    src(ctx, C['pink2'])
    ctx.stroke()
    for j in range(1, 8):
        aa = math.radians(200 + j * 140 / 8)
        line(ctx, 0, 8, math.cos(aa) * 22, math.sin(aa) * 22 + 6, 2, alpha(C['pink2'], 0.7))
    ctx.restore()


# ---------------------------------------------------------------- Draufsicht (Lösung)
X0, YN, WID = 280, 1380, 480
PALM_T = (X0, YN - WID)
XE = X0 + WID


def top_world(ctx, T):
    rect(ctx, 0, 0, W, H, hexc('#9BCB6A'))
    for i in range(30):
        r = random.Random(i)
        circle(ctx, r.uniform(0, W), r.uniform(0, PALM_T[1] - 60), r.uniform(8, 18), alpha(hexc('#7FB25A'), 0.6))
    # Hütten (Dächer von oben)
    for hx, hy, col in ((60, 560, '#E86A6A'), (230, 480, '#7A9BE0'), (480, 540, '#F2A65A'), (690, 480, '#D86AA8'), (880, 560, '#E86A6A')):
        rect(ctx, hx + 8, hy + 8, 130, 100, alpha(C['shadow'], 0.25))
        rect(ctx, hx, hy, 130, 100, hexc(col))
        line(ctx, hx, hy + 50, hx + 130, hy + 50, 4, mixc(hexc(col), C['ink'], 0.2))
    rect(ctx, 600, 660, 200, 120, hexc('#F7F4EE'))
    rect(ctx, 684, 680, 32, 80, hexc('#D8302E'))
    rect(ctx, 660, 704, 80, 32, hexc('#D8302E'))
    rect(ctx, 0, PALM_T[1] + 20, W, 20, hexc('#E9D3A0'))
    ry0, ry1 = PALM_T[1] + 40, YN - 50
    vgrad(ctx, 0, ry0, W, ry1 - ry0, [(0, hexc('#3FA6C8')), (1, hexc('#2C7FB0'))])
    r = random.Random(5)
    for i in range(40):
        yy = r.uniform(ry0 + 10, ry1 - 10)
        ln = r.uniform(30, 90)
        xx = (r.uniform(0, W + 300) + T * 380) % (W + 300) - 150
        line(ctx, xx, yy, xx + ln, yy, 4, alpha(C['white'], 0.35))
    rect(ctx, 0, ry1, W, 30, hexc('#D9BE82'))
    rect(ctx, 0, ry1 + 30, W, H - ry1, hexc('#EBD39A'))
    rect(ctx, 0, YN - 10, W, 70, hexc('#F3E2B6'))
    # Brückenreste
    for bx in (880,):
        rect(ctx, bx, ry0 - 30, 70, 60, hexc('#B98250'))
        rect(ctx, bx, ry1 - 20, 70, 60, hexc('#B98250'))
    # Palme von oben
    px, py = PALM_T
    circle(ctx, px + 10, py + 12, 70, alpha(C['shadow'], 0.25))
    for i in range(9):
        a = i * math.pi * 2 / 9 + math.sin(T * 1.5) * 0.04
        ctx.move_to(px, py)
        ctx.curve_to(px + math.cos(a - 0.3) * 50, py + math.sin(a - 0.3) * 50, px + math.cos(a) * 80, py + math.sin(a) * 80,
                     px + math.cos(a) * 86, py + math.sin(a) * 86)
        ctx.curve_to(px + math.cos(a + 0.3) * 50, py + math.sin(a + 0.3) * 50, px, py, px, py)
        src(ctx, hexc('#3DAA6A') if i % 2 else hexc('#2F8F58'))
        ctx.fill()
    circle(ctx, px, py, 12, hexc('#8A5A2E'))


def right_angle(ctx, x, y, k, s=34):
    if k <= 0:
        return
    poly(ctx, [(x, y), (x + s * k, y), (x + s * k, y - s * k), (x, y - s * k)], alpha(C['white'], 0.0))
    line(ctx, x + s, y, x + s, y - s, 5, alpha(C['white'], k))
    line(ctx, x, y - s, x + s, y - s, 5, alpha(C['white'], k))
    circle(ctx, x + s * 0.5, y - s * 0.5, 4, alpha(C['white'], k))


def angle_arc(ctx, x, y, a0, a1, r, k, col, lab=None, lx=0, ly=0):
    if k <= 0:
        return
    ctx.new_sub_path()
    ctx.arc(x, y, r, a0, lerp(a0, a1, k))
    ctx.set_line_width(6)
    src(ctx, col)
    ctx.stroke()
    if lab and k >= 1:
        label(ctx, lab, lx, ly, 30, C['white'], col)


def tick(ctx, x0, y0, x1, y1, n=2):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    for i in range(n):
        o = (i - (n - 1) / 2) * 14
        cx, cy = mx + ux * o, my + uy * o
        line(ctx, cx - px * 16, cy - py * 16, cx + px * 16, cy + py * 16, 6, P['red'])


# ---------------------------------------------------------------- Szenen
def cast(ctx, T, xs=(130, 320, 820, 990), expr=None, arms=None, walk_k=1.0, face=None):
    expr = expr or {}
    arms = arms or {}
    face = face or {}
    w = None if walk_k >= 1 else T * 9
    xo = lerp(-500, 0, walk_k)
    bert(ctx, xs[0] + xo, PATH_Y, 1.75, T, face=face.get('bert', 1), walk=w, arm=arms.get('bert'))
    worker(ctx, 'sophia', xs[1] + xo, PATH_Y, 1.75, T, expr.get('sophia', 'smile'), arms.get('sophia'), walk=w, face=face.get('sophia', 0.6))
    worker(ctx, 'laura', xs[3] + xo * 1.6, PATH_Y, 1.75, T, expr.get('laura', 'smile'), arms.get('laura'), walk=w, face=face.get('laura', -0.6),
           mirror=True)


def sc_hook(ctx, T, t0):
    z = lerp(1.25, 1.0, ease(T, 0, 2.5))

    def d():
        side_world(ctx, T)
        worker(ctx, 'shelly', 400, PATH_Y, 1.85, T, 'think' if T > 3.5 else 'smile', {'R': (8, -112)} if T > 3.5 else None, face=0.2)
        if T >= 3.52:
            dashed(ctx, 560, RIV1 - 10, 560, RIV0 + 10, 7, C['white'], ease(T, 3.6, 4.4))
            if T >= 4.4:
                label(ctx, '?? M', 650, (RIV0 + RIV1) / 2, 50, C['white'], P['red'], pop(T, 4.4))
    zoomed(ctx, 540, 1000, z, d)
    card(ctx, T, 0.1, [('SHELLY MUSS', 34, TYPE, P['ink']), ('EINE BRÜCKE BAUEN', 54, SLAB, P['ink'])], 540, 300, -2)
    if T >= 3.52:
        card(ctx, T, 3.52, [('ABER: FLUSS', 40, SLAB, P['ink']), ('NICHT MESSBAR!', 56, SLAB, P['red'])], 540, 500, 2)
    if T >= 6.88:
        card(ctx, T, 6.88, [('TROTZDEM WEISS SIE', 40, SLAB, P['ink']), ('WIE BREIT ER IST', 52, SLAB, hexc('#2F8A4A'))], 540, 690, -2)


def sc_storm(ctx, T, t0):
    tb = t0 + 0.6
    br = 'whole' if T < tb + 1.4 else 'broken'
    night = T < nw('sie', 0, after=nw('weggerissen')) - 0.2
    if night:
        def d():
            side_world(ctx, T, 'night', br, storm=1.0)
            if tb + 1.4 <= T < tb + 3.0:
                k = ease(T, tb + 1.4, tb + 3.0)
                for i in range(6):
                    x = lerp(800, 880, i / 5)
                    y = lerp(820, 1000, (i % 3) / 2) + k * 260
                    if y < RIV1:
                        ctx.save()
                        ctx.translate(x + k * 200, y)
                        ctx.rotate(k * (2 + i))
                        rect(ctx, -30, -6, 60, 12, hexc('#9A6A40'))
                        ctx.restore()
        zoomed(ctx, 700, 900, 1.15, d)
        r = random.Random(3)
        for i in range(120):
            sp = r.uniform(1500, 2200)
            x = (r.uniform(0, W + 300) - T * sp * 0.3) % (W + 300) - 100
            y = (r.uniform(0, H) + T * sp) % (H + 200) - 100
            line(ctx, x, y, x - 14, y + 46, 3, alpha(hexc('#C9D4FF'), 0.3))
        for tf in (tb + 1.3, tb + 2.6):
            if tf <= T < tf + 0.5:
                f = math.exp(-(T - tf) * 7)
                rect(ctx, 0, 0, W, H, alpha(hexc('#E8E4FF'), 0.6 * f))
        card(ctx, T, t0 + 0.1, [('STURM!', 90, SLAB, P['red'])], 540, 300, -3)
        if T >= tb + 1.4:
            card(ctx, T, tb + 1.4, [('BRÜCKE', 44, SLAB, P['ink']), ('WEGGERISSEN!', 60, SLAB, P['red'])], 540, 520, 2)
        return
    t_cl = nw('krankenhaus') - 0.2
    side_world(ctx, T, 'day', 'broken', clinic_glow=ease(T, t_cl, t_cl + 0.5))
    worker(ctx, 'shelly', 400, PATH_Y, 1.85, T, 'o', face=0.2)
    if T >= t_cl:
        label(ctx, 'KRANKENHAUS', 730, FAR_Y - 260, 40, C['white'], hexc('#D8302E'), pop(T, t_cl))
    card(ctx, T, nw('sie', 0, after=nw('weggerissen')) - 0.2, [('EINZIGE VERBINDUNG', 44, SLAB, P['ink']), ('ZUM KRANKENHAUS', 50, SLAB, P['red'])],
         540, 300, -2)
    t_arzt = nw('mehrere') - 0.2

    def resid(c, r):
        vgrad(c, -r, -r, 2 * r, 2 * r, [(0, hexc('#FFE9C2')), (1, hexc('#F3E2B6'))])
        rect(c, -r, 90, 2 * r, r, hexc('#E3C58A'))
        bert(c, -110, 190, 1.4, T, face=1)
        worker(c, 'laura', 10, 200, 1.4, T, 'o', face=0.4, hcol=hexc('#F7F4EE'))
        worker(c, 'sophia', 120, 190, 1.4, T, 'think', face=-0.4, mirror=True, hcol=hexc('#F7F4EE'))
        fill_rrect(c, 20, -70, 70, 26, 8, C['white'])
        rect(c, 50, -76, 10, 38, hexc('#D8302E'))
    if T >= t_arzt:
        inset(ctx, 540, 1180, 250, back_out(T, t_arzt, t_arzt + 0.35, 1.8), resid)
        card(ctx, T, t_arzt, [('BEWOHNER BRAUCHEN', 40, SLAB, P['ink']), ('DRINGEND EINEN ARZT', 46, SLAB, P['red'])], 540, 520, 2)


def sc_team(ctx, T, t0):
    kw = ease(T, t0, t0 + 1.6)
    side_world(ctx, T)
    t_b, t_s, t_l = nw('muschelbert') - 0.1, nw('sophia') - 0.1, nw('laura') - 0.1
    cast(ctx, T, walk_k=ease(T, t0 + 0.8, t0 + 2.2))
    worker(ctx, 'shelly', lerp(-120, 560, kw), PATH_Y, 1.85, T, 'smile', walk=T * 9 if kw < 1 else None, face=0.6 if kw < 1 else 0.2)
    for t, nm, x, yy in ((t_b, 'MUSCHELBERT', 150, 60), (t_s, 'SOPHIA', 330, 130), (t_l, 'LAURA', 960, 60)):
        if T >= t:
            label(ctx, nm, x, PATH_Y + yy, 30, C['white'], hexc('#2B2F4A'), pop(T, t))
    if T >= nw('shelly') - 0.1 or True:
        label(ctx, 'SHELLY · INGENIEURIN', 600, PATH_Y + 200, 34, C['white'], hexc('#E07A1A'), pop(T, t0 + 0.4))
    card(ctx, T, nw('notbrücke') - 0.3, [('AUFTRAG:', 34, TYPE, P['ink']), ('NOTBRÜCKE BAUEN', 56, SLAB, P['ink'])], 540, 300, -2)
    t_q = nw('wie', 0, after=nw('notbrücke')) - 0.3
    if T >= t_q - 0.4:
        dashed(ctx, 560, RIV1 - 10, 560, RIV0 + 10, 7, C['white'], ease(T, t_q - 0.4, t_q + 0.3))
        label(ctx, '?? M', 650, (RIV0 + RIV1) / 2, 50, C['white'], P['red'], pop(T, t_q + 0.3))
        card(ctx, T, t_q, [('WIE BREIT IST', 46, SLAB, P['ink']), ('DER FLUSS?', 66, SLAB, P['red'])], 540, 500, 2)


def sc_problems(ctx, T, t0):
    side_world(ctx, T, storm=0.6)
    cast(ctx, T, expr={'sophia': 'o', 'laura': 'o'})
    worker(ctx, 'shelly', 560, PATH_Y, 1.85, T, 'think', {'R': (8, -112)}, face=0.2)
    t_g = nw('und', 0, after=nw('schwimmen')) - 0.1
    t_t = nw('shelly', 0, after=nw('weggespült')) - 0.1

    def current(c, r):
        vgrad(c, -r, -r, 2 * r, 2 * r, [(0, hexc('#3FA6C8')), (1, hexc('#1E6A96'))])
        for i in range(16):
            yy = -r + i * 28
            xx = ((T * 900 + i * 97) % (2 * r + 200)) - r - 100
            line(c, xx, yy, xx + 90, yy + 6, 7, alpha(C['white'], 0.6))
        for i in range(3):
            c.new_sub_path()
            c.arc(-60 + i * 70, 20 + (i % 2) * 50, 30, T * 8 + i, T * 8 + i + 4)
            c.set_line_width(6)
            src(c, alpha(C['white'], 0.7))
            c.stroke()

    def gear(c, r):
        vgrad(c, -r, -r, 2 * r, 2 * r, [(0, hexc('#3FA6C8')), (1, hexc('#1E6A96'))])
        k = (T - t_g) * 0.6
        c.save()
        c.translate(-60 + k * 200, math.sin(T * 3) * 12)
        c.rotate(math.sin(T * 2) * 0.3)
        rect(c, -14, -70, 10, 120, hexc('#8A8F9E'))
        rect(c, 4, -70, 10, 120, hexc('#8A8F9E'))
        fill_rrect(c, -40, -110, 80, 50, 10, hexc('#FFD23A'))
        circle(c, 0, -85, 16, hexc('#3A3F4F'))
        c.restore()
        line(c, -r, 60, r, 60 + math.sin(T * 4) * 6, 10, alpha(C['white'], 0.6))

    def bag(c, r):
        vgrad(c, -r, -r, 2 * r, 2 * r, [(0, hexc('#FFF1D6')), (1, hexc('#F3DDB0'))])
        fill_rrect(c, -150, -70, 300, 190, 30, hexc('#8A5A3A'))
        fill_rrect(c, -150, -110, 300, 70, 26, hexc('#A06A44'))
        k = ease(T, t_t + 0.3, t_t + 1.0)
        tape(c, -70, -40 - 70 * k, 0.9)
        note(c, 60, -40 - 90 * k, 0.55, rot=0.2)
        shell_marker(c, 120, 60 - 40 * k, 1.2)
        line(c, -130, 70 - 30 * k, -40, 30 - 30 * k, 8, hexc('#4A8BD8'))
    if T < t_g:
        inset(ctx, 540, 880, 240, back_out(T, t0, t0 + 0.35, 1.8), current)
        card(ctx, T, t0 + 0.05, [('STRÖMUNG', 50, SLAB, P['ink']), ('VIEL ZU STARK!', 56, SLAB, P['red'])], 540, 300, -2)
    elif T < t_t:
        inset(ctx, 540, 880, 240, back_out(T, t_g, t_g + 0.35, 1.8), gear)
        card(ctx, T, t_g, [('MESSGERÄTE', 50, SLAB, P['ink']), ('WEGGESPÜLT!', 60, SLAB, P['red'])], 540, 300, 2)
    else:
        inset(ctx, 540, 880, 240, back_out(T, t_t, t_t + 0.35, 1.8), bag)
        card(ctx, T, t_t, [('NUR: MASSBAND', 50, SLAB, P['ink']), ('+ IHRE TASCHE', 44, SLAB, hexc('#2F8A4A'))], 540, 300, -2)


def sc_sides(ctx, T, t0):
    side_world(ctx, T)
    cast(ctx, T)
    worker(ctx, 'shelly', 560, PATH_Y, 1.85, T, 'smile', face=0.2)
    k1 = ease(T, t0, t0 + 0.5)
    rect(ctx, 0, RIV1, W, 220, alpha(hexc('#7DE0A0'), 0.25 * k1))
    label(ctx, 'HIER: ALLES MESSBAR', 540, RIV1 + 70, 40, C['white'], hexc('#2F8A4A'), pop(T, t0 + 0.2))
    t_n = nw('aber', 0, after=nw('strecke')) - 0.1
    if T >= t_n:
        rect(ctx, 0, FAR_Y - 60, W, RIV0 - FAR_Y + 60, alpha(P['red'], 0.25 * ease(T, t_n, t_n + 0.4)))
        label(ctx, 'DORT: UNERREICHBAR', 540, FAR_Y - 110, 40, C['white'], P['red'], pop(T, t_n))
    card(ctx, T, t0 + 0.05, [('NUR AUF IHRER SEITE', 46, SLAB, P['ink'])], 540, 300, -2)


def sc_argue(ctx, T, t0):
    side_world(ctx, T)
    t_s, t_sh = nw('sophia', 1) - 0.1, nw('doch', 0, after=nw('bestellen')) - 0.1
    cast(ctx, T, expr={'sophia': 'open' if T >= t_s else 'smile'}, arms={'bert': (20, -150), 'sophia': (40, -150) if T >= t_s else None})
    worker(ctx, 'shelly', 560, PATH_Y, 1.85, T, 'open' if T >= t_sh else 'think', {'R': (30, -150)} if T >= t_sh else None, face=0.2)
    speech(ctx, T, t0 + 0.05, 'WARTEN!', 230, PATH_Y - 420, (160, PATH_Y - 300))
    speech(ctx, T, t_s, 'SPEZIALGERÄTE!', 400, PATH_Y - 570, (340, PATH_Y - 320))
    if T >= t_sh:
        speech(ctx, T, t_sh, 'KEINE ZEIT!', 720, PATH_Y - 450, (580, PATH_Y - 330), P['red'])
        hourglass(ctx, 900, 640, ease(T, t_sh, t_sh + 2), pop(T, t_sh + 0.2))


def sc_palm(ctx, T, t0):
    t_p = nw('palme') - 0.3
    t_walk = nw('läuft') - 0.2
    t_min = nw('ein', 0, after=nw('entlang')) - 0.1
    t_back = nw('kommt', 0, after=nw('minuten')) - 0.2
    t_25 = nw('fünfundzwanzig') - 0.3
    z = 1.0
    if T < t_walk:
        cx, cy, z = lerp(540, 540, 0), lerp(1000, 640, ease(T, t0, t0 + 1.0)), lerp(1.0, 1.7, ease(T, t0, t0 + 1.0))
    else:
        k = ease(T, t_walk, t_walk + 0.8)
        cx, cy, z = 540, lerp(640, 1000, k), lerp(1.7, 1.0, k)
    if T < t_walk:
        sx = 580
        walk = None
    elif T < t_min:
        sx = lerp(580, 1250, ease(T, t_walk + 0.2, t_min))
        walk = T * 9
    elif T < t_back:
        sx = 1250
        walk = None
    else:
        k = ease(T, t_back, t_back + 1.2)
        sx = lerp(1250, 600, k)
        walk = T * 9 if k < 1 else None

    def d():
        side_world(ctx, T)
        cast(ctx, T, expr={'sophia': 'o' if T > t_25 else 'smile', 'laura': 'o' if T > t_25 else 'smile'})
        worker(ctx, 'shelly', sx, PATH_Y, 1.85, T, 'smile', {'R': (30, -150)} if T > t_25 else None,
               face=0.6 if walk is not None and T < t_back else (-0.6 if walk is not None else 0.2), walk=walk,
               mirror=walk is not None and T >= t_back)
        if t_p <= T < t_walk + 0.6:
            crosshair(ctx, PALM_X + 16, FAR_Y - 200, 70, ease(T, t_p, t_p + 0.5))
    zoomed(ctx, cx, cy, z, d)
    if T < t_min:
        card(ctx, T, t0 + 0.05, [('EINE PALME', 50, SLAB, P['ink']), ('GENAU GEGENÜBER', 46, SLAB, hexc('#2F8A4A'))], 540, 300, -2)
    elif T < t_25:
        card(ctx, T, t_min, [('EIN PAAR MINUTEN', 50, SLAB, P['ink']), ('SPÄTER …', 46, TYPE, P['red'])], 540, 300, 2)
    else:
        card(ctx, T, t_25, [('DER FLUSS IST', 40, SLAB, P['ink']), ('25 M BREIT!', 80, SLAB, P['red'])], 540, 320, -2)
        dashed(ctx, 560, RIV1 - 10, 560, RIV0 + 10, 7, C['white'], ease(T, t_25, t_25 + 0.5))
        if T >= t_25 + 0.5:
            label(ctx, '25 M', 660, (RIV0 + RIV1) / 2, 54, C['white'], P['red'], pop(T, t_25 + 0.5))
        t_o = nw('ohne', 1) - 0.1
        if T >= t_o:
            card(ctx, T, t_o, [('OHNE ÜBERQUEREN', 40, SLAB, P['ink']), ('OHNE ELEKTRONIK', 40, SLAB, P['ink'])], 540, 560, 2)


def sc_question(ctx, T, t0):
    side_world(ctx, T)
    cast(ctx, T, expr={'sophia': 'think', 'laura': 'think'})
    worker(ctx, 'shelly', 560, PATH_Y, 1.85, T, 'smile', face=0.2)
    dashed(ctx, 560, RIV1 - 10, 560, RIV0 + 10, 7, C['white'])
    label(ctx, '25 M', 660, (RIV0 + RIV1) / 2, 54, C['white'], P['red'])
    card(ctx, T, t0 + 0.05, [('WIE HAT SIE', 56, SLAB, P['ink']), ('DAS GEMESSEN?', 64, SLAB, P['red'])], 540, 300, -2)
    if T >= nw('schreibt') - 0.1:
        card(ctx, T, nw('schreibt') - 0.1, [("SCHREIB'S IN DIE", 32, SLAB, P['ink']), ('KOMMENTARE', 50, SLAB, P['red'])], 540, 510, 2)
    if T >= GAP_AT:
        hourglass(ctx, 900, 760, clamp((T - GAP_AT) / GAP), pop(T, GAP_AT))


def sc_answer(ctx, T, t0):
    side_world(ctx, T)
    cast(ctx, T)
    worker(ctx, 'shelly', 560, PATH_Y, 1.85, T, 'open', {'R': (30, -150)}, face=0.2)
    card(ctx, T, t0 + 0.05, [('DIE LÖSUNG', 80, SLAB, P['ink'])], 540, 300, -2)
    t_d = TW('dreieck') - 0.4
    if T >= t_d:
        k = back_out(T, t_d, t_d + 0.35, 1.8)
        ctx.save()
        ctx.translate(540, 700)
        ctx.scale(k, k)
        poly(ctx, [(-150, 110), (150, 110), (-150, -150)], alpha(hexc('#FFE27A'), 0.95))
        line(ctx, -150, 110, 150, 110, 8, P['ink'])
        line(ctx, -150, 110, -150, -150, 8, P['ink'])
        line(ctx, -150, -150, 150, 110, 8, P['ink'])
        ctx.restore()
        card(ctx, T, t_d, [('EIN DREIECK!', 60, SLAB, P['red'])], 540, 940, 2)


def top_shelly(ctx, x, T, walk=None, arms=None, expr='smile'):
    worker(ctx, 'shelly', x, YN + 40, 0.95, T, expr, arms, walk=walk, face=0.6 if walk is not None else 0.0)


def sc_top(ctx, T, t0):
    t_st = TW('stellt') - 0.2
    t_mu = TW('muschel', 0, after=nw('punkt')) - 0.3
    t_wa = TW('läuft', 1) - 0.2
    t_bl = TW('blick') - 0.2
    t_45 = TW('fünfundvierzig') - 0.3
    k_in = ease(T, t0, t0 + 0.8)
    top_world(ctx, T)
    dashed(ctx, X0, YN, PALM_T[0], PALM_T[1], 7, C['white'], ease(T, t_st + 0.4, t_st + 1.4))
    if T >= t_mu:
        shell_marker(ctx, X0, YN + 6, pop(T, t_mu) * 1.3)
        label(ctx, 'START', X0, YN + 110, 30, C['white'], hexc('#2B2F4A'), pop(T, t_mu + 0.2))
    k = ease(T, t_wa, t_bl)
    sx = lerp(X0 + 40, XE, k)
    if T >= t_bl:
        dashed(ctx, XE, YN, PALM_T[0], PALM_T[1], 7, hexc('#FFE27A'), ease(T, t_bl, t_bl + 1.0))
    angle_arc(ctx, XE, YN, math.radians(180), math.radians(225), 90, ease(T, t_45, t_45 + 0.5), P['red'], '45°', XE - 150, YN - 50)
    top_shelly(ctx, sx, T, walk=T * 9 if 0 < k < 1 else None)
    card(ctx, T, t0 + 0.05, [('VON OBEN', 50, SLAB, P['ink'])], 540, 300, -2)
    if T >= t_st:
        card(ctx, T, t_st, [('GENAU GEGENÜBER', 44, SLAB, P['ink']), ('DER PALME', 50, SLAB, hexc('#2F8A4A'))], 540, 300, 2)
    if T >= t_bl:
        card(ctx, T, t_bl, [('BLICK ZUR PALME', 44, SLAB, P['ink']), ('= 45° ZUM UFER', 52, SLAB, P['red'])], 540, 300, -2)


def sc_fold(ctx, T, t0):
    t_f = TW('faltet') - 0.2
    t_s = TW('schon') - 0.2
    t_p = TW('peilt') - 0.3
    if T < t_p:
        rect(ctx, 0, 0, W, H, hexc('#F3E2B6'))
        vgrad(ctx, 0, 0, W, 900, [(0, hexc('#BFE6F7')), (1, hexc('#FFE9C2'))])
        worker(ctx, 'shelly', 300, 1700, 2.6, T, 'think' if T < t_f else 'open', {'R': (46, -120)}, face=0.4)
        fold = ease(T, t_f + 0.2, t_f + 1.6)
        k = back_out(T, t0, t0 + 0.35, 1.8)
        ctx.save()
        ctx.translate(680, 860)
        ctx.scale(k, k)
        circle(ctx, 8, 12, 300, alpha(C['shadow'], 0.3))
        circle(ctx, 0, 0, 300, C['white'])
        note(ctx, 0, 0, 2.2, fold, 0.0, angle_mark=T >= t_s)
        ctx.restore()
        card(ctx, T, t0 + 0.05, [('KEIN GERÄT NÖTIG', 50, SLAB, P['ink'])], 540, 300, -2)
        if T >= t_f:
            card(ctx, T, t_f, [('QUADRAT FALTEN', 46, SLAB, P['ink']), ('= 45°', 70, SLAB, P['red'])], 540, 300, 2)
        return
    # Peilen: Blick über die Zettelkante zur Palme
    def d():
        side_world(ctx, T)
    zoomed(ctx, PALM_X, FAR_Y - 150, 1.8, d)
    crosshair(ctx, 540 + 16 * 1.8, H / 2, 110, ease(T, t_p, t_p + 0.5), P['red'])
    ctx.save()
    ctx.translate(140, 1600)
    ctx.rotate(-0.1)
    note(ctx, 0, 0, 3.2, 1.0, 0.0)
    ctx.restore()
    line(ctx, 140 - 3.2 * 80, 1600 - 3.2 * 80 + 30, 540 + 29, H / 2, 6, alpha(hexc('#FFE27A'), 0.8 * ease(T, t_p + 0.3, t_p + 0.8)))
    card(ctx, T, t_p, [('UND PEILT', 44, SLAB, P['ink']), ('DIE PALME AN', 52, SLAB, hexc('#2F8A4A'))], 540, 300, -2)


def triangle_base(ctx, T, kf, eq=0.0, tape_k=0.0, show_w=0.0):
    top_world(ctx, T)
    if kf > 0:
        poly(ctx, [(X0, YN), (XE, YN), PALM_T], alpha(hexc('#FFE27A'), 0.45 * kf))
    line(ctx, X0, YN, PALM_T[0], PALM_T[1], 7, C['white'])
    line(ctx, XE, YN, PALM_T[0], PALM_T[1], 7, hexc('#FFE27A'))
    line(ctx, X0, YN, XE, YN, 7, C['white'])
    shell_marker(ctx, X0, YN + 6, 1.3)
    top_shelly(ctx, XE, T)
    if eq > 0:
        tick(ctx, X0, YN, PALM_T[0], PALM_T[1])
        tick(ctx, X0, YN, XE, YN)
    if tape_k > 0:
        xk = lerp(X0, XE, tape_k)
        rect(ctx, X0, YN + 52, xk - X0, 22, hexc('#F7E27A'))
        for i in range(int((xk - X0) / 18)):
            line(ctx, X0 + i * 18, YN + 52, X0 + i * 18, YN + (60 if i % 2 else 66), 2, C['ink'])
        tape(ctx, xk + 30, YN + 60, 0.55)


def sc_triangle(ctx, T, t0):
    t_sp = TW('startpunkt') - 0.2
    t_pa = TW('palme', 0, after=nw('startpunkt')) - 0.2
    t_so = TW('standort') - 0.2
    t_dr = TW('dreieck', 0, after=nw('rechtwinkeliges') - 1) - 0.4
    t_45 = TW('fünfundvierzig', 0, after=nw('weil')) - 0.3
    t_gl = TW('beiden', 0, after=nw('weil')) - 0.2
    triangle_base(ctx, T, ease(T, t_dr, t_dr + 0.6), eq=1.0 if T >= t_gl + 0.6 else 0.0)
    circle(ctx, X0, YN, 34 * pop(T, t_sp), alpha(P['red'], 0.6))
    circle(ctx, PALM_T[0], PALM_T[1], 50 * pop(T, t_pa), alpha(P['red'], 0.5))
    circle(ctx, XE, YN, 34 * pop(T, t_so), alpha(P['red'], 0.6))
    right_angle(ctx, X0, YN, ease(T, t_dr, t_dr + 0.4), 44)
    angle_arc(ctx, XE, YN, math.radians(180), math.radians(225), 90, ease(T, t_45, t_45 + 0.4), P['red'], '45°', XE - 150, YN - 50)
    angle_arc(ctx, PALM_T[0], PALM_T[1], math.radians(45), math.radians(90), 90, ease(T, t_45 + 0.6, t_45 + 1.0), P['red'], '45°',
              PALM_T[0] + 90, PALM_T[1] + 140)
    card(ctx, T, t0 + 0.05, [('JETZT PASS AUF!', 56, SLAB, P['ink'])], 540, 300, -2)
    if T >= t_dr:
        card(ctx, T, t_dr, [('RECHTWINKLIGES', 46, SLAB, P['ink']), ('DREIECK', 70, SLAB, P['red'])], 540, 300, 2)
    if T >= t_gl:
        card(ctx, T, t_gl, [('45°: BEIDE SEITEN', 42, SLAB, P['ink']), ('GLEICH LANG!', 64, SLAB, P['red'])], 540, 300, -2)


def sc_measure(ctx, T, t0):
    t_m = TW('misst', 1) - 0.2
    t_25 = TW('fünfundzwanzig', 1) - 0.3
    t_br = TW('brücke', 0, after=nw('fünfundzwanzig', 1)) - 0.3
    if T < t_br:
        triangle_base(ctx, T, 1.0, 1.0, ease(T, t_m, t_25), 1.0)
        if T >= t0 + 0.6:
            label(ctx, 'GELAUFEN', (X0 + XE) / 2, YN - 60, 34, C['white'], hexc('#2B2F4A'), pop(T, t0 + 0.6))
            label(ctx, 'FLUSSBREITE', X0 - 10, (YN + PALM_T[1]) / 2, 34, C['white'], hexc('#2B2F4A'), pop(T, t0 + 1.2), -math.pi / 2)
        if T >= t_25:
            label(ctx, '25 M', (X0 + XE) / 2, YN + 150, 64, C['white'], P['red'], pop(T, t_25))
            label(ctx, '= 25 M', X0 + 150, (YN + PALM_T[1]) / 2 + 40, 64, C['white'], P['red'], pop(T, t_25 + 0.4))
        card(ctx, T, t0 + 0.05, [('GELAUFEN', 46, SLAB, P['ink']), ('= FLUSSBREITE', 56, SLAB, P['red'])], 540, 300, -2)
        return
    k = ease(T, t_br, t_br + 2.0)
    side_world(ctx, T, br='build', bk=k)
    cast(ctx, T, expr={'sophia': 'open', 'laura': 'open'}, arms={'bert': (20, -150), 'sophia': (40, -150), 'laura': (40, -150)})
    worker(ctx, 'shelly', 560, PATH_Y, 1.85, T, 'open', {'R': (30, -150 + math.sin(T * 8) * 10), 'L': (-30, -150)}, face=0.2)
    card(ctx, T, t_br, [('DIE BRÜCKE', 50, SLAB, P['ink']), ('KANN GEBAUT WERDEN!', 50, SLAB, hexc('#2F8A4A'))], 540, 300, -2)


def sc_you(ctx, T, t0):
    side_world(ctx, T, br='whole')
    cast(ctx, T)
    worker(ctx, 'shelly', 560, PATH_Y, 1.85, T, 'smile', {'R': (8, -112)}, face=0.2)
    card(ctx, T, t0 + 0.05, [('WÄRST DU AUFS', 44, SLAB, P['ink']), ('DREIECK GEKOMMEN?', 54, SLAB, P['red'])], 540, 300, -2)
    if T >= TW("schreib's") - 0.1:
        card(ctx, T, TW("schreib's") - 0.1, [('IN DIE KOMMENTARE!', 36, SLAB, P['red'])], 540, 520, 2)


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
    side_world(ctx, T, br='whole')
    cast(ctx, T)
    worker(ctx, 'shelly', 560, PATH_Y, 1.85, T, 'open', {'R': (32, -140 + math.sin(T * 8) * 10)}, face=0.2)
    card(ctx, T, TW('wohnst') - 0.6, [('WOHNST DU SCHON IN', 34, TYPE, P['ink']), ('MUSCHELTAL?', 80, SLAB, P['ink'])], 540, 300, -2)
    tf = TW('folge') - 0.05
    tap = TW('namen') + 0.5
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
    hut(ctx, T, TW('hütte') - 0.2, 800, 1000)


def badge(ctx, T, lab, col, t0):
    if not UI_ON[0]:
        return
    k = back_out(T, t0, t0 + 0.3, 2.0) if T < t0 + 0.3 else 1.0
    if k <= 0.01:
        return
    ctx.save()
    ctx.translate(190, 175)
    ctx.rotate(math.radians(-4))
    ctx.scale(k, k)
    tw = text_size(ctx, lab, 44, SLAB)[0]
    w = tw + 96
    fill_rrect(ctx, -w / 2 + 5, -32, w, 80, 14, alpha(C['shadow'], 0.35))
    fill_rrect(ctx, -w / 2, -40, w, 80, 14, col)
    circle(ctx, -w / 2 + 38, 0, 20, C['white'])
    text(ctx, '?' if lab == 'RÄTSEL' else '!', -w / 2 + 38, 1, 30, col, font=SLAB)
    text(ctx, lab, 24, 2, 44, C['white'], font=SLAB)
    ctx.restore()


SC = [
    ('hook', 0.0, sc_hook),
    ('storm', nw('in') - 0.1, sc_storm),
    ('team', nw('shelly', 0, after=nw('arzt')) - 0.1, sc_team),
    ('problems', nw('die', 0, after=nw('fluss', 1)) - 0.1, sc_problems),
    ('sides', nw('auf', 0, after=nw('tasche')) - 0.1, sc_sides),
    ('argue', nw('muschelbert', 1) - 0.1, sc_argue),
    ('palm', nw('sie', 0, after=nw('verlieren')) - 0.1, sc_palm),
    ('question', nw('wie', 0, after=nw('gerät')) - 0.1, sc_question),
    ('answer', TW('hier') - 0.1, sc_answer),
    ('top', TW('zuerst') - 0.1, sc_top),
    ('fold', TW('dafür') - 0.1, sc_fold),
    ('triangle', TW('jetzt') - 0.1, sc_triangle),
    ('measure', TW('die', 0, after=nw('lang', 0, after=nw('gleich'))) - 0.1, sc_measure),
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
    elif T < SC[-1][1]:
        badge(ctx, T, 'LÖSUNG', hexc('#2F8A4A'), t_sol)
