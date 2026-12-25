"""The eight scenes of the film. Each function draws one scene at time t (seconds)."""

import random
from math import cos, pi, sin

import cairocffi as C
import cv2
import numpy as np

import story
from characters import *
from drawing import *
from world import *


def caption(c, who, text, a, b, t, top=False, px=960):
    al = min(smooth(t, a, a + 0.35), 1 - smooth(t, b - 0.35, b))
    if al <= 0:
        return
    c.identity_matrix()
    c.push_group()
    L = text.split("\n")
    fs = 42
    c.select_font_face("Lora", C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD)
    c.set_font_size(fs)
    name = who + ":  " if who else ""
    W0 = [c.text_extents((name if i == 0 else "") + l)[4] for i, l in enumerate(L)]
    w = max(W0) + 84
    h = len(L) * 54 + 30
    y = 34 if top else 1050 - h
    x = px - w / 2

    def rr(c, r=16):
        c.new_path()
        for X, Y, q in (
            (x + w - r, y + r, -0.5),
            (x + w - r, y + h - r, 0),
            (x + r, y + h - r, 0.5),
            (x + r, y + r, 1),
        ):
            c.arc(X, Y, r, q * pi, (q + 0.5) * pi)
        c.close_path()

    fill(c, rgb("fff3da"), rr, 7, 0.35)
    col = {"Boy": "1f7672", "Father": "9b3a28", "Shopkeeper": "4f6b3d"}.get(who)
    for i, l in enumerate(L):
        X = px - W0[i] / 2
        Y = y + 54 * (i + 1) - 3
        if i == 0 and name:
            c.set_source_rgb(*rgb(col))
            c.move_to(X, Y)
            c.show_text(name)
            X += c.text_extents(name)[4]
        c.set_source_rgb(*rgb("3a211b"))
        c.move_to(X, Y)
        c.show_text(l)
    c.pop_group_to_source()
    c.paint_with_alpha(al)


def opening(c, t):  # the title, the narrator and the walking boy all start together
    k = smooth(t, -2.2, 7.4)
    fx = lerp(-330, 560, k)
    v = 1 - smooth(t, 5.7, 7.0)
    world(
        c,
        t,
        z0=1 + 0.03 * smooth(t, -2, 8),
        chars=pair(t, fx, fx + 120 + 75 * smooth(t, 5.5, 7.3), v, v, hold=1 - smooth(t, 5.3, 5.7)),
    )
    a = min(smooth(t, 0.1, 0.8), 1 - smooth(t, 6.0, 7.0))
    if a > 0:
        c.identity_matrix()
        c.select_font_face("Lora", C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD)
        c.set_font_size(92)
        T = story.TITLE
        w = c.text_extents(T)[4]
        for d, q in ((6, (*SHADOW, 0.25 * a)), (0, (*rgb("5c2a20"), a))):
            c.set_source_rgba(*q)
            c.move_to(930 - w / 2 + d * 0.7, 160 + d)
            c.show_text(T)


def kaaba_rises(c, t):  # the Kaaba grows while the boy speaks; it never stands still
    k = 0.93 * smooth(t, 1.6, 10.2) + 0.07 * smooth(t, 7, 14)
    world(
        c,
        t * 1.2,
        k=k,
        gl=smooth(t, 0.5, 4.5),
        chars=pair(
            t,
            560,
            755 + 14 * smooth(t, 1, 2),
            lk=smooth(t, 0.2, 1.2) + 0.06 * sin(t * 3),
            pt=smooth(t, 0.6, 1.6),
            fl=smooth(t, 3.2, 5) + 0.05 * sin(t * 2) * smooth(t, 3.2, 5),
        ),
    )
    c.identity_matrix()
    for i in range(22):
        q = random.Random(i + 600)
        u = (t * 0.3 + q.random()) % 1
        a = q.uniform(-2.7, -0.45)
        d = lerp(80, 860, u)
        c.set_source_rgba(1, 0.95, 0.68, 0.75 * sin(pi * u) * smooth(t, 2, 4.5))
        c.arc(960 + cos(a) * d, 760 + sin(a) * d * 0.8, q.uniform(2.5, 6.5) * (1 - 0.4 * u), 0, 2 * pi)
        c.fill()


