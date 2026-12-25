"""The boy, his father, the shopkeeper and the passers-by, and the heart inside the boy."""

from math import cos, pi, sin

import cairocffi as C

from drawing import *

# Who is speaking right now: {"boy": small head movement}. Filled in by scenes.frame().
TALKING = {}


PEOPLE = {
    "boy": ("2f8f8b", "f3c65b", "c98a60", None, "f4ead4"),
    "father": ("efe0c2", "a8462f", "b97a52", "8c3b2e", "f7efdf"),
    "keeper": ("6d8a5a", "e3b25a", "a56a45", None, "d98a3c"),
    "p0": ("9b4a5a", "e3b25a", "b97a52", "5c3a52", "f3e3c3"),
    "p1": ("b98a4e", "7a3b2a", "a56a45", "5a6b52", "c9563a"),
    "p2": ("4f6f8c", "e3b25a", "c98a60", "33465e", "efe0c2"),
    "p3": ("c7a27a", "8c3b2e", "a56a45", "7a4a34", "8a9a78"),
}


def limb(c, col, a, b, m, w, hand, hr):
    c.new_path()
    c.move_to(*a)
    c.curve_to(*m, *m, *b)
    c.set_line_cap(C.LINE_CAP_ROUND)
    c.save()
    c.translate(3, 5)
    c.restore()
    c.set_source_rgb(*col)
    c.set_line_width(w)
    c.stroke()
    d = math.hypot(b[0] - m[0], b[1] - m[1]) or 1
    fill(c, hand, circ(b[0] + (b[0] - m[0]) / d * w * 0.45, b[1] + (b[1] - m[1]) / d * w * 0.45, hr), 0)


