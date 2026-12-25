"""Drawing tools: colors, easing, paper-cut shapes, and everything that stands in the bazaar."""

import math
import random
from math import cos, pi, sin

import cairocffi as C
import cv2
import numpy as np

W, H, FPS = 1920, 1080, 30
SHADOW = (0.17, 0.06, 0.08)


def rgb(s):
    return tuple(int(s[i : i + 2], 16) / 255 for i in (0, 2, 4))


def clamp(x, a=0, b=1):
    return max(a, min(b, x))


def smooth(t, a, b):
    x = clamp((t - a) / (b - a))
    return x * x * x * (x * (6 * x - 15) + 10)


def mix(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


def lerp(a, b, k):
    return a + (b - a) * k


def fill(c, col, path, sh=7, sa=0.2):
    if sh:
        c.save()
        c.translate(sh * 0.7, sh)
        path(c)
        c.set_source_rgba(*SHADOW, sa)
        c.fill()
        c.restore()
    path(c)
    c.set_source_rgb(*col)
    c.fill()


def poly(p):
    def f(c):
        c.new_path()
        c.move_to(*p[0])
        for q in p[1:]:
            c.line_to(*q)
        c.close_path()

    return f


def rect(x, y, w, h):
    return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])


def circ(x, y, r, ry=None):
    def f(c):
        c.new_path()
        c.save()
        c.translate(x, y)
        c.scale(1, (ry or r) / r)
        c.arc(0, 0, r, 0, 2 * pi)
        c.restore()

    return f


def arch(x, y, w, h):  # base-centre x, base y; pointed arch
    def f(c):
        c.new_path()
        c.move_to(x - w / 2, y)
        c.line_to(x - w / 2, y - h * 0.6)
        c.curve_to(x - w / 2, y - h * 0.85, x - w * 0.15, y - h * 0.93, x, y - h)
        c.curve_to(x + w * 0.15, y - h * 0.93, x + w / 2, y - h * 0.85, x + w / 2, y - h * 0.6)
        c.line_to(x + w / 2, y)
        c.close_path()

    return f


def line(c, col, pts, w):
    c.new_path()
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.set_source_rgb(*col)
    c.set_line_width(w)
    c.set_line_cap(C.LINE_CAP_ROUND)
    c.set_line_join(C.LINE_JOIN_ROUND)
    c.stroke()


WALL = [rgb(s) for s in ("d9a06a", "cf9160", "e2b07a", "c98656", "dba877")]


FAR = [rgb(s) for s in ("d99a78", "cf8c70", "e0a583")]


DARK = rgb("5c3128")


def camera(c, cx, cy, z, p):
    c.identity_matrix()
    c.translate(W / 2, H / 2)
    c.scale(z, z)
    c.translate(-(960 + (cx - 960) * p), -(540 + (cy - 540) * p))


def building(c, x, y, w, h, col, r):
    n = max(3, int(w / 34))
    s = w / (2 * n - 1)
    pts = [(x, y), (x, y - h)]
    for i in range(n):
        a = x + 2 * i * s
        pts += [(a, y - h - 15), (a + s, y - h - 15), (a + s, y - h)]
        if i < n - 1:
            pts += [(a + 2 * s, y - h)]
    fill(c, col, poly(pts + [(x + w, y)]), 9)
    fill(c, mix(col, (1, 0.93, 0.78), 0.28), rect(x, y - h + 14, w, 7), 0)
    # beam ends
    for i in range(int(w / 42)):
        fill(c, DARK, circ(x + 24 + i * 42, y - h + 40, 5), 0)
    for _ in range(int(w * h / 9000)):  # exposed mud brick
        bx = x + 10 + r.random() * (w - 50)
        by = y - 20 - r.random() * (h - 60)
        fill(c, mix(col, DARK, 0.14), rect(bx, by, 22, 8), 0)
        fill(c, mix(col, DARK, 0.14), rect(bx + 11, by + 11, 22, 8), 0)
    k = max(1, int(w / 95))
    for row in range(int((h - 90) / 105)):
        for i in range(k):
            if r.random() < 0.2:
                continue
            wx = x + w * (i + 0.5) / k
            wy = y - h + 118 + row * 105
            fill(c, mix(col, DARK, 0.25), arch(wx, wy + 5, 42, 62), 0)
            lit = r.random() < 0.35
            fill(c, rgb("f6c165") if lit else DARK, arch(wx, wy, 30, 48), 0)
            if not lit:
                line(c, mix(DARK, col, 0.35), [(wx, wy - 44), (wx, wy)], 3)
                line(c, mix(DARK, col, 0.35), [(wx - 14, wy - 22), (wx + 14, wy - 22)], 3)


