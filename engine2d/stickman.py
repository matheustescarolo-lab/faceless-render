"""Monitos animados (Shorts verticales sin voz): una historia en "beats" con monitos articulados, escenarios, objetos,
texto en pantalla y camara. Plantillas S_beat (escena) y S_title (moraleja final).

Beat (params):
  scene: track | gym | city | rain | bedroom | office | stairs | mountain | void | podium | bank
  text: frase en pantalla (<= 9 palabras; *palabra* = resaltada)
  mood: calm | low | build | tense | high
  camera: static | push | pull | follow | pan
  scroll: velocidad del mundo (el heroe corre en su lugar y el fondo pasa), 0 = quieto
  actors: [{id, label, color, x, face, size, speed, hold, timeline:[{at:0-1, act, to(x), hold}]}]
  props:  [{kind, x, y, size, count, color, at, front}]
  fx: none | rain | dust | sparks | confetti | snow
"""
from __future__ import annotations

import math
import random
import sys

import skia

R = sys.modules.get("render2d") or sys.modules["__main__"]
W, H = 1080, 1920
C, paint, text, rrect, circle, icon = R.C, R.paint, R.text, R.rrect, R.circle, R.icon
ease, prog, lerp, cl, trig = R.ease, R.prog, R.lerp, R.cl, R.trig
CREAM, ORANGE, RED = R.CREAM, R.ORANGE, R.RED
INK = (12, 10, 10)
COLS = {"white": (245, 240, 232), "red": (226, 48, 52), "orange": ORANGE, "green": (66, 186, 110), "blue": (70, 140, 232),
        "gold": (236, 190, 70), "gray": (150, 146, 140), "purple": (150, 100, 220)}
GROUND = {"custom": 1420, "track": 1430, "gym": 1380, "city": 1420, "rain": 1420, "bedroom": 1400, "office": 1400, "stairs": 1500,
          "mountain": 1500, "void": 1380, "podium": 1480, "bank": 1400}
MOVING = ("walk", "run", "sprint", "tired", "climb", "push", "carry")


def col(name, default=CREAM):
    if isinstance(name, (list, tuple)) and len(name) == 3:
        return tuple(name)
    return COLS.get(str(name or "").lower(), default)


def smooth(k):
    k = cl(k)
    return k * k * (3 - 2 * k)


def _back(k):
    return R.back(k) if hasattr(R, "back") else ease(k)


# ======================================================================= POSES
# grados. muslo/brazo: 0 = abajo, + = adelante. rodilla <= 0 (dobla atras). codo >= 0 (dobla adelante).
BASE = dict(lean=0, tilt=0, thL=4, knL=-4, thR=-4, knR=-4, uaL=-8, elL=12, uaR=8, elR=12, air=0, rot=0, lie=0)


GAIT = {"walk": (0.85, 24), "tired": (0.6, 16), "climb": (0.75, 30), "push": (0.5, 28), "carry": (0.8, 20),
        "run": (1.25, 46), "sprint": (1.45, 58)}   # (pasos completos por segundo, amplitud del muslo)


def cycle_len(act, h):
    """lo que avanza el monito en un ciclo completo (dos pasos) sin que los pies resbalen."""
    A = GAIT.get(act, (0.85, 24))[1]
    return 4 * 0.46 * h * math.sin(math.radians(A)) * 0.92


def nat_speed(act, h, sp=1.0):
    return GAIT.get(act, (0.85, 24))[0] * cl(sp, 0.8, 1.2) * cycle_len(act, h)


def act_pose(act, u, sp=1.0, seed=0.0, ph=None):
    """u = segundos desde que empezo la accion; ph = fase de pasos (si viene, manda sobre u)."""
    P = dict(BASE)
    if act in ("run", "sprint"):
        f = 1.55 if act == "run" else 1.9
        ph = (u * 2 * math.pi * f * sp + seed) if ph is None else ph + seed
        s, c = math.sin(ph), math.cos(ph)
        A = 46 if act == "run" else 58
        P.update(lean=14 if act == "run" else 22, tilt=-6,
                 thL=A * s, knL=-(12 + 88 * max(0.0, c)), thR=-A * s, knR=-(12 + 88 * max(0.0, -c)),
                 uaL=-50 * s, elL=88, uaR=50 * s, elR=88)
    elif act in ("walk", "tired", "climb", "push", "carry"):
        f = {"walk": 0.95, "tired": 0.6, "climb": 0.8, "push": 0.55, "carry": 0.85}[act]
        ph = (u * 2 * math.pi * f * sp + seed) if ph is None else ph + seed
        s, c = math.sin(ph), math.cos(ph)
        A = {"walk": 24, "tired": 16, "climb": 30, "push": 28, "carry": 20}[act]
        kb = {"walk": 38, "tired": 24, "climb": 70, "push": 45, "carry": 30}[act]
        P.update(thL=A * s, knL=-(6 + kb * max(0.0, c)), thR=-A * s, knR=-(6 + kb * max(0.0, -c)),
                 uaL=-20 * s, elL=18, uaR=20 * s, elR=18)
        if act == "tired":
            P.update(lean=24, tilt=22, uaL=-6 * s, elL=6, uaR=6 * s, elR=6)
        if act == "climb":
            P.update(lean=12)
        if act == "push":
            P.update(lean=48, tilt=-30, uaL=88, elL=10, uaR=84, elR=14)
        if act == "carry":
            P.update(lean=-4, uaL=40, elL=60, uaR=36, elR=64)
    elif act == "sit":
        P.update(seat=0.36, lean=-6, thL=86, knL=-80, thR=82, knR=-78, uaL=22, elL=48, uaR=26, elR=50)
    elif act == "type":
        j = math.sin(u * 16 + seed) * 3
        P.update(seat=0.36, lean=4, tilt=8 + math.sin(u * 0.8) * 2, thL=86, knL=-80, thR=82, knR=-78,
                 uaL=58 + j, elL=34, uaR=55 - j, elR=36)
    elif act == "phone":
        P.update(tilt=26, uaL=14, elL=128, uaR=-6, elR=10, thL=3, thR=-3)
    elif act == "sleep":
        b = math.sin(u * 1.8) * 1.5
        P.update(lie=1, lean=b, thL=6, knL=-10, thR=-2, knR=-6, uaL=10, elL=30, uaR=-10, elR=10)
    elif act == "kneel":
        P.update(lean=30, tilt=40, thL=86, knL=-86, thR=-8, knR=-96, uaL=20, elL=10, uaR=10, elR=8)
    elif act == "crouch":
        P.update(lean=72, tilt=-20, thL=100, knL=-130, thR=30, knR=-120, uaL=84, elL=0, uaR=80, elR=0)
    elif act == "lift":
        k = 0.5 - 0.5 * math.cos(u * 2 * math.pi * 0.42 * sp)
        P.update(lean=lerp(42, 0, k), tilt=lerp(-20, -6, k), thL=lerp(74, 4, k), knL=lerp(-118, -4, k), thR=lerp(70, -4, k),
                 knR=lerp(-114, -4, k), uaL=lerp(36, -2, k), elL=4, uaR=lerp(32, 2, k), elR=4, bar=k)
    elif act == "celebrate":
        j = abs(math.sin(u * 5.2))
        P.update(tilt=-18, uaL=165, elL=8, uaR=-165, elR=-8, air=j * 0.10, thL=10 + 10 * j, knL=-30 * j, thR=-6, knR=-30 * j)
    elif act == "jump":
        k = cl(u / 0.9)
        cr = math.sin(min(1.0, k * 2.5) * math.pi) if k < 0.4 else 0
        P.update(lean=20 * cr, thL=60 * cr, knL=-100 * cr, thR=56 * cr, knR=-96 * cr,
                 air=0.35 * math.sin(cl((k - 0.3) / 0.7) * math.pi), uaL=150 * (1 - cr), uaR=-150 * (1 - cr))
    elif act == "fall":
        k = smooth(u / 0.8)
        P.update(rot=88 * k, tilt=20 * k, uaL=lerp(-8, 150, k), elL=20, uaR=lerp(8, 110, k), elR=30, thR=lerp(-4, -30, k))
    elif act == "point":
        P.update(uaR=92, elR=4, tilt=-4)
    elif act == "wave":
        P.update(uaR=150 + 18 * math.sin(u * 9), elR=20, tilt=-6)
    elif act == "think":
        P.update(tilt=12, uaR=30, elR=150, uaL=-6, elL=10)
    elif act == "look_up":
        P.update(tilt=-40, lean=-6)
    elif act == "sad":
        P.update(lean=10, tilt=34, uaL=-2, elL=4, uaR=2, elR=4)
    elif act == "give":   # extiende el brazo para dar algo
        k = smooth(u / 0.5)
        P.update(lean=6 * k, tilt=4, uaL=lerp(-8, 78, k), elL=lerp(12, 6, k), uaR=6, elR=14)
    elif act == "count":   # cuenta dinero en las manos
        j = math.sin(u * 7 + seed) * 6
        P.update(tilt=26, lean=4, uaL=34, elL=72 + j, uaR=30, elR=78 - j)
    elif act == "shrug":
        j = abs(math.sin(u * 2.2)) * 10
        P.update(tilt=-6 + j * 0.3, uaL=34 + j, elL=96, uaR=-28 - j, elR=100)
    elif act == "stress":   # manos a la cabeza
        j = math.sin(u * 6) * 4
        P.update(tilt=20 + j, lean=10, uaL=152, elL=150, uaR=146, elR=156)
    elif act == "dance":
        s = math.sin(u * 2 * math.pi * 1.6 + seed)
        P.update(tilt=-8 * s, lean=6 * s, uaL=120 + 40 * s, elL=40, uaR=-120 + 40 * s, elR=40,
                 thL=14 + 12 * max(0, s), knL=-26 * max(0, s), thR=-10 + 12 * max(0, -s), knR=-26 * max(0, -s), air=0.03 * abs(s))
    elif act == "water":   # riega: brazo adelante y abajo (con regadera)
        j = math.sin(u * 3) * 3
        P.update(lean=10, tilt=16, uaL=62 + j, elL=24, uaR=4, elR=12)
    elif act == "read":
        P.update(tilt=24, uaL=40, elL=84, uaR=36, elR=88)
    else:   # idle: respira
        b = math.sin(u * 2.0 + seed)
        P.update(lean=1.5 * b, tilt=2 * b)
    return P


