"""The bazaar around the Kaaba, and the date shop."""

import random
from math import cos, pi, sin

import cairocffi as C

from drawing import *

rb = random.Random(5)
BACK = []
x = -2700
while x < 4500:
    w = rb.randint(150, 260)
    if not 610 < x + w / 2 < 1310:
        BACK.append((x, w, rb.randint(170, 330), rb.choice(FAR), rb.random()))
    x += w - 8
MID = [
    (-150, 215, 300, WALL[1], 0.3),
    (60, 200, 390, WALL[0], 0.62),
    (255, 215, 330, WALL[2], 0.13),
    (1450, 250, 340, WALL[4], 0.4),
    (1690, 240, 420, WALL[1], 0.7),
]
for a, b in ((-2700, -160), (1922, 4500)):
    x = a
    while x < b:
        w = min(rb.randint(210, 330), b - x + 8)
        MID.append((x, w, rb.randint(250, 430), rb.choice(WALL), rb.random()))
        x += w - 6


def mono(q):
    q = rgb(q)
    return (q, mix(q, DARK, 0.035))


YE, OR, BE, HO = mono("e6b04a"), mono("dd8440"), mono("dcbf92"), mono("cf9a4a")
STALLS = [(260, OR, "ddd", 2), (-120, YE, "sgod", 1), (1400, YE, "pppp", 3), (1790, BE, "osgs", 4)]
_c = [BE, OR, YE]
_g = ["ppop", "dodd", "ogsd", "pspg", "dpdp"]
for i in range(6):
    STALLS.append((-560 - i * 430, _c[i % 3], _g[i % 5], 5 + i))
for i in range(5):
    STALLS.append((2250 + i * 430, _c[(i + 1) % 3], _g[(i + 2) % 5], 12 + i))


MERCHANTS = [(rgb("6f8f7a"), rgb("f3e3c3")), (rgb("3f5f86"), rgb("d98a3c")), (rgb("9b4a5a"), rgb("f3e3c3"))]


BIRD_COLORS = ["fff8ea", "1f2c4d", "fff8ea", "17181f", "2a3a63"]


_r = random.Random(21)
SPARKS = [
    (_r.uniform(-500, 2400), _r.uniform(0, 2600), _r.uniform(40, 150), _r.uniform(2, 6), _r.random() * 6)
    for _ in range(90)
]


def flock(c, t, k=0):
    c.identity_matrix()
    for i in range(5):
        A = t * 0.24 + i * 1.27
        X = 960 + cos(A) * (560 + i % 3 * 110)
        Y = 250 + sin(A) * 80 + (i * 53) % 120
        bird(c, X, Y, lerp(0.95, 0.7, k), -1 if sin(A) > 0 else 1, sin(t * 8 + i * 1.7), rgb(BIRD_COLORS[i]))


def motes(c, t, gl):
    c.identity_matrix()
    c.set_operator(C.OPERATOR_ADD)
    for X, Y, sp_, r_, o in SPARKS[:90]:
        c.set_source_rgba(1, 0.8, 0.42, gl * (0.35 + 0.3 * sin(t * 2 + o)))
        c.arc((X + 500) * 0.68 + sin(t + o) * 16, 1080 - ((Y + t * sp_ * 0.6) % 1200), r_ * 0.8, 0, 2 * pi)
        c.fill()
    c.set_operator(C.OPERATOR_OVER)