def person(c, x, y, s, kind, walk=0, ph=0, look=0, arm=None, back=None, f=1, kn=0, rot=0, item=False):
    look += TALKING.get(kind, 0)
    child = kind == "boy"
    q0 = PEOPLE[kind]
    robe, trim, skin = map(rgb, q0[:3])
    cloak = q0[3] and rgb(q0[3])
    tb = rgb(q0[4])
    c.save()
    c.translate(x, y - abs(sin(ph)) * 6 * walk * s)
    c.scale(s * f, s)
    ht = lerp(150, 104, kn) if child else lerp(235, 150, kn)
    bw = 30 if child else 40
    hw = lerp(46, 58, kn) if child else lerp(62, 92, kn)
    q = sin(ph) * walk
    foot = rgb("5a3324")
    for k, sg in ((-1, -1), (1, 1)):
        fx = sg * q * 24 + k * 9
        lift = max(0, cos(ph) * sg) * 9 * walk
        fill(c, foot, circ(fx + 8, -6 - lift, 18, 8), 0)
        if kn < 0.3:
            line(c, skin, [(fx * 0.6, -34), (fx, -12 - lift)], 12)
    lean = -look * 10
    c.translate(0, -20)
    c.rotate(rot)
    c.translate(0, 20)

    def inv(p):
        if not p:
            return p
        X, Y = p[0], p[1] + 20
        return (X * cos(rot) + Y * sin(rot), -X * sin(rot) + Y * cos(rot) - 20)

    arm, back = inv(arm), inv(back)
    if back:
        limb(
            c,
            mix(robe, (0.25, 0.1, 0.1), 0.22),
            (lean - 4, -ht + 26),
            back,
            ((lean + back[0]) / 2 - 10, (-ht + back[1]) / 2 + 18),
            22 if child else 28,
            skin,
            9 if child else 11,
        )

    def body(c):
        c.new_path()
        c.move_to(lean - bw * 0.55, -ht)
        c.curve_to(lean + bw * 0.2, -ht - 10, lean + bw * 0.7, -ht, lean + bw * 0.8, -ht + 22)
        c.curve_to(bw, -ht * 0.5, hw - 6 + q * 9, -ht * 0.3, hw + q * 9, -24 + kn * 14)
        c.curve_to(20, -14 + kn * 10, -20, -14 + kn * 10, -hw + q * 6, -24 + kn * 14)
        c.curve_to(-hw + 6, -ht * 0.35, -bw * 1.05, -ht * 0.6, lean - bw * 0.95, -ht + 24)
        c.close_path()

    fill(c, robe, body, 8)
    if cloak:

        def ck(c):
            c.new_path()
            c.move_to(lean - bw * 0.6, -ht - 2)
            c.line_to(lean + 6, -ht - 4)
            c.curve_to(2, -ht * 0.6, -6, -ht * 0.3, -4 + q * 6, -20 + kn * 12)
            c.curve_to(-30, -14 + kn * 10, -50, -18 + kn * 10, -hw - 8 + q * 4, -26 + kn * 16)
            c.curve_to(-hw, -ht * 0.4, -bw * 1.3, -ht * 0.7, lean - bw * 0.6, -ht - 2)

        fill(c, cloak, ck, 3)
        line(c, rgb("e0a94a"), [(lean + 6, -ht - 2), (1, -ht * 0.5), (-4 + q * 6, -22 + kn * 12)], 4)
    line(c, trim, [(lean * 0.6 - bw * 0.9, -ht * 0.55), (lean * 0.6 + bw * 0.97, -ht * 0.52)], 9)
    c.save()
    c.translate(lean + 4, -ht - 2)
    c.rotate(-look * 0.55)
    R = 30 if child else 28
    fill(c, skin, rect(-9, -12, 18, 20), 0)
    fill(c, skin, circ(2, -R - 4, R), 5)
    if child:
        fill(
            c,
            rgb("3a211b"),
            lambda c: (
                c.new_path(),
                c.arc(-1, -R - 6, R + 1, pi * 0.62, pi * 1.72),
                c.curve_to(6, -R - 18, -8, -R - 6, -12, -R + 16),
                c.close_path(),
            ),
            0,
        )
        fill(c, tb, lambda c: (c.new_path(), c.arc(0, -R - 13, R - 1, pi * 1.02, pi * 1.98), c.close_path()), 4)
        line(c, trim, [(-R + 3, -R - 15), (R - 3, -R - 15)], 6)
    else:
        fill(
            c,
            rgb("43291f"),
            lambda c: (
                c.new_path(),
                c.move_to(-16, -R + 2),
                c.curve_to(-8, -R + 16, 6, -R + 17, R - 4, -R + 13),
                c.curve_to(R - 2, 2, 16, 18, 8, 17),
                c.curve_to(-6, 12, -18, -4, -16, -R + 2),
                c.close_path(),
            ),
            0,
        )
        fill(c, tb, poly([(-24, -R - 16), (-10, -R - 10), (-22, 34), (-42, 28)]), 4)
        fill(c, tb, circ(0, -R - 21, 34, 19), 5)
        for a in (
            [(-28, -R - 18), (4, -R - 30), (28, -R - 26)],
            [(-24, -R - 10), (8, -R - 20), (31, -R - 17)],
        ):
            line(c, mix(tb, DARK, 0.2), a, 3)
    fill(c, mix(skin, DARK, 0.18), circ(-7, -R - 1, 6, 8), 0)
    c.restore()
    if arm:
        limb(
            c,
            mix(robe, (0.25, 0.1, 0.1), 0.1),
            (lean + 6, -ht + 28),
            arm,
            ((lean + arm[0]) / 2 + 4, (-ht + arm[1]) / 2 + (14 if arm[1] > -ht else 6)),
            22 if child else 30,
            skin,
            9 if child else 11,
        )
        if item:
            date(c, arm[0] + 14, arm[1] - 6, 0.95, -0.4)
    c.restore()


def shadow(c, x, y, r):
    c.set_source_rgba(*SHADOW, 0.2)
    circ(x + 8, y, r, r * 0.16)(c)
    c.fill()


