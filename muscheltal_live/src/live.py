"""Muscheltal LIVE: Auslosung (Hook), Minispiele, Events, Bau-Wünsche, 1000-Bewohner-Ziel."""
import math, random
import cairo
from draw import *
from pop import *
from pop import _norm  # noqa

T_LIVE = nw('live')


def tw(p, k=0, after=-1.0):
    return nw(p, k, after)


# ---------------------------------------------------------------- Bausteine
def live_badge(ctx, T, x=170, y=175):
    if not UI_ON[0]:
        return
    ctx.save()
    ctx.translate(x, y)
    pop_box(ctx, 220, 84, hexc('#E8222E'), r=42, lw=6, sh=8)
    a = 0.5 + 0.5 * math.sin(T * 8)
    circle(ctx, -62, 0, 14, alpha(WHITE, 0.4 + 0.6 * a))
    ptext(ctx, 'LIVE', 22, 0, 52, WHITE)
    ctx.restore()


NAMES_FAKE = ['● ● ● ● ●', '● ● ● ●', '● ● ● ● ● ●', '● ● ●']


def reel(ctx, T, t0, t_stop, x, y, title, col):
    """Losrad: Namen rauschen durch, stoppen auf 'DU?'."""
    k, wob = pop_in(T, t0)
    if T < t0 or k <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(wob))
    ctx.scale(k, k)
    pop_box(ctx, 880, 300, WHITE, r=44)
    tw_ = ptw(ctx, title, 40, SUBF, True)
    fill_rrect(ctx, -tw_ / 2 - 26, -170, tw_ + 52, 66, 33, col)
    rrect(ctx, -tw_ / 2 - 26, -170, tw_ + 52, 66, 33)
    ctx.set_line_width(5)
    src(ctx, INK)
    ctx.stroke()
    ptext(ctx, title, 0, -137, 40, WHITE, SUBF, True)
    # Fenster
    fill_rrect(ctx, -380, -90, 760, 200, 30, hexc('#FFF4D0'))
    ctx.save()
    rrect(ctx, -380, -90, 760, 200, 30)
    ctx.clip()
    if T < t_stop:
        spd = 14 * (1 - 0.7 * ease(T, t_stop - 1.0, t_stop))
        off = (T - t0) * spd * 120
        for i in range(-2, 3):
            yy = (off % 120) + i * 120 - 60 + 10
            j = int(off // 120) - i
            wn = [300, 380, 260, 340][j % 4]
            ptext(ctx, '@', -wn / 2 - 30, yy, 64, alpha(INK, 0.6))
            fill_rrect(ctx, -wn / 2 + 10, yy - 22, wn, 44, 22, alpha([PINK, TEAL, INK, YEL][j % 4], 0.55))
        for i in range(10):
            line(ctx, -380, -90 + i * 22, 380, -90 + i * 22, 3, alpha(WHITE, 0.25))
    else:
        kk = back_out(T, t_stop, t_stop + 0.35, 2.4)
        ctx.save()
        ctx.translate(0, 10)
        ctx.scale(max(kk, 0.01), max(kk, 0.01))
        ptext(ctx, 'DU?!', 0, 0, 120, col, outline=12)
        ctx.restore()
    ctx.restore()
    rrect(ctx, -380, -90, 760, 200, 30)
    ctx.set_line_width(6)
    src(ctx, INK)
    ctx.stroke()
    for sx in (-410, 410):
        poly(ctx, [(sx, -20), (sx + (24 if sx < 0 else -24), 10), (sx, 40)], PINK)
    ctx.restore()
    if t_stop <= T < t_stop + 0.25:
        rect(ctx, 0, 0, W, H, alpha(WHITE, 0.4 * (1 - (T - t_stop) / 0.25)))


def phone(ctx, T, t0, draw, title, sub, col):
    """Minispiel im Handy-Rahmen."""
    k, wob = pop_in(T, t0)
    if T < t0 or k <= 0.01:
        return
    ctx.save()
    ctx.translate(540, 1010)
    ctx.rotate(math.radians(-3 + wob))
    ctx.scale(k, k)
    w, h = 640, 1060
    fill_rrect(ctx, -w / 2 + 8, -h / 2 + 18, w, h, 70, INK)
    fill_rrect(ctx, -w / 2, -h / 2, w, h, 70, hexc('#1E1B2E'))
    ctx.save()
    rrect(ctx, -w / 2 + 22, -h / 2 + 22, w - 44, h - 44, 52)
    ctx.clip()
    ctx.translate(-w / 2 + 22, -h / 2 + 22)
    draw(ctx, T - t0, w - 44, h - 44)
    ctx.restore()
    fill_rrect(ctx, -70, -h / 2 + 34, 140, 26, 13, hexc('#1E1B2E'))
    ctx.restore()
    card(ctx, T, t0 + 0.05, [(title, 64, SLAB, P['ink']), (sub, 30, TYPE, col)], 540, 330, 2)


def hud(ctx, w, left, right):
    for x, s_, al in ((26, left, 'l'), (w - 26, right, 'r')):
        tw_ = ptw(ctx, s_, 30, SUBF, True)
        xx = x if al == 'l' else x - tw_ - 30
        fill_rrect(ctx, xx, 70, tw_ + 30, 50, 25, alpha(WHITE, 0.9))
        ptext(ctx, s_, xx + 15, 95, 30, INK, SUBF, True, align='l')


def g_taucher(ctx, d, w, h):
    vgrad(ctx, 0, 0, w, h, [(0, hexc('#5FD0E8')), (0.5, hexc('#1E8FB8')), (1, hexc('#0B4A73'))])
    for i in range(6):
        x = (i * 140 - d * 260) % (w + 200) - 100
        g = cairo.LinearGradient(x, 0, x + 60, h)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.18)
        g.add_color_stop_rgba(1, 1, 1, 1, 0)
        poly(ctx, [(x, 0), (x + 50, 0), (x + 160, h), (x + 60, h)])
        ctx.set_source(g)
        ctx.fill()
    r = random.Random(2)
    for i in range(10):
        x = (r.uniform(0, 1400) - d * 420) % 1400 - 100
        y = r.uniform(250, h - 200)
        circle(ctx, x, y, 18, hexc('#FFF6FB'))
        circle(ctx, x - 5, y - 5, 6, WHITE)
    for i in range(4):
        x = (i * 380 + 250 - d * 420) % 1400 - 100
        poly(ctx, [(x, h), (x + 50, h - 180 - (i % 2) * 120), (x + 100, h)], hexc('#E86A6A'))
    y = h / 2 + math.sin(d * 3.2) * 220
    ctx.save()
    ctx.translate(200, y)
    ctx.rotate(math.sin(d * 3.2 + 1.5) * -0.3)
    ellipse(ctx, -40, 10, 60, 26, hexc('#F28C28'))
    circle(ctx, 30, 0, 40, hexc('#C9CCD8'))
    circle(ctx, 36, -4, 26, hexc('#7FD8F0'))
    circle(ctx, 40, -4, 6, INK)
    for b in range(3):
        circle(ctx, 60 + b * 14, -40 - b * 26 - (d * 80) % 26, 8 - b * 2, alpha(WHITE, 0.7))
    ctx.restore()
    hud(ctx, w, 'PERLEN: %d' % (12 + int(d * 6)), '0:%02d' % (45 - int(d * 3)))


