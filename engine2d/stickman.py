"""Monitos animados (stickman) para Shorts verticales: metaforas sin voz o con voz.
Plantillas: S_track (pista de atletismo), S_gym (gimnasio con lampara), S_city (calle al atardecer), S_board (marcador final).
Cada monito tiene etiqueta (DISCIPLINA, TALENTO...) y una accion: run, walk, idle, lift, crouch, celebrate, fall, tired."""
from __future__ import annotations

import math
import random
import sys

import skia

R = sys.modules.get("render2d") or sys.modules["__main__"]
W, H = 1080, 1920
C, paint, text, rrect, circle, pill, icon = R.C, R.paint, R.text, R.rrect, R.circle, R.pill, R.icon
ease, prog, lerp, cl, trig = R.ease, R.prog, R.lerp, R.cl, R.trig
CREAM, ORANGE, RED = R.CREAM, R.ORANGE, R.RED
INK = (14, 12, 12)
LABEL_COL = {"white": CREAM, "red": (225, 45, 50), "orange": ORANGE, "green": (70, 190, 110), "blue": (70, 140, 230), "gold": (235, 190, 70)}


# ---------------------------------------------------------------- monito
def pose(action, t, speed=1.0, seed=0):
    """angulos (grados, 0 = hacia abajo, + hacia adelante): torso, brazos (hombro, codo) y piernas (cadera, rodilla)."""
    ph = t * 2 * math.pi * (1.7 * speed if action == "run" else 1.0 * speed) + seed
    s, c2 = math.sin(ph), math.cos(ph)
    if action == "run":
        return dict(lean=14, bob=abs(c2) * 10, aL=(-55 * s, 85), aR=(55 * s, 85),
                    lL=(48 * s, -(60 + 45 * max(0, -s))), lR=(-48 * s, -(60 + 45 * max(0, s))))
    if action in ("walk", "tired"):
        k = 0.6 if action == "tired" else 1.0
        return dict(lean=8 if action == "walk" else 22, bob=abs(c2) * 4, aL=(-22 * s * k, 20), aR=(22 * s * k, 20),
                    lL=(24 * s * k, -18 * max(0, -s) - 4), lR=(-24 * s * k, -18 * max(0, s) - 4))
    if action == "crouch":   # en los tacos de salida
        return dict(lean=70, bob=-95, aL=(80, 0), aR=(75, 0), lL=(95, -120), lR=(40, -110))
    if action == "lift":     # sube y baja la barra
        k = 0.5 - 0.5 * math.cos(t * 2 * math.pi * 0.45 * speed)
        return dict(lean=lerp(40, 0, k), bob=lerp(-70, 0, k), aL=(lerp(20, 5, k), 0), aR=(lerp(20, 5, k), 0),
                    lL=(lerp(70, 6, k), lerp(-110, -6, k)), lR=(lerp(70, 6, k), lerp(-110, -6, k)), bar=k)
    if action == "celebrate":
        j = abs(math.sin(t * 5)) * 30
        return dict(lean=0, bob=j, aL=(-160, 20), aR=(160, -20), lL=(12, -10), lR=(-12, -10))
    if action == "fall":
        k = ease(cl(t / 0.7))
        return dict(lean=lerp(10, 85, k), bob=lerp(0, -110, k), aL=(lerp(0, 120, k), -30), aR=(lerp(0, 90, k), -20),
                    lL=(lerp(10, -10, k), -10), lR=(lerp(-10, 20, k), -20))
    b = math.sin(t * 2.2 + seed) * 2   # idle: respira
    return dict(lean=b, bob=b, aL=(-8, -8), aR=(8, 8), lL=(5, 0), lR=(-5, 0))


