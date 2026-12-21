"""Plantillas ANIMADAS verticales (1080x1920) para los Shorts con voz: mismo estilo motion graphics del canal, con
mas movimiento. Se registran en render2d.T2D con prefijo V_. La zona segura va de y=470 (debajo de los subtitulos
de arriba) a y=1500 (arriba de la pastilla).

V_sim   recreacion: vehiculos o personas (iconos) recorren rutas sobre calle de noche vista desde arriba, mar, cielo o
        radar, con eventos (explosion, ondas, desaparece, etiqueta, destello, se detiene) y reloj.
V_flow  proceso paso a paso de arriba hacia abajo: nodos con icono que aparecen y flechas que se dibujan.
V_icons cuadricula de iconos que se llena contando y una parte se pinta (proporciones: '1 de cada 10').
"""
import math
import random

import skia

import render2d as R
from render2d import (C, CREAM, GRAY, INK, ORANGE, RED, back, cl, col, ease, icon, lerp, paint, pill, prog, ring, rrect,
                      text, trig, circle, num_parse, count_text)

W, H = 1080, 1920
TOP, BOT = 480, 1480          # zona util
GROUND = {"car", "car-side", "truck", "bus", "taxi", "motorcycle", "bicycle", "person", "person-walking", "person-running",
          "horse", "train", "ship", "sailboat", "ferry"}
TOPVIEW = {"car", "car-side", "truck", "bus", "taxi"}


def _pt(xy):
    try:
        a, b = float(xy[0]), float(xy[1])
    except Exception:
        return W / 2, (TOP + BOT) / 2
    return 110 + cl(a) * (W - 220), TOP + 40 + cl(b) * (BOT - TOP - 80)


def _poly_at(pts, u):
    if len(pts) == 1:
        return pts[0][0], pts[0][1], 0.0
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    d = cl(u) * (sum(seg) or 1)
    for i, L in enumerate(seg):
        if d <= L or i == len(seg) - 1:
            k = cl(d / L) if L else 0
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            return lerp(x0, x1, k), lerp(y0, y1, k), math.atan2(y1 - y0, x1 - x0)
        d -= L


def _grad(c, top, bot):
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H)], [C(top), C(bot)])
    c.drawRect(skia.Rect.MakeXYWH(-400, -400, W + 800, H + 800), skia.Paint(Shader=sh))


def _vign(c):
    vg = skia.GradientShader.MakeRadial(skia.Point(W / 2, H * 0.5), H * 0.7, [C((0, 0, 0), 0), C((0, 0, 0), 200)], [0.55, 1.0])
    c.drawRect(skia.Rect.MakeXYWH(-400, -400, W + 800, H + 800), skia.Paint(Shader=vg))


def _sim_bg(c, t, bg, roads):
    if bg == "radar":
        c.drawRect(skia.Rect.MakeXYWH(-400, -400, W + 800, H + 800), paint((4, 18, 12)))
        for x in range(0, W + 1, 120):
            c.drawLine(x, 0, x, H, paint((40, 140, 80), 35, stroke=1))
        for y in range(0, H + 1, 120):
            c.drawLine(0, y, W, y, paint((40, 140, 80), 35, stroke=1))
        cx, cy = W / 2, (TOP + BOT) / 2
        for r in (160, 320, 480):
            circle(c, cx, cy, r, (60, 220, 130), 60, stroke=2)
        ang = (t * 1.6) % (2 * math.pi)
        for k in range(24):
            a2 = ang - k * 0.03
            c.drawLine(cx, cy, cx + 1200 * math.cos(a2), cy + 1200 * math.sin(a2), paint((80, 255, 150), 70 * (1 - k / 24), stroke=6))
        return
    if bg == "sea":
        _grad(c, (18, 44, 70), (6, 16, 30))
        rnd = random.Random(3)
        for k in range(110):
            x = (rnd.uniform(0, W) + t * 30) % (W + 200) - 100
            y = rnd.uniform(0, H)
            c.drawLine(x, y, x + 60, y, paint((120, 170, 210), 50, stroke=3, cap_round=True))
        return
    if bg == "sky":
        _grad(c, (30, 60, 110), (200, 140, 90))
        rnd = random.Random(5)
        for k in range(12):
            x = (rnd.uniform(0, W) - t * rnd.uniform(40, 90)) % (W + 600) - 300
            y = rnd.uniform(200, H - 300)
            for j in range(4):
                circle(c, x + j * 70, y + (j % 2) * 18, 70, (240, 230, 220), 70, blur=18)
        return
    # street: ciudad de noche desde arriba, con las calles por donde pasa la accion
    c.drawRect(skia.Rect.MakeXYWH(-400, -400, W + 800, H + 800), paint((18, 18, 22)))
    rnd = random.Random(11)
    for gx in range(-2, 8):
        for gy in range(-2, 13):
            x, y = gx * 170 + 20, gy * 170 + 20
            rrect(c, x, y, 130, 130, 10, fill=(38 + rnd.randint(0, 14), 34 + rnd.randint(0, 10), 32), a=255)
            if rnd.random() < 0.4:
                circle(c, x + rnd.uniform(20, 110), y + rnd.uniform(20, 110), 4, (250, 200, 120), 160 + 80 * math.sin(t * 2 + gx + gy), blur=3)
    for pts in roads:
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        c.drawPath(p, paint((70, 66, 62), 255, stroke=92, cap_round=True))
        c.drawPath(p, paint((52, 50, 48), 255, stroke=78, cap_round=True))
        c.drawPath(p, skia.Paint(AntiAlias=True, Color=C((230, 200, 120), 150), Style=skia.Paint.kStroke_Style, StrokeWidth=4,
                                 PathEffect=skia.DashPathEffect.Make([26, 22], 0)))