def g_turm(ctx, d, w, h):
    vgrad(ctx, 0, 0, w, h, [(0, hexc('#FFB36A')), (0.6, hexc('#FF7AA8')), (1, hexc('#7A5AC8'))])
    circle(ctx, w * 0.75, 260, 70, alpha(hexc('#FFF1A8'), 0.9))
    rect(ctx, 0, h - 120, w, 120, hexc('#F3E2B6'))
    n = 5 + int(d * 2.5)
    base_y = h - 120
    cam = max(0, (n - 7) * 70)
    for i in range(n):
        ww = 300 - i * 12
        x = w / 2 - ww / 2 + math.sin(i * 1.7) * 10
        y = base_y - (i + 1) * 70 + cam
        fill_rrect(ctx, x, y, ww, 66, 20, hexc('#8A5A2E') if i % 2 else hexc('#A9744A'))
        for j in range(5):
            line(ctx, x + 20 + j * (ww - 40) / 4, y + 14, x + 26 + j * (ww - 40) / 4, y + 52, 4, alpha(hexc('#5A3A1E'), 0.5))
    sw = math.sin(d * 4) * 200
    yb = base_y - (n + 1) * 70 + cam - 60
    line(ctx, w / 2 + sw * 0.3, 160, w / 2 + sw, yb, 5, INK)
    fill_rrect(ctx, w / 2 + sw - 130, yb, 260, 66, 20, hexc('#A9744A'))
    hud(ctx, w, 'HÖHE: %d' % n, 'TIPP!')