def palm(c, x, y, h, t, k=1.0):
    sw = sin(t * 0.9 + x) * 7
    c.save()
    c.translate(x, y)

    def tr(c):
        c.new_path()
        c.move_to(-10, 0)
        c.curve_to(-6, -h * 0.4, 2 + sw * 0.3, -h * 0.7, sw + 8, -h)
        c.line_to(sw + 18, -h)
        c.curve_to(16 + sw * 0.3, -h * 0.7, 8, -h * 0.4, 12, 0)
        c.close_path()

    fill(c, rgb("8a5236"), tr, 5)
    for i, a in enumerate((-200, -165, -130, -95, -60, -25, 15)):
        A = math.radians(a + sin(t * 1.1 + i + x) * 2.5)
        L = h * 0.42

        def lf(c):
            ex, ey = sw + 13 + cos(A) * L, -h + sin(A) * L * 0.75 + L * 0.32
            mx, my = sw + 13 + cos(A) * L * 0.55, -h + sin(A) * L * 0.8 - 14
            c.new_path()
            c.move_to(sw + 13, -h)
            c.curve_to(mx, my - 12, mx, my - 10, ex, ey)
            c.curve_to(mx, my + 20, mx, my + 18, sw + 13, -h + 8)
            c.close_path()

        fill(c, (rgb("4d7a56"), rgb("3f6a4e"), rgb("5f8b5c"))[i % 3], lf, 4)
    c.restore()


def lamp(c, x, y, L, t, k=1):
    a = sin(t * 1.5 + x * 0.03) * 0.09
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(k, k)
    line(c, DARK, [(0, 0), (0, L)], 2.5)
    g = C.RadialGradient(0, L + 18, 2, 0, L + 18, 75)
    g.add_color_stop_rgba(0, 1, 0.78, 0.35, 0.5)
    g.add_color_stop_rgba(1, 1, 0.7, 0.3, 0)
    c.set_source(g)
    c.arc(0, L + 18, 75, 0, 2 * pi)
    c.fill()
    fill(c, rgb("a34a2c"), poly([(-7, L), (7, L), (17, L + 14), (12, L + 36), (-12, L + 36), (-17, L + 14)]), 4)
    fill(c, rgb("ffd77a"), circ(0, L + 20, 8), 0)
    c.restore()


def date(c, x, y, s, a=0, k=0.0):
    base = mix(rgb("9a4520"), rgb("6a2a16"), k)
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    fill(c, base, circ(0, 0, 15, 9), 2.5, 0.3)
    fill(c, mix(base, rgb("ffc07a"), 0.55), circ(-3, -3.4, 8, 2.3), 0)
    fill(c, rgb("e2b36b"), circ(14.5, 0, 3, 3.6), 0)
    c.restore()


def heap(c, x, y, w, s, seed, rows=4):
    r = random.Random(seed)
    for i in range(rows):
        n = max(2, int(w / (22 * s)) - i * 2)
        for j in range(n):
            date(
                c,
                x + (j - (n - 1) / 2) * 22 * s + r.uniform(-3, 3) * s,
                y - i * 12 * s,
                s,
                r.uniform(-0.6, 0.6),
                r.random(),
            )


def basket(c, x, y, w, col, r):
    if col == rgb("6b2f1e"):
        heap(c, x, y - 44, w * 0.98, 0.62, int(x) % 97, 5)
    else:
        for i in range(3):
            for j in range(int(w / 13) - i * 2):
                fill(
                    c,
                    mix(col, (0, 0, 0), r.random() * 0.25),
                    circ(x - w / 2 + 9 + i * 13 + j * 13, y - 42 - i * 9, 8, 6.5),
                    0,
                )
    fill(
        c,
        rgb("c08a4a"),
        poly([(x - w / 2, y - 42), (x + w / 2, y - 42), (x + w * 0.38, y), (x - w * 0.38, y)]),
        5,
    )
    for k in (12, 24):
        line(c, rgb("976532"), [(x - w * 0.45 + k * 0.2, y - 42 + k), (x + w * 0.45 - k * 0.2, y - 42 + k)], 3)


