"""Muschelbert und die Tiefkühltruhe – Rätsel in Muscheltal (Muschel im Eisbecher)."""
import json, math, os, random, re
import cairo
from draw import *
from chars import shelly
import retro
from retro import P, SLAB, TYPE
from figs import man

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
NEW = json.load(open(f'{ROOT}/audio/vo_words.json'))


def _norm(w):
    w = re.sub(r"[^\wäöüß']", '', w.lower()).replace('ß', 'ss')
    return {'shelley': 'shelly', 'werst': 'wärst', 'freht': 'friert'}.get(w, w)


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


INK = hexc('#2A1B12')
ICE, ICE2 = hexc('#D8F1FF'), hexc('#A9DDF5')
WATER, WATER2 = hexc('#6EC1E4'), hexc('#3E97C8')


# ---------------------------------------------------------------- Kamera
def zoomed(ctx, cx, cy, z, draw):
    ctx.save()
    ctx.translate(W / 2, H / 2)
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)
    draw()
    ctx.restore()


def cam_path(T, keys):
    if T <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if T <= b[0]:
            k = ease(T, a[0], b[0])
            return (lerp(a[1], b[1], k), lerp(a[2], b[2], k), math.exp(lerp(math.log(a[3]), math.log(b[3]), k)))
    return keys[-1][1:]