def date_shop(c, t):
    b1 = smooth(t, -1.5, 4.6)
    bx = lerp(-330, 540, b1)
    fx = bx + 165
    if t > 4.2:
        fx = lerp(705, 1560, smooth(t, 4.4, 10.5))
    run = smooth(t, 20.3, 24.5)
    bx += run * 860
    v = 1 - smooth(t, 3.9, 4.7)
    fw = v if t < 4.3 else sin(pi * clamp((t - 4.4) / 6.1)) ** 0.5
    bw = max(v, sin(pi * clamp((t - 20.3) / 4.2)) ** 0.5)
    kn = smooth(t, 8.6, 10) * (1 - smooth(t, 11.4, 12.8))
    has = 10.4 < t < 16.2
    DX, DY = 650, 922
    zz = smooth(t, 5.4, 8) * (1 - smooth(t, 17.5, 20.5))
    z = 1 + 0.75 * zz
    cx = lerp(960, 690, zz)
    cy = lerp(540, 735, zz)

    def keep(c):
        person(c, 1190, 832, 1.45, "keeper", arm=(70 + sin(t * 1.8) * 14, -150 + sin(t * 2.6) * 8), look=-0.15)

    def front(c):
        if t < 10.4:
            date(c, DX, DY, 1.25, -0.3)
            g = smooth(t, 5, 6) * (1 - smooth(t, 9.8, 10.3))
            if g > 0:
                c.set_source_rgba(1, 0.95, 0.7, 0.9 * g)
                c.set_line_width(4)
                for i in range(8):
                    a = i * pi / 4 + t * 0.6
                    r = 30 + 5 * sin(t * 4)
                    c.move_to(DX + cos(a) * r, DY + sin(a) * r * 0.8)
                    c.line_to(DX + cos(a) * (r + 13), DY + sin(a) * (r + 13) * 0.8)
                    c.stroke()
        shadow(c, fx, 925, 110)
        shadow(c, bx, 932, 75)
        person(c, fx, 925, 1.42, "father", max(0, fw), fx * 0.032, arm=(-60, -105) if t < 4.1 else (40, -112))
        chew = smooth(t, 16.1, 16.5) * (1 - smooth(t, 19, 19.6))
        reach = (lerp(24, (DX - bx - 14) / 1.42, kn), lerp(-72, -20, kn))
        up = smooth(t, 12.6, 15.2) * (1 - smooth(t, 16.6, 17.5))
        A = (lerp(reach[0], 30, up), lerp(reach[1], -168, up))
        person(
            c,
            bx,
            932,
            1.42,
            "boy",
            bw if t < 5 or t > 20 else 0,
            bx * 0.045,
            -0.55 * smooth(t, 5.2, 6.2) * (1 - smooth(t, 12.6, 14))
            + 0.05 * sin(t * 11) * chew
            - 0.35 * smooth(t, 18, 20),
            A,
            (((fx - 85 - bx) / 1.42), -108) if t < 4.1 else (-32, -72),
            kn=kn,
            rot=0.42 * kn,
            item=has,
        )

    shop(c, t, keep, front, z, cx, cy)
    return (0.62 * smooth(t, 14.6, 19.5), smooth(t, 14.6, 19.5))


def noise_marks(c, x, y, s, t, col):
    k = (t % 1.1) / 1.1
    c.save()
    c.translate(x, y)
    c.scale(s * (0.6 + 0.6 * k), s * (0.6 + 0.6 * k))
    c.set_source_rgba(*col, 1 - k)
    c.set_line_width(9)
    for i in range(3):
        c.new_path()
        for j in range(6):
            (c.move_to if j == 0 else c.line_to)(30 + i * 34 + (j % 2) * 18, (j - 2.5) * (18 + i * 10))
        c.stroke()
    c.restore()