def _actor(c, a, x, y, hd, size, rgb, alpha, bg, t):
    name = str(a.get("icon") or "car-side").lower()
    if bg == "radar":
        circle(c, x, y, size * 0.45, (80, 255, 150), alpha * 0.5, blur=14)
        p = skia.Path(); s = size * 0.32
        p.moveTo(x + s * math.cos(hd), y + s * math.sin(hd))
        p.lineTo(x + s * math.cos(hd + 2.5), y + s * math.sin(hd + 2.5))
        p.lineTo(x + s * math.cos(hd - 2.5), y + s * math.sin(hd - 2.5)); p.close()
        c.drawPath(p, paint((170, 255, 200), alpha))
    else:
        c.save(); c.translate(x, y)
        if name in ("plane", "rocket", "jet-fighter", "helicopter") and bg != "street":
            c.rotate(math.degrees(hd) + (45 if name == "rocket" else 0))
        elif math.cos(hd) < -0.2:
            c.scale(-1, 1)
        if name in GROUND and bg == "street" and name not in TOPVIEW:   # personas: pasito
            c.translate(0, -6 * abs(math.sin(t * 9)))
        circle(c, 0, 0, size * 0.62, rgb, alpha * 0.28, blur=22)
        if name in TOPVIEW and bg == "street":   # faros
            c.drawPath(_beam(size), paint((255, 236, 170), alpha * 0.35, blur=12))
        icon(c, name, 0, 0, size, rgb, alpha, glow=10)
        c.restore()
    if a.get("label"):
        lx = min(W - 120, max(120, x))
        pill(c, str(a["label"]).upper()[:16], lx, y - size * 0.95, rgb if bg != "radar" else (120, 255, 170), alpha, 34)


def _beam(size):
    p = skia.Path(); p.moveTo(size * 0.45, -size * 0.2); p.lineTo(size * 1.9, -size * 0.55)
    p.lineTo(size * 1.9, size * 0.55); p.lineTo(size * 0.45, size * 0.2); p.close()
    return p