def pot(c, x, y, s, col):
    def f(c):
        c.new_path()
        c.move_to(x - 9 * s, y - 60 * s)
        c.line_to(x + 9 * s, y - 60 * s)
        c.curve_to(x + 7 * s, y - 48 * s, x + 27 * s, y - 44 * s, x + 25 * s, y - 24 * s)
        c.curve_to(x + 23 * s, y - 8 * s, x + 12 * s, y, x + 10 * s, y)
        c.line_to(x - 10 * s, y)
        c.curve_to(x - 12 * s, y, x - 23 * s, y - 8 * s, x - 25 * s, y - 24 * s)
        c.curve_to(x - 27 * s, y - 44 * s, x - 7 * s, y - 48 * s, x - 9 * s, y - 60 * s)

    fill(c, col, f, 5)
    line(c, mix(col, (1, 0.9, 0.7), 0.45), [(x - 22 * s, y - 34 * s), (x + 22 * s, y - 34 * s)], 3 * s)


SKINS = (rgb("b97a52"), rgb("a56a45"), rgb("c98a60"))


def merchant(c, x, y, robe, turb, t, f=1):
    c.save()
    c.translate(x, y + sin(t * 1.3 + x) * 2)
    c.scale(f, 1)
    fill(c, robe, poly([(-36, 0), (-30, -90), (-14, -118), (14, -118), (30, -90), (36, 0)]), 6)
    line(
        c,
        mix(robe, (0, 0, 0), 0.18),
        [(-24, -86), (10 + sin(t * 1.7 + x) * 5, -58), (34, -66 + sin(t * 1.7 + x) * 6)],
        19,
    )
    fill(c, SKINS[1], circ(40, -66 + sin(t * 1.7 + x) * 6, 8), 0)
    fill(c, SKINS[0], circ(0, -138, 21), 4)
    fill(c, rgb("4a2b22"), lambda c: (c.new_path(), c.arc(1, -133, 20, 0.1, pi - 0.1), c.close_path()), 0)
    fill(c, turb, circ(0, -152, 27, 15), 4)
    fill(c, mix(turb, (1, 1, 1), 0.25), circ(-3, -158, 20, 9), 0)
    c.restore()


def stall(c, x, y, w, cols, goods, t, seed, who):
    r = random.Random(seed)
    h = 292
    fill(c, rgb("6e3b2c"), rect(x + 12, y - h + 20, w - 24, h - 20), 0)
    c.save()
    c.translate(x + w * 0.5, y - 54)
    c.scale(0.92, 0.92)
    merchant(c, 0, 0, *who, t + seed, 1 if seed % 2 else -1)
    c.restore()
    for px in (x + 8, x + w - 16):
        fill(c, rgb("7d4a30"), rect(px, y - h, 10, h), 4)
    fill(c, rgb("9b6038"), rect(x - 4, y - 74, w + 8, 74), 6)
    fill(c, rgb("b87a48"), rect(x - 10, y - 84, w + 20, 14), 5)
    for i in range(int(w / 50)):
        line(c, rgb("7f4b2d"), [(x + 20 + i * 50, y - 66), (x + 20 + i * 50, y - 4)], 3)
    n = len(goods)
    for i, g in enumerate(goods):
        gx = x + w * (i + 0.5) / n
        if g == "p":
            pot(c, gx, y - 84, 1.05, rgb("b9573a") if i % 2 else rgb("d9a15a"))
        else:
            basket(
                c,
                gx,
                y - 84,
                w / n * 0.86,
                {"d": rgb("6b2f1e"), "o": rgb("e08a2e"), "s": rgb("d9a531"), "g": rgb("7c8f45")}[g],
                r,
            )
    m = 8
    s = (w + 60) / m
    for i in range(m):
        a = x - 30 + i * s
        col = cols[i % 2]
        sw = sin(t * 1.6 + i * 0.55 + seed) * 4

        def f(c, a=a, sw=sw):
            tx = x + (a + 30 - x) * w / (w + 60)
            ts = w / m
            c.new_path()
            c.move_to(tx, y - h - 46)
            c.line_to(tx + ts, y - h - 46)
            c.line_to(a + s, y - h + 36 + sw)
            c.arc(a + s / 2, y - h + 36 + sw, s / 2, 0, pi)
            c.close_path()

        fill(c, col, f, 8, 0.24)