def stick(c, x, y, h, action="idle", t=0.0, speed=1.0, seed=0, flip=False, rgb=INK, rim=(255, 190, 120), a=255):
    """x, y = pies. h = altura total."""
    P = pose(action, t, speed, seed)
    L = h / 7.2   # unidad
    sw = max(4, L * 0.62)
    hip = (0.0, -L * 3.6 + P["bob"] * h / 600)
    tl = math.radians(P["lean"])
    neck = (hip[0] + math.sin(tl) * L * 2.5, hip[1] - math.cos(tl) * L * 2.5)
    head = (neck[0] + math.sin(tl) * L * 0.95, neck[1] - math.cos(tl) * L * 0.95)

    def limb(o, ang1, bend, l1, l2):
        a1 = math.radians(ang1)
        j = (o[0] + math.sin(a1) * l1, o[1] + math.cos(a1) * l1)
        a2 = a1 + math.radians(bend)
        e = (j[0] + math.sin(a2) * l2, j[1] + math.cos(a2) * l2)
        return [o, j, e]

    legs = [limb(hip, *P["lL"], L * 1.9, L * 1.8), limb(hip, *P["lR"], L * 1.9, L * 1.8)]
    sh = (lerp(hip[0], neck[0], 0.88), lerp(hip[1], neck[1], 0.88))
    arms = [limb(sh, *P["aL"], L * 1.35, L * 1.3), limb(sh, *P["aR"], L * 1.35, L * 1.3)]
    c.save(); c.translate(x, y)
    if flip:
        c.scale(-1, 1)
    c.drawOval(skia.Rect.MakeXYWH(-L * 2.2, -L * 0.25, L * 4.4, L * 0.5), paint((0, 0, 0), 90 * a / 255, blur=6))

    def draw(pts, col_, w_, al):
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        pa = skia.Paint(AntiAlias=True, Color=C(col_, al), Style=skia.Paint.kStroke_Style, StrokeWidth=w_,
                        StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        c.drawPath(p, pa)
    back = [legs[1], arms[1]]
    front = [legs[0], arms[0]]
    for pts in back:
        draw(pts, tuple(int(v * 0.55 + 10) for v in rgb) if rgb != INK else (34, 30, 30), sw, a)
    draw([hip, neck], rgb, sw * 1.25, a)
    for pts in front:
        draw(pts, rgb, sw, a)
    circle(c, head[0], head[1], L * 0.95, rgb, a)
    # luz de borde (contraluz calido)
    c.drawArc(skia.Rect.MakeXYWH(head[0] - L * 0.95, head[1] - L * 0.95, L * 1.9, L * 1.9), 200, 110, False,
              paint(rim, 120 * a / 255, stroke=max(2, L * 0.12)))
    if "bar" in P:   # barra con discos
        by = lerp(hip[1] + L * 0.6, neck[1] + L * 0.1, P["bar"])
        c.drawLine(-L * 3.6, by, L * 3.6, by, paint((150, 150, 150), a, stroke=L * 0.22))
        for sx in (-1, 1):
            rrect(c, sx * L * 3.2 - L * 0.3, by - L * 1.1, L * 0.6, L * 2.2, L * 0.15, fill=(40, 40, 44), a=a)
            rrect(c, sx * L * 2.8 - L * 0.25, by - L * 0.85, L * 0.5, L * 1.7, L * 0.15, fill=(60, 60, 64), a=a)
    c.restore()
    return x + (-1 if flip else 1) * head[0], y + head[1] - L * 0.95


# ---------------------------------------------------------------- fondos
_CROWD: dict = {}


def crowd(c, y0, y1, scroll, dark=(42, 30, 28), seed=1):
    key = (y0, y1, seed)
    if key not in _CROWD:
        rnd = random.Random(seed)
        _CROWD[key] = [(rnd.uniform(0, 2400), rnd.uniform(y0, y1), rnd.uniform(7, 13), rnd.randint(0, 40)) for _ in range(1600)]
    for x, y, r, v in _CROWD[key]:
        xx = (x - scroll * 0.25) % 2400 - 600
        if -20 < xx < W + 20:
            circle(c, xx, y, r, (dark[0] + v, dark[1] + v // 2, dark[2] + v // 3), 255)


def floodlights(c, t, y=140, xs=(240, 840)):
    for x in xs:
        for k in range(3):
            circle(c, x - 40 + k * 40, y, 12, (255, 244, 220), 255)
        p = skia.Path(); p.moveTo(x - 60, y); p.lineTo(x + 60, y); p.lineTo(x + 380, 1300); p.lineTo(x - 380, 1300); p.close()
        sh = skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, 1300)], [C((255, 220, 170), 60), C((255, 220, 170), 0)])
        c.drawPath(p, skia.Paint(AntiAlias=True, Shader=sh))
        circle(c, x, y, 70, (255, 230, 190), 90, blur=30)