def world(c, t, k=0.0, gl=0.0, loom=1.0, z0=1.0, cx=960, cy0=None, chars=None, ks=1.0, birds=1):
    """k: 0 ordinary view .. 1 bazaar tiny, sky near, Kaaba vast"""
    z = z0 * 0.3**k
    u = ks * 1.25 * 6.4**k
    Ys = lerp(1022, 893, k)
    cy = 1022 - (Ys - 540) / z if cy0 is None else cy0
    near = k * k * (3 - 2 * k)
    c.identity_matrix()
    G = C.LinearGradient(0, 0, 0, 860)
    sun = max(near, gl * 0.45)
    for o, a, b in (
        (0, "7fa9a2", "86b4b4"),
        (0.36, "dcc59c", "ffe3a4"),
        (0.7, "f3bb85", "ffc36e"),
        (1, "f3a26d", "ff9a5e"),
    ):
        G.add_color_stop_rgb(o, *mix(rgb(a), rgb(b), sun))
    c.set_source(G)
    c.paint()
    camera(c, cx, cy, z, 0.8)
    if gl < 1 and k == 0:
        c.set_source_rgba(*rgb("fbe3a6"), 1 - smooth(gl, 0.0, 0.5))
        c.arc(1540, 560, 74, 0, 2 * pi)
        c.fill()
    if gl > 0:
        c.identity_matrix()
        sy = lerp(760, 470, near)
        for q, (R0, al) in enumerate(((720, 0.20), (560, 0.26), (420, 0.34))):
            c.set_source_rgba(1, 0.90 - 0.02 * q, 0.62, al * gl)
            c.arc(960, sy, R0 * lerp(0.45, 1.12, near) * (1 + 0.012 * sin(t * 1.1 + q)), 0, 2 * pi)
            c.fill()
        R = C.RadialGradient(960, 820, 40, 960, 820, 1250)
        R.add_color_stop_rgba(0, 1, 0.80, 0.42, 0.75 * gl)
        R.add_color_stop_rgba(0.5, 1, 0.62, 0.32, 0.32 * gl)
        R.add_color_stop_rgba(1, 1, 0.6, 0.3, 0)
        c.set_source(R)
        c.paint()
    top = (800 - 330 * u - cy) * z + 540
    kx = 960 + (KX - cx) * z
    c.identity_matrix()
    if gl > 0:
        rays(c, kx, top + 40, lerp(700, 1500, k), t, gl)
    CC = mix(rgb("f6dcc0"), rgb("ffeccb"), gl)
    # near sky: stars and clouds come down
    for i, (X, Y, s) in enumerate(((180, 230, 0.75), (1720, 170, 0.85))):
        cloud(
            c,
            X + (-1 if i == 0 else 1) * (t * 4 + near * 500),
            Y + near * 120,
            s,
            mix(CC, rgb("e9b59b"), 0.25),
            i,
        )
    if birds:
        flock(c, t, k)

    def wide(p):
        camera(c, cx, cy, z, p)
        c.translate(960, 0)
        c.scale(1.35, 1)
        c.translate(-960, 0)

    wide(0.95)
    hills(c, rgb("c98a78"), 640, 90, 1)
    hills(c, rgb("b9705c"), 700, 60, 4)
    camera(c, cx, cy, z, 1)
    for X, w, h, col, sd in BACK:
        building(c, X, 790, w, h, col, random.Random(sd))
    for X, hh in (
        (-1900, 350),
        (-1240, 360),
        (-560, 390),
        (560, 250),
        (1362, 270),
        (2350, 380),
        (3000, 350),
        (3700, 370),
    ):
        palm(c, X, 800, hh, t)
    wide(1)
    fill(c, rgb("ecc48d"), rect(-1900, 782, 5800, 1500), -8, 0.12)
    camera(c, cx, cy, z, 1)
    fill(c, rgb("f2d3a0"), circ(KX, 850, 760, 70), 0)
    P = [(random.Random(i).uniform(0, 2 * pi), i) for i in range(20)]
    wd = 300 * min(u, 1.9)
    cs = [rgb(q) for q in ("f5ead6", "e9d9bd", "8a9a78", "c98a5a", "f5ead6")]

    def ring(front):
        for a, i in P:
            A = a + t * 0.05
            if (sin(A) > 0) == front:
                pilgrim(
                    c,
                    KX + cos(A) * (wd * 0.72 + 60 + i % 4 * 22),
                    KY + 4 + sin(A) * 34 + (14 if front else -6),
                    0.95 + 0.15 * sin(A),
                    cs[i % 5],
                    t,
                )

    if k < 0.6:
        ring(False)
    c.save()
    c.translate(KX, KY)
    c.scale(u, u)
    c.translate(-KX, -KY)
    kaaba(c, 0, gl)
    c.restore()
    ring(True)
    if k > 0:
        c.identity_matrix()
        for X, Y, s, i, d in ((430, 250, 0.95, 41, -1), (1530, 210, 1.0, 42, 1)):
            cloud(
                c,
                X + d * (1 - near) * 620 + sin(t * 0.4 + i) * 12,
                Y - (1 - near) * 380,
                s * (0.6 + 0.4 * near),
                CC,
                i,
            )
        yt = top
        R = C.RadialGradient(960, yt, 20, 960, yt, 560)
        R.add_color_stop_rgba(0, 1, 0.88, 0.56, 0.6 * near)
        R.add_color_stop_rgba(0.35, 1, 0.84, 0.5, 0.24 * near)
        R.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
        c.set_source(R)
        c.arc(960, yt, 560, 0, 2 * pi)
        c.fill()
    for side in (0, 1):
        camera(c, cx, cy, z, 1)
        ax = 0 if side == 0 else 1920
        c.translate(ax, 1080)
        c.scale(loom, loom)
        c.translate(-ax, -1080)
        on = lambda X: (X > 960) == (side == 1)
        for X, w, h, col, sd in MID:
            if on(X):
                building(c, X, 872, w, h * 0.8, col, random.Random(sd))
        for X, co, go, sd in STALLS:
            if on(X):
                stall(c, X, 935, 310, co, go, t * (1 if loom == 1 else 2), sd, MERCHANTS[sd % 3])
        X, Y, X2 = ((-60, 540, 300), (1640, 540, 1990))[side]
        c.new_path()
        c.move_to(X, Y)
        c.curve_to(X + 100, Y + 60, X2 - 100, Y + 60, X2, Y)
        c.set_source_rgb(*DARK)
        c.set_line_width(3)
        c.stroke()
        for uu in (0.2, 0.5, 0.8):
            lamp(c, lerp(X, X2, uu), Y + 180 * uu * (1 - uu), 22, t)
        for X, Y, s, o, f in (
            (1690, 1010, 0.92, 0, -1),
            (-420, 1010, 0.95, 2, 1),
            (2560, 1015, 1.0, 1, -1),
            (-1500, 1010, 0.95, 3, 1),
            (3300, 1010, 0.95, 3, -1),
        ):
            if on(X):
                camel(c, X, Y, s, t + o, f)
        if side == 1:
            pot(c, 1850, 1062, 1.6, rgb("b9573a"))
    camera(c, cx, cy, z, 1)
    if chars:
        chars(c)
    if gl > 0:
        motes(c, t, gl)