def camel(c, x, y, s, t, f=1):
    col = rgb("c58a52")
    d = mix(col, DARK, 0.25)
    b = sin(t * 1.2) * 3
    c.save()
    c.translate(x, y)
    c.scale(s * f, s)
    for lx, q in ((-62, d), (48, d), (-42, col), (66, col)):
        fill(c, q, poly([(lx - 9, -95), (lx + 11, -95), (lx + 6, 0), (lx - 6, 0)]), 3)

    def body(c):
        c.new_path()
        c.move_to(-88, -120)
        c.curve_to(-80, -170, -45, -165, -30, -178)
        c.curve_to(-12, -222, 16, -222, 32, -176)
        c.curve_to(60, -160, 82, -150, 96, -168)
        c.curve_to(112, -190, 112, -235, 122, -262 + b)
        c.line_to(146, -256 + b)
        c.curve_to(142, -205, 140, -150, 108, -112)
        c.curve_to(80, -78, -60, -74, -88, -120)
        c.close_path()

    fill(c, col, body, 7)
    c.save()
    c.translate(134, -262 + b)
    c.rotate(sin(t * 0.8) * 0.05)
    fill(
        c,
        col,
        lambda c: (
            c.new_path(),
            c.move_to(-16, 6),
            c.curve_to(-18, -26, 8, -30, 20, -22),
            c.curve_to(40, -16, 56, -10, 54, 2),
            c.curve_to(50, 14, 10, 16, -16, 6),
        ),
        4,
    )
    fill(c, d, circ(-6, -24, 6, 9), 0)
    line(c, DARK, [(12, -10), (20, -8)], 3.5)
    line(c, rgb("a3352c"), [(24, -20), (22, 10)], 4)
    c.restore()
    line(c, d, [(-88, -122), (-98, -95 + b), (-96, -74 + b)], 6)
    fill(c, rgb("a3352c"), poly([(-34, -180), (34, -180), (46, -108), (-46, -108)]), 5)
    for k, q in ((-160, "e9b44c"), (-140, "2f6f78"), (-122, "e9b44c")):
        line(c, rgb(q), [(-39, k), (39, k)], 5)
    for i in range(8):
        line(c, rgb("e9b44c"), [(-42 + i * 12, -106), (-42 + i * 12, -94)], 3)
    c.restore()


def cloud(c, x, y, s, col, seed):
    r = random.Random(seed)
    n = 6
    bl = []
    for i in range(n):
        u = (i + 0.5) / n
        bl.append(((u - 0.5) * 300, -26 - 46 * sin(pi * u) * (0.7 + 0.5 * r.random()), 40 + 38 * sin(pi * u)))

    def f(c):
        c.new_path()
        for a, b, q in bl:
            c.new_sub_path()
            c.arc(a, b, q, 0, 2 * pi)
        c.rectangle(-140, -34, 280, 38)

    c.save()
    c.translate(x, y)
    c.scale(s, s)
    fill(c, col, f, 12, 0.16)
    c.translate(12, 14)
    c.scale(0.8, 0.72)
    fill(c, mix(col, (1, 1, 1), 0.4), f, 0)
    c.restore()


def hills(c, col, base, amp, seed, sh=10):
    r = random.Random(seed)
    a = [r.random() * 6 for _ in range(4)]

    def f(c):
        c.new_path()
        c.move_to(-1900, 1600)
        for i in range(0, 97):
            x = -1900 + i * 60
            c.line_to(
                x,
                base
                - amp * (0.5 * sin(x * 0.0021 + a[0]) + 0.3 * sin(x * 0.0053 + a[1]) + 0.16 * sin(x * 0.013 + a[2])),
            )
        c.line_to(3860, 1600)
        c.close_path()

    fill(c, col, f, -sh, 0.13)


def pilgrim(c, x, y, s, col, t):
    c.save()
    c.translate(x, y + sin(t * 2 + x) * 1.2)
    c.scale(s, s)
    fill(c, col, poly([(-11, 0), (-8, -34), (8, -34), (11, 0)]), 3)
    fill(c, SKINS[int(x) % 3], circ(0, -42, 8), 0)
    fill(c, mix(col, (1, 1, 1), 0.3), lambda c: (c.new_path(), c.arc(0, -44, 9, pi, 2 * pi), c.close_path()), 0)
    c.restore()