def V_sim(c, t, T, P):
    bg = P.get("bg") if P.get("bg") in ("street", "sea", "sky", "radar") else "street"
    actors = []
    for a in (P.get("actors") or [])[:3]:
        path = [_pt(q) for q in (a.get("path") or [])[:10]]
        if path:
            actors.append((a, path))
    events = sorted([e for e in (P.get("events") or []) if isinstance(e, dict)][:5], key=lambda e: float(e.get("at", 0) or 0))
    ids = {str(a.get("id", k)): k for k, (a, _) in enumerate(actors)}

    def who(e):
        k = ids.get(str(e.get("actor"))) if e.get("actor") is not None else None
        return k if k is not None and k < len(actors) else None
    pos = []
    for k, (a, path) in enumerate(actors):
        t0, t1 = float(a.get("start", 0) or 0) * T, float(a.get("end", 1) or 1) * T
        stop = min([float(e.get("at", 1) or 1) * T for e in events if e.get("type") in ("stop", "vanish", "explode") and who(e) == k] or [T * 9])
        u = cl((min(t, stop) - t0) / max(0.1, t1 - t0))
        u = u * u * (3 - 2 * u)
        x, y, hd = _poly_at(path, u)
        trail = [q for q in path if math.dist(q, path[0]) <= math.dist((x, y), path[0]) + 1]
        pos.append([x, y, hd, 255 * prog(t, t0 - 0.2, 0.3), trail + [(x, y)]])
    focus = pos[0][:2] if pos else (W / 2, H / 2)
    z = 1.0 + 0.08 * ease(t / max(T, 0.1))
    fx_, fy_ = lerp(W / 2, focus[0], 0.25), lerp(H * 0.52, focus[1], 0.25)
    shake = 0.0
    for e in events:
        d = t - float(e.get("at", 0) or 0) * T
        if e.get("type") == "explode" and 0 <= d < 0.45:
            shake = 16 * (1 - d / 0.45)
    c.save()
    c.translate(W / 2 + math.sin(t * 60) * shake, H * 0.52 + math.cos(t * 47) * shake); c.scale(z, z); c.translate(-fx_, -fy_)
    roads = [p for a, p in actors if str(a.get("icon", "")).lower() in GROUND] if bg == "street" else []
    _sim_bg(c, t, bg, roads)
    for pl in (P.get("places") or [])[:3]:
        if not isinstance(pl, dict):
            continue
        x, y = _pt(pl.get("at") or [0.5, 0.5])
        rgb = col(pl.get("color"), CREAM if bg != "radar" else (120, 255, 170))
        kp = back(prog(t, 0.1, 0.4))
        circle(c, x, y, 95 * kp, rgb, 40, blur=20)
        icon(c, pl.get("icon") or "location-dot", x, y, 120 * kp, rgb, 240)
        if pl.get("label"):
            pill(c, str(pl["label"]).upper()[:18], min(W - 150, max(150, x)), y + 110, rgb, 240 * kp, 32)
    for k, (a, path) in enumerate(actors):
        x, y, hd, alpha, tr = pos[k]
        rgb = col(a.get("color"), ORANGE if bg != "radar" else (120, 255, 170))
        gone = 1.0
        for e in events:
            d = t - float(e.get("at", 0) or 0) * T
            if who(e) == k and d >= 0 and e.get("type") in ("vanish", "explode"):
                gone = 0.0 if d > 1.0 else (1.0 if int(d * 8) % 2 == 0 else 0.15) * (1 - d) if e["type"] == "vanish" else (0 if d > 0.15 else 1)
        if len(tr) > 1 and bg != "street":
            p = skia.Path(); p.moveTo(*tr[0])
            for q in tr[1:]:
                p.lineTo(*q)
            c.drawPath(p, skia.Paint(AntiAlias=True, Color=C(rgb, 170 * alpha / 255), Style=skia.Paint.kStroke_Style, StrokeWidth=5,
                                     PathEffect=skia.DashPathEffect.Make([18, 14], -t * 60)))
        if alpha * gone > 3:
            _actor(c, a, x, y, hd, float(a.get("size", 1) or 1) * 160, rgb, alpha * gone, bg, t)
    for e in events:
        at = float(e.get("at", 0) or 0) * T
        d = t - at
        if d < 0:
            continue
        k = who(e)
        ex, ey = _pt(e["where"]) if e.get("where") is not None else (pos[k][0], pos[k][1]) if k is not None else (W / 2, H / 2)
        ty = e.get("type")
        if ty == "explode" and d < 2.0:
            trig(t, at, "impact")
            kk, fade = ease(d / 0.6), cl(1 - d / 1.1)
            circle(c, ex, ey, 80 + 280 * kk, (255, 120, 30), 200 * fade, blur=40)
            circle(c, ex, ey, 50 + 170 * kk, (255, 170, 50), 255 * fade, blur=12)
            circle(c, ex, ey, 26 + 90 * kk, (255, 240, 190), 255 * cl(1 - d / 0.7))
            rnd = random.Random(int(at * 100))
            for j in range(22):
                an, sp = rnd.uniform(0, 6.28), rnd.uniform(150, 480)
                r_ = sp * min(d, 1.2)
                circle(c, ex + math.cos(an) * r_, ey + math.sin(an) * r_ + 120 * d * d, 7, (255, 170, 60), 255 * cl(1 - d / 1.6))
        elif ty == "ping" and d < 2.0:
            trig(t, at, "pop")
            for j in range(3):
                kk = cl((d - j * 0.3) / 1.0)
                if kk > 0:
                    circle(c, ex, ey, 30 + 150 * kk, col(e.get("color"), ORANGE if bg != "radar" else (120, 255, 170)), 255 * (1 - kk), stroke=5)
        if e.get("text") and ty in ("label", "stop", "vanish", "ping"):
            pill(c, str(e["text"]).upper()[:18], min(W - 150, max(150, ex)), ey + 150 if ey + 150 < BOT else ey - 230,
                 RED if ty == "vanish" else col(e.get("color"), CREAM), 255 * prog(t, at, 0.25), 32)
    c.restore()
    for e in events:
        d = t - float(e.get("at", 0) or 0) * T
        if e.get("type") in ("flash", "explode") and 0 <= d < 0.3:
            c.drawRect(skia.Rect.MakeWH(W, H), paint((255, 250, 235), 170 * (1 - d / 0.3)))
    if P.get("clock"):
        ck = P["clock"] if isinstance(P["clock"], list) else [P["clock"], P["clock"]]
        try:
            h0, m0 = map(int, str(ck[0]).split(":")[:2]); h1, m1 = map(int, str(ck[-1]).split(":")[:2])
            mins = int(lerp(h0 * 60 + m0, h1 * 60 + m1 + (1440 if h1 * 60 + m1 < h0 * 60 + m0 else 0), cl(t / max(T, 0.1)))) % 1440
            rrect(c, W / 2 - 130, BOT + 40, 260, 100, 14, fill=(10, 10, 12), a=220, stroke=RED, sw=3)
            text(c, f"{mins // 60:02d}:{mins % 60:02d}", W / 2, BOT + 90, 60, RED, 255, "xbold")
        except Exception:
            pass
    _vign(c)