def g_memory(ctx, d, w, h):
    vgrad(ctx, 0, 0, w, h, [(0, hexc('#FFE9F2')), (1, hexc('#FFD0E0'))])
    cols = [hexc(c) for c in ('#E8467C', '#14A3B5', '#FFD23F', '#7BC67E', '#9A7AE0', '#F28C28', '#E86A6A', '#4FA3E8')]
    cw, chh = 120, 150
    x0, y0 = (w - 4 * cw - 3 * 16) / 2, 190
    order = [0, 3, 5, 1, 6, 2, 7, 4, 4, 1, 3, 0, 2, 6, 5, 7]
    for i in range(16):
        cx, cy = x0 + (i % 4) * (cw + 16), y0 + (i // 4) * (chh + 16)
        open_ = (i * 0.17) % 1.0 < min(1, d * 0.45) or (i in (2, 9) and (d % 1.2) < 0.8)
        f = abs(math.cos(min(math.pi / 2, max(0, (d * 0.45 - (i * 0.17) % 1.0) * 10)))) if not open_ else 1
        ww = cw * (1 if open_ else max(0.15, f))
        fill_rrect(ctx, cx + (cw - ww) / 2, cy, ww, chh, 18, WHITE if open_ else TEAL)
        rrect(ctx, cx + (cw - ww) / 2, cy, ww, chh, 18)
        ctx.set_line_width(4)
        src(ctx, INK)
        ctx.stroke()
        if open_:
            shell_icon(ctx, cx + cw / 2, cy + chh / 2 - 14, 0.9, alpha(cols[order[i]], 1), INK)
        else:
            ptext(ctx, '?', cx + cw / 2, cy + chh / 2, 60, WHITE)
    hud(ctx, w, 'PAARE: %d/8' % min(8, 2 + int(d * 2)), '0:%02d' % (8 + int(d * 3)))


def g_krebs(ctx, d, w, h):
    rect(ctx, 0, 0, w, h, hexc('#F3E2B6'))
    for i in range(1, 3):
        x = w * i / 3
        for j in range(12):
            yy = (j * 110 + d * 700) % (h + 100) - 100
            rect(ctx, x - 4, yy, 8, 60, alpha(hexc('#D9BE82'), 1))
    r = random.Random(5)
    for i in range(7):
        lane = r.randint(0, 2)
        yy = (r.uniform(0, 1400) + d * 700) % 1500 - 200
        cx = w * (lane + 0.5) / 3
        if i % 3 == 0:
            shell_icon(ctx, cx, yy, 0.8)
        else:
            circle(ctx, cx, yy, 40, hexc('#9A938A'))
            circle(ctx, cx - 12, yy - 12, 14, alpha(WHITE, 0.3))
    lane = [1, 1, 0, 0, 2, 2, 1][int(d * 2.2) % 7]
    tx = w * (lane + 0.5) / 3
    ctx.save()
    ctx.translate(tx, h - 220 + math.sin(d * 20) * 6)
    ellipse(ctx, 0, 0, 62, 42, hexc('#E8402E'))
    for sgn in (-1, 1):
        line(ctx, sgn * 50, -10, sgn * 86, -50, 9, hexc('#E8402E'))
        circle(ctx, sgn * 90, -56, 18, hexc('#E8402E'))
        for k_ in range(3):
            line(ctx, sgn * 40, 10 + k_ * 10, sgn * 80, 24 + k_ * 14 + math.sin(d * 30 + k_) * 5, 6, hexc('#C8321E'))
        line(ctx, sgn * 14, -30, sgn * 18, -56, 5, INK)
        circle(ctx, sgn * 18, -60, 10, WHITE)
        circle(ctx, sgn * 19, -60, 5, INK)
    ctx.restore()
    hud(ctx, w, 'PUNKTE: %d' % (40 + int(d * 37)), 'x3')


def ranking(ctx, T, t0):
    k, wob = pop_in(T, t0)
    if T < t0 or k <= 0.01:
        return
    ctx.save()
    ctx.translate(540, 1050)
    ctx.rotate(math.radians(2 + wob))
    ctx.scale(k, k)
    pop_box(ctx, 760, 560, WHITE, r=50)
    ptext(ctx, 'WOCHEN-RANGLISTE', 0, -210, 54, INK)
    for i, (col, pl) in enumerate(((hexc('#FFD23F'), '1'), (hexc('#C9CCD8'), '2'), (hexc('#E0A060'), '3'))):
        y = -100 + i * 120
        kk = back_out(T, t0 + 0.2 + i * 0.15, t0 + 0.5 + i * 0.15, 2.0)
        if kk <= 0.01:
            continue
        ctx.save()
        ctx.translate(0, y)
        ctx.scale(kk, kk)
        fill_rrect(ctx, -320, -46, 640, 92, 46, hexc('#FFF4D0'))
        circle(ctx, -260, 0, 38, col)
        ctx.new_sub_path()
        ctx.arc(-260, 0, 38, 0, 2 * math.pi)
        ctx.set_line_width(5)
        src(ctx, INK)
        ctx.stroke()
        ptext(ctx, pl, -260, 0, 48, INK)
        ptext(ctx, 'DU?' if i == 0 else '???', -180, 0, 46, PINK if i == 0 else alpha(INK, 0.5), align='l')
        shell_icon(ctx, 200, -14, 0.8)
        ptext(ctx, '+' + ('50', '30', '20')[i], 260, 0, 40, INK)
        ctx.restore()
    ctx.restore()


def sandcastle(ctx, x, y, s, k, T):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    sand, sand2 = hexc('#E8C88A'), hexc('#C9A464')
    ellipse(ctx, 0, 10, 260, 40, alpha(sand2, 0.6))
    hgt = 1 + 3 * k
    for i in range(int(hgt)):
        ww = 400 - i * 90
        hh = 90
        y0 = -i * hh
        rect(ctx, -ww / 2, y0 - hh, ww, hh, sand if i % 2 == 0 else mixc(sand, sand2, 0.3))
        for j in range(int(ww / 50)):
            rect(ctx, -ww / 2 + j * 50 + 8, y0 - hh - 22, 30, 24, sand)
        fill_rrect(ctx, -18, y0 - hh + 30, 36, 60, 18, sand2)
    top = -int(hgt) * 90 - 22
    line(ctx, 0, top, 0, top - 120, 5, INK)
    poly(ctx, [(0, top - 120), (70 + math.sin(T * 6) * 8, top - 100), (0, top - 80)], PINK)
    ctx.restore()


def fish_jump(ctx, T, t0, x, y, s=1.0):
    d = (T - t0) % 1.6
    if d > 1.0:
        return
    ctx.save()
    ctx.translate(x + d * 200 * s, y - math.sin(d * math.pi) * 260 * s)
    ctx.rotate(-0.9 + d * 1.8)
    ctx.scale(s, s)
    ellipse(ctx, 0, 0, 60, 26, hexc('#FFB23F'))
    poly(ctx, [(-50, 0), (-90, -30), (-90, 30)], hexc('#F28C28'))
    circle(ctx, 32, -6, 7, WHITE)
    circle(ctx, 34, -6, 3.5, INK)
    ctx.restore()
    for i in range(6):
        a = i / 6 * math.pi
        circle(ctx, x + math.cos(a) * 60 * d, y - math.sin(a) * 40 * d, 8 * (1 - d), alpha(WHITE, 0.8 * (1 - d)))


def firework(ctx, T, t0, x, y, col, n=28):
    d = T - t0
    if d < 0 or d > 1.6:
        return
    if d < 0.45:
        yy = lerp(H, y, ease(d, 0, 0.45))
        circle(ctx, x, yy, 8, WHITE)
        line(ctx, x, yy, x, yy + 70, 4, alpha(hexc('#FFE9A0'), 0.6))
        return
    e = d - 0.45
    for i in range(n):
        a = i / n * math.pi * 2
        r = 260 * ease(e, 0, 0.7)
        px, py = x + math.cos(a) * r, y + math.sin(a) * r + 80 * e * e
        line(ctx, x + math.cos(a) * r * 0.7, y + math.sin(a) * r * 0.7 + 80 * e * e, px, py, 7, alpha(col, max(0, 1 - e / 1.15)))
        circle(ctx, px, py, 7, alpha(WHITE, max(0, 1 - e / 1.15)))


def note(ctx, T, t0, x, y, col):
    d = (T - t0) % 1.8
    ctx.save()
    ctx.translate(x + math.sin(d * 4) * 30, y - d * 260)
    a = 1 - d / 1.8
    circle(ctx, 0, 0, 22, alpha(col, a))
    line(ctx, 18, 0, 18, -80, 7, alpha(col, a))
    poly(ctx, [(18, -80), (54, -64), (54, -48), (18, -60)], alpha(col, a))
    ctx.restore()


def wish(ctx, T, t0, s_, x, y, rot, col):
    k, wob = pop_in(T, t0)
    if T < t0 or k <= 0.01 or not UI_ON[0]:
        return
    ctx.save()
    ctx.translate(x, y + math.sin(T * 2 + x) * 6)
    ctx.rotate(math.radians(rot + wob))
    ctx.scale(k, k)
    tw_ = ptw(ctx, s_, 46, SUBF, True)
    w = tw_ + 130
    poly(ctx, [(-w / 2 + 50, 40), (-w / 2 + 100, 40), (-w / 2 + 30, 96)], INK)
    pop_box(ctx, w, 100, col, r=50, lw=6, sh=8)
    poly(ctx, [(-w / 2 + 54, 44), (-w / 2 + 92, 44), (-w / 2 + 38, 84)], col)
    circle(ctx, -w / 2 + 48, 0, 26, WHITE)
    person_mini(ctx, -w / 2 + 48, 0, col)
    ptext(ctx, s_, 30, 0, 46, WHITE, SUBF, True, outline=0)
    ctx.restore()


def person_mini(ctx, x, y, col):
    circle(ctx, x, y - 8, 9, col)
    ctx.new_path()
    ctx.arc(x, y + 16, 15, math.pi, 2 * math.pi)
    ctx.close_path()
    src(ctx, col)
    ctx.fill()


def crane(ctx, T, t0, x, y, k):
    if T < t0:
        return
    line(ctx, x, y, x, y - 520, 22, hexc('#FFD23F'))
    for i in range(10):
        line(ctx, x - 11, y - i * 52, x + 11, y - i * 52 - 52, 5, INK)
    line(ctx, x - 120, y - 520, x + 380, y - 520, 22, hexc('#FFD23F'))
    rect(ctx, x - 150, y - 540, 60, 60, INK)
    hx = x + 120 + 200 * k
    ly = y - 500 + 260 * (1 - abs(math.sin(k * math.pi)))
    line(ctx, hx, y - 510, hx, ly, 4, INK)
    fill_rrect(ctx, hx - 60, ly, 120, 80, 10, PINK)


def progress_1000(ctx, T, t0):
    k, wob = pop_in(T, t0)
    if T < t0 or k <= 0.01:
        return
    ctx.save()
    ctx.translate(540, 1150)
    ctx.rotate(math.radians(-2 + wob))
    ctx.scale(k, k)
    pop_box(ctx, 880, 300, WHITE, r=50)
    f = lerp(0.0, 812 / 1000, ease(T, t0 + 0.2, t0 + 1.2))
    n = int(1000 * f)
    ptext(ctx, f'{n} / 1.000', 0, -86, 84, PINK, outline=10)
    fill_rrect(ctx, -380, -10, 760, 70, 35, hexc('#FFF4D0'))
    fill_rrect(ctx, -380, -10, max(70, 760 * f), 70, 35, TEAL)
    for i in range(int(760 * f / 50)):
        line(ctx, -370 + i * 50, 56, -344 + i * 50, -6, 10, alpha(WHITE, 0.25))
    rrect(ctx, -380, -10, 760, 70, 35)
    ctx.set_line_width(6)
    src(ctx, INK)
    ctx.stroke()
    tw_ = ptw(ctx, 'BEWOHNER', 34, SUBF, True)
    fill_rrect(ctx, -tw_ / 2 - 22, 82, tw_ + 44, 54, 27, INK)
    ptext(ctx, 'BEWOHNER', 0, 109, 34, WHITE, SUBF, True)
    ctx.restore()


# ---------------------------------------------------------------- Szenen
def sc_draw(ctx, T, t0):
    shot(ctx, 'palast', ease(T, 0, 9.7), 1.25, 1.05, 0.5, 0.42)
    rect(ctx, 0, 0, W, H, alpha(hexc('#2A1B12'), 0.25))
    shade(ctx)
    live_badge(ctx, T)
    card(ctx, T, 0.05, [('LIVE-AUSLOSUNG!', 78, SLAB, P['red'])], 540, 330, -3)
    t_b = tw('bürgermeister') - 0.5
    t_p = tw('muschelpalast') - 0.6
    reel(ctx, T, t_b, tw('jeden') - 0.3, 540, 760, 'BÜRGERMEISTER/IN', PINK)
    reel(ctx, T, t_p, tw('jeden') + 0.25, 540, 1160, 'PALAST-LEITUNG', TEAL)
    t_m = tw('jeden')
    if T >= t_m:
        card(ctx, T, t_m, [('JEDEN MONTAG', 70, SLAB, P['ink']), ('NEU AUSGELOST', 34, TYPE, P['red'])], 540, 1560, 2, bg=YEL)
    t_g = tw('jeder') - 0.1
    confetti(ctx, T, t_g)
    if T >= t_g:
        k = back_out(T, t_g, t_g + 0.3, 2.2)
        ctx.save()
        ctx.translate(540, 1760)
        ctx.scale(max(k, 0.01), max(k, 0.01))
        tw_ = ptw(ctx, 'JEDER KANN GEWINNEN!', 40, SUBF, True)
        pop_box(ctx, tw_ + 70, 84, PINK, r=42, lw=6, sh=8)
        ptext(ctx, 'JEDER KANN GEWINNEN!', 0, 0, 40, WHITE, SUBF, True)
        ctx.restore()


MONT = ['huetten', 'cafemiau', 'sunken']


def sc_lively(ctx, T, t0):
    t1 = tw('im') - 0.1
    n = len(MONT)
    i = min(n - 1, int((T - t0) / ((t1 - t0) / n)))
    seg = (t1 - t0) / n
    k = (T - t0 - i * seg) / seg
    shot(ctx, MONT[i], k, 1.25, 1.05)
    shade(ctx)
    if 0 <= T - t0 - i * seg < 0.08 and i > 0:
        rect(ctx, 0, 0, W, H, alpha(WHITE, 0.4))
    card(ctx, T, t0 + 0.05, [('AUF DEN INSELN', 46, SLAB, P['ink']), ('IST IMMER WAS LOS!', 34, TYPE, P['red'])], 540, 330, -2)


def sc_golden(ctx, T, t0):
    shot(ctx, 'golden', ease(T, t0, t0 + 2.0), 1.3, 1.05, 0.5, 0.42)
    shade(ctx)
    card(ctx, T, t0 + 0.05, [('MINISPIELE IM', 46, SLAB, P['ink']), ('GOLDEN PEARL', 76, SLAB, P['red'])], 540, 330, -2)


def sc_games(ctx, T, t0):
    ts = [tw('perlentaucher') - 0.15, tw('kokosturm') - 0.15, tw('muschelmemorie') - 0.15, tw('krebssprint') - 0.15]
    games = [(g_taucher, 'PERLENTAUCHER', 'HALTEN = HOCH', TEAL), (g_turm, 'KOKOS-TURM', 'TIPPEN = BLOCK FALLEN LASSEN', PINK),
             (g_memory, 'MUSCHEL-MEMORY', 'FINDE ALLE 8 PAARE', TEAL), (g_krebs, 'KREBS-SPRINT', 'SPUR WECHSELN!', PINK)]
    idx = 0
    for i, t in enumerate(ts):
        if T >= t:
            idx = i
    bg = ['golden', 'beide', 'cafemiau', 'huetten'][idx]
    shot(ctx, bg, 0.5, 1.6, 1.6)
    rect(ctx, 0, 0, W, H, alpha(hexc('#14A3B5'), 0.55))
    r = random.Random(idx)
    for j in range(14):
        circle(ctx, r.uniform(0, W), r.uniform(0, H), r.uniform(10, 40), alpha(WHITE, 0.15))
    g, ti, sub, col = games[idx]
    phone(ctx, T, ts[idx], g, ti, sub, col)
    if T - ts[idx] < 0.08 and idx > 0:
        rect(ctx, 0, 0, W, H, alpha(WHITE, 0.4))


def sc_rank(ctx, T, t0):
    shot(ctx, 'golden', 0.6, 1.4, 1.4, 0.5, 0.38)
    rect(ctx, 0, 0, W, H, alpha(hexc('#2A1B12'), 0.35))
    card(ctx, T, t0 + 0.05, [('TOP 3', 70, SLAB, P['ink']), ('GEWINNEN MUSCHELN', 32, TYPE, P['red'])], 540, 330, -2)
    ranking(ctx, T, t0 + 0.15)


def sc_sand(ctx, T, t0):
    t1 = tw('am') - 0.1
    shot(ctx, 'sandburg', ease(T, t0, t1), 1.0, 1.1, 0.42, 0.62)
    shade(ctx)
    k = ease(T, t0 + 0.3, t0 + 3.6)
    sandcastle(ctx, 520, 1380, 1.1, k, T)
    r = random.Random(7)
    for i in range(8):
        tt = t0 + 0.4 + i * 0.45
        if tt <= T < tt + 0.7:
            d = T - tt
            ptext(ctx, '+1', r.uniform(260, 820), 1180 - d * 220, 54, alpha(WHITE, 1 - d / 0.7), outline=8, ocol=alpha(INK, 1 - d / 0.7))
    t_f = tw('flut') - 0.1
    if T >= t_f:
        kf = ease(T, t_f, t_f + 0.8)
        g = cairo.LinearGradient(0, H, 0, H - 900 * kf)
        g.add_color_stop_rgba(0, 0.15, 0.6, 0.8, 0.85)
        g.add_color_stop_rgba(1, 0.15, 0.6, 0.8, 0)
        ctx.rectangle(0, H - 900 * kf, W, 900 * kf)
        ctx.set_source(g)
        ctx.fill()
        ctx.move_to(0, H - 900 * kf * 0.6)
        for x in range(0, W + 40, 40):
            ctx.line_to(x, H - 900 * kf * 0.6 + math.sin(x * 0.03 + T * 8) * 18)
        ctx.set_line_width(10)
        src(ctx, alpha(WHITE, 0.8))
        ctx.stroke()
    card(ctx, T, t0 + 0.05, [('SANDBURG DER WOCHE', 52, SLAB, P['ink']), ('ALLE BAUEN MIT', 32, TYPE, P['red'])], 540, 330, -2)
    if T >= t_f:
        card(ctx, T, t_f, [('… BIS DIE FLUT KOMMT!', 46, SLAB, hexc('#14A3B5'))], 540, 560, 2)


def sc_fish(ctx, T, t0):
    shot(ctx, 'angeln', ease(T, t0, t0 + 2.2), 1.2, 1.0, 0.5, 0.5)
    shade(ctx)
    fish_jump(ctx, T, t0 + 0.2, 380, 1250, 1.2)
    fish_jump(ctx, T, t0 + 0.9, 620, 1450, 0.9)
    card(ctx, T, t0 + 0.05, [('ANGELSTEG', 70, SLAB, P['ink']), ('FÜLL DEIN FISCH-ALBUM', 32, TYPE, P['red'])], 540, 330, -2)


def sc_events(ctx, T, t0):
    t_k = tw('freiluftkino') - 0.15
    t_c = tw('konzerte') - 0.15
    t_fw = tw('feuerwerk') - 0.15
    if T < t_c:
        shot(ctx, 'kino', ease(T, t0, t_c), 1.2, 1.05)
        rect(ctx, 0, 0, W, H, alpha(hexc('#141A45'), 0.45))
        g = cairo.RadialGradient(540, 900, 30, 540, 900, 520)
        g.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.55)
        g.add_color_stop_rgba(1, 1, 0.95, 0.7, 0)
        ctx.arc(540, 900, 520, 0, 2 * math.pi)
        ctx.set_source(g)
        ctx.fill()
        card(ctx, T, max(t0, t_k - 0.4) + 0.05, [('EVENTS!', 60, SLAB, P['ink']), ('FREILUFTKINO', 34, TYPE, P['red'])], 540, 330, -2)
    elif T < t_fw:
        shot(ctx, 'palast', ease(T, t_c, t_fw), 1.1, 1.0, 0.5, 0.42)
        rect(ctx, 0, 0, W, H, alpha(hexc('#141A45'), 0.35))
        for i in range(5):
            ang = math.sin(T * 3 + i) * 0.4
            ctx.save()
            ctx.translate(140 + i * 200, 0)
            ctx.rotate(ang)
            poly(ctx, [(-20, 0), (20, 0), (160, 1200), (-160, 1200)], alpha([PINK, YEL, TEAL, PINK, YEL][i], 0.18))
            ctx.restore()
        for i in range(6):
            note(ctx, T, t_c + i * 0.3, 200 + i * 140, 1300, [PINK, YEL, TEAL][i % 3])
        card(ctx, T, t_c, [('KONZERT DER', 40, SLAB, P['ink']), ('MUSCHELBAND', 70, SLAB, P['red'])], 540, 330, 2)
    else:
        shot(ctx, 'haupt', ease(T, t_fw, t_fw + 1.6), 1.1, 1.0)
        rect(ctx, 0, 0, W, H, alpha(hexc('#0B1030'), 0.6))
        for i, (dt, x, y, col) in enumerate(((0.0, 300, 600, PINK), (0.25, 780, 520, YEL), (0.5, 540, 820, TEAL), (0.8, 260, 960, YEL),
                                              (1.0, 820, 900, PINK))):
            firework(ctx, T, t_fw + dt, x, y, col)
        card(ctx, T, t_fw, [('FEUERWERK!', 80, SLAB, P['red'])], 540, 330, -2)