def noisy_bazaar(c, t):
    h = smooth(t, 0.3, 5.5)
    j = h * 3

    def chars(c):
        for i, (kd, sp, y, s, f) in enumerate(
            (
                ("p0", 150, 985, 1.1, 1),
                ("p1", 175, 975, 1.05, -1),
                ("p2", 200, 990, 1.12, 1),
                ("p3", 160, 980, 1.08, -1),
                ("p1", 165, 978, 1.05, 1),
            )
        ):
            X = ((i * 520 + t * sp * f) % 2700) - 390
            person(
                c,
                X,
                y,
                s,
                kd,
                1,
                X * 0.045 * f,
                arm=(50 + sin(t * 5 + i) * 12, -150 + sin(t * 4 + i) * 25),
                f=f,
            )
        camel(c, 2500 - t * 190, 1000, 1.15, t * 3, -1)
        pair(
            t,
            860,
            1035,
            lk=0.1 - 0.1 * h,
            pt=smooth(t, 7.6, 8.6) * (1 - smooth(t, 13, 14)) * 0.8,
            fl=0.35 * smooth(t, 9, 10.5),
        )(c)

    world(
        c,
        t,
        loom=lerp(1, 1.2, h),
        z0=1.02,
        chars=chars,
        birds=0,
        cx=960 + sin(t * 7) * j,
        cy0=540 + sin(t * 9 + 1) * j * 0.7,
    )
    c.identity_matrix()
    if h > 0.2:
        for i, (X, Y, f) in enumerate(((480, 560, 1), (1440, 540, -1), (330, 380, 1), (1600, 380, -1))):
            c.save()
            c.translate(X, Y)
            c.scale(f, 1)
            noise_marks(c, 0, 0, 0.9 * h, t + i * 0.37, (rgb("b5402f"), rgb("7a3b1e"))[i % 2])
            c.restore()
        for kd, t0, f in (("p2", 1.6, 1), ("p3", 4.2, -1), ("p0", 12.0, 1)):
            X = (t - t0) * 820 - 350
            X = X if f > 0 else 1920 - X
            if -400 < X < 2320:
                person(c, X, 1440, 2.6, kd, 1, X * 0.012 * f, f=f, arm=(50, -120))
        for i in range(12):
            q = random.Random(i)
            k = (t * 0.25 + q.random()) % 1
            c.set_source_rgba(0.62, 0.45, 0.3, 0.2 * sin(pi * k) * h)
            c.arc(q.uniform(0, 1920) + 60 * k, 980 - 150 * k, 70 + 90 * k, 0, 2 * pi)
            c.fill()
    return (0.55, 0.8)


def father_asks(c, t):
    world(c, t * 0.6, z0=1.2, cx=1010, cy0=590, loom=1.08, birds=0)
    c.identity_matrix()
    c.set_source_rgba(0.30, 0.20, 0.18, 0.34)
    c.paint()
    kn = smooth(t, 0.6, 2.4)
    up = smooth(t, 17, 19)
    K = kn * (1 - up)
    sh = smooth(t, 5.6, 6.8) * (1 - smooth(t, 16.4, 17.6))
    q = smooth(t, 12.2, 13.6)
    e = max(smooth(t, 2.4, 3.4) * (1 - smooth(t, 5.2, 6)), q)
    shadow(c, 740, 950, 170)
    shadow(c, 1110, 952, 110)
    person(c, 740, 950, 1.95, "father", look=-0.12, kn=K, arm=(lerp(70, 128, e), lerp(-70, -108, e)))
    person(
        c,
        1110,
        952,
        1.95,
        "boy",
        look=-0.75 * sh + 0.03 * sin(t * 2),
        f=-1,
        arm=(lerp(24, 34, sh), lerp(-70, -92, sh)),
        back=(-30, -72),
    )
    b = smooth(t, 7, 8) * (1 - smooth(t, 11.4, 12.2))
    if b > 0:
        for X, Y, r in ((1235, 470, 13), (1290, 410, 21)):
            fill(c, rgb("fff3da"), circ(X, Y, r * b), 5)
        cloud(c, 1490, 350, 1.55 * b, rgb("fff3da"), 71)
        c.save()
        c.translate(1490, 285)
        c.scale(b, b)
        date(c, 0, 0, 4.2, -0.3)
        c.restore()
    return (0.42, 0.7)