# ---------------------------------------------------------------- Requisiten
def shell(ctx, x, y, s, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    ellipse(ctx, 2, 14, 30, 6, alpha(C['shadow'], 0.18))
    ctx.move_to(0, 12)
    n = 9
    for j in range(n + 1):
        a = math.radians(195 + j * 150 / n)
        ctx.line_to(math.cos(a) * 30, math.sin(a) * 30 + 8)
    ctx.close_path()
    g = cairo.LinearGradient(0, -24, 0, 12)
    g.add_color_stop_rgba(0, *hexc('#FFD6E2'))
    g.add_color_stop_rgba(1, *hexc('#F28DB2'))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(2.5)
    src(ctx, hexc('#C8507E'))
    ctx.stroke()
    for j in range(1, n):
        a = math.radians(195 + j * 150 / n)
        line(ctx, 0, 11, math.cos(a) * 27, math.sin(a) * 27 + 8, 1.8, alpha(hexc('#C8507E'), 0.7))
    poly(ctx, [(-8, 11), (8, 11), (5, 17), (-5, 17)], hexc('#E2669A'))
    ctx.restore()


def cup(ctx, x, y, s, level=0.75, frozen=1.0, shell_y=None, shell_on=True, T=0.0, label=None):
    """Glasbecher, Unterkante (x, y). frozen 0..1 (Wasser -> Eis). shell_y: 0 = Boden, 1 = Oberfläche."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    wt, wb, h = 110, 84, 260
    ellipse(ctx, 0, 6, 110, 16, alpha(C['shadow'], 0.2))
    body = [(-wb, 0), (wb, 0), (wt, -h), (-wt, -h)]
    poly(ctx, body, alpha(hexc('#EAF6FF'), 0.35))
    lv = level * (h - 16)
    top_w = lerp(wb, wt, lv / h)
    fill = [(-wb + 6, -6), (wb - 6, -6), (top_w - 6, -lv), (-top_w + 6, -lv)]
    g = cairo.LinearGradient(-wt, 0, wt, 0)
    c0 = mixc(WATER, ICE, frozen)
    c1 = mixc(WATER2, ICE2, frozen)
    g.add_color_stop_rgba(0, *c1)
    g.add_color_stop_rgba(0.45, *c0)
    g.add_color_stop_rgba(1, *c1)
    poly(ctx, fill)
    ctx.set_source(g)
    ctx.fill()
    ellipse(ctx, 0, -lv, top_w - 6, 10, mixc(hexc('#A6DCF5'), hexc('#F2FBFF'), frozen))
    if frozen > 0.3:
        r = random.Random(5)
        for i in range(9):
            x0, y0 = r.uniform(-60, 60), r.uniform(-lv + 20, -20)
            ctx.move_to(x0, y0)
            for j in range(3):
                x0 += r.uniform(-24, 24)
                y0 += r.uniform(-24, 24)
                ctx.line_to(x0, max(-lv + 10, min(-10, y0)))
            ctx.set_line_width(2.2)
            src(ctx, alpha(C['white'], 0.75 * frozen))
            ctx.stroke()
        for i in range(14):
            circle(ctx, r.uniform(-60, 60), r.uniform(-lv + 15, -15), r.uniform(1.5, 3.5), alpha(C['white'], 0.6 * frozen))
    else:
        r = random.Random(int(T * 4))
        for i in range(5):
            bx = r.uniform(-50, 50)
            by = -((T * 60 + i * 50) % lv)
            circle(ctx, bx, by, 3, alpha(C['white'], 0.5 * (1 - frozen)))
    if shell_on:
        sy = shell_y if shell_y is not None else 1.0
        yy = lerp(-14, -lv - 2, sy)
        shell(ctx, 0, yy, 1.15, math.sin(T * 3) * 0.05 * (1 - frozen))
    # Glaskanten + Glanz
    poly(ctx, body)
    ctx.set_line_width(5)
    src(ctx, alpha(hexc('#BFD9EA'), 0.9))
    ctx.stroke()
    poly(ctx, [(-wt + 18, -h + 14), (-wt + 34, -h + 14), (-wb + 26, -16), (-wb + 12, -16)], alpha(C['white'], 0.55))
    ellipse(ctx, 0, -h, wt, 12, alpha(hexc('#EAF6FF'), 0.5))
    ctx.new_sub_path()
    ctx.save()
    ctx.scale(1, 12 / wt)
    ctx.arc(0, -h * wt / 12, wt, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_line_width(4)
    src(ctx, alpha(hexc('#BFD9EA'), 0.9))
    ctx.stroke()
    ctx.restore()


def tag(ctx, s, x, y, col, k=1.0, left=True):
    if k <= 0.01 or not UI_ON[0]:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(k, 0.01), max(k, 0.01))
    tw = text_size(ctx, s, 34, SLAB)[0]
    w = tw + 44
    xx = 0 if left else -w
    poly(ctx, [(xx - 18 if left else xx + w + 18, 0), (xx + (0 if left else w), -26), (xx + (0 if left else w), 26)], col)
    fill_rrect(ctx, xx, -30, w, 60, 30, col)
    text(ctx, s, xx + w / 2, 1, 34, C['white'], font=SLAB)
    ctx.restore()


def display(ctx, x, y, s, temp, on=True, warn=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    fill_rrect(ctx, -90, -40, 180, 80, 14, hexc('#1E2430'))
    fill_rrect(ctx, -82, -32, 164, 64, 10, hexc('#0E1218'))
    if on:
        col = hexc('#FF4A4A') if warn else hexc('#5CFF8A')
        circle(ctx, 0, 0, 60, alpha(col, 0.12))
        text(ctx, temp, 0, 2, 50, col, font=SLAB)
    ctx.restore()


def freezer(ctx, x, y, w, h, lid=0.0, temp='-18°', on=True, warn=False, contents=None):
    """Gefriertruhe, linke untere Ecke (x, y). lid 0..1 öffnet den Deckel nach hinten."""
    ellipse(ctx, x + w / 2, y + 6, w * 0.55, 16, alpha(C['shadow'], 0.22))
    if lid > 0.05:
        fill_rrect(ctx, x + 14, y - h - 4, w - 28, 40, 8, hexc('#B9C6D2'))
        if contents:
            contents(x, y - h)
    g = cairo.LinearGradient(x, 0, x + w, 0)
    g.add_color_stop_rgba(0, *hexc('#E9EEF3'))
    g.add_color_stop_rgba(0.5, *hexc('#FFFFFF'))
    g.add_color_stop_rgba(1, *hexc('#D7DFE7'))
    rrect(ctx, x, y - h, w, h, 18)
    ctx.set_source(g)
    ctx.fill()
    rrect(ctx, x, y - h, w, h, 18)
    ctx.set_line_width(4)
    src(ctx, hexc('#AEB9C4'))
    ctx.stroke()
    rect(ctx, x + 10, y - 16, w - 20, 10, hexc('#C8D1DA'))
    fill_rrect(ctx, x + w * 0.28, y - h + 40, w * 0.44, 18, 9, hexc('#AEB9C4'))
    display(ctx, x + w - 90, y - h + 120, 0.7, temp, on, warn)
    # Deckel
    lh = 46
    if lid < 0.05:
        fill_rrect(ctx, x - 6, y - h - lh + 8, w + 12, lh, 14, hexc('#F7FAFC'))
        rrect(ctx, x - 6, y - h - lh + 8, w + 12, lh, 14)
        ctx.set_line_width(4)
        src(ctx, hexc('#AEB9C4'))
        ctx.stroke()
    else:
        hh = lerp(lh, 200, lid)
        poly(ctx, [(x - 6, y - h + 6), (x + w + 6, y - h + 6), (x + w - 10, y - h - hh), (x + 10, y - h - hh)], hexc('#F4F8FB'))
        poly(ctx, [(x + 6, y - h), (x + w - 6, y - h), (x + w - 16, y - h - hh + 20), (x + 16, y - h - hh + 20)], alpha(hexc('#DDE7EF'), 0.6))


def food_items(ctx, x, y, w, frost=1.0, take=()):
    """Inhalt der Truhe (von oben sichtbar), Oberkante y."""
    items = [('fisch', x + 40, y - 40), ('pizza', x + 170, y - 36), ('erbsen', x + 300, y - 44)]
    for name, ix, iy in items:
        if name in take:
            continue
        food(ctx, name, ix, iy, 1.0, frost)


def food(ctx, name, x, y, s, frost=1.0, thaw=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    if name == 'fisch':
        fill_rrect(ctx, -10, -40, 120, 70, 8, hexc('#2F6FC4'))
        fill_rrect(ctx, -2, -32, 104, 22, 6, hexc('#F2C94A'))
        text(ctx, 'FISCH', 50, -21, 18, hexc('#2F6FC4'), font=SLAB)
        for i in range(3):
            fill_rrect(ctx, 6 + i * 32, -2, 26, 14, 5, hexc('#E0A050'))
    elif name == 'pizza':
        circle(ctx, 50, 0, 50, hexc('#F2C27A'))
        circle(ctx, 50, 0, 42, hexc('#E2553A'))
        for a, r in ((0.3, 22), (2.0, 26), (4.0, 18), (5.2, 28)):
            circle(ctx, 50 + math.cos(a) * r, math.sin(a) * r, 7, hexc('#F7E6A8'))
            circle(ctx, 50 + math.cos(a + 1) * r * 0.7, math.sin(a + 1) * r * 0.7, 5, hexc('#5A8A3A'))
    elif name == 'erbsen':
        ctx.move_to(0, -44)
        ctx.curve_to(40, -54, 80, -54, 110, -44)
        ctx.line_to(104, 36)
        ctx.curve_to(70, 44, 30, 44, 4, 36)
        ctx.close_path()
        src(ctx, hexc('#3FA05A'))
        ctx.fill()
        for i in range(5):
            circle(ctx, 24 + (i % 3) * 22, -6 + (i // 3) * 20, 9, hexc('#9BE07A'))
        text(ctx, 'ERBSEN', 55, -28, 16, C['white'], font=SLAB)
    if frost > 0:
        r = random.Random(hash(name) % 100)
        for i in range(10):
            circle(ctx, r.uniform(0, 100), r.uniform(-40, 30), r.uniform(1.5, 4), alpha(C['white'], 0.7 * frost))
    if thaw > 0:
        for i in range(3):
            yy = 30 + ((thaw * 120 + i * 40) % 80)
            circle(ctx, 20 + i * 30, yy, 5, alpha(WATER, 0.8))
    ctx.restore()


def bin_(ctx, x, y, lid=0.0):
    ellipse(ctx, x, y + 4, 70, 12, alpha(C['shadow'], 0.2))
    poly(ctx, [(x - 62, y - 200), (x + 62, y - 200), (x + 54, y), (x - 54, y)], hexc('#5A626E'))
    for i in range(4):
        line(ctx, x - 40 + i * 27, y - 180, x - 36 + i * 25, y - 20, 4, hexc('#4A515C'))
    circle(ctx, x - 40, y, 12, hexc('#2A2E36'))
    ctx.save()
    ctx.translate(x - 66, y - 200)
    ctx.rotate(-lid * 1.3)
    fill_rrect(ctx, 0, -18, 132, 22, 8, hexc('#4A515C'))
    ctx.restore()


def watering_can(ctx, x, y, s, tilt=0.0, T=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(tilt)
    ctx.scale(s, s)
    fill_rrect(ctx, -30, -30, 60, 50, 12, hexc('#4FB3A9'))
    line(ctx, 26, -10, 70, -38, 8, hexc('#4FB3A9'))
    ctx.new_sub_path()
    ctx.arc(0, -34, 20, math.pi, 2 * math.pi)
    ctx.set_line_width(6)
    src(ctx, hexc('#3C8F87'))
    ctx.stroke()
    ctx.restore()
    if tilt > 0.3:
        for i in range(8):
            d = (T * 3 + i / 8) % 1.0
            px = x + 70 * s * math.cos(tilt) + 30 * d
            py = y - 38 * s + 70 * s * math.sin(tilt) + d * 120
            circle(ctx, px, py, 4, alpha(hexc('#7FD0F0'), 1 - d))


def flower(ctx, x, y, col, T, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    poly(ctx, [(-34, 0), (34, 0), (26, 50), (-26, 50)], hexc('#D9744A'))
    rect(ctx, -38, -6, 76, 12, hexc('#E88A5A'))
    for i, (dx, hh) in enumerate(((-16, 70), (0, 90), (16, 64))):
        sw = math.sin(T * 2 + i) * 4
        line(ctx, dx, 0, dx + sw, -hh, 4, hexc('#3B8A4A'))
        for k in range(5):
            a = k / 5 * math.pi * 2 + T * 0.3
            circle(ctx, dx + sw + math.cos(a) * 10, -hh + math.sin(a) * 10, 8, col)
        circle(ctx, dx + sw, -hh, 6, hexc('#FFD23F'))
    ctx.restore()


def suitcase(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    fill_rrect(ctx, -46, -110, 92, 110, 14, hexc('#D8302E'))
    for i in range(3):
        line(ctx, -26 + i * 26, -100, -26 + i * 26, -10, 4, alpha(hexc('#A82420'), 0.8))
    line(ctx, -14, -110, -14, -150, 6, hexc('#3A3F4F'))
    line(ctx, 14, -110, 14, -150, 6, hexc('#3A3F4F'))
    line(ctx, -14, -150, 14, -150, 6, hexc('#3A3F4F'))
    circle(ctx, -30, 4, 8, INK)
    circle(ctx, 30, 4, 8, INK)
    shell(ctx, 18, -60, 0.45)
    ctx.restore()


def wall_clock(ctx, x, y, r, T, speed=1.0):
    circle(ctx, x + 4, y + 6, r, alpha(C['shadow'], 0.2))
    circle(ctx, x, y, r, C['white'])
    ctx.new_sub_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_line_width(r * 0.12)
    src(ctx, INK)
    ctx.stroke()
    for i in range(12):
        a = i * math.pi / 6
        line(ctx, x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8, x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9, 3, INK)
    a1 = T * 0.2 * speed - math.pi / 2
    a2 = T * 2.4 * speed - math.pi / 2
    line(ctx, x, y, x + math.cos(a1) * r * 0.5, y + math.sin(a1) * r * 0.5, r * 0.09, INK)
    line(ctx, x, y, x + math.cos(a2) * r * 0.75, y + math.sin(a2) * r * 0.75, r * 0.06, INK)
    circle(ctx, x, y, r * 0.08, P['red'])


def calendar(ctx, T, t0, x, y, day):
    if T < t0 or not UI_ON[0]:
        return
    k = back_out(T, t0, t0 + 0.3, 1.8)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(-4))
    ctx.scale(max(k, 0.01), max(k, 0.01))
    fill_rrect(ctx, -110 + 6, -120 + 10, 220, 240, 14, alpha(C['shadow'], 0.3))
    fill_rrect(ctx, -110, -120, 220, 240, 14, C['white'])
    fill_rrect(ctx, -110, -120, 220, 64, 14, P['red'])
    rect(ctx, -110, -80, 220, 24, P['red'])
    text(ctx, 'TAG', 0, -88, 34, C['white'], font=SLAB)
    text(ctx, str(day), 0, 30, 110, INK, font=SLAB)
    ctx.restore()


# ---------------------------------------------------------------- Welt: Hütte im Aufschnitt + Garten
FLOOR = 1420
DOOR0 = 760


def world(ctx, T, night=False, lid=0.0, temp='-18°', disp_on=True, warn=False, take=(), bin_lid=0.0, bert_pos=None,
          shelly_pos=None, extra=None):
    # Garten (rechts)
    vgrad(ctx, DOOR0, -400, 1700, FLOOR + 400, [(0, hexc('#7EC8F0') if not night else hexc('#1A2150')), (1, hexc('#CFEFFF') if not night else hexc('#3A3F7A'))])
    if not night:
        circle(ctx, 1500, 260, 70, alpha(hexc('#FFF3B0'), 0.6))
        circle(ctx, 1500, 260, 48, hexc('#FFE27A'))
        for i, (cx, cy, s_) in enumerate([(1150, 300, 50), (1550, 520, 40)]):
            cloud_shape(ctx, cx + (T * 10) % 80, cy, s_, alpha(C['white'], 0.9))
    rect(ctx, DOOR0, 900, 1700, 120, hexc('#3EB4D3') if not night else hexc('#1E3A6A'))
    for i in range(10):
        xx = DOOR0 + (i * 97 + T * 30) % 900
        line(ctx, xx, 930 + (i % 3) * 25, xx + 40, 930 + (i % 3) * 25, 3, alpha(C['white'], 0.5))
    rect(ctx, DOOR0, 1010, 1700, 80, hexc('#F3D9A4'))
    rect(ctx, DOOR0, 1090, 1700, 1600, hexc('#8FCB5A') if not night else hexc('#3E6A3A'))
    for gx in range(DOOR0, 2600, 40):
        line(ctx, gx, 1100, gx - 6, 1080 + math.sin(T * 2 + gx) * 3, 4, hexc('#6FB04A'))
    rect(ctx, DOOR0, FLOOR - 20, 1700, 40, hexc('#C9B48E'))
    fill_rrect(ctx, 1140, FLOOR - 40, 220, 40, 20, hexc('#D9C49A'))
    for i, (fx, col) in enumerate(((870, '#F28DB2'), (1230, '#FFB23F'), (1330, '#9A7AE0'), (1440, '#E8467C'))):
        flower(ctx, fx, FLOOR + 20, hexc(col), T, 0.9)
    # Hütte innen (links)
    g = cairo.LinearGradient(0, 0, DOOR0, 0)
    g.add_color_stop_rgba(0, *hexc('#C98B5A'))
    g.add_color_stop_rgba(1, *hexc('#D9A06E'))
    ctx.rectangle(-400, -400, DOOR0 + 400, FLOOR + 400)
    ctx.set_source(g)
    ctx.fill()
    for i in range(-400, DOOR0, 70):
        line(ctx, i, 0, i, FLOOR, 3, alpha(hexc('#9A6438'), 0.5))
    for j in range(8):
        for i in range(-400, DOOR0, 70):
            if (i // 70 + j) % 3 == 0:
                line(ctx, i + 10, 160 + j * 160, i + 60, 160 + j * 160, 2, alpha(hexc('#9A6438'), 0.3))
    # Fenster mit Meerblick
    fill_rrect(ctx, 220, 380, 300, 260, 16, hexc('#7A4E2E'))
    vgrad(ctx, 236, 396, 268, 228, [(0, hexc('#9AD8F5') if not night else hexc('#1A2150')), (0.62, hexc('#CFEFFF') if not night else hexc('#2E3577')),
                                     (0.63, hexc('#3EB4D3') if not night else hexc('#1E3A6A')), (1, hexc('#1E8FB8') if not night else hexc('#142A50'))])
    line(ctx, 370, 396, 370, 624, 8, hexc('#7A4E2E'))
    line(ctx, 236, 510, 504, 510, 8, hexc('#7A4E2E'))
    rect(ctx, 210, 636, 320, 22, hexc('#8A5A3A'))
    shell(ctx, 300, 630, 0.6)
    shell(ctx, 440, 632, 0.5, 0.3)
    # Regal mit Muscheln
    rect(ctx, -280, 520, 360, 18, hexc('#8A5A3A'))
    for i in range(4):
        shell(ctx, -240 + i * 90, 516, 0.55, i * 0.2)
    wall_clock(ctx, -120, 300, 70, T)
    # Lampe
    line(ctx, 420, 0, 420, 150, 4, INK)
    poly(ctx, [(380, 150), (460, 150), (440, 120), (400, 120)], hexc('#3A3F4F'))
    circle(ctx, 420, 160, 14, hexc('#FFE6A8'))
    circle(ctx, 420, 160, 60, alpha(hexc('#FFE6A8'), 0.25))
    # Boden + Teppich
    rect(ctx, -400, FLOOR, DOOR0 + 400, 1400, hexc('#B9B2A6'))
    for i in range(-400, DOOR0, 90):
        line(ctx, i, FLOOR, i - 40, H + 200, 2, alpha(hexc('#9A9488'), 0.6))
    line(ctx, -400, FLOOR + 120, DOOR0, FLOOR + 120, 2, alpha(hexc('#9A9488'), 0.6))
    ellipse(ctx, 400, FLOOR + 160, 300, 60, hexc('#2F8A86'))
    ellipse(ctx, 400, FLOOR + 160, 260, 46, hexc('#3FA6A0'))
    ellipse(ctx, 400, FLOOR + 160, 200, 32, alpha(hexc('#F3D9A4'), 0.4))
    # Türrahmen
    rect(ctx, DOOR0 - 30, 0, 40, FLOOR, hexc('#8A5A3A'))
    rect(ctx, DOOR0 - 30, 0, 40, FLOOR, alpha(C['shadow'], 0.08))
    # Truhe
    freezer(ctx, -260, FLOOR + 10, 520, 300, lid, temp, disp_on, warn,
            contents=lambda x0, y0: food_items(ctx, x0 + 40, y0 + 10, 440, take=take))
    bin_(ctx, 1050, FLOOR + 40, bin_lid)
    if extra:
        extra()
    if night:
        rect(ctx, -400, 0, 2200, 2400, alpha(hexc('#0B1030'), 0.35))


def bert_fig(ctx, T, x, face=1, walk=None, arm=None, hat=True, y=FLOOR + 10, s=2.4):
    man(ctx, x, y, s, 'bert', walk=walk, face=face, T=T, cap_on=False, arm=arm)
    if hat:
        ctx.save()
        ctx.translate(x + 2 * s * face, y - 150 * s * 0.98)
        ctx.scale(s / 1.8, s / 1.8)
        ellipse(ctx, 0, 0, 66, 14, hexc('#F2D27A'))
        ctx.new_path()
        ctx.arc(0, -4, 36, math.pi, 2 * math.pi)
        ctx.close_path()
        src(ctx, hexc('#F2D27A'))
        ctx.fill()
        rect(ctx, -36, -14, 72, 10, hexc('#E8467C'))
        ctx.restore()


def shelly_fig(ctx, T, x, expr='smile', arms=None, face=-0.5, mirror=True, y=FLOOR + 20, s=2.1):
    shelly(ctx, x, y, s, expr=expr, blink=blink(T), arms=arms, face=face, mirror=mirror)


def badge(ctx, T, lab, col, t0):
    if not UI_ON[0]:
        return
    k = back_out(T, t0, t0 + 0.3, 2.0) if T < t0 + 0.3 else 1.0
    if k <= 0.01:
        return
    ctx.save()
    ctx.translate(180, 175)
    ctx.rotate(math.radians(-4))
    ctx.scale(max(k, 0.01), max(k, 0.01))
    tw = text_size(ctx, lab, 44, SLAB)[0]
    w = tw + 96
    fill_rrect(ctx, -w / 2 + 5, -32, w, 80, 14, alpha(C['shadow'], 0.35))
    fill_rrect(ctx, -w / 2, -40, w, 80, 14, col)
    circle(ctx, -w / 2 + 38, 0, 20, C['white'])
    text(ctx, '?' if lab == 'RÄTSEL' else '!', -w / 2 + 38, 1, 30, col, font=SLAB)
    text(ctx, lab, 24, 2, 44, C['white'], font=SLAB)
    ctx.restore()


# ---------------------------------------------------------------- Nahaufnahme Truhe innen
def macro(ctx, T, frozen=1.0, shell_y=1.0, level=0.72, temp='-18°', on=True, warn=False, thaw_food=0.0, dark=0.0, x=540, s=1.9,
          second=None):
    vgrad(ctx, 0, 0, W, H, [(0, hexc('#EAF6FF')), (0.55, hexc('#D2E8F5')), (1, hexc('#B9D6E8'))])
    r = random.Random(3)
    for i in range(60):
        circle(ctx, r.uniform(0, W), r.uniform(0, H), r.uniform(1, 4), alpha(C['white'], 0.6 * (1 - dark)))
    # Innenwand oben (Truhenrand)
    rect(ctx, 0, 0, W, 230, hexc('#F4F8FB'))
    rect(ctx, 0, 230, W, 16, hexc('#C8D3DD'))
    # Eisboden
    vgrad(ctx, 0, 1300, W, 620, [(0, hexc('#C9E3F2')), (1, hexc('#A9CCE0'))])
    food(ctx, 'pizza', 40, 1420, 1.6, 1.0 - thaw_food * 0.8, thaw_food)
    food(ctx, 'erbsen', 820, 1440, 1.6, 1.0 - thaw_food * 0.8, thaw_food)
    if second is None:
        cup(ctx, x, 1360, s, level, frozen, shell_y, T=T)
    else:
        cup(ctx, 300, 1360, 1.5, level, 1.0, 1.0, T=T)
        cup(ctx, 780, 1360, 1.5, level, 0.0, second, T=T)
    rect(ctx, 0, 1640, W, 280, hexc('#F4F8FB'))
    display(ctx, 820, 1760, 1.4, temp, on, warn)
    if dark > 0:
        rect(ctx, 0, 0, W, H, alpha(hexc('#2A2F3E'), 0.45 * dark))


# ---------------------------------------------------------------- Szenen
def product_card(ctx, T, t0, name, x, y, rot):
    if T < t0 or not UI_ON[0]:
        return
    k = back_out(T, t0, t0 + 0.3, 2.2)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(rot))
    ctx.scale(max(k, 0.01), max(k, 0.01))
    fill_rrect(ctx, -150 + 8, -170 + 12, 300, 340, 22, alpha(C['shadow'], 0.4))
    fill_rrect(ctx, -150, -170, 300, 340, 22, P['paper'])
    food(ctx, name, -75, -40, 1.5, 0.6)
    fill_rrect(ctx, -130, 70, 260, 80, 14, hexc('#2F8A4A'))
    text(ctx, 'HALTBAR', -10, 92, 30, C['white'], font=SLAB)
    text(ctx, 'BIS 2027', -10, 128, 30, C['white'], font=SLAB)
    check_icon(ctx, 100, 110, 24)
    ctx.restore()


def vignette(ctx, a, col=(0.05, 0.02, 0.02)):
    if a <= 0:
        return
    g = cairo.RadialGradient(W / 2, H / 2, 250, W / 2, H / 2, 1150)
    g.add_color_stop_rgba(0, *col, 0)
    g.add_color_stop_rgba(1, *col, a)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()


def sc_hook(ctx, T, t0):
    t_items = [nw('fischstäbchen') - 0.15, nw('pizza') - 0.15, nw('erbsen') - 0.15]
    t_sh = nw('shelly') - 0.2
    t_doch = nw('doch') - 0.1
    lid = 1.0
    took, flying = [], []
    for nm, tt in zip(('fisch', 'pizza', 'erbsen'), t_items):
        if T >= tt:
            took.append(nm)
            if T < tt + 0.8:
                flying.append((nm, ease(T, tt, tt + 0.8)))
    shake = 0.0
    for tt in t_items:
        if tt + 0.75 <= T < tt + 1.0:
            shake = 1 - (T - tt - 0.75) / 0.25
    cx, cy, z = cam_path(T, [(0, 260, 1000, 1.45), (1.6, 300, 1020, 1.3), (3.4, 560, 1060, 0.98), (t_sh - 0.3, 560, 1060, 0.98),
                             (t_sh + 0.3, 880, 1080, 1.35), (t_doch - 0.2, 880, 1080, 1.35), (t_doch + 0.5, 360, 1020, 1.7), (14.0, 380, 1020, 1.8)])
    cx += math.sin(T * 70) * 14 * shake
    cy += math.cos(T * 60) * 10 * shake

    def extra():
        suitcase(ctx, 600, FLOOR + 10, 1.5)
        arm = (30, -150) if (T < 3.2 or flying) else ((20, -100) if T > t_doch else None)
        bert_fig(ctx, T, 380, 1, arm=arm)
        if T < 3.2:
            for i, nm in enumerate(('fisch', 'pizza', 'erbsen')):
                food(ctx, nm, 300 + i * 30, FLOOR - 470 - i * 70 + math.sin(T * 4 + i) * 6, 1.2)
        shelly_fig(ctx, T, 900, 'o' if T >= t_sh else 'smile', {'R': (40, -150), 'L': (-40, -150)} if T >= t_sh else None, face=-0.4)
        for nm, k in flying:
            x = lerp(260, 1050, k)
            y = lerp(FLOOR - 420, FLOOR - 220, k) - math.sin(k * math.pi) * 360
            food(ctx, nm, x - 50, y, 1.3)
    zoomed(ctx, cx, cy, z, lambda: world(ctx, T, lid=lid, take=took if T >= 3.2 else ('fisch', 'pizza', 'erbsen'),
                                         bin_lid=1.0 if flying else 0.0, extra=extra))
    dark = ease(T, t_doch, t_doch + 0.5)
    vignette(ctx, 0.35 + 0.15 * math.sin(T * 6) if T < t_doch else 0.35 + 0.45 * dark)
    if dark > 0:
        rect(ctx, 0, 0, W, H, alpha(hexc('#0B0E24'), 0.35 * dark))
    if T < t_items[0] - 0.1:
        card(ctx, T, 0.1, [('ER WIRFT', 50, SLAB, P['ink']), ('ALLES WEG!', 90, SLAB, P['red'])], 540, 330, -3)
    elif T < t_sh:
        for (nm, tt), (x, rot) in zip(zip(('fisch', 'pizza', 'erbsen'), t_items), ((230, -8), (540, 3), (850, 7))):
            product_card(ctx, T, tt, nm, x, 560, rot)
        if T >= nw('alles') - 0.1:
            card(ctx, T, nw('alles') - 0.1, [('-18° STEINHART GEFROREN', 40, SLAB, hexc('#2F6FC4'))], 540, 300, -2)
        if T >= nw('monatelang') - 0.2:
            card(ctx, T, nw('monatelang') - 0.2, [('ALLES NOCH HALTBAR!', 50, SLAB, hexc('#2F8A4A'))], 540, 860, 2)
    elif T < t_doch:
        card(ctx, T, t_sh, [('BIST DU', 50, SLAB, P['ink']), ('VERRÜCKT?!', 90, SLAB, P['red'])], 540, 360, 3)
    else:
        card(ctx, T, t_doch + 0.2, [('DOCH ER HAT EINEN', 44, SLAB, P['ink']), ('SEHR GUTEN GRUND …', 56, SLAB, P['red'])], 540, 360, -2)


def sc_cruise(ctx, T, t0):
    vgrad(ctx, 0, 0, W, 1000, [(0, hexc('#7EC8F0')), (1, hexc('#CFEFFF'))])
    circle(ctx, 820, 300, 90, alpha(hexc('#FFF3B0'), 0.6))
    circle(ctx, 820, 300, 62, hexc('#FFE27A'))
    for i, (cx, cy, s_) in enumerate([(200, 260, 60), (640, 180, 46)]):
        cloud_shape(ctx, cx + T * 12, cy, s_, alpha(C['white'], 0.9))
    vgrad(ctx, 0, 1000, W, 920, [(0, hexc('#3EB4D3')), (1, hexc('#1677A8'))])
    for i in range(18):
        xx = (i * 97 + T * 40) % (W + 100) - 50
        line(ctx, xx, 1060 + (i % 6) * 120, xx + 60, 1060 + (i % 6) * 120, 4, alpha(C['white'], 0.4))
    k = ease(T, t0, t0 + 3.0)
    sx = lerp(1300, 380, k)
    bob = math.sin(T * 2) * 8
    ctx.save()
    ctx.translate(sx, 1000 + bob)
    poly(ctx, [(-360, -40), (360, -40), (300, 90), (-300, 90)], C['white'])
    rect(ctx, -330, 30, 660, 24, hexc('#1D2A4D'))
    rect(ctx, -260, -150, 480, 110, C['white'])
    rect(ctx, -200, -240, 340, 90, C['white'])
    for i in range(9):
        circle(ctx, -230 + i * 52, -95, 12, hexc('#7FB6D8'))
    for i in range(6):
        circle(ctx, -170 + i * 52, -195, 12, hexc('#7FB6D8'))
    rect(ctx, 80, -330, 70, 100, P['red'])
    rect(ctx, 80, -330, 70, 22, hexc('#1D2A4D'))
    for i in range(3):
        circle(ctx, 115 + (T * 30 + i * 40) % 120 * 0.3, -360 - (T * 30 + i * 40) % 120, 22 + i * 6, alpha(C['white'], 0.7))
    shell(ctx, -300, -10, 0.9)
    ctx.restore()
    for i in range(4):
        line(ctx, sx + 380 + i * 40, 1090 + bob, sx + 440 + i * 60, 1100 + bob, 6, alpha(C['white'], 0.6))
    card(ctx, T, t0 + 0.05, [('3 WOCHEN', 70, SLAB, P['ink']), ('KREUZFAHRT', 70, SLAB, P['red'])], 540, 360, -2)
    calendar(ctx, T, t0 + 0.6, 820, 1560, 21)


def sc_ritual(ctx, T, t0):
    t_f = nw('gefrieren') - 0.4
    t_m = nw('legt') - 0.1
    t_b = nw('stellt') - 0.1
    fr = ease(T, t_f, t_f + 1.0)
    if T < t_m:
        sy = None
        shell_on = False
    else:
        shell_on = True
    vgrad(ctx, 0, 0, W, H, [(0, hexc('#E7C99A')), (1, hexc('#C9A06E'))])
    for i in range(0, W, 70):
        line(ctx, i, 0, i, 1300, 3, alpha(hexc('#9A6438'), 0.4))
    rect(ctx, 0, 1300, W, 620, hexc('#F4F8FB'))
    rect(ctx, 0, 1300, W, 20, hexc('#C8D3DD'))
    display(ctx, 820, 1600, 1.2, '-18°')
    k_in = 1 - ease(T, t_b + 0.2, t_b + 1.1)
    cy_ = lerp(1700, 1300, k_in)
    if k_in > 0:
        ctx.save()
        ctx.rectangle(0, 0, W, 1310)
        ctx.clip()
        sy_ = 1.0
        if shell_on:
            ks = ease(T, t_m, t_m + 0.7)
            cup(ctx, 540, cy_, 1.9, 0.72, fr, 1.0, shell_on=False, T=T)
            shell(ctx, 540, lerp(500, cy_ - 0.72 * 244 * 1.9 - 18, ks), 1.15 * 1.9)
            if ks >= 1 and T < t_b + 0.3:
                tag(ctx, 'OBEN', 760, cy_ - 0.72 * 244 * 1.9, hexc('#2FA35A'), pop(T, t_m + 0.7))
        else:
            cup(ctx, 540, cy_, 1.9, 0.72, fr, shell_on=False, T=T)
        ctx.restore()
    # Hand mit Muschel / Frost-Schneeflocken
    if T < t_f + 1.2 and T >= t_f:
        r = random.Random(1)
        for i in range(18):
            a = r.uniform(0, 6.28)
            d = (T - t_f) * 300
            circle(ctx, 540 + math.cos(a) * d, 900 + math.sin(a) * d * 0.6, 6, alpha(C['white'], 1 - ease(T, t_f, t_f + 1.2)))
    rect(ctx, 0, 0, W, H, alpha(hexc('#F2D9A6'), 0.18))
    card(ctx, T, t0 + 0.05, [('VOR JEDER REISE', 54, SLAB, P['ink'])], 540, 300, -2)
    if T >= t_f:
        card(ctx, T, t_f, [('1. WASSER EINFRIEREN', 40, SLAB, hexc('#2F6FC4'))], 540, 480, 2)
    if T >= t_m:
        card(ctx, T, t_m, [('2. MUSCHEL OBEN DRAUF', 40, SLAB, P['red'])], 540, 620, -2)
    if T >= t_b:
        card(ctx, T, t_b, [('3. ZURÜCK IN DIE TRUHE', 40, SLAB, P['ink'])], 540, 760, 2)


def sc_shelly(ctx, T, t0):
    def extra():
        tilt = 0.6 + math.sin(T * 3) * 0.1
        shelly_fig(ctx, T, 880, 'think' if T > t0 + 1.0 else 'smile', {'L': (-60, -110)}, face=-0.4, mirror=True)
        watering_can(ctx, 800, FLOOR - 210, 1.6, 3.14 - tilt, T)
    zoomed(ctx, 1000, 1060, 1.15, lambda: world(ctx, T, extra=extra))
    day = 1 + int(clamp((T - t0) / 1.8) * 20)
    calendar(ctx, T, t0 + 0.1, 300, 760, day)
    card(ctx, T, t0 + 0.05, [('SHELLY GIESST', 46, SLAB, P['ink']), ('DIE BLUMEN', 46, SLAB, hexc('#2F8A4A'))], 540, 300, -2)
    if T >= t0 + 1.0 and UI_ON[0]:
        for i in range(3):
            kk = pop(T, t0 + 1.0 + i * 0.15)
            ctx.save()
            ctx.translate(800 + i * 60, 900 - i * 80)
            ctx.scale(max(kk, 0.01), max(kk, 0.01))
            fill_rrect(ctx, -30, -34, 60, 68, 10, hexc('#FFD23F'))
            text(ctx, '?', 0, 0, 44, INK, font=SLAB)
            ctx.restore()


def sc_return(ctx, T, t0):
    t_open = nw('öffnet') - 0.1
    t_look = nw('schaut') - 0.1
    t_take = nw('trägt') - 0.1
    lid = ease(T, t_open, t_open + 0.6)
    took, flying = [], []
    for i, nm in enumerate(('fisch', 'pizza', 'erbsen')):
        tt = t_take + i * 0.5
        if T >= tt:
            took.append(nm)
            if T < tt + 0.9:
                flying.append((nm, ease(T, tt, tt + 0.9)))
    kw = ease(T, t0, t0 + 1.0)
    bx = lerp(1100, 380, kw)

    def extra():
        if kw < 1:
            suitcase(ctx, bx + 120, FLOOR + 10, 1.4)
        else:
            suitcase(ctx, 600, FLOOR + 10, 1.5)
        bert_fig(ctx, T, bx, -1 if kw < 1 else 1, walk=T * 9 if kw < 1 else None, arm=(30, -120) if flying else None)
        shelly_fig(ctx, T, 900, 'o' if flying else 'smile', face=-0.4)
        for nm, k in flying:
            x = lerp(200, 1050, k)
            y = lerp(FLOOR - 340, FLOOR - 220, k) - math.sin(k * math.pi) * 360
            food(ctx, nm, x - 50, y, 1.3)
    cx, cy, z = cam_path(T, [(t0, 560, 1060, 0.98), (t_look - 0.2, 280, 1060, 1.25), (t_look + 1.0, 280, 1060, 1.25), (t_take + 0.6, 560, 1060, 0.98)])
    zoomed(ctx, cx, cy, z, lambda: world(ctx, T, lid=lid, take=took, bin_lid=1.0 if flying else 0.0, extra=extra))
    card(ctx, T, t0 + 0.05, [('ZURÜCK VON DER REISE', 46, SLAB, P['ink'])], 540, 300, -2)
    if T >= t_look and UI_ON[0] and T < t_take:
        k = back_out(T, t_look, t_look + 0.3, 1.8)
        ctx.save()
        ctx.translate(780, 760)
        ctx.scale(max(k, 0.01), max(k, 0.01))
        circle(ctx, 6, 10, 170, alpha(C['shadow'], 0.35))
        circle(ctx, 0, 0, 170, C['white'])
        ellipse(ctx, 0, 0, 110, 60, C['white'])
        ctx.new_sub_path()
        ctx.arc(0, 0, 160, 0, 2 * math.pi)
        ctx.clip()
        vgrad(ctx, -170, -170, 340, 340, [(0, hexc('#EAF6FF')), (1, hexc('#B9D6E8'))])
        text(ctx, '?', 0, 0, 160, alpha(INK, 0.8), font=SLAB)
        ctx.restore()
    if T >= t_take:
        card(ctx, T, t_take, [('FISCHSTÄBCHEN, PIZZA,', 38, SLAB, P['ink']), ('ERBSEN: AB IN DEN MÜLL!', 40, SLAB, P['red'])], 540, 480, 2)


def sc_question(ctx, T, t0):
    def extra():
        suitcase(ctx, 600, FLOOR + 10, 1.5)
        bert_fig(ctx, T, 380, 1)
        shelly_fig(ctx, T, 900, 'open', {'R': (40, -150), 'L': (-40, -150)}, face=-0.4)
    zoomed(ctx, 560, 1060, 0.98, lambda: world(ctx, T, lid=1.0, take=('fisch', 'pizza', 'erbsen'), extra=extra))
    card(ctx, T, t0 + 0.05, [('ES IST DOCH ALLES', 44, SLAB, P['ink']), ('GEFROREN!', 70, SLAB, hexc('#2F6FC4'))], 540, 300, -2)
    t_w = nw('warum') - 0.1
    if T >= t_w:
        card(ctx, T, t_w, [('WARUM IN', 40, SLAB, P['ink']), ('DEN MÜLL?', 76, SLAB, P['red'])], 540, 560, 2)
    t_k = nw('schreibt') - 0.1
    if T >= t_k:
        card(ctx, T, t_k, [('IN DIE KOMMENTARE!', 38, SLAB, P['red'])], 540, 790, -2)
    if T >= GAP_AT:
        k = clamp((T - GAP_AT) / GAP)
        sc = pop(T, GAP_AT)
        ctx.save()
        ctx.translate(860, 1060)
        ctx.scale(max(sc, 0.01), max(sc, 0.01))
        rect(ctx, -60, -110, 120, 14, P['wood2'])
        rect(ctx, -60, 96, 120, 14, P['wood2'])
        poly(ctx, [(-48, -96), (48, -96), (6, 0), (48, 96), (-48, 96), (-6, 0)], alpha(hexc('#DFF4FF'), 0.85))
        top = 1 - k
        poly(ctx, [(-40 * top, -90 + 80 * (1 - top)), (40 * top, -90 + 80 * (1 - top)), (4, -6), (-4, -6)], hexc('#E3C58A'))
        poly(ctx, [(-44, 92), (44, 92), (44 * k * 0.6, 92 - 60 * k), (-44 * k * 0.6, 92 - 60 * k)], hexc('#E3C58A'))
        ctx.restore()


def sc_reveal(ctx, T, t0):
    t_u = TW('unten') - 0.2
    macro(ctx, T, 1.0, 0.0 if T >= t_u - 0.6 else 1.0)
    if T < t_u - 0.6:
        rect(ctx, 0, 0, W, H, alpha(C['white'], 0.0))
    card(ctx, T, t0 + 0.05, [('DIE LÖSUNG', 80, SLAB, P['ink'])], 540, 300, -2)
    t_n = TW('nicht') - 0.2
    if T >= t_n:
        card(ctx, T, t_n, [('NICHT MEHR OBEN …', 50, SLAB, P['ink'])], 540, 500, 2)
    if T >= t_u:
        tag(ctx, 'UNTEN!', 760, 1320, P['red'], pop(T, t_u))
        ring = ease(T, t_u, t_u + 0.4)
        ctx.new_sub_path()
        ctx.arc(540, 1320, 90 + 30 * ring, 0, 2 * math.pi)
        ctx.set_line_width(8)
        src(ctx, alpha(P['red'], ring))
        ctx.stroke()


def sc_rewind(ctx, T, t0):
    t_s = TW('strom') - 0.3
    t_m = TW('eis', 0, after=nw('ausgefallen')) - 0.2
    t_sink = TW('muschel', 0, after=nw('geschmolzen')) - 0.2
    t_back = TW('später') - 0.1
    t_fr = TW('wieder', 0, after=nw('später')) - 0.3
    on = not (t_s <= T < t_back + 0.4)
    warn = t_s + 0.6 <= T < t_back + 0.4
    temp = '+4°' if warn else '-18°'
    fr = 1 - ease(T, t_m, t_m + 1.2)
    if T >= t_back:
        fr = ease(T, t_fr, t_fr + 1.2)
    sy = 1.0 - ease(T, t_sink, t_sink + 1.4) if T < t_back else 0.0
    dark = ease(T, t_s, t_s + 0.3) * (1 - ease(T, t_back + 0.2, t_back + 0.6))
    macro(ctx, T, fr, sy, 0.72, temp, on, warn, dark=dark)
    if T < t_s:
        for j in range(2):
            poly(ctx, [(300 + j * 120, 900), (400 + j * 120, 840), (400 + j * 120, 960)], alpha(C['white'], 0.9))
        card(ctx, T, t0 + 0.05, [('WÄHREND DER REISE …', 50, SLAB, P['ink'])], 540, 300, -2)
    elif T < t_back:
        card(ctx, T, t_s, [('STROMAUSFALL!', 70, SLAB, P['red'])], 540, 300, -2)
        if T >= t_m:
            card(ctx, T, t_m, [('EIS SCHMILZT', 46, SLAB, hexc('#2F6FC4'))], 540, 500, 2)
        if T >= t_sink:
            card(ctx, T, t_sink, [('MUSCHEL SINKT', 46, SLAB, P['red'])], 540, 660, -2)
        r = random.Random(int(T * 6))
        for i in range(3):
            if r.random() < 0.15:
                rect(ctx, 0, 0, W, H, alpha(hexc('#000000'), 0.15))
    else:
        card(ctx, T, t_back, [('STROM WIEDER DA:', 44, SLAB, P['ink']), ('ALLES GEFRIERT NEU', 46, SLAB, hexc('#2F6FC4'))], 540, 300, -2)
        if T >= t_fr + 1.2:
            tag(ctx, 'UNTEN IM EIS', 760, 1320, P['red'], pop(T, t_fr + 1.2))


def sc_food(ctx, T, t0):
    t_a = TW('aufgetaut') - 0.4
    thaw = ease(T, t0 + 0.5, t_a)
    vgrad(ctx, 0, 0, W, H, [(0, hexc('#EAF6FF')), (1, hexc('#B9D6E8'))])
    food(ctx, 'pizza', 260, 1000, 3.0, 1 - thaw * 0.9, thaw)
    food(ctx, 'fisch', 120, 1400, 2.6, 1 - thaw * 0.9, thaw)
    food(ctx, 'erbsen', 640, 1380, 2.4, 1 - thaw * 0.9, thaw)
    card(ctx, T, t0 + 0.05, [('WIRKT FRISCH …', 56, SLAB, P['ink'])], 540, 300, -2)
    if T >= t_a:
        card(ctx, T, t_a, [('WAR ABER', 40, SLAB, P['ink']), ('AUFGETAUT!', 80, SLAB, P['red'])], 540, 520, 2)
        k = pop(T, t_a + 0.2)
        ctx.save()
        ctx.translate(540, 1150)
        ctx.scale(max(k, 0.01), max(k, 0.01))
        circle(ctx, 0, 0, 150, alpha(P['red'], 0.9))
        line(ctx, -80, -80, 80, 80, 26, C['white'])
        line(ctx, -80, 80, 80, -80, 26, C['white'])
        ctx.restore()


def sc_why(ctx, T, t0):
    t_ice = TW('weil') - 0.1
    t_w = TW('im', 0, after=nw('bleibt')) - 0.2
    sink = ease(T, t_w + 0.2, t_w + 1.0)
    macro(ctx, T, 1.0, 1.0, 0.72, second=1.0 - sink)
    card(ctx, T, t0 + 0.05, [('WARUM ERST', 46, SLAB, P['ink']), ('EINFRIEREN?', 64, SLAB, P['red'])], 540, 300, 2)
    if T >= t_ice:
        tag(ctx, 'EIS', 120, 1360 - 0.72 * 244 * 1.5 - 30, hexc('#2F6FC4'), pop(T, t_ice))
        if UI_ON[0]:
            check_icon(ctx, 300, 700, 40 * pop(T, t_ice + 0.6))
    if T >= t_w:
        tag(ctx, 'WASSER', 960, 1120, hexc('#3E97C8'), pop(T, t_w), left=False)
        if sink >= 1 and UI_ON[0]:
            circle(ctx, 780, 700, 40, P['red'])
            line(ctx, 760, 680, 800, 720, 9, C['white'])
            line(ctx, 760, 720, 800, 680, 9, C['white'])


def sc_you(ctx, T, t0):
    def extra():
        suitcase(ctx, 600, FLOOR + 10, 1.5)
        bert_fig(ctx, T, 380, 1, arm=(30, -150 + math.sin(T * 8) * 10))
        shelly_fig(ctx, T, 900, 'smile', face=-0.4)
    zoomed(ctx, 560, 1060, 0.98, lambda: world(ctx, T, extra=extra))
    card(ctx, T, t0 + 0.05, [('WÄRST DU', 50, SLAB, P['ink']), ('DRAUFGEKOMMEN?', 60, SLAB, P['red'])], 540, 300, -2)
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
    ctx.scale(max(k, 0.01), max(k, 0.01))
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
    def extra():
        bert_fig(ctx, T, 380, 1, arm=(30, -150 + math.sin(T * 8) * 10))
        shelly_fig(ctx, T, 900, 'open', {'R': (40, -150 + math.sin(T * 8) * 10)}, face=-0.4)
    zoomed(ctx, 560, 1060, 0.98, lambda: world(ctx, T, extra=extra))
    card(ctx, T, TW('wohnst') - 0.6, [('WOHNST DU SCHON IN', 34, TYPE, P['ink']), ('MUSCHELTAL?', 80, SLAB, P['ink'])], 540, 300, -2)
    tf = TW('folge') - 0.05
    tap = TW('namen') + 0.4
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
    hut(ctx, T, TW('hütte') - 0.2, 800, 1050)


SC = [
    ('hook', 0.0, sc_hook),
    ('cruise', nw('er') - 0.1, sc_cruise),
    ('ritual', nw('und', 0, after=nw('zurück')) - 0.05, sc_ritual),
    ('shelly', nw('shelly', 1) - 0.1, sc_shelly),
    ('return', nw('als') - 0.1, sc_return),
    ('question', nw('shelly', 2) - 0.1, sc_question),
    ('reveal', TW('hier') - 0.1, sc_reveal),
    ('rewind', TW('während') - 0.1, sc_rewind),
    ('food', TW('das', 0, after=nw('später')) - 0.1, sc_food),
    ('why', TW('und', 0, after=nw('aufgetaut')) - 0.1, sc_why),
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