def lanes(c, y_top, scroll, n=6, gap=110):
    c.drawRect(skia.Rect.MakeXYWH(0, y_top, W, n * gap + 40), paint((120, 52, 46)))
    sh = skia.GradientShader.MakeLinear([skia.Point(0, y_top), skia.Point(0, y_top + n * gap)], [C((70, 30, 28)), C((150, 66, 56))])
    c.drawRect(skia.Rect.MakeXYWH(0, y_top, W, n * gap + 40), skia.Paint(Shader=sh))
    for k in range(n + 1):
        y = y_top + k * gap
        c.drawLine(0, y, W, y, paint((235, 220, 210), 200, stroke=4))
    for k in range(n):   # numeros de carril que pasan
        y = y_top + k * gap + gap / 2
        for m in range(-1, 3):
            x = (m * 900 - scroll) % 2700 - 200
            text(c, str(k + 1), x, y + 22, 56, (235, 220, 210), 120, "black")


def bg_track(c, t, scroll):
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 900)], [C((18, 12, 12)), C((60, 36, 30))])
    c.drawRect(skia.Rect.MakeWH(W, 900), skia.Paint(Shader=sh))
    crowd(c, 330, 740, scroll)
    c.drawRect(skia.Rect.MakeXYWH(0, 740, W, 40), paint((30, 22, 20)))
    c.drawLine(0, 780, W, 780, paint((255, 170, 90), 160, stroke=3))
    floodlights(c, t)
    lanes(c, 800, scroll)
    c.drawRect(skia.Rect.MakeXYWH(0, 1500, W, H - 1500), paint((16, 12, 12)))
    crowd(c, 1560, 1920, scroll * 2.2, dark=(8, 6, 6), seed=7)