def apology(c, t):
    k = smooth(t, -1.2, 3.6)
    fx = lerp(-420, 640, k)
    bx = fx + 165
    v = 1 - smooth(t, 2.9, 3.6)
    fg = smooth(t, 4, 5) * (1 - smooth(t, 8.6, 9.4))
    ok = smooth(t, 9.2, 10.4)
    pk = smooth(t, 10, 12.2)

    def keep(c):
        person(
            c,
            1180,
            832,
            1.45,
            "keeper",
            f=-1,
            look=-0.05,
            arm=(lerp(48, 104, ok), lerp(-120, -172 + sin(t * 2.4) * 7, ok)),
            item=ok > 0.4,
        )

    def front(c):
        shadow(c, fx, 925, 110)
        shadow(c, bx, 932, 75)
        person(
            c,
            fx,
            925,
            1.42,
            "father",
            v,
            fx * 0.032,
            arm=(lerp(58, 100, fg), lerp(-98, -150 + sin(t * 2.4) * 6, fg)),
        )
        person(
            c,
            bx,
            932,
            1.42,
            "boy",
            v,
            bx * 0.045,
            lerp(-0.6 * smooth(t, 3.2, 4.6), 0.2, pk),
            (lerp(24, 30, fg), lerp(-72, -95, smooth(t, 4, 5) * (1 - pk))),
            ((fx + 88 - bx) / 1.42, -108) if t < 4 else (-32, -72),
        )

    e = smooth(t, 3, 7)
    shop(c, t, keep, front, 1 + 0.16 * e, lerp(960, 940, e), lerp(540, 585, e))
    return (0.42 * (1 - pk), 0.7 * (1 - pk))


def kaaba_rises_again(c, t):  # light, growth, the boy's words and his jumping all together
    k = smooth(t, 0.3, 6.6) * 0.985 + 0.015 * smooth(t, 6.4, 11)
    jp = max(0, sin((t - 0.5) * 2 * pi / 0.95)) * lerp(62, 120, k) * min(smooth(t, 0.5, 0.9), 1 - smooth(t, 9.2, 10))
    world(
        c,
        t * 1.25,
        k=k,
        gl=smooth(t, 0.1, 2.4),
        chars=pair(
            t,
            560,
            755,
            lk=0.7 + 0.3 * smooth(t, 0.1, 0.6),
            pt=0.6 + 0.4 * smooth(t, 0.1, 0.6),
            fl=smooth(t, 0.6, 1.8),
            jump=jp,
        ),
    )
    c.identity_matrix()  # little golden sparks bursting up with the light
    for i in range(34):
        q = random.Random(i + 300)
        u = (t * 0.42 + q.random()) % 1
        a = q.uniform(-2.7, -0.45)
        d = lerp(80, 900, u)
        al = sin(pi * u) * smooth(t, 0.4, 1.6)
        c.set_source_rgba(1, 0.95, 0.68, 0.9 * al)
        c.arc(960 + cos(a) * d, 760 + sin(a) * d * 0.8, q.uniform(3, 8) * (1 - 0.4 * u), 0, 2 * pi)
        c.fill()