def blend(a, b, k):
    return {key: lerp(a.get(key, BASE.get(key, 0)), b.get(key, BASE.get(key, 0)), k) for key in set(a) | set(b)}


# ======================================================================= MONITO
def figure(c, x, gy, h, P, rgb=INK, rim=(255, 196, 130), a=255, flip=False, hold=None):
    """x, gy = suelo bajo el monito; los pies (o rodillas) quedan apoyados."""
    r_head = 0.072 * h
    torso, thigh, shin, uarm, farm = 0.30 * h, 0.235 * h, 0.225 * h, 0.165 * h, 0.155 * h
    sw = 0.058 * h

    def v(ang, ln, o):
        rad = math.radians(ang)
        return (o[0] + math.sin(rad) * ln, o[1] + math.cos(rad) * ln)

    hip = (0.0, 0.0)
    lean = math.radians(P["lean"])
    neck = (math.sin(lean) * torso, -math.cos(lean) * torso)
    sh = (lerp(hip[0], neck[0], 0.9), lerp(hip[1], neck[1], 0.9))
    tilt = math.radians(P["lean"] * 0.4 + P["tilt"])
    head = (neck[0] + math.sin(tilt) * r_head * 1.25, neck[1] - math.cos(tilt) * r_head * 1.25)
    kL = v(P["thL"], thigh, hip); aL = v(P["thL"] + P["knL"], shin, kL)
    kR = v(P["thR"], thigh, hip); aR = v(P["thR"] + P["knR"], shin, kR)
    eL = v(P["uaL"], uarm, sh); hL = v(P["uaL"] + P["elL"], farm, eL)
    eR = v(P["uaR"], uarm, sh); hR = v(P["uaR"] + P["elR"], farm, eR)
    fL = (aL[0] + 0.06 * h, aL[1] + 0.004 * h); fR = (aR[0] + 0.06 * h, aR[1] + 0.004 * h)
    low = max(aL[1], aR[1], kL[1] - sw * 0.3, kR[1] - sw * 0.3) + sw * 0.45
    if P.get("seat"):   # sentado: la cadera queda a la altura del asiento
        low = P["seat"] * h
    air = P.get("air", 0) * h
    c.save()
    c.translate(x, gy)
    sk = 1 / (1 + air / (0.2 * h))
    if not P.get("lie"):
        c.drawOval(skia.Rect.MakeXYWH(-0.22 * h * sk, -0.018 * h, 0.44 * h * sk, 0.036 * h), paint((0, 0, 0), 110 * a / 255 * sk, blur=8))
    if flip:
        c.scale(-1, 1)
    if P.get("lie"):
        c.translate(0, -0.05 * h); c.rotate(-90)
    if P.get("rot"):
        c.rotate(P["rot"])
    c.translate(0, -low - air if not P.get("lie") else 0)

    def seg(pts, rgb_, w_, al):
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        c.drawPath(p, skia.Paint(AntiAlias=True, Color=C(rgb_, al), Style=skia.Paint.kStroke_Style, StrokeWidth=w_,
                                 StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
    dim = tuple(min(255, int(v_ * 0.55 + 24)) for v_ in rgb) if rgb != INK else (40, 34, 34)
    if P.get("seat") and P.get("seat_k", 1) > 0.5:   # silla
        sy = hip[1] + sw * 0.6
        ch = (58, 58, 66)
        rrect(c, -0.16 * h, sy, 0.3 * h, 0.035 * h, 0.01 * h, fill=ch, a=a)
        rrect(c, -0.17 * h, sy - 0.34 * h, 0.035 * h, 0.36 * h, 0.01 * h, fill=ch, a=a)
        c.drawLine(-0.01 * h, sy, -0.01 * h, low, paint((44, 44, 50), a, stroke=0.025 * h))
        c.drawLine(-0.12 * h, low, 0.1 * h, low, paint((44, 44, 50), a, stroke=0.02 * h, cap_round=True))
    seg([hip, kR, aR, fR], dim, sw, a)
    seg([sh, eR, hR], dim, sw * 0.92, a)
    seg([hip, sh, neck], rgb, sw * 1.35, a)
    seg([hip, kL, aL, fL], rgb, sw, a)
    circle(c, head[0], head[1], r_head, rgb, a)
    if hold:
        _held(c, hold, hL, h, a, low + air)
    seg([sh, eL, hL], rgb, sw * 0.92, a)
    c.drawArc(skia.Rect.MakeXYWH(head[0] - r_head, head[1] - r_head, 2 * r_head, 2 * r_head), 200, 120, False,
              paint(rim, 150 * a / 255, stroke=max(2.0, 0.012 * h)))
    seg([(hip[0] - sw * 0.5, hip[1]), (sh[0] - sw * 0.5, sh[1])], rim, max(2.0, 0.01 * h), 70 * a / 255)
    if "bar" in P:
        c.drawLine(hL[0] - 0.36 * h, hL[1], hL[0] + 0.36 * h, hL[1], paint((160, 160, 164), a, stroke=0.02 * h))
        for sx in (-1, 1):
            rrect(c, hL[0] + sx * 0.32 * h - 0.03 * h, hL[1] - 0.11 * h, 0.06 * h, 0.22 * h, 0.015 * h, fill=(36, 36, 40), a=a)
            rrect(c, hL[0] + sx * 0.27 * h - 0.025 * h, hL[1] - 0.085 * h, 0.05 * h, 0.17 * h, 0.015 * h, fill=(58, 58, 62), a=a)
    c.restore()
    if P.get("lie"):
        return x - (0.46 * h if not flip else -0.46 * h), gy - 0.2 * h
    hx = x + (-1 if flip else 1) * head[0]
    return hx, gy + head[1] - low - air - r_head


def _held(c, kind, hand, h, a, low=None):
    x, y = hand
    if kind == "phone":
        rrect(c, x - 0.025 * h, y - 0.07 * h, 0.05 * h, 0.09 * h, 0.01 * h, fill=(30, 30, 34), a=a)
        rrect(c, x - 0.02 * h, y - 0.064 * h, 0.04 * h, 0.076 * h, 0.008 * h, fill=(120, 190, 255), a=a)
        circle(c, x, y - 0.03 * h, 0.12 * h, (120, 190, 255), 50 * a / 255, blur=20)
    elif kind == "box":
        rrect(c, x - 0.12 * h, y - 0.16 * h, 0.24 * h, 0.18 * h, 0.01 * h, fill=(170, 120, 70), a=a)
    elif kind in ("money", "coins"):
        icon(c, "money-bill-wave" if kind == "money" else "coins", x, y - 0.02 * h, 0.1 * h, (90, 200, 120), a)
    elif kind == "bag":
        icon(c, "bag-shopping", x, y + 0.04 * h, 0.13 * h, (236, 120, 90), a)
    elif kind == "can":   # regadera + chorro de agua
        rrect(c, x - 0.05 * h, y - 0.02 * h, 0.1 * h, 0.08 * h, 0.012 * h, fill=(80, 150, 200), a=a)
        c.drawLine(x + 0.05 * h, y, x + 0.11 * h, y - 0.03 * h, paint((80, 150, 200), a, stroke=0.014 * h))
        t_ = (R._PREV[0] if R._PREV[0] > 0 else 0)
        for k in range(6):
            ph = (t_ * 2.2 + k / 6) % 1
            circle(c, x + 0.12 * h + ph * 0.05 * h, y - 0.02 * h + ph * 0.32 * h, 0.008 * h, (140, 200, 255), a * (1 - ph))
    elif kind == "book":
        rrect(c, x - 0.06 * h, y - 0.06 * h, 0.12 * h, 0.08 * h, 0.008 * h, fill=(200, 80, 70), a=a)
        c.drawLine(x, y - 0.06 * h, x, y + 0.02 * h, paint((240, 230, 210), a, stroke=0.006 * h))
    elif kind == "card":
        rrect(c, x - 0.05 * h, y - 0.05 * h, 0.1 * h, 0.064 * h, 0.01 * h, fill=(70, 120, 220), a=a)
        c.drawRect(skia.Rect.MakeXYWH(x - 0.05 * h, y - 0.04 * h, 0.1 * h, 0.012 * h), paint((20, 20, 30), a))
    elif kind == "cart":   # carrito de super delante del monito, ruedas en el piso
        g = low if low is not None else y + 0.3 * h
        top, bot = y + 0.02 * h, g - 0.05 * h
        c.drawLine(x, y, x + 0.08 * h, top, paint((190, 196, 206), a, stroke=0.012 * h, cap_round=True))
        p = skia.Path(); p.moveTo(x + 0.08 * h, top); p.lineTo(x + 0.42 * h, top)
        p.lineTo(x + 0.37 * h, bot); p.lineTo(x + 0.13 * h, bot); p.close()
        c.drawPath(p, paint((190, 196, 206), a, stroke=0.012 * h))
        for gx in range(1, 5):
            xx = x + 0.08 * h + gx * 0.068 * h
            c.drawLine(xx, top, xx - 0.01 * h, bot, paint((190, 196, 206), a * 0.6, stroke=0.006 * h))
        icon(c, "bag-shopping", x + 0.25 * h, top - 0.03 * h, 0.12 * h, (236, 120, 90), a)
        for wx in (x + 0.16 * h, x + 0.34 * h):
            circle(c, wx, g - 0.025 * h, 0.025 * h, (40, 40, 46), a)
    else:
        icon(c, str(kind), x, y - 0.02 * h, 0.1 * h, CREAM, a)


# ======================================================================= ESCENARIOS
_CACHE: dict = {}


def _crowd(c, y0, y1, scroll, dark, seed, n=1500, par=0.25):
    key = ("crowd", y0, y1, seed, n)
    if key not in _CACHE:
        rnd = random.Random(seed)
        _CACHE[key] = [(rnd.uniform(0, 2600), rnd.uniform(y0, y1), rnd.uniform(7, 14), rnd.randint(0, 40)) for _ in range(n)]
    for x, y, r, v in _CACHE[key]:
        xx = (x - scroll * par) % 2600 - 700
        if -20 < xx < W + 20:
            circle(c, xx, y, r, (dark[0] + v, dark[1] + v // 2, dark[2] + v // 3), 255)


def _cone(c, x, y, spread, ybot, rgb, a):
    p = skia.Path(); p.moveTo(x - 30, y); p.lineTo(x + 30, y); p.lineTo(x + spread, ybot); p.lineTo(x - spread, ybot); p.close()
    sh = skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, ybot)], [C(rgb, int(max(0, a))), C(rgb, 0)])
    c.drawPath(p, skia.Paint(AntiAlias=True, Shader=sh))


def _grad(c, y0, y1, top, bot):
    sh = skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)], [C(top), C(bot)])
    c.drawRect(skia.Rect.MakeXYWH(-300, y0, W + 600, y1 - y0), skia.Paint(Shader=sh))