WISHES = [('EISDIELE?', 260, 760, -4, PINK), ('FREIZEITPARK?', 700, 920, 3, TEAL), ('SCHULE?', 300, 1100, 2, hexc('#9A7AE0')),
          ('ZOO?', 760, 1270, -3, hexc('#F28C28')), ('KRANKENHAUS?', 360, 1440, -2, TEAL), ('BOWLING?', 760, 1600, 3, PINK)]


def sc_wish(ctx, T, t0):
    t_c = tw('schreibt') - 0.1
    t_e = tw('ihr', 0, after=nw('kommentare')) - 0.1
    t_s = tw('sagt') - 0.15
    shot(ctx, 'haupt', ease(T, t0, t_s + 1.5), 1.0, 1.15)
    rect(ctx, 0, 0, W, H, alpha(hexc('#07547A'), 0.25))
    shade(ctx)
    if T < t_e:
        card(ctx, T, t0 + 0.05, [('WELCHES GEBÄUDE', 56, SLAB, P['ink']), ('FEHLT EUCH NOCH?', 56, SLAB, P['red'])], 540, 330, -2)
        for i, (s_, x, y, rot, col) in enumerate(WISHES):
            wish(ctx, T, t_c - 0.4 + i * 0.28, s_, x, y, rot, col)
    elif T < t_s:
        card(ctx, T, t_e, [('IHR ENTSCHEIDET,', 56, SLAB, P['ink']), ('WAS GEBAUT WIRD!', 56, SLAB, P['red'])], 540, 330, 2)
        for i, (s_, x, y, rot, col) in enumerate(WISHES):
            wish(ctx, T, -1, s_, x, y, rot, col)
        r = random.Random(4)
        for i in range(16):
            tt = t_e + i * 0.12
            if T >= tt:
                d = min(1.0, (T - tt) / 0.5)
                x = r.uniform(120, 960)
                ptext(ctx, '+1', x, 1800 - d * 300, 44, alpha(WHITE, 1 - d), outline=6, ocol=alpha(INK, 1 - d))
    else:
        card(ctx, T, t_s, [('IHR SAGT ES …', 56, SLAB, P['ink']), ('WIR BAUEN ES!', 76, SLAB, P['red'])], 540, 330, -2)
        k = ease(T, t_s, t_s + 1.4)
        crane(ctx, T, t_s, 300, 1500, k)
        kb = back_out(T, t_s + 0.9, t_s + 1.3, 2.0)
        if kb > 0.01:
            ctx.save()
            ctx.translate(680, 1480)
            ctx.scale(kb, kb)
            fill_rrect(ctx, -170 + 6, -300 + 12, 340, 300, 20, INK)
            fill_rrect(ctx, -170, -300, 340, 300, 20, WHITE)
            poly(ctx, [(-200, -290), (0, -420), (200, -290)], PINK)
            for i in range(2):
                for j in range(2):
                    fill_rrect(ctx, -120 + i * 150, -250 + j * 110, 90, 80, 10, TEAL)
            ptext(ctx, '?', 0, -350, 70, WHITE, outline=8)
            ctx.restore()
            confetti(ctx, T, t_s + 1.0, 60)