def shop(c, t, keep, front, z=1, cx=960, cy=540):
    camera(c, cx, cy, z, 1)
    fill(c, rgb("f0b27a"), rect(-600, -600, 3200, 1700), 0)
    building(c, -160, 810, 420, 640, WALL[2], random.Random(3))
    building(c, 245, 810, 360, 520, WALL[1], random.Random(8))
    building(c, 1730, 810, 420, 600, WALL[0], random.Random(4))
    fill(c, rgb("ecc48d"), rect(-600, 800, 3200, 900), -7, 0.13)
    x0, x1 = 600, 1740
    fill(c, rgb("5f3024"), rect(x0 + 20, 250, x1 - x0 - 40, 580), 0)
    for yy_ in (420,):
        fill(c, rgb("8a5231"), rect(x0 + 20, yy_, x1 - x0 - 40, 12), 5)
        for i in range(11):
            if not 4 <= i <= 6:
                pot(
                    c,
                    x0 + 75 + i * 100,
                    yy_,
                    1.0 if i % 2 else 0.8,
                    (rgb("b9573a"), rgb("c98a4e"), rgb("d9a15a"))[i % 3],
                )
    for X in (690, 860, 1500, 1660):  # hanging date bunches
        sw = sin(t * 1.2 + X) * 0.05
        c.save()
        c.translate(X, 335)
        c.rotate(sw)
        line(c, rgb("b98a3c"), [(0, -20), (0, 60)], 6)
        for j in range(17):
            q = random.Random(j + X)
            a = q.uniform(-1, 1)
            yy2 = 60 + j * 6
            line(c, rgb("c99a48"), [(0, 40), (a * 36, yy2)], 2.5)
            date(c, a * 38, yy2, 1.05, pi / 2 + a * 0.5, q.random())
        c.restore()
    keep(c)
    fill(c, rgb("9b6038"), rect(x0 - 6, 660, x1 - x0 + 12, 190), 8)
    fill(c, rgb("b87a48"), rect(x0 - 24, 640, x1 - x0 + 48, 26), 6)
    for i in range(19):
        line(c, rgb("7f4b2d"), [(x0 + 30 + i * 60, 676), (x0 + 30 + i * 60, 842)], 3.5)
    for i, X in enumerate((715, 905, 1440, 1625)):
        heap(c, X, 570, 172, 1.3, i + 2, 5)
        fill(c, rgb("c08a4a"), poly([(X - 94, 566), (X + 94, 566), (X + 74, 642), (X - 74, 642)]), 7)
        for r_ in range(3):
            line(c, rgb("976532"), [(X - 88 + r_ * 6, 584 + r_ * 18), (X + 88 - r_ * 6, 584 + r_ * 18)], 4)
    for px in (x0 - 4, x1 - 18):
        fill(c, rgb("7d4a30"), rect(px, 230, 22, 620), 6)
    n = 12
    s = (x1 - x0 + 120) / n
    for i in range(n):
        a = x0 - 60 + i * s
        sw = sin(t * 1.5 + i * 0.5) * 5

        def f(c, a=a, sw=sw, i=i):
            tx = x0 + i * (x1 - x0) / n
            ts = (x1 - x0) / n
            c.new_path()
            c.move_to(tx, 130)
            c.line_to(tx + ts, 130)
            c.line_to(a + s, 275 + sw)
            c.arc(a + s / 2, 275 + sw, s / 2, 0, pi)
            c.close_path()

        fill(c, OR[i % 2], f, 10, 0.26)
    for X in (150,):
        pot(c, X, 860, 2.2, rgb("c98a4e"))
        pot(c, X + 100, 870, 1.6, rgb("b9573a"))
    front(c)