def _lamp(c, t, x, y, gy, warm=(255, 200, 130), a=1.0):
    c.drawLine(x, -300, x, y, paint((18, 18, 18), 255, stroke=4))
    p = skia.Path(); p.moveTo(x - 48, y + 30); p.lineTo(x + 48, y + 30); p.lineTo(x + 20, y); p.lineTo(x - 20, y); p.close()
    c.drawPath(p, paint((24, 24, 24)))
    fl = (0.93 + 0.07 * math.sin(t * 23) * math.sin(t * 7)) * a
    _cone(c, x, y + 30, 430, gy + 40, warm, 105 * fl)
    circle(c, x, y + 34, 16, (255, 242, 210), 255 * min(1, a + 0.3))
    circle(c, x, y + 34, 100, warm, 110 * fl, blur=40)
    c.drawOval(skia.Rect.MakeXYWH(x - 430, gy - 50, 860, 120), paint(warm, 55 * fl, blur=30))


def _bricks(c, y0, y1, base=(48, 40, 38)):
    for row in range(int((y1 - y0) / 46) + 1):
        y = y0 + row * 46
        off = 60 if row % 2 else 0
        for k in range(-3, 11):
            v = (k * 7 + row * 13) % 11
            rrect(c, k * 120 + off, y, 112, 40, 4, fill=(base[0] + v, base[1] + v // 2, base[2]), a=255)


SET = [None]
LOOKS = {   # cielo arriba, cielo abajo, piso arriba, piso abajo
    "day": ((120, 180, 235), (230, 226, 210), (110, 120, 96), (60, 66, 54)),
    "dusk": ((40, 34, 80), (236, 140, 90), (50, 40, 50), (20, 16, 22)),
    "night": ((10, 14, 36), (40, 44, 80), (30, 30, 40), (12, 12, 16)),
    "indoor_warm": ((70, 52, 44), (110, 82, 64), (80, 60, 48), (40, 30, 26)),
    "indoor_cool": ((40, 46, 58), (74, 82, 96), (56, 60, 70), (26, 28, 34)),
    "dark": ((12, 10, 12), (26, 22, 26), (20, 18, 20), (8, 8, 10)),
    "beach": ((90, 170, 230), (250, 220, 170), (236, 214, 160), (200, 170, 120)),
    "snow": ((150, 170, 200), (230, 236, 244), (236, 240, 246), (190, 200, 214)),
}


def custom_bg(c, t, gy, scroll, S):
    look = LOOKS.get(S.get("look"), LOOKS["dusk"])
    _grad(c, -300, gy, look[0], look[1])
    if S.get("light") == "sun":
        circle(c, W * 0.86, 600, 62, (255, 236, 190), 240); circle(c, W * 0.86, 600, 170, (255, 210, 150), 60, blur=60)
    elif S.get("light") == "moon":
        circle(c, W * 0.86, 600, 50, (236, 236, 226), 240); circle(c, W * 0.86, 600, 140, (200, 210, 255), 50, blur=50)
    sk = S.get("skyline")
    if sk in ("city", "hills", "trees"):
        rnd = random.Random(31)
        for layer in range(2):
            col_ = tuple(int(v * (0.55 - 0.15 * layer)) for v in look[1])
            x = -300 - (scroll * (0.2 + 0.25 * layer)) % 500
            while x < W + 400:
                w_ = rnd.uniform(120, 240)
                hh = rnd.uniform(160, 420) - layer * 60
                if sk == "city":
                    c.drawRect(skia.Rect.MakeXYWH(x, gy - hh, w_ - 12, hh), paint(col_))
                elif sk == "hills":
                    circle(c, x + w_ / 2, gy + hh * 0.3, w_ * 0.9, col_, 255)
                else:
                    circle(c, x + w_ / 2, gy - hh * 0.7, w_ * 0.35, col_, 255)
                    c.drawRect(skia.Rect.MakeXYWH(x + w_ / 2 - 10, gy - hh * 0.5, 20, hh * 0.5), paint(col_))
                x += w_
    _grad(c, gy, H + 300, look[2], look[3])
    c.drawLine(-300, gy, W + 300, gy, paint(tuple(min(255, v + 40) for v in look[2]), 255, stroke=4))
    if S.get("light") == "lamp":
        _lamp(c, t, W / 2, 240, gy, a=0.7)
    elif S.get("light") == "window":
        rrect(c, W * 0.62, gy - 900, 300, 380, 10, fill=(255, 220, 160), a=200)
        _cone(c, W * 0.7, gy - 700, 380, gy + 40, (255, 220, 170), 50)
    for name, x, y, sz, rgb, al, glow in layout_objects(S, gy, scroll):
        if glow:
            circle(c, x, y, sz * 0.7, rgb, 70, blur=40)
        icon(c, name, x, y, sz, rgb, al)


def layout_objects(S, gy, scroll=0.0):
    """Iconos del escenario custom SIN amontonarse: max 4 distintos, sin encimarse entre ellos, dentro del cuadro,
    y los de enfrente nunca debajo de un monito (se recorren a un hueco libre). Los de atras van mas tenues."""
    look = LOOKS.get(S.get("look"), LOOKS["dusk"])
    seen, objs = set(), []
    for ob in (S.get("objects") or []):
        name = str(ob.get("icon", ""))
        if name not in R.ICONS or name in seen:
            continue
        seen.add(name); objs.append(ob)
        if len(objs) == 4:
            break
    occ = S.get("_occ") or []
    items = []
    for ob in objs:
        back = ob.get("layer") == "back"
        sz = (250 if back else 190) * max(0.6, min(1.3, float(ob.get("size", 1) or 1)))
        x = W * float(ob.get("x", 0.5) if ob.get("x") is not None else 0.5)
        if ob.get("scroll"):
            x -= scroll * (0.6 if back else 1.0)
        items.append([x, sz, back, ob])

    def clash(x, half):
        return [(ox, oh) for ox, oh in occ if abs(ox - x) < oh + half]
    for it in items:   # enfrente: a un hueco libre; si no hay, pasa al fondo (tenue y mas arriba)
        if it[2] or not clash(it[0], it[1] / 2):
            continue
        cands = sorted(range(int(SAFE + it[1] / 2), int(W - SAFE - it[1] / 2) + 1, 20), key=lambda v: abs(v - it[0]))
        ok = next((v for v in cands if not clash(v, it[1] / 2)
                   and all(abs(v - o[0]) >= (o[1] + it[1]) / 2 for o in items if o is not it and not o[2])), None)
        if ok is None:
            it[2] = True
        else:
            it[0] = ok
    fr = [it for it in items if not it[2]]
    for group in (fr, [it for it in items if it[2]]):
        total = sum(it[1] for it in group) * 1.08
        if total > W - 2 * SAFE:   # no caben: se achican
            f = (W - 2 * SAFE) / total
            for it in group:
                it[1] *= f
        for _ in range(8):
            group.sort(key=lambda it: it[0])
            for j in range(len(group) - 1):
                need = (group[j][1] + group[j + 1][1]) / 2 * 1.08
                gap = group[j + 1][0] - group[j][0]
                if gap < need:
                    group[j][0] -= (need - gap) / 2; group[j + 1][0] += (need - gap) / 2
            for it in group:
                it[0] = min(W - SAFE - it[1] / 2, max(SAFE + it[1] / 2, it[0]))
    out = []
    for x, sz, back, ob in sorted(items, key=lambda it: not it[2]):
        y = gy - sz * 0.5 - (sz * 0.5 if back else 0)
        rgb = COLS.get(str(ob.get("color", "")), None) or (tuple(int(v * 0.75) for v in look[1]) if back else (232, 226, 216))
        out.append((str(ob["icon"]), x, y, sz, rgb if not back else tuple(min(255, int(v * 1.1) + 20) for v in rgb), 175 if back else 255, ob.get("glow")))
    return out


def bg(c, t, scene, scroll, mood):
    gy = GROUND.get(scene, 1400)
    if scene in ("track", "podium"):
        _grad(c, -300, 900, (16, 10, 10), (64, 38, 30))
        _crowd(c, 330, 760, scroll, (42, 30, 28), 1)
        c.drawRect(skia.Rect.MakeXYWH(-300, 760, W + 600, 40), paint((28, 20, 18)))
        c.drawLine(-300, 800, W + 300, 800, paint((255, 170, 90), 150, stroke=3))
        for x in (240, 840):
            for k in range(3):
                circle(c, x - 40 + k * 40, 140, 12, (255, 244, 220), 255)
            _cone(c, x, 140, 400, 1350, (255, 222, 170), 62)
            circle(c, x, 140, 80, (255, 230, 190), 90, blur=30)
        _grad(c, 800, 1520, (82, 36, 32), (156, 68, 58))
        for k in range(7):
            c.drawLine(-300, 820 + k * 100, W + 300, 820 + k * 100, paint((236, 222, 210), 190, stroke=4))
        for k in range(6):
            for m in range(-1, 3):
                xx = (m * 900 - scroll) % 2700 - 300
                text(c, str(k + 1), xx, 890 + k * 100, 54, (236, 222, 210), 110, "black")
        c.drawRect(skia.Rect.MakeXYWH(-300, 1520, W + 600, H - 1520 + 300), paint((14, 10, 10)))
        _crowd(c, 1580, 1960, scroll, (8, 6, 6), 7, n=500, par=1.6)
        if scene == "podium":
            for k, (dx, hh, nn) in enumerate(((0, 260, "1"), (-300, 180, "2"), (300, 130, "3"))):
                rrect(c, W / 2 + dx - 130, gy - hh, 260, hh, 10, fill=(236, 230, 220) if k == 0 else (190, 186, 180), a=255, shadow=20)
                text(c, nn, W / 2 + dx, gy - hh + 110, 90, (40, 36, 36), 255, "black")
    elif scene == "gym":
        c.drawRect(skia.Rect.MakeXYWH(-300, -300, W + 600, H + 600), paint((30, 26, 26)))
        _bricks(c, 60, gy)
        _grad(c, gy, H + 300, (30, 26, 28), (14, 12, 14))
        c.drawLine(-300, gy, W + 300, gy, paint((80, 70, 66), 255, stroke=4))
        for k in range(6):
            x0 = 70 + (k % 2) * 76
            circle(c, x0, gy - 200 + (k // 2) * 70, 34, (62, 60, 64), 255)
            circle(c, x0, gy - 200 + (k // 2) * 70, 9, (28, 28, 30), 255)
        rrect(c, W - 140, gy - 340, 24, 340, 6, fill=(40, 40, 44), a=255)
        _lamp(c, t, W / 2, 520, gy)
    elif scene in ("city", "rain"):
        night = scene == "rain" or mood in ("low", "tense")
        if night:
            _grad(c, -300, gy, (8, 10, 22), (34, 34, 60))
        else:
            sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, gy)], [C((38, 28, 68)), C((118, 66, 92)), C((242, 140, 70))])
            c.drawRect(skia.Rect.MakeXYWH(-300, -300, W + 600, gy + 300), skia.Paint(Shader=sh))
            circle(c, 760, gy - 260, 110, (255, 190, 110), 255, blur=4)
            circle(c, 760, gy - 260, 260, (255, 160, 90), 80, blur=60)
        for layer, (cc, sp, h0, h1) in enumerate([((58, 40, 62) if not night else (24, 24, 44), 0.25, 260, 520),
                                                  ((34, 24, 36) if not night else (14, 14, 28), 0.55, 180, 420)]):
            rnd = random.Random(10 + layer)
            x = -((scroll * sp) % 1600) - 300
            while x < W + 300:
                w_, h_ = rnd.uniform(120, 230), rnd.uniform(h0, h1)
                c.drawRect(skia.Rect.MakeXYWH(x, gy - h_, w_ - 10, h_), paint(cc))
                if layer:
                    for wy in range(int(gy - h_ + 30), int(gy - 20), 62):
                        for wx in range(int(x + 20), int(x + w_ - 34), 52):
                            if rnd.random() < 0.33:
                                rrect(c, wx, wy, 22, 30, 3, fill=(255, 204, 116), a=210)
                x += w_
        _grad(c, gy, H + 300, (34, 28, 34), (14, 12, 16))
        c.drawLine(-300, gy, W + 300, gy, paint((80, 70, 80), 255, stroke=4))
        for k in range(-1, 4):
            xx = (k * 520 - scroll) % 2080 - 400
            c.drawLine(xx, gy + 90, xx + 220, gy + 90, paint((100, 90, 100), 170, stroke=6))
        lx = (760 - scroll) % 1900 - 400
        c.drawLine(lx, gy, lx, gy - 760, paint((16, 14, 18), 255, stroke=12))
        c.drawLine(lx, gy - 760, lx - 60, gy - 760, paint((16, 14, 18), 255, stroke=10))
        _cone(c, lx - 60, gy - 750, 260, gy + 30, (255, 206, 140), 70)
        circle(c, lx - 60, gy - 752, 16, (255, 236, 190), 255)
        circle(c, lx - 60, gy - 752, 120, (255, 200, 130), 90, blur=50)
    elif scene == "bedroom":
        c.drawRect(skia.Rect.MakeXYWH(-300, -300, W + 600, H + 600), paint((22, 22, 36)))
        rrect(c, 120, 420, 360, 420, 10, fill=(16, 20, 44), a=255, stroke=(60, 50, 50), sw=14)
        circle(c, 360, 540, 56, (236, 232, 210), 255)
        circle(c, 380, 526, 50, (16, 20, 44), 255)
        for k in range(14):
            rnd = random.Random(k)
            circle(c, 140 + rnd.uniform(0, 320), 440 + rnd.uniform(0, 380), 2.4, (230, 230, 255), 120 + 120 * math.sin(t * 2 + k))
        c.drawLine(300, 420, 300, 840, paint((60, 50, 50), 255, stroke=8))
        _grad(c, gy, H + 300, (30, 26, 32), (12, 10, 14))
        c.drawLine(-300, gy, W + 300, gy, paint((70, 62, 70), 255, stroke=4))
        rrect(c, 560, gy - 170, 500, 110, 18, fill=(70, 60, 80), a=255)
        rrect(c, 540, gy - 240, 40, 240, 10, fill=(60, 44, 40), a=255)
        rrect(c, 1040, gy - 160, 30, 160, 10, fill=(60, 44, 40), a=255)
        rrect(c, 590, gy - 205, 150, 50, 24, fill=(220, 214, 230), a=255)
        rrect(c, 60, gy - 150, 120, 150, 8, fill=(50, 40, 38), a=255)
        icon(c, "clock", 120, gy - 190, 60, (255, 120, 100), 255)
        circle(c, 120, gy - 190, 70, (255, 90, 80), 60 + 40 * math.sin(t * 6), blur=20)
    elif scene == "office":
        c.drawRect(skia.Rect.MakeXYWH(-300, -300, W + 600, H + 600), paint((28, 30, 36)))
        for k in range(5):
            c.drawRect(skia.Rect.MakeXYWH(-300, 200 + k * 260, W + 600, 2), paint((40, 42, 50)))
        circle(c, W - 170, 700, 80, (230, 226, 216), 255)
        circle(c, W - 170, 700, 80, (60, 60, 64), 255, stroke=10)
        for hand, ln, sp in ((0, 50, 0.08), (1, 72, 1.2)):
            ang = t * sp * 2 * math.pi
            c.drawLine(W - 170, 700, W - 170 + math.sin(ang) * ln * 0.9, 700 - math.cos(ang) * ln * 0.9, paint((30, 30, 34), 255, stroke=7 - hand * 2, cap_round=True))
        _grad(c, gy, H + 300, (36, 34, 40), (14, 14, 18))
        c.drawLine(-300, gy, W + 300, gy, paint((70, 70, 80), 255, stroke=4))
        rrect(c, 300, gy - 330, 620, 30, 8, fill=(92, 70, 56), a=255)
        c.drawRect(skia.Rect.MakeXYWH(330, gy - 300, 22, 300), paint((70, 54, 44)))
        c.drawRect(skia.Rect.MakeXYWH(870, gy - 300, 22, 300), paint((70, 54, 44)))
        rrect(c, 560, gy - 520, 280, 180, 10, fill=(22, 22, 26), a=255)
        rrect(c, 572, gy - 508, 256, 156, 6, fill=(60, 120, 200), a=255)
        circle(c, 700, gy - 430, 220, (80, 150, 255), 50, blur=60)
        c.drawRect(skia.Rect.MakeXYWH(690, gy - 340, 20, 20), paint((22, 22, 26)))
        icon(c, "mug-hot", 420, gy - 360, 50, (200, 190, 180), 255)
        _lamp(c, t, 700, 120, gy, warm=(255, 220, 170), a=0.55)
    elif scene == "stairs":
        _grad(c, -300, H + 300, (20, 16, 26), (52, 36, 40))
        _cone(c, W - 100, -100, 520, 900, (255, 220, 170), 80)
        for k in range(14):   # escalones con borde claro: que se vea donde pisa
            x0, y0 = 60 + k * 150, gy - k * 110
            c.drawRect(skia.Rect.MakeXYWH(x0, y0, 1400, 2400), paint((62 + k * 4, 52 + k * 3, 56 + k * 3)))
            c.drawRect(skia.Rect.MakeXYWH(x0, y0, 1400, 14), paint((120 + k * 4, 100 + k * 3, 90 + k * 2)))
            c.drawLine(x0, y0, x0 + 1400, y0, paint((250, 214, 170), 230, stroke=4))
            c.drawLine(x0, y0, x0, y0 + 110, paint((20, 16, 18), 160, stroke=4))
        c.drawRect(skia.Rect.MakeXYWH(-300, gy, 360, 2400), paint((40, 34, 38)))
    elif scene == "mountain":
        _grad(c, -300, gy, (24, 30, 62), (230, 150, 110))
        circle(c, 220, 820, 60, (255, 240, 220), 230, blur=4)
        for layer, (cc, sp) in enumerate([((70, 70, 110), 0.2), ((44, 44, 70), 0.45)]):
            p = skia.Path(); p.moveTo(-300, gy)
            rnd = random.Random(20 + layer)
            x = -300 - (scroll * sp) % 600
            while x < W + 600:
                p.lineTo(x + 150, gy - rnd.uniform(380, 820) + layer * 160); p.lineTo(x + 300, gy - rnd.uniform(160, 300))
                x += 300
            p.lineTo(W + 600, gy); p.close()
            c.drawPath(p, paint(cc))
        p = skia.Path(); p.moveTo(-300, gy); p.lineTo(W * 0.85, 960); p.lineTo(W + 300, 1020); p.lineTo(W + 300, H + 300); p.lineTo(-300, H + 300); p.close()
        c.drawPath(p, paint((26, 24, 34)))
        c.drawLine(W * 0.85, 960, W * 0.85, 800, paint((200, 200, 200), 255, stroke=6))
        p = skia.Path(); p.moveTo(W * 0.85, 800); p.lineTo(W * 0.85 + 110, 835 + 8 * math.sin(t * 5)); p.lineTo(W * 0.85, 870); p.close()
        c.drawPath(p, paint(RED))
    elif scene == "bank":
        c.drawRect(skia.Rect.MakeXYWH(-300, -300, W + 600, H + 600), paint((20, 26, 24)))
        for k in range(6):
            rrect(c, 40 + k * 200, 300, 90, gy - 300, 8, fill=(46, 56, 52), a=255)
        _grad(c, gy, H + 300, (30, 36, 34), (10, 14, 12))
        c.drawLine(-300, gy, W + 300, gy, paint((90, 110, 100), 255, stroke=4))
        _lamp(c, t, W / 2, 260, gy, warm=(200, 255, 220), a=0.6)
    elif scene == "custom":
        custom_bg(c, t, gy, scroll, SET[0] or {})
    else:   # void
        c.drawRect(skia.Rect.MakeXYWH(-300, -300, W + 600, H + 600), paint((10, 9, 10)))
        _cone(c, W / 2, -100, 520, gy + 40, (255, 226, 180), 90)
        c.drawOval(skia.Rect.MakeXYWH(W / 2 - 380, gy - 50, 760, 110), paint((255, 220, 170), 70, blur=24))
    return gy


# ======================================================================= OBJETOS
PROP_HALF = {"coins": 70, "bills": 100, "boulder": 180, "plant": 200, "piggy": 150, "house": 190, "car": 200, "hourglass": 100,
             "scale": 270}
SAFE = 90   # margen de pantalla: con el zoom de camara (hasta 1.14) los bordes se recortan ~70 px


VIEW = [0.0, float(W)]   # lo que la camara deja ver (en coordenadas del mundo), lo pone S_beat


def _sx(x, half):
    """x dentro del cuadro: el objeto completo (half = medio ancho en px) nunca se sale, ni con el zoom de la camara."""
    lo, hi = max(SAFE, VIEW[0] + 30), min(W - SAFE, VIEW[1] - 30)
    return min(hi - half, max(lo + half, x)) if hi - lo > 2 * half else (lo + hi) / 2


def _house(c, x, y, s, k, a, lit=True):
    """casa que se construye de abajo hacia arriba (k 0-1)."""
    w, hh = 300 * s, 230 * s
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(x - w, y - (hh + 190 * s) * k - 2, x + w, y + 4))
    rrect(c, x - w / 2, y - hh, w, hh, 6, fill=(214, 196, 170), a=a)
    p = skia.Path(); p.moveTo(x - w / 2 - 30 * s, y - hh); p.lineTo(x, y - hh - 170 * s); p.lineTo(x + w / 2 + 30 * s, y - hh); p.close()
    c.drawPath(p, paint((170, 70, 60), a))
    rrect(c, x - 40 * s, y - 130 * s, 80 * s, 130 * s, 6, fill=(96, 64, 46), a=a)
    for dx in (-95, 95):
        rrect(c, x + dx * s - 35 * s, y - 175 * s, 70 * s, 60 * s, 6, fill=(255, 214, 130) if lit else (60, 70, 90), a=a)
    c.restore()


def _car(c, x, y, s, rgb, a, t):
    w = 380 * s
    rrect(c, x - w / 2, y - 120 * s, w, 80 * s, 26 * s, fill=rgb, a=a)
    p = skia.Path(); p.moveTo(x - w * 0.28, y - 118 * s); p.lineTo(x - w * 0.16, y - 190 * s); p.lineTo(x + w * 0.18, y - 190 * s)
    p.lineTo(x + w * 0.32, y - 118 * s); p.close()
    c.drawPath(p, paint(rgb, a))
    p = skia.Path(); p.moveTo(x - w * 0.22, y - 122 * s); p.lineTo(x - w * 0.13, y - 178 * s); p.lineTo(x + w * 0.15, y - 178 * s)
    p.lineTo(x + w * 0.26, y - 122 * s); p.close()
    c.drawPath(p, paint((150, 200, 235), a * 0.9))
    for wx in (-w * 0.3, w * 0.3):
        circle(c, x + wx, y - 40 * s, 40 * s, (24, 24, 28), a)
        circle(c, x + wx, y - 40 * s, 18 * s, (150, 150, 156), a)
        c.save(); c.translate(x + wx, y - 40 * s); c.rotate(t * 400 % 360)
        c.drawLine(-16 * s, 0, 16 * s, 0, paint((90, 90, 96), a, stroke=4)); c.restore()
    circle(c, x + w / 2 - 8 * s, y - 96 * s, 12 * s, (255, 236, 170), a)


def prop(c, t, T, pr, gy):
    kind = str(pr.get("kind", "coins"))
    sz = min(1.4, max(0.5, float(pr.get("size", 1) or 1)))
    x = W * float(pr.get("x", 0.5) if pr.get("x") is not None else 0.5)
    y = gy if pr.get("y") is None else 300 + float(pr["y"]) * (gy - 300)
    at = float(pr.get("at", 0) or 0) * T
    k = ease(prog(t, at, 0.4))
    if k <= 0:
        return
    grow = float(pr.get("count", 1) if pr.get("count") is not None else 1)
    gk = ease(prog(t, at, max(0.6, (T - at) * 0.85)))   # crecimiento a lo largo del beat
    up = str(pr.get("dir", "up")) != "down"
    if kind == "coins":
        x = _sx(x, 60 * sz)
        n = max(1, int(1 + 14 * grow * gk))
        for i in range(n):
            c.drawOval(skia.Rect.MakeXYWH(x - 60 * sz, y - 22 * sz - i * 18 * sz, 120 * sz, 34 * sz), paint((200, 150, 40), 255 * k))
            c.drawOval(skia.Rect.MakeXYWH(x - 60 * sz, y - 26 * sz - i * 18 * sz, 120 * sz, 34 * sz), paint((250, 210, 90), 255 * k))
        trig(t, at, "pop")
    elif kind == "bills":   # fajos de billetes que se apilan
        x = _sx(x, 90 * sz)
        n = max(1, int(1 + 12 * grow * gk))
        for i in range(n):
            yy = y - 16 * sz - i * 20 * sz
            rrect(c, x - 90 * sz + (i % 3 - 1) * 6, yy, 180 * sz, 18 * sz, 3, fill=(70, 160, 96), a=int(255 * k))
            c.drawLine(x - 20 * sz, yy + 2, x - 20 * sz, yy + 16 * sz, paint((210, 236, 200), 180 * k, stroke=3))
    elif kind == "chart":   # panel flotante arriba (no depende del piso: nunca tapa a nadie ni se sale)
        sz = min(sz, 0.9)
        bw, bh = 520 * sz, 340 * sz
        bx, by = _sx(x, bw / 2) - bw / 2, 620
        rrect(c, bx, by, bw, bh, 12, fill=(24, 30, 28), a=int(235 * k), stroke=(120, 120, 110), sw=6)
        kk = ease(prog(t, at + 0.3, max(0.8, (T - at) * 0.7)))
        p = skia.Path(); p.moveTo(bx + 30, by + bh - 40 if up else by + 50)
        rnd = random.Random(5)
        steps = 14
        for i in range(1, int(steps * kk) + 1):
            u = i / steps
            yy = by + bh - 40 - (bh - 90) * (u ** 1.8 if up else 1 - u) + rnd.uniform(-12, 12) * (1 - u if up else 1)
            p.lineTo(bx + 30 + (bw - 60) * u, yy)
        c.drawPath(p, paint((90, 220, 130) if up else (235, 70, 70), 255 * k, stroke=8, cap_round=True))
    elif kind == "boulder":
        x = _sx(x, 170 * sz)
        circle(c, x, y - 170 * sz, 170 * sz, (70, 64, 62), 255 * k)
        circle(c, x - 40 * sz, y - 220 * sz, 60 * sz, (90, 84, 80), 255 * k, blur=10)
        if pr.get("label"):
            text(c, str(pr["label"]).upper()[:12], x, y - 170 * sz, 40 * sz, (236, 230, 220), 230 * k, "black")
    elif kind == "wall":
        x = _sx(x, 40 * sz)
        rrect(c, x - 40 * sz, y - 600 * sz, 80 * sz, 600 * sz, 6, fill=(60, 50, 50), a=int(255 * k))
    elif kind == "finish":
        for i in range(10):
            rrect(c, x - 20, y - 500 + i * 50, 40, 25, 2, fill=(20, 20, 20) if i % 2 else (240, 240, 240), a=int(255 * k))
    elif kind == "money_rain":
        rnd = random.Random(9)
        for i in range(30):
            mx = rnd.uniform(0, W)
            my = (rnd.uniform(-H, 0) + (t - at) * rnd.uniform(300, 600)) % (H + 200) - 100
            c.save(); c.translate(mx, my); c.rotate((t * 90 + i * 37) % 360)
            rrect(c, -40, -20, 80, 40, 4, fill=(90, 190, 110), a=int(230 * k))
            c.restore()
    elif kind == "plant":   # semilla -> arbol (con monedas si "money")
        x = _sx(x, 200 * sz)
        g = gk * min(1.5, max(0.3, grow))
        trunk = 40 + 360 * g
        c.drawLine(x, y, x, y - trunk * sz, paint((110, 76, 50), 255 * k, stroke=max(6, 30 * g) * sz, cap_round=True))
        if g < 0.35:   # brote
            for sx_ in (-1, 1):
                c.drawOval(skia.Rect.MakeXYWH(x + (0 if sx_ > 0 else -50 * sz), y - trunk * sz - 18 * sz, 50 * sz, 26 * sz),
                           paint((96, 190, 96), 255 * k))
        else:
            r = (70 + 150 * g) * sz
            for dx, dy, rr in ((0, 0, 1.0), (-0.55, 0.3, 0.7), (0.55, 0.3, 0.7)):
                circle(c, x + dx * r, y - trunk * sz - r * 0.4 + dy * r, r * rr, (64, 150, 80), 255 * k)
            circle(c, x - r * 0.3, y - trunk * sz - r * 0.7, r * 0.35, (110, 200, 120), 120 * k, blur=10)
            if pr.get("money") and g > 0.7:
                rnd = random.Random(12)
                for i in range(int(8 * (g - 0.6) / 0.9) + 1):
                    circle(c, x + rnd.uniform(-0.8, 0.8) * r, y - trunk * sz - r * 0.3 + rnd.uniform(-0.5, 0.6) * r, 18 * sz, (250, 210, 90), 255 * k)
    elif kind == "piggy":   # alcancia que se llena (o se rompe con dir down)
        x = _sx(x, 150 * sz)
        cy = y - 120 * sz
        icon(c, "piggy-bank", x, cy, 240 * sz, (240, 150, 170), 255 * k)
        if up:
            for i in range(3):
                ph = ((t - at) * 0.9 + i / 3) % 1
                circle(c, x + 10 * sz, cy - 260 * sz + ph * 170 * sz, 20 * sz, (250, 210, 90), 255 * k * (1 - ph ** 4))
        else:
            kk = ease(prog(t, at + 0.5, 0.6))
            for i in range(5):
                ang = math.radians(-60 + i * 30)
                c.drawLine(x, cy - 40 * sz, x + math.sin(ang) * 90 * sz * kk, cy - 40 * sz + math.cos(ang) * 90 * sz * kk,
                           paint((40, 20, 24), 255 * k, stroke=5))
            for i in range(6):
                circle(c, x - 120 * sz + i * 48 * sz, y - 14 * sz - 40 * sz * (1 - kk), 18 * sz, (250, 210, 90), 255 * kk)
    elif kind == "house":
        x = _sx(x, 180 * sz)
        _house(c, x, y, sz, gk if pr.get("build", True) else k, int(255 * k))
    elif kind == "car":   # entra desde un lado y se estaciona en x (dir down = se va)
        tgt = _sx(x, 190 * sz)
        kk = ease(prog(t, at, 1.4))
        xx = lerp(-300, tgt, kk) if up else lerp(tgt, W + 400, ease(prog(t, at + 0.4, 1.4)))
        _car(c, xx, y, sz, col(pr.get("color"), (200, 60, 60)), 255, t if (kk < 1 or not up) else 0)
    elif kind == "hourglass":   # arena que cae: el tiempo se acaba
        x = _sx(x, 90 * sz)
        cy, hh, ww = y - 220 * sz, 180 * sz, 150 * sz
        kk = gk
        for yy in (cy - hh, cy + hh):
            rrect(c, x - ww / 2 - 14, yy - 12, ww + 28, 24, 6, fill=(120, 80, 50), a=int(255 * k))
        for sgn in (-1, 1):
            top = cy + sgn * hh
            p = skia.Path(); p.moveTo(x - ww / 2, top); p.lineTo(x + ww / 2, top); p.lineTo(x + 8, cy); p.lineTo(x - 8, cy); p.close()
            c.drawPath(p, paint((200, 220, 240), 60 * k))
            c.save(); c.clipPath(p, doAntiAlias=True)
            if sgn < 0:   # arena de arriba: el nivel baja hacia el cuello
                lev = lerp(cy - hh * 0.85, cy, kk)
                c.drawRect(skia.Rect.MakeLTRB(x - ww, lev, x + ww, cy), paint((236, 190, 110), 255 * k))
            else:         # abajo: se apila desde la base
                lev = lerp(cy + hh, cy + hh * 0.2, kk)
                c.drawRect(skia.Rect.MakeLTRB(x - ww, lev, x + ww, cy + hh), paint((236, 190, 110), 255 * k))
            c.restore()
            c.drawPath(p, paint((220, 230, 240), 200 * k, stroke=4))
        if kk < 0.98:
            c.drawLine(x, cy, x, cy + hh, paint((236, 190, 110), 255 * k, stroke=4))
    elif kind == "scale":   # balanza: se inclina hacia dir (left|right)
        x = _sx(x, 260 * sz)
        side = str(pr.get("dir", "left"))
        ang = 14 * ease(prog(t, at + 0.4, 1.0)) * (-1 if side == "left" else 1)
        top = y - 420 * sz
        c.drawLine(x, y, x, top, paint((160, 150, 140), 255 * k, stroke=10 * sz))
        rrect(c, x - 70 * sz, y - 16, 140 * sz, 16, 6, fill=(120, 110, 100), a=int(255 * k))
        labs = pr.get("labels") or []
        for sgn in (-1, 1):
            ex = x + sgn * 230 * sz * math.cos(math.radians(ang)); ey = top + sgn * 230 * sz * math.sin(math.radians(ang))
            c.drawLine(ex, ey, ex, ey + 110 * sz, paint((160, 150, 140), 255 * k, stroke=3))
            c.drawArc(skia.Rect.MakeXYWH(ex - 90 * sz, ey + 70 * sz, 180 * sz, 80 * sz), 0, 180, False, paint((190, 180, 170), 255 * k, stroke=6))
            heavy = (sgn < 0) == (side == "left")
            for i in range(4 if heavy else 1):
                c.drawOval(skia.Rect.MakeXYWH(ex - 40 * sz, ey + 96 * sz - i * 14 * sz, 80 * sz, 22 * sz), paint((250, 210, 90), 255 * k))
            lb = labs[0 if sgn < 0 else 1] if len(labs) == 2 else ""
            if lb:
                text(c, str(lb).upper()[:10], ex, ey + 190 * sz, 30, (236, 230, 220), 255 * k, "black")
        c.drawLine(x - 230 * sz * math.cos(math.radians(ang)), top - 230 * sz * math.sin(math.radians(ang)),
                   x + 230 * sz * math.cos(math.radians(ang)), top + 230 * sz * math.sin(math.radians(ang)),
                   paint((200, 190, 180), 255 * k, stroke=10 * sz, cap_round=True))
    else:
        rgb = col(pr.get("color"), CREAM)
        s_ = 150 * sz * (0.6 + 0.4 * _back(prog(t, at, 0.4)))
        x = _sx(x, s_ / 2)
        circle(c, x, y - s_ * 0.6, s_ * 0.9, rgb, 50 * k, blur=30)
        icon(c, kind, x, y - s_ * 0.6, s_, rgb, 255 * k)
        if k > 0.5 and pr.get("at"):
            trig(t, at, "pop")


def bubble(c, t, hx, hy, ic, flip, top_lim, others=()):
    """globo de pensamiento con un icono (lo que el monito desea/teme/imagina). Va del lado donde no hay otro monito."""
    k = _back(prog(t, 0.5, 0.4))
    if k <= 0:
        return
    side = -1 if flip else 1
    near = [ox for ox in others if abs(ox - hx) < 420]
    if near:
        side = -1 if sum(near) / len(near) > hx else 1
    above = False
    if not (SAFE + 220 < hx + side * 170 < W - SAFE - 220):
        side = -side
        if near and (side > 0) == (sum(near) / len(near) > hx):   # tampoco hay lugar del otro lado: arriba de su etiqueta
            above = True
    bx = hx + side * 170
    by = max(top_lim + 110, hy - 150)
    if above:
        bx, by = hx, max(top_lim + 110, hy - 250)
    bx = min(W - SAFE - 110, max(SAFE + 110, bx))
    for i, (dx, dy, r) in enumerate(((0.25, 0.75, 12), (0.5, 0.45, 20))):
        circle(c, lerp(hx, bx, dx), lerp(hy, by, dy), r * k, (246, 242, 236), 240)
    c.save(); c.translate(bx, by); c.scale(k, k)
    for dx, dy, r in ((0, 0, 100), (-70, 14, 62), (72, 12, 66), (-30, -52, 60), (40, -48, 58)):
        circle(c, dx, dy, r, (246, 242, 236), 245)
    icon(c, ic, 0, 0, 110, (40, 34, 34), 255)
    c.restore()


def chain(c, t, x, gy, h, flip, label, moving):
    """bola con cadena amarrada al tobillo (deuda, carga, vicio). Se arrastra detras del monito."""
    side = 1 if flip else -1   # detras
    r = 0.15 * h
    bx = x + side * 0.33 * h + (math.sin(t * 6) * 6 if moving else 0)
    by = gy - r
    ax, ay = x + side * 0.02 * h, gy - 0.03 * h
    n = 7
    for i in range(1, n):
        u = i / n
        sag = math.sin(u * math.pi) * 0.03 * h
        c.drawOval(skia.Rect.MakeXYWH(lerp(ax, bx, u) - 9, lerp(ay, by, u) + sag - 6, 18, 12), paint((170, 166, 162), 255, stroke=6))
    circle(c, bx, by, r, (52, 50, 54), 255)
    circle(c, bx, by, r, (150, 146, 150), 255, stroke=5)
    circle(c, bx - r * 0.3, by - r * 0.35, r * 0.3, (120, 118, 122), 160, blur=6)
    if label:
        text(c, str(label).upper()[:8], bx, by + 4, min(36, 2.6 * r / max(3, len(str(label)))), (255, 110, 90), 255, "black")


# ======================================================================= EFECTOS / LUZ / TEXTO
def fx_layer(c, t, kind, gy):
    if kind == "rain":
        rnd = random.Random(2)
        for k in range(170):
            x0, y0 = rnd.uniform(-100, W + 100), rnd.uniform(0, H)
            y = (y0 + t * 1500) % (H + 100) - 50
            c.drawLine(x0 - y * 0.06, y, x0 - y * 0.06 - 9, y + 44, paint((190, 200, 235), 100, stroke=2))
        for k in range(10):
            rx = rnd.uniform(0, W)
            ph = (t * 1.3 + k * 0.37) % 1
            c.drawOval(skia.Rect.MakeXYWH(rx - 40 * ph, gy + 30 - 6 * ph, 80 * ph, 12 * ph), paint((190, 200, 235), 140 * (1 - ph), stroke=2))
    elif kind == "dust":
        rnd = random.Random(3)
        for k in range(50):
            x = (rnd.uniform(0, W) + t * rnd.uniform(-12, 12)) % W
            y = (rnd.uniform(0, H) - t * rnd.uniform(6, 20)) % H
            circle(c, x, y, rnd.uniform(1.5, 3.5), (255, 230, 190), 60 + 50 * math.sin(t * 2 + k))
    elif kind == "sparks":
        rnd = random.Random(4)
        for k in range(40):
            x = rnd.uniform(0, W); sp = rnd.uniform(120, 300)
            y = (rnd.uniform(0, H) - t * sp) % H
            circle(c, x + math.sin(t * 3 + k) * 20, y, 3, (255, 180, 80), 200, blur=2)
    elif kind == "confetti":
        rnd = random.Random(5)
        cols = list(COLS.values())
        for k in range(90):
            x = rnd.uniform(0, W) + math.sin(t * 2 + k) * 30
            y = (rnd.uniform(-H, 0) + t * rnd.uniform(250, 450)) % (H + 100) - 50
            c.save(); c.translate(x, y); c.rotate((t * 200 + k * 40) % 360)
            c.drawRect(skia.Rect.MakeXYWH(-8, -4, 16, 8), paint(cols[k % len(cols)]))
            c.restore()
    elif kind == "snow":
        rnd = random.Random(6)
        for k in range(110):
            x = (rnd.uniform(0, W) + math.sin(t + k) * 30) % W
            y = (rnd.uniform(0, H) + t * rnd.uniform(60, 140)) % H
            circle(c, x, y, rnd.uniform(2, 5), (240, 240, 255), 200)


MOOD = {"calm": ((255, 200, 140), 0), "low": ((50, 70, 140), 80), "build": ((255, 170, 90), 22), "tense": ((150, 24, 24), 60),
        "high": ((255, 214, 130), 18)}


def grade(c, mood):
    rgb, a = MOOD.get(mood, MOOD["calm"])
    if a:
        c.drawRect(skia.Rect.MakeXYWH(-300, -300, W + 600, H + 600), paint(rgb, a))
    vg = skia.GradientShader.MakeRadial(skia.Point(W / 2, H * 0.46), H * 0.72, [C((0, 0, 0), 0), C((0, 0, 0), 190)], [0.55, 1.0])
    c.drawRect(skia.Rect.MakeXYWH(-300, -300, W + 600, H + 600), skia.Paint(Shader=vg))


def _story_lines(s):
    """Corta la frase en renglones (17 caracteres) -> (renglones [(palabra, resaltada)], tamano de letra, n palabras)."""
    toks, hi = [], False
    for w_ in str(s).replace("*", " * ").split():
        if w_ == "*":
            hi = not hi
            continue
        if toks and all(ch in ".,;:!?…)»" for ch in w_):
            toks[-1] = (toks[-1][0] + w_, toks[-1][1])
            continue
        toks.append((w_, hi))
    fs = 74 if len(toks) <= 5 else 64
    lines, cur = [], []
    for w_, h_ in toks:
        if cur and sum(len(x) + 1 for x, _ in cur) + len(w_) > 17:
            lines.append(cur); cur = []
        cur.append((w_, h_))
    if cur:
        lines.append(cur)
    return lines, fs, len(toks)


def text_bottom(s, y=300):
    """Donde termina (en y) el texto de arriba, segun cuantos renglones ocupa."""
    lines, fs, _ = _story_lines(s)
    return y + (len(lines) - 1) * fs * 1.2 + fs * 0.45 if lines else 0


def story_text(c, t, T, s, y=300):
    """Frase en pantalla con *resaltado*; aparece palabra por palabra."""
    lines, fs, nt = _story_lines(s)
    if not lines:
        return
    per = min(0.16, 0.9 / nt)
    n = 0
    fo = 1 - prog(t, T - 0.4, 0.3)
    sp = R.tw(" ", fs, "black")
    for li, ln in enumerate(lines):
        ws = [R.tw(w_, fs, "black") for w_, _ in ln]
        x = W / 2 - (sum(ws) + sp * (len(ws) - 1)) / 2
        yy = y + li * fs * 1.2
        for (w_, h_), ww in zip(ln, ws):
            k = ease(prog(t, 0.2 + n * per, 0.25)) * fo
            if k > 0:
                text(c, w_, x + ww / 2, yy + (1 - k) * 26, fs, ORANGE if h_ else (248, 244, 236), 255 * k, "black", glow=12 if h_ else 0)
            x += ww + sp
            n += 1


# ======================================================================= PLANTILLAS
def actor_state(a, t, T, h=560.0, world_v=0.0):
    """Devuelve x (0-1), pose, flip, evento actual y la distancia que el mundo debe correr (si la camara lo sigue).
    Regla de oro: los pies nunca resbalan. La fase de los pasos sale de lo que el monito AVANZA:
    - con "to": avanza en pantalla a la velocidad que da la distancia;
    - si el mundo se mueve (world_v): avanza el fondo y el monito se queda en su lugar;
    - si no hay ni una ni otra: camina/corre solo hacia adelante a velocidad natural (y se detiene en el borde)."""
    tl = sorted([e for e in (a.get("timeline") or []) if isinstance(e, dict)], key=lambda e: float(e.get("at", 0) or 0))
    if not tl:
        tl = [{"at": 0, "act": a.get("act", "idle")}]
    sp = float(a.get("speed", 1) or 1)
    seed = (sum(map(ord, str(a.get("id", "")))) % 7) * 0.9
    face = a.get("face")
    x = float(a.get("x", 0.5) if a.get("x") is not None else 0.5)
    ph, cur, moving, stopped, walk_to = 0.0, 0, 0.0, False, None
    dirn = -1.0 if face == "left" else 1.0
    for i, e in enumerate(tl):
        t0 = float(e.get("at", 0) or 0) * T
        if t < t0:
            break
        cur = i
        t1 = float(tl[i + 1].get("at", 1)) * T if i + 1 < len(tl) else T
        te = min(t, t1)
        dt = max(0.0, te - t0)
        act = e.get("act", "idle")
        walk_to = None
        if act not in MOVING:
            if e.get("to") is not None:   # nunca teletransporta: camina hasta ahi y luego hace la accion
                x1 = float(e["to"])
                v = nat_speed("walk", h, sp)
                need = abs(x1 - x) * W / max(v, 1.0)
                d = min(dt, need)
                nx = x + (x1 - x) * (d / need if need > 0 else 1)
                ph += abs(nx - x) * W / cycle_len("walk", h) * 2 * math.pi
                if abs(x1 - x) > 1e-4:
                    moving = x1 - x
                x = nx
                walk_to = (need, dt)
            continue
        if e.get("to") is not None:
            x1 = float(e["to"])
            seg = max(0.2, t1 - t0)
            v = abs(x1 - x) * W / seg
            nx = lerp(x, x1, cl(dt / seg))
            moving = x1 - x
            ph += (v * dt) / cycle_len(act, h) * 2 * math.pi
            x = nx
            stopped = v < 5
        elif world_v > 0:   # el mundo avanza: el monito se queda en su lugar, sus pasos van a SU velocidad de este tramo
            ph += nat_speed(act, h, sp) * dt / cycle_len(act, h) * 2 * math.pi
            stopped = False
        else:
            v = nat_speed(act, h, sp)
            lim = (0.85 - x) if dirn > 0 else (x - 0.15)
            dist = min(max(0.0, lim) * W, v * dt)
            x += dirn * dist / W
            ph += dist / cycle_len(act, h) * 2 * math.pi
            moving = dirn
            stopped = dist < v * dt - 1   # llego al borde: se detiene
    e = tl[cur]
    t0 = float(e.get("at", 0) or 0) * T
    act = e.get("act", "idle")
    if stopped and act in MOVING:
        act = "idle"
    if walk_to and walk_to[1] < walk_to[0]:   # todavia va caminando hacia su lugar
        P = act_pose("walk", 0, sp, seed, ph=ph)
        return x, P, (moving < -0.001) if not face else (face == "left"), e
    P = act_pose(act, t - t0 - (walk_to[0] if walk_to else 0), sp, seed, ph=ph if act in MOVING else None)
    if walk_to and walk_to[0] > 0:   # acaba de llegar: suaviza de caminar a la accion
        kb = smooth((walk_to[1] - walk_to[0]) / 0.35)
        if kb < 1:
            P = blend(act_pose("walk", 0, sp, seed, ph=ph), P, kb)
            return x, P, (moving < -0.001) if not face else (face == "left"), e
    if cur > 0:
        kb = smooth((t - t0) / 0.35)
        if kb < 1:
            pe = tl[cur - 1]
            pa = pe.get("act", "idle")
            P = blend(act_pose(pa, t - float(pe.get("at", 0) or 0) * T, sp, seed, ph=ph if pa in MOVING else None), P, kb)
    flip = (face == "left") if face else moving < -0.001
    return x, P, flip, e


def own_dist(a, t, T, h):
    """distancia EXACTA que este monito ha caminado/corrido sin destino hasta t (integral por tramos, sin saltos)."""
    tl = sorted([e for e in (a.get("timeline") or []) if isinstance(e, dict)], key=lambda e: float(e.get("at", 0) or 0)) or [
        {"at": 0, "act": a.get("act", "idle")}]
    sp, d = float(a.get("speed", 1) or 1), 0.0
    for i, e in enumerate(tl):
        t0 = float(e.get("at", 0) or 0) * T
        t1 = float(tl[i + 1].get("at", 1)) * T if i + 1 < len(tl) else 1e9
        if t <= t0:
            break
        if e.get("act") in MOVING and e.get("to") is None:
            d += nat_speed(e["act"], h, sp) * (min(t, t1) - t0)
    return d


def lead_speed(a, t, T, h):
    """velocidad a la que debe correr el mundo si este monito se mueve sin destino (la camara lo sigue)."""
    tl = sorted([e for e in (a.get("timeline") or []) if isinstance(e, dict)], key=lambda e: float(e.get("at", 0) or 0)) or [
        {"at": 0, "act": a.get("act", "idle")}]
    cur = None
    for e in tl:
        if t >= float(e.get("at", 0) or 0) * T:
            cur = e
    if cur and cur.get("act") in MOVING and cur.get("to") is None:
        return nat_speed(cur["act"], h, float(a.get("speed", 1) or 1))
    return 0.0


def _labels(c, t, heads, top=0, cx=W / 2, z=1.0):
    """top = donde termina el texto de arriba: ninguna etiqueta se le puede encimar. Nunca sale del cuadro."""
    lim = max(660, top + 52)
    vis0, vis1 = cx - W / (2 * z) + 50, cx + W / (2 * z) - 50
    for a, hx, hy, i in heads:
        if not a.get("label"):
            continue
        rgb = col(a.get("color"), (245, 240, 232))
        kk = _back(prog(t, 0.25 + 0.15 * i, 0.35))
        tx = (20, 16, 16) if rgb == (245, 240, 232) else (255, 255, 255)
        ww = R.tw(str(a["label"]).upper(), 34, "black") + 60
        lx, ly = hx, hy - 58
        if ly < lim:   # chocaria con el texto de arriba: la etiqueta va a un lado de la cabeza (y nunca arriba del limite)
            lx, ly = (hx + ww / 2 + 46, hy + 30) if hx < W * 0.6 else (hx - ww / 2 - 46, hy + 30)
            ly = max(ly, lim)
        lx = min(vis1 - ww / 2, max(vis0 + ww / 2, lx))
        c.save(); c.translate(lx, ly); c.scale(kk, kk)
        rrect(c, -ww / 2, -32, ww, 64, 32, fill=rgb, a=255, shadow=14)
        text(c, str(a["label"]).upper(), 0, 13, 34, tx, 255, "black")
        c.restore()


def _fade(c, t, T):
    fa = max(1 - prog(t, 0.0, 0.22), prog(t, T - 0.18, 0.18))
    if fa > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 255 * fa))