def at_home(c, t):  # quiet evening at home, father's voice
    r = smooth(t, 8.2, 12.2) * (1 - smooth(t, 15, 19.2))
    zz = smooth(t, 4.6, 8.2) * (1 - 0.82 * smooth(t, 19.8, 23))
    z = lerp(1.0, 3.2, zz)
    camera(c, lerp(960, 1195, zz**0.6), lerp(560, 752, zz**0.6), z, 1)
    fill(c, rgb("c98d5e"), rect(-200, -200, 2400, 1500), 0)
    for i in range(46):
        q = random.Random(i + 3)
        X, Y = q.uniform(-60, 1980), q.uniform(20, 740)
        fill(c, rgb("bd8152"), rect(X, Y, 46, 15), 0)
        fill(c, rgb("bd8152"), rect(X + 22, Y + 21, 46, 15), 0)
    for X in range(60, 1920, 230):
        fill(c, rgb("6e3b2c"), rect(X, -60, 34, 90), 6)
    # window onto the night, the Kaaba in the distance
    fill(c, rgb("e2b07a"), arch(330, 690, 400, 520), 8)
    c.save()
    arch(330, 672, 340, 470)(c)
    c.clip()
    G = C.LinearGradient(0, 200, 0, 680)
    G.add_color_stop_rgb(0, *rgb("1b2a52"))
    G.add_color_stop_rgb(1, *rgb("6b6a94"))
    c.set_source(G)
    c.paint()
    for i in range(16):
        q = random.Random(i + 70)
        c.set_source_rgba(1, 0.95, 0.8, 0.55 + 0.35 * sin(t * 1.5 + i))
        c.arc(q.uniform(170, 490), q.uniform(230, 480), q.uniform(1.5, 3.2), 0, 2 * pi)
        c.fill()
    fill(c, rgb("fbe9b8"), circ(425, 320, 30), 0)
    fill(c, rgb("24335c"), circ(437, 313, 27), 0)
    fill(c, rgb("8a6a6e"), rect(100, 630, 500, 80), 0)
    fill(c, rgb("5d5a86"), circ(330, 700, 260, 80), 0)
    [palm(c, X, 655, h_, t * 0.6) for X, h_ in ((225, 130), (445, 100))]
    c.restore()
    line(c, rgb("8a5231"), [(140, 682), (520, 682)], 16)
    # shelf
    fill(c, rgb("8a5231"), rect(1440, 360, 380, 16), 6)
    for i, (X, s_, q) in enumerate(((1500, 1.2, "b9573a"), (1590, 0.9, "c98a4e"), (1760, 1.3, "d9a15a"))):
        pot(c, X, 360, s_, rgb(q))
    # floor, rug, cushions
    fill(c, rgb("9a5f3f"), rect(-200, 790, 2400, 500), -6, 0.2)
    fill(c, rgb("8c2f2a"), circ(960, 925, 640, 92), 8)
    c.set_source_rgb(*rgb("e3b25a"))
    c.set_line_width(6)
    circ(960, 925, 600, 78)(c)
    c.stroke()
    for i in range(24):
        a = i * pi / 12
        fill(c, rgb("e3b25a") if i % 2 else rgb("2f7f86"), circ(960 + cos(a) * 555, 925 + sin(a) * 64, 11, 6), 0)
    basket(c, 1650, 880, 190, rgb("6b2f1e"), random.Random(4))
    # lamp
    a = sin(t * 0.9) * 0.03
    c.save()
    c.translate(1290, -40)
    c.rotate(a)
    line(c, DARK, [(0, 0), (0, 250)], 5)
    R = C.RadialGradient(0, 300, 10, 0, 300, 760)
    R.add_color_stop_rgba(0, 1, 0.82, 0.45, 0.6)
    R.add_color_stop_rgba(0.4, 1, 0.72, 0.35, 0.2)
    R.add_color_stop_rgba(1, 1, 0.7, 0.3, 0)
    c.set_source(R)
    c.arc(0, 300, 760, 0, 2 * pi)
    c.fill()
    fill(c, rgb("a34a2c"), poly([(-22, 240), (22, 240), (52, 285), (38, 350), (-38, 350), (-52, 285)]), 7)
    fill(c, rgb("ffe08f"), circ(0, 300, 24), 0)
    c.restore()
    shadow(c, 690, 925, 170)
    shadow(c, 1215, 930, 110)
    g = smooth(t, 1.8, 3) * (1 - smooth(t, 6.4, 7.6)) + smooth(t, 14.4, 15.6) * (1 - smooth(t, 19.6, 20.6))
    person(
        c,
        690,
        925,
        1.75,
        "father",
        look=0.05,
        kn=1,
        arm=(lerp(56, 100, g), lerp(-58, -104 + sin(t * 1.7) * 5, g)),
    )
    person(c, 1215, 930, 1.75, "boy", look=lerp(0.0, -0.42, r) + 0.2 * smooth(t, 18, 20), f=-1, kn=0.9, arm=(34, -26))
    h = smooth(t, 5, 7)
    if h > 0:
        c.push_group()
        body_heart(c, 1216, 790, 33, r, t)
        c.pop_group_to_source()
        c.paint_with_alpha(h)
    return (0.12 * r, 0.55 * r)