def V_flow(c, t, T, P):
    """Proceso de arriba hacia abajo: cada paso entra, la flecha baja al siguiente, el ultimo se enciende."""
    R.bg_wood(c, 47)
    steps = [s for s in (P.get("steps") or []) if isinstance(s, dict)][:4] or [{"icon": "question", "text": ""}]
    n = len(steps)
    rgb = col(P.get("color"), ORANGE)
    gap = 270   # pasos juntos y el bloque centrado: nada de flechas larguisimas con 2 pasos
    mid = (TOP + 90 + (60 if P.get("title") else 0) + BOT - 60) / 2 + 30
    ys = [mid + (i - (n - 1) / 2) * gap for i in range(n)]
    if P.get("title"):
        P = dict(P, _ty=ys[0] - 170)
    per = max(0.45, (T - 0.6) / n)
    if P.get("title"):
        text(c, str(P["title"])[:40], W / 2, max(TOP + 20, P.get("_ty", TOP + 20)), 60, CREAM, 255 * prog(t, 0.05, 0.3), "black", maxw=W - 120)
    x = 250
    for i, st in enumerate(steps):
        t0 = 0.2 + i * per
        k = back(prog(t, t0, 0.35))
        trig(t, t0, "pop")
        if i > 0:
            ka = ease(prog(t, t0 - 0.3, 0.3))
            if ka > 0:
                ya, yb = ys[i - 1] + 100, ys[i] - 100
                ye = lerp(ya, yb, ka)
                c.drawLine(x, ya, x, ye, paint(rgb, 230, stroke=9, cap_round=True))
                if ka > 0.9:
                    p = skia.Path(); p.moveTo(x, yb + 6); p.lineTo(x - 20, yb - 22); p.lineTo(x + 20, yb - 22); p.close()
                    c.drawPath(p, paint(rgb))
                for j in range(3):   # pulso que viaja por la flecha
                    u = (t * 0.9 + j / 3) % 1
                    if ka >= 1:
                        circle(c, x, lerp(ya, yb, u), 8, rgb, 200 * math.sin(u * math.pi), blur=4)
        if k <= 0:
            continue
        last = i == n - 1
        glow = last and t > t0 + 0.4
        c.save(); c.translate(x, ys[i]); c.scale(k, k)
        if glow:
            circle(c, 0, 0, 140, rgb, 70 + 40 * math.sin(t * 4), blur=30)
        circle(c, 0, 0, 92, rgb if last else (40, 34, 30), 255)
        circle(c, 0, 0, 92, rgb, 255, stroke=6)
        icon(c, st.get("icon") or "circle", 0, 0, 80, INK if last else CREAM, 255)
        c.restore()
        kt = prog(t, t0 + 0.15, 0.3)
        tx = x + 140 + (1 - ease(kt)) * 40
        lines = R.wrap(str(st.get("text", "")), 56, W - tx - 60, "bold")[:2]
        for j, l in enumerate(lines):
            text(c, l, tx, ys[i] - (len(lines) - 1) * 32 + j * 64 + (0 if not st.get("sub") else -18), 56, CREAM, 255 * kt, "bold", "left")
        if st.get("sub"):
            text(c, str(st["sub"])[:30], tx, ys[i] + 52 + (len(lines) - 1) * 32, 36, GRAY, 255 * prog(t, t0 + 0.25, 0.3), "semi", "left")