def S_beat(c, t, T, P):
    scene = P.get("scene", "void")
    acts = [a for a in (P.get("actors") or []) if isinstance(a, dict)][:4]
    if scene == "custom":
        occ = []   # lo que ya ocupa el piso: monitos (todo su recorrido) y objetos animados
        for a in acts:
            xs_ = [float(a.get("x", 0.5) or 0.5)] + [float(e["to"]) for e in (a.get("timeline") or []) if isinstance(e, dict) and e.get("to") is not None]
            occ.append(((min(xs_) + max(xs_)) / 2 * W, (max(xs_) - min(xs_)) / 2 * W + 120 + (200 if a.get("hold") == "cart" else 0)))
        for pr in (P.get("props") or []):
            if isinstance(pr, dict) and pr.get("kind") in PROP_HALF:
                occ.append((W * float(pr.get("x", 0.5) or 0.5), PROP_HALF[pr["kind"]] * min(1.4, float(pr.get("size", 1) or 1))))
        SET[0] = dict(P.get("set") or {}, _occ=occ)
    else:
        SET[0] = None
    mood = P.get("mood", "calm")
    scene_h = 560 * {"podium": 0.8, "stairs": 0.72, "mountain": 0.8}.get(scene, 1) * float(P.get("scale", 1) or 1)
    rolling = scene in ("track", "city", "rain", "mountain") and (float(P.get("scroll", 0) or 0) > 0 or scene in ("track", "city", "rain"))
    lead = acts[0] if acts else None
    if rolling and lead is not None:
        lead_h = scene_h * float(lead.get("size", 1) or 1)
        scroll = own_dist(lead, t, T, lead_h)
    else:
        scroll, lead_h = 0.0, scene_h
    # 1) donde queda cada monito (antes de la camara: la camara se ajusta para que nadie quede fuera de cuadro)
    todo = []
    for i, a in enumerate(acts):
        h = scene_h * float(a.get("size", 1) or 1)
        x, Pp, flip, e = actor_state(a, t, T, h, 1.0 if rolling else 0.0)
        out = False
        if rolling and i > 0 and e.get("to") is None and not Pp.get("seat"):
            # cada quien a su paso, integrado en el tiempo: el mas lento o el quieto se queda atras (y puede salir del cuadro)
            x += (own_dist(a, t, T, h) - own_dist(lead, t, T, lead_h)) / W
            out = True
        if scene == "office" and Pp.get("seat"):   # sentado frente a la computadora
            x, flip = 0.36, False
        todo.append([i, a, x, Pp, flip, e, h, out])
    if scene not in ("podium",) and len(todo) > 1:   # nadie encimado (orden fijo: sin brincos al cruzarse)
        free = [d for d in todo if not d[3].get("seat") and not d[3].get("lie") and not d[7]]
        for _ in range(6):
            free.sort(key=lambda d: (float(d[1].get("x", 0.5) or 0.5), d[0]))
            for j in range(len(free) - 1):
                gap = free[j + 1][2] - free[j][2]
                need = 0.11 * (free[j][6] + free[j + 1][6]) / 560
                if gap < need:
                    push = (need - gap) / 2
                    free[j][2] -= push; free[j + 1][2] += push
    for d in todo:
        if not d[7]:
            ext = 0.42 * d[6] / W if (d[5].get("hold") or d[1].get("hold")) == "cart" else 0.0   # el carrito va adelante
            d[2] = min(0.86 - (0 if d[4] else ext), max(0.14 + (ext if d[4] else 0), d[2]))
    # 2) camara: el movimiento pedido, pero nunca deja a un monito (ni su etiqueta) fuera del cuadro
    cam = P.get("camera", "push")
    k = smooth(t / max(T, 0.1))
    z, cx, cy = 1.0, W / 2, H * 0.55
    hero_x = W * todo[0][2] if todo else W / 2
    if cam == "push":
        z = 1.04   # fijo: el acercamiento que se reiniciaba en cada escena mareaba (queja de Matheus, 23/12). No reintroducir.
    elif cam == "pull":
        z = 1.0
    elif cam == "follow":
        z, cx = 1.08, lerp(W / 2, hero_x, 0.5)
    elif cam == "pan":
        z, cx = 1.06, W / 2
    xs = [W * d[2] for d in todo if not d[7]]
    if xs:
        lo, hi = min(xs) - 150, max(xs) + 150
        if hi - lo > W / z:
            z = max(1.0, W / (hi - lo))
        half = W / (2 * z)
        cx = min(max(cx, hi - half), lo + half)
        cx = min(max(cx, half), W - half)
    VIEW[0], VIEW[1] = cx - W / (2 * z), cx + W / (2 * z)
    c.save()
    c.translate(W / 2, H * 0.55); c.scale(z, z); c.translate(-cx, -cy)
    gy = bg(c, t, scene, scroll, mood)
    props = [p for p in (P.get("props") or []) if isinstance(p, dict)][:5]
    for pr in props:
        if not pr.get("front"):
            prop(c, t, T, pr, gy)
    tb = text_bottom(P.get("text", ""), int(P.get("text_y", 300))) if P.get("text") else 0
    top_lim = (tb - H * 0.55) / z + cy if tb else 0
    heads = []
    for i, a, x, Pp, flip, e, h, out in sorted(todo, key=lambda d: d[0], reverse=True):
        yy = gy
        if Pp.get("lie") and scene == "bedroom":
            x, yy = 0.8, gy - 150
        if scene == "stairs":
            x = min(x, 0.62)   # mas arriba la cabeza taparia el texto
            kf = max(0.0, (W * x - 60) / 150)
            yy = gy - (math.floor(kf) + smooth((kf % 1 - 0.75) / 0.25)) * 110
        elif scene == "mountain":
            yy = gy - (gy - 960) * cl(W * x / (W * 0.85))
        elif scene == "podium" and a.get("place"):
            pl = int(a["place"])
            yy = gy - {1: 260, 2: 180, 3: 130}.get(pl, 0)
            x = 0.5 + {1: 0, 2: -300, 3: 300}.get(pl, 0) / W
        elif scene == "track" and i > 0:   # otro carril, un poco mas atras
            yy, h = gy - 70 * i, h * (1 - 0.06 * i)
        if out and not (-0.2 < x < 1.2):
            continue
        hold = e.get("hold") or a.get("hold")
        if a.get("chain"):
            chain(c, t, W * x, yy, h, flip, a.get("chain") if isinstance(a.get("chain"), str) else "", e.get("act") in MOVING)
        hx, hy = figure(c, W * x, yy, h, Pp, rgb=col(a.get("body"), INK) if a.get("body") else INK, flip=flip, hold=hold)
        heads.append((a, hx, hy, i, flip, out))
    for pr in props:
        if pr.get("front"):
            prop(c, t, T, pr, gy)
    fx_layer(c, t, P.get("fx", "none"), gy)
    for a, hx, hy, i, flip, out in heads:
        if a.get("bubble") and str(a["bubble"]) in R.ICONS and not out:
            bubble(c, t, hx, hy, str(a["bubble"]), flip, top_lim, [h_[1] for h_ in heads if h_[0] is not a and not h_[5]])
    _labels(c, t, [(a, hx, hy, i) for a, hx, hy, i, flip, out in heads if not out or 0.13 * W < hx < 0.87 * W], top_lim, cx, z)
    c.restore()
    grade(c, mood)
    if P.get("text"):
        story_text(c, t, T, P["text"], y=int(P.get("text_y", 300)))
    if not P.get("voice"):   # en los Shorts con voz las tomas se cortan sin pasar por negro
        _fade(c, t, T)


def S_title(c, t, T, P):
    """Cierre: moraleja grande con foco."""
    gy = bg(c, t, "void", 0, "calm")
    if P.get("act"):
        figure(c, W / 2, gy, 520, act_pose(P.get("act", "idle"), t))
    grade(c, "calm")
    story_text(c, t, T, P.get("text", ""), y=int(P.get("text_y", 420)))
    if P.get("sub"):
        text(c, P["sub"], W / 2, 1640, 40, (200, 196, 190), 255 * prog(t, 0.9, 0.4), "bold", maxw=900)
    _fade(c, t, T)


TEMPLATES = {"S_beat": S_beat, "S_title": S_title}


def register():
    for k_, fn in TEMPLATES.items():
        R.T2D[k_] = (fn, lambda P: [(W / 2, H / 2, 1.0)])
        R.NOCAM.add(k_)