KX, KY = 960, 800


def kaaba(c, g, gl):
    w = lerp(300, 560, g)
    h = lerp(330, 2080, g**1.0)
    u = w / 300
    x0 = KX - w * 0.60
    x1 = KX + w * 0.22
    x2 = KX + w * 0.52
    top = KY - h
    pr = 16 * u  # perspective of receding side
    # ground shadow
    c.set_source_rgba(*SHADOW, 0.25)
    circ(KX + 20 * u, KY + 6, w * 0.68, 20 * u)(c)
    c.fill()
    blk = rgb("26222b")
    sid = rgb("17141c")
    fill(
        c,
        rgb("d8c7ae"),
        poly(
            [
                (x0 - 9 * u, KY + 10 * u),
                (x1 + 3 * u, KY + 10 * u),
                (x2 + 9 * u, KY - pr * 0.5 + 6 * u),
                (x2 + 5 * u, KY - pr * 0.5 - 14 * u),
                (x1, KY - 12 * u),
                (x0 - 5 * u, KY - 12 * u),
            ]
        ),
        6,
    )
    fill(c, blk, poly([(x0, KY - 10 * u), (x1, KY - 10 * u), (x1, top), (x0, top)]), 10, 0.25)
    fill(c, sid, poly([(x1, KY - 10 * u), (x2, KY - pr * 0.5 - 12 * u), (x2, top + pr), (x1, top)]), 0)
    c.set_line_width(2 * u)
    for i in range(1, 12):  # cloth folds
        X = lerp(x0, x1, i / 12)
        c.set_source_rgba(1, 0.85, 0.7, 0.055)
        c.move_to(X, top + 4)
        c.line_to(X, KY - 14 * u)
        c.stroke()
    for i in range(1, 5):
        X = lerp(x1, x2, i / 5)
        c.set_source_rgba(1, 0.85, 0.7, 0.04)
        c.move_to(X, top + pr * i / 5 + 4)
        c.line_to(X, KY - 14 * u)
        c.stroke()
    G = mix(rgb("d9a43c"), rgb("ffd873"), gl)
    G2 = mix(G, sid, 0.35)
    by = top + 62 * u
    bh = 34 * u
    fill(c, G, rect(x0, by, x1 - x0, bh), 0)
    fill(c, G2, poly([(x1, by), (x2, by + pr * 0.75), (x2, by + pr * 0.75 + bh * 0.96), (x1, by + bh)]), 0)
    n = 11
    for i in range(n):
        X = x0 + (x1 - x0) * (i + 0.5) / n
        q = 9.5 * u
        Y = by + bh / 2
        fill(c, blk, poly([(X - q, Y), (X, Y - q), (X + q, Y), (X, Y + q)]), 0)
        fill(c, G, circ(X, Y, 3.6 * u), 0)
    for i in range(4):
        X = lerp(x1, x2, (i + 0.5) / 4)
        Y = by + bh / 2 + pr * 0.75 * (i + 0.5) / 4
        q = 8.5 * u
        fill(c, sid, poly([(X - q * 0.8, Y), (X, Y - q), (X + q * 0.8, Y), (X, Y + q)]), 0)
    for dy, lw in ((-6, 2.5), (40, 2.5)):
        line(c, G, [(x0, by + dy * u), (x1, by + dy * u)], lw * u)
        line(c, G2, [(x1, by + dy * u), (x2, by + dy * u + pr * 0.75)], lw * u)
    for i in range(5):  # medallions below band
        X = lerp(x0, x1, (i + 0.5) / 5)
        fill(c, G, circ(X, by + 62 * u, 7 * u), 0)
        fill(c, blk, circ(X, by + 62 * u, 3.5 * u), 0)
    dx = lerp(x0, x1, 0.72)
    dw = 48 * u
    dy = KY - 48 * u
    dh = 96 * u
    fill(c, G, rect(dx - dw / 2 - 6 * u, dy - dh - 6 * u, dw + 12 * u, dh + 6 * u), 0)
    fill(c, rgb("8f5f1f"), rect(dx - dw / 2, dy - dh, dw, dh), 0)
    fill(c, G, rect(dx - dw / 2 + 3 * u, dy - dh + 3 * u, dw / 2 - 5 * u, dh - 6 * u), 0)
    fill(c, G, rect(dx + 2 * u, dy - dh + 3 * u, dw / 2 - 5 * u, dh - 6 * u), 0)
    for k in range(3):
        for sx in (-dw / 4, dw / 4):
            fill(c, rgb("8f5f1f"), circ(dx + sx, dy - dh * (k + 0.6) / 3.2, 4.5 * u), 0)
    if gl > 0:  # lit edge
        c.set_source_rgba(1, 0.86, 0.5, 0.75 * gl)
        c.set_line_width(3.5 * u)
        c.move_to(x0, KY - 12 * u)
        c.line_to(x0, top)
        c.line_to(x1, top)
        c.line_to(x2, top + pr)
        c.stroke()
    return top, w