def pair(t, fx, bx, v=0, bw=0, lk=0, pt=0, fl=0, hold=0, s=1.0, jump=0):
    def f(c):
        shadow(c, fx, 1022, 80)
        shadow(c, bx, 1034, 56)
        ph = fx * 0.043
        bph = bx * 0.06
        hd = fx + 70.8 - bx
        fa = (lerp(lerp(40, 60, hold), 92, fl), lerp(lerp(-112, -98, hold), -186, fl))
        person(c, fx, 1022, 1.08, "father", v, ph, fl * 0.75, fa)
        person(
            c,
            bx,
            1034 - jump,
            1.0,
            "boy",
            bw,
            bph,
            lk,
            (lerp(24 + sin(bph) * 18 * bw, 84, pt), lerp(-72, -222, pt)),
            (
                lerp(lerp(-34, hd, hold), -70, min(1, jump / 40)),
                lerp(lerp(-72, -108, hold), -205, min(1, jump / 40)),
            ),
        )

    return f


def glow(c, R, k, r=2.4):
    if k <= 0:
        return
    G = C.RadialGradient(0, 0, R * 0.4, 0, 0, R * r)
    G.add_color_stop_rgba(0, 1, 0.93, 0.6, 0.95 * k)
    G.add_color_stop_rgba(1, 1, 0.85, 0.45, 0)
    c.set_source(G)
    c.arc(0, 0, R * r, 0, 2 * pi)
    c.fill()


SPOT = (
    (-0.50, -0.28, 0.20, 0.05),
    (0.48, 0.10, 0.19, 0.2),
    (0.14, -0.46, 0.13, 0.32),
    (-0.22, 0.36, 0.17, 0.42),
    (0.52, -0.38, 0.13, 0.55),
    (0.10, 0.66, 0.13, 0.65),
)


def spots(c, R, rust):
    for i, (X, Y, q, th) in enumerate(SPOT):
        g = smooth(rust, th, th + 0.32)
        if g > 0:
            fill(c, (rgb("6e3f26"), rgb("b56a35"))[i % 2], circ(X * R, Y * R, q * R * g), 0)


def body_heart(c, x, y, R, rust, t):  # 1: a little real heart, drawn as a toy
    b = 1 + 0.035 * (1 - 0.7 * rust) * sin(t * 4.2)
    c.save()
    c.translate(x, y)
    c.scale(b, b)
    glow(c, R, 1 - rust)
    c.rotate(-0.18)
    rim = mix(rgb("fff1c9"), rgb("6f4a35"), rust)
    col = mix(rgb("ef6f63"), rgb("9a6b4e"), rust)
    tube = mix(rgb("f59a86"), rgb("8a6048"), rust)

    def shape(c):
        c.new_path()
        c.move_to(0.18 * R, 0.92 * R)
        c.curve_to(-0.45 * R, 0.80 * R, -0.95 * R, 0.25 * R, -0.86 * R, -0.22 * R)
        c.curve_to(-0.78 * R, -0.66 * R, -0.25 * R, -0.74 * R, 0.05 * R, -0.56 * R)
        c.curve_to(0.40 * R, -0.74 * R, 0.88 * R, -0.50 * R, 0.86 * R, -0.05 * R)
        c.curve_to(0.84 * R, 0.42 * R, 0.55 * R, 0.80 * R, 0.18 * R, 0.92 * R)
        c.close_path()

    T = (((-0.18, -0.5), (-0.22, -1.0)), ((0.20, -0.5), (0.30, -1.08)))
    for w, cc in ((0.46, rim), (0.28, tube)):
        for a, e in T:
            line(c, cc, [(a[0] * R, a[1] * R), (e[0] * R, e[1] * R)], w * R)
    shape(c)
    c.set_source_rgb(*rim)
    c.set_line_width(0.2 * R)
    c.set_line_join(C.LINE_JOIN_ROUND)
    c.stroke_preserve()
    c.set_source_rgb(*col)
    c.fill()
    spots(c, R, rust)
    c.save()
    c.translate(-0.45 * R, -0.36 * R)
    c.rotate(-0.6)
    c.set_source_rgba(1, 1, 1, 0.6 * (1 - rust))
    circ(0, 0, R * 0.2, R * 0.1)(c)
    c.fill()
    c.restore()
    c.restore()