def V_icons(c, t, T, P):
    """Cuadricula de iconos que se llena contando; una parte se pinta al final."""
    R.bg_night(c)
    total_txt = str(P.get("total") or "")
    tv = (num_parse(total_txt) or ("", 100, "", 0))[1]
    n = int(max(1, min(100, tv if tv <= 100 else 100)))
    hl_txt = str(P.get("highlight") or "")
    hv = (num_parse(hl_txt) or ("", 0, "", 0))[1]
    nh = int(round(n * hv / tv)) if tv > 100 and hv else int(min(n, hv))
    cols_ = 10 if n > 30 else 6 if n > 12 else max(1, min(n, 4))
    rows = math.ceil(n / cols_)
    cell = min((W - 160) / cols_, 760 / rows)
    x0, y0 = W / 2 - cols_ * cell / 2 + cell / 2, 1060 - rows * cell / 2 + cell / 2
    ic, rgb, hrgb = P.get("icon") or "person", col(P.get("color"), CREAM), col(P.get("highlight_color"), RED)
    fill_t = min(1.6, T * 0.4)
    for i in range(n):
        r_, c_ = divmod(i, cols_)
        k = ease(prog(t, 0.15 + fill_t * i / n, 0.25))
        if k <= 0:
            continue
        hi = i >= n - nh and t > 0.4 + fill_t
        kh = ease(prog(t, 0.4 + fill_t + 0.4 * (i - (n - nh)) / max(1, nh), 0.25)) if hi else 0
        icon(c, ic, x0 + c_ * cell, y0 + r_ * cell - 10 * kh, cell * 0.72 * (0.6 + 0.4 * k),
             tuple(int(lerp(a, b, kh)) for a, b in zip(rgb, hrgb)), 255 * k, glow=8 if kh > 0.5 else 0)
    trig(t, 0.15, "pop")
    if nh:
        trig(t, 0.4 + fill_t, "ding")
    kk = prog(t, 0.15, fill_t)
    text(c, count_text(total_txt, kk) if num_parse(total_txt) else total_txt, W / 2, TOP + 60, 110, ORANGE, 255, "black", glow=12, maxw=W - 100)
    if P.get("label"):
        text(c, str(P["label"])[:40], W / 2, TOP + 150, 42, CREAM, 255 * prog(t, 0.3, 0.4), "bold", maxw=W - 120)
    if nh and P.get("highlight_label"):
        pill(c, str(P["highlight_label"])[:24], W / 2, min(BOT - 20, y0 + rows * cell + 30), hrgb, 255 * prog(t, 0.5 + fill_t, 0.3), 36)


ONE = lambda P: [(W / 2, H / 2, 1.0)]
TEMPLATES = {"V_sim": V_sim, "V_flow": V_flow, "V_icons": V_icons}


def register():
    for k, fn in TEMPLATES.items():
        R.T2D[k] = (fn, ONE)
        R.NOCAM.add(k)   # se mueven solas: sin cortes de camara encima
    import mech   # mecanismos con cinematica exacta (V_chain, V_gears, V_engine)
    mech.register()