SCENES = [opening, kaaba_rises, date_shop, noisy_bazaar, father_asks, apology, kaaba_rises_again, at_home]


def gloom_mask():
    y, x = np.mgrid[0:H, 0:W]
    v = np.clip(150 - 105 * (((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / 1.6, 20, 255)
    return cv2.merge([np.clip(v * 1.12, 0, 255), v * 0.94, v * 0.86, v]).astype("u1")


GLOOM = gloom_mask()


def frame(i, t):
    """Draw scene i (0-7) at t seconds and return it as an RGB picture."""
    scene, length = SCENES[i], story.SCENES[i]["seconds"]
    lines = [(at, story.LINES[key], story.voice_seconds(key), key) for key, at in story.SCENES[i]["lines"].items()]

    TALKING.clear()
    for at, info, seconds, _ in lines:
        if info["speaker"] != "narrator" and not info.get("voice_over") and at < t < at + seconds:
            TALKING[info["speaker"]] = 0.07 * sin(t * 8.5) * (0.6 + 0.4 * sin(t * 3.1))

    surface = C.ImageSurface(C.FORMAT_RGB24, W, H)
    gray, dark = scene(C.Context(surface), t) or (0, 0)
    surface.flush()
    picture = np.frombuffer(surface.get_data(), "u1").reshape(H, W, 4)

    if gray > 0:  # the gloomy look: less color, darker corners
        g = cv2.cvtColor(picture, cv2.COLOR_BGRA2GRAY)
        g = cv2.merge([g, cv2.convertScaleAbs(g, alpha=0.92), cv2.convertScaleAbs(g, alpha=0.86), g])
        picture = cv2.addWeighted(picture, 1 - gray, g, gray, 0)
        darker = cv2.multiply(picture, GLOOM, scale=1 / 255)
        picture = cv2.addWeighted(picture, 1 - 0.5 * dark, darker, 0.5 * dark, 0)

    picture = np.ascontiguousarray(picture).copy()
    top = C.ImageSurface.create_for_data(memoryview(picture).cast("B"), C.FORMAT_RGB24, W, H, W * 4)
    c = C.Context(top)
    for at, info, seconds, key in lines:
        name = "" if info["speaker"] == "narrator" or info.get("voice_over") else info["speaker"].capitalize()
        place = story.SCENES[i].get("caption_x", {}).get(key, 960)
        caption(
            c,
            name,
            info["caption"],
            at - 0.15,
            at + seconds + 0.75,
            t,
            story.SCENES[i].get("caption_top", False),
            place,
        )

    fade_in = 0.4 if i == 0 else 0.35
    fade_out = 1.4 if i == len(SCENES) - 1 else 0.35
    fade = max(1 - smooth(t, 0, fade_in), smooth(t, length - fade_out, length - 0.03))
    if fade > 0:
        c.identity_matrix()
        c.set_source_rgba(0.08, 0.04, 0.05, fade)
        c.paint()
    top.flush()
    return cv2.multiply(cv2.cvtColor(picture, cv2.COLOR_BGRA2RGB), PAPER, scale=1 / 255)