def bird(c, x, y, s, f, flap, col):
    # small, round paper bird
    hi = mix(col, (1, 1, 1), 0.22) if sum(col) < 1.5 else mix(col, DARK, 0.16)
    c.save()
    c.translate(x, y)
    c.scale(s * f, s)
    c.rotate(-0.12)
    fill(
        c,
        hi,
        lambda c: (
            c.new_path(),
            c.move_to(-9, -2),
            c.curve_to(-16, -6, -24, -5, -25, -1),
            c.curve_to(-24, 4, -15, 4, -9, 4),
            c.close_path(),
        ),
        0,
    )
    fill(c, col, circ(0, 0, 13, 9.5), 2, 0.15)
    fill(c, col, circ(11, -5.5, 7.2), 0)
    fill(c, rgb("e8a13c"), poly([(17.2, -7.5), (23, -5), (17.2, -3)]), 0)
    fill(c, (1, 1, 1) if sum(col) < 1.5 else DARK, circ(13, -7, 1.2), 0)
    c.translate(-1, -3)
    c.rotate(-0.5 - flap * 0.75)
    c.scale(1, 0.55 + 0.45 * abs(flap))
    fill(
        c,
        hi,
        lambda c: (
            c.new_path(),
            c.move_to(6, 1),
            c.curve_to(7, -9, 2, -20, -6, -22),
            c.curve_to(-13, -20, -11, -5, -6, 2),
            c.curve_to(-2, 5, 4, 4, 6, 1),
        ),
        0,
    )
    c.restore()


def rays(c, x, y, L, t, k):
    c.save()
    c.translate(x, y)
    R = C.RadialGradient(0, 0, L * 0.03, 0, 0, L)
    R.add_color_stop_rgba(0, 1, 0.93, 0.72, 0.7 * k)
    R.add_color_stop_rgba(0.5, 1, 0.88, 0.62, 0.3 * k)
    R.add_color_stop_rgba(1, 1, 0.85, 0.6, 0)
    c.set_source(R)
    c.new_path()
    for i in range(18):
        a = i * 2 * pi / 18 + t * 0.035
        d = 0.075 + 0.03 * sin(i * 2.4 + t * 0.6)
        c.move_to(0, 0)
        c.line_to(cos(a - d) * L, sin(a - d) * L)
        c.line_to(cos(a + d) * L, sin(a + d) * L)
        c.close_path()
    c.fill()
    c.arc(0, 0, L * 0.6, 0, 2 * pi)
    R = C.RadialGradient(0, 0, L * 0.01, 0, 0, L * 0.6)
    R.add_color_stop_rgba(0, 1, 0.95, 0.78, 0.9 * k)
    R.add_color_stop_rgba(1, 1, 0.88, 0.6, 0)
    c.set_source(R)
    c.fill()
    c.restore()


def paper_texture():
    """A soft paper grain with darker corners. Every frame is multiplied by it."""
    noise = np.random.default_rng(3)
    grain = cv2.GaussianBlur(noise.normal(0, 1, (H, W)).astype("f4"), (0, 0), 1.1)
    fibre = cv2.GaussianBlur(noise.normal(0, 1, (H, W)).astype("f4"), (0, 0), sigmaX=9, sigmaY=1.2)
    y, x = np.mgrid[0:H, 0:W]
    corners = 1 - 0.17 * (((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / 1.4
    paper = (0.975 + 0.016 * grain / grain.std() + 0.008 * fibre / fibre.std()) * corners * 255
    return np.repeat(np.clip(paper, 0, 255).astype("u1")[:, :, None], 3, 2)


PAPER = paper_texture()