def bg_gym(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), paint((34, 30, 30)))
    for row in range(0, 30):   # ladrillos
        y = 120 + row * 46
        off = 60 if row % 2 else 0
        for k in range(-1, 10):
            rrect(c, k * 120 + off, y, 112, 40, 4, fill=(48 + (k * 7 + row * 3) % 10, 40, 38), a=255)
    c.drawRect(skia.Rect.MakeXYWH(0, 1350, W, H - 1350), paint((26, 22, 24)))
    c.drawLine(0, 1350, W, 1350, paint((70, 60, 56), 255, stroke=4))
    for k in range(4):   # discos en el rack
        circle(c, 80 + (k % 2) * 70, 1180 + (k // 2) * 80, 36, (60, 58, 60), 255)
        circle(c, 80 + (k % 2) * 70, 1180 + (k // 2) * 80, 10, (30, 30, 32), 255)
    x, y = W / 2, 520
    c.drawLine(x, 0, x, y, paint((20, 20, 20), 255, stroke=4))
    p = skia.Path(); p.moveTo(x - 45, y + 30); p.lineTo(x + 45, y + 30); p.lineTo(x + 20, y); p.lineTo(x - 20, y); p.close()
    c.drawPath(p, paint((25, 25, 25)))
    flick = 0.92 + 0.08 * math.sin(t * 23) * math.sin(t * 7)
    cone = skia.Path(); cone.moveTo(x - 40, y + 30); cone.lineTo(x + 40, y + 30); cone.lineTo(x + 420, 1400); cone.lineTo(x - 420, 1400); cone.close()
    sh = skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, 1400)], [C((255, 200, 130), int(110 * flick)), C((255, 200, 130), 10)])
    c.drawPath(cone, skia.Paint(AntiAlias=True, Shader=sh))
    circle(c, x, y + 34, 16, (255, 240, 200), 255)
    circle(c, x, y + 34, 90, (255, 200, 130), 120 * flick, blur=40)
    c.drawOval(skia.Rect.MakeXYWH(x - 420, 1330, 840, 120), paint((255, 200, 130), 60 * flick, blur=30))


def bg_city(c, t, scroll):
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 1300)], [C((40, 30, 70)), C((120, 70, 90)), C((240, 140, 70))])
    c.drawRect(skia.Rect.MakeWH(W, 1300), skia.Paint(Shader=sh))
    rnd = random.Random(4)
    for layer, (col_, sp, hmin, hmax) in enumerate([((60, 40, 60), 0.2, 200, 420), ((36, 26, 36), 0.5, 150, 360)]):
        rnd = random.Random(10 + layer)
        x = -((scroll * sp) % 1400)
        while x < W + 200:
            w_, h_ = rnd.uniform(110, 220), rnd.uniform(hmin, hmax)
            c.drawRect(skia.Rect.MakeXYWH(x, 1300 - h_, w_ - 10, h_), paint(col_))
            if layer:
                for wy in range(int(1300 - h_ + 30), 1280, 60):
                    for wx in range(int(x + 20), int(x + w_ - 30), 50):
                        if rnd.random() < 0.3:
                            rrect(c, wx, wy, 22, 30, 3, fill=(255, 200, 110), a=200)
            x += w_
    c.drawRect(skia.Rect.MakeXYWH(0, 1300, W, H - 1300), paint((30, 24, 30)))
    for k in range(-1, 3):   # lineas de la banqueta
        xx = (k * 520 - scroll) % 1560 - 260
        c.drawLine(xx, 1420, xx + 200, 1420, paint((90, 80, 90), 200, stroke=6))
    lx = (700 - scroll * 1.0) % 1800 - 300   # farola
    c.drawLine(lx, 1300, lx, 700, paint((20, 18, 22), 255, stroke=12))
    circle(c, lx, 700, 18, (255, 230, 180), 255)
    circle(c, lx, 700, 120, (255, 200, 130), 100, blur=50)


# ---------------------------------------------------------------- plantillas
def _actors(P):
    acts = [a for a in (P.get("actors") or []) if isinstance(a, dict)][:6] or [{"label": "", "action": "run"}]
    return acts


def _label(c, a, hx, hy, t, delay=0.2):
    if a.get("label"):
        rgb = LABEL_COL.get(str(a.get("color", "white")).lower(), CREAM)
        k = R.back(prog(t, delay, 0.35)) if hasattr(R, "back") else ease(prog(t, delay, 0.35))
        bg = rgb if rgb != CREAM else (245, 240, 232)
        tx = (255, 255, 255) if rgb != CREAM else INK
        w_ = max(150, len(a["label"]) * 30 + 50)
        c.save(); c.translate(hx, hy - 70); c.scale(k, k)
        rrect(c, -w_ / 2, -32, w_, 64, 32, fill=bg, a=255, shadow=14)
        text(c, str(a["label"]).upper(), 0, 13, 36, tx, 255, "black")
        c.restore()


def S_track(c, t, T, P):
    acts = _actors(P)
    cam_sp = float(acts[0].get("speed", 1) or 1) * 420 if acts[0].get("action", "run") in ("run", "walk") else 0
    scroll = t * cam_sp
    bg_track(c, t, scroll)
    order = sorted(range(len(acts)), key=lambda i: int(acts[i].get("lane", i + 1) or i + 1))
    for i in order:
        a = acts[i]
        lane = int(a.get("lane", i + 1) or i + 1)
        y = 800 + (lane - 0.5) * 110 + 30
        sp = float(a.get("speed", 1) or 1)
        act = a.get("action", "run")
        if act == "run" and a.get("start_at"):
            act = "crouch" if t < float(a["start_at"]) * T else "run"
        x = W * float(a.get("x", 0.45) or 0.45) + (sp * 420 - cam_sp) * t * (1 if act in ("run", "walk", "tired") else 0)
        if act not in ("run", "walk", "tired"):
            x -= cam_sp * t * 0
        h = 300 + lane * 14
        hx, hy = stick(c, x, y, h, act, t, sp, seed=i * 1.7)
        _label(c, a, hx, hy, t, 0.2 + i * 0.15)
    if P.get("finish") and t > float(P["finish"]) * T:   # linea de meta que pasa
        fx = W - (t - float(P["finish"]) * T) * 900
        c.drawLine(fx + 120, 800, fx - 60, 1460, paint((245, 240, 235), 230, stroke=10))
    R.vign(c, 0.85) if hasattr(R, "vign") else None