def sc_1000(ctx, T, t0):
    shot(ctx, 'beide', ease(T, t0, t0 + 2.0), 1.0, 1.1)
    shade(ctx)
    card(ctx, T, t0 + 0.05, [('BEI 1.000 BEWOHNERN', 50, SLAB, P['ink']), ('STARTET DAS SPIEL!', 64, SLAB, P['red'])], 540, 330, -2)
    progress_1000(ctx, T, t0 + 0.3)


def sc_outro(ctx, T, t0):
    shot(ctx, 'haupt', ease(T, t0, END), 1.0, 1.12)
    rect(ctx, 0, 0, W, H, alpha(hexc('#07547A'), 0.15))
    shade(ctx)
    card(ctx, T, tw('wohnst') - 0.4, [('WOHNST DU SCHON IN', 34, TYPE, P['ink']), ('MUSCHELTAL?', 80, SLAB, P['ink'])], 540, 300, -2)
    tf = tw('folge') - 0.05
    tap = tw('namen') + 0.4
    if UI_ON[0] and T >= tf:
        k = back_out(T, tf, tf + 0.3, 2.0)
        ctx.save()
        ctx.translate(540, 530)
        ctx.scale(max(k, 0.01), max(k, 0.01))
        on = T >= tap
        pop_box(ctx, 380, 116, TEAL if on else PINK, r=58)
        ptext(ctx, 'GEFOLGT' if on else 'FOLGEN', -24 if on else 0, 0, 56, WHITE, outline=8)
        if on:
            tick_mark(ctx, 120, 0, 34, C['white'])
        ctx.restore()
    hut(ctx, T, tw('hütte') - 0.2, 780, 1250)


SC = [
    ('draw', 0.0, sc_draw),
    ('lively', tw('und', 0, after=nw('gewinnen')) - 0.1, sc_lively),
    ('golden', tw('im') - 0.1, sc_golden),
    ('games', tw('perlentaucher') - 0.15, sc_games),
    ('rank', tw('mit', 0, after=nw('krebssprint')) - 0.1, sc_rank),
    ('sand', tw('jede') - 0.1, sc_sand),
    ('fish', tw('am') - 0.1, sc_fish),
    ('events', tw('und', 0, after=nw('fischalbum')) - 0.1, sc_events),
    ('wish', tw('und', 0, after=nw('feuerwerk')) - 0.1, sc_wish),
    ('k1000', tw('bei') - 0.1, sc_1000),
    ('outro', tw('also') - 0.1, sc_outro),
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