def S_gym(c, t, T, P):
    bg_gym(c, t)
    acts = _actors(P)
    n = len(acts)
    for i, a in enumerate(acts):
        x = W / 2 + (i - (n - 1) / 2) * 380
        hx, hy = stick(c, x, 1360, 560 if n == 1 else 440, a.get("action", "lift"), t, float(a.get("speed", 1) or 1), seed=i)
        _label(c, a, hx, hy, t, 0.25)
    if P.get("sweat"):
        rnd = random.Random(int(t * 6))
        for k in range(8):
            circle(c, W / 2 + rnd.uniform(-200, 200), 1380 + rnd.uniform(-30, 40), 4, (230, 230, 240), 180)


def S_city(c, t, T, P):
    acts = _actors(P)
    sp = float(acts[0].get("speed", 1) or 1)
    act0 = acts[0].get("action", "run")
    scroll = t * (380 if act0 == "run" else 160 if act0 in ("walk", "tired") else 0) * sp
    bg_city(c, t, scroll)
    for i, a in enumerate(acts):
        x = W * float(a.get("x", 0.45 + i * 0.25) or 0.45)
        hx, hy = stick(c, x, 1400, 460, a.get("action", "run"), t, float(a.get("speed", 1) or 1), seed=i, rgb=INK, rim=(255, 170, 110))
        _label(c, a, hx, hy, t, 0.25)
    if P.get("rain"):
        rnd = random.Random(2)
        for k in range(140):
            x0, y0 = rnd.uniform(0, W), rnd.uniform(0, H)
            y = (y0 + t * 1400) % H
            c.drawLine(x0 - y * 0.05, y, x0 - y * 0.05 - 8, y + 40, paint((200, 210, 240), 90, stroke=2))


def S_board(c, t, T, P):
    bg_track(c, t, 0)
    rows = [r for r in (P.get("rows") or []) if isinstance(r, list) and len(r) >= 2][:4]
    k = ease(prog(t, 0.2, 0.5))
    rrect(c, 140, 180 - 40 * (1 - k), 800, 110 + len(rows) * 95, 18, fill=(14, 14, 16), a=int(235 * k), stroke=(90, 90, 96), sw=3)
    for i, r in enumerate(rows):
        kk = prog(t, 0.5 + i * 0.35, 0.3)
        trig(t, 0.5 + i * 0.35, "pop")
        y = 270 + i * 95
        rgb = LABEL_COL.get(str(r[2]).lower(), ORANGE if i == 0 else CREAM) if len(r) > 2 else (RED if i == 0 else CREAM)
        text(c, str(i + 1), 200, y, 50, CREAM, 255 * kk, "black")
        text(c, str(r[0]).upper(), 250, y, 54, rgb, 255 * kk, "black", align="left")
        text(c, str(r[1]), 900, y, 54, CREAM, 255 * kk, "black", align="right")
    acts = _actors(P)
    for i, a in enumerate(acts):
        x = W / 2 + (i - (len(acts) - 1) / 2) * 340
        hx, hy = stick(c, x, 1330, 420, a.get("action", "idle"), t, 1, seed=i)
        _label(c, a, hx, hy, t, 0.3)


TEMPLATES = {"S_track": S_track, "S_gym": S_gym, "S_city": S_city, "S_board": S_board}


def register():
    for k, fn in TEMPLATES.items():
        R.T2D[k] = (fn, lambda P: [(W / 2, H / 2, 1.0)])
        R.NOCAM.add(k)
