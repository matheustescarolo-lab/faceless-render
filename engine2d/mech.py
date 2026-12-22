"""Mecanismos animados con CINEMATICA EXACTA para los Shorts con voz (1080x1920). Todo sale de un solo angulo
motor theta(t): nada gira 'a ojo'.

V_chain  transmision por cadena (pinon del motor -> cadena -> corona de la rueda). Los rodillos de la cadena avanzan
         exactamente lo que giran los dientes (v = w*r en los dos), el paso es el mismo en los dos y el largo de la
         cadena es un numero entero de eslabones. 1 o 2 transmisiones apiladas para comparar dientes.
V_gears  engranes que engranan (2-3 en fila): w2 = -w1*N1/N2, los dientes de uno caen en los huecos del otro.
         1 o 2 trenes apilados para comparar.
V_engine motor de piston de 4 tiempos (biela-manivela): y = r*cos(a) + sqrt(L^2 - r^2*sin(a)^2); valvulas y chispa en el
         tiempo correcto del ciclo de 720 grados.
"""
import math

import skia

import render2d as R
from render2d import C, CREAM, GRAY, ORANGE, RED, cl, col, ease, lerp, paint, pill, prog, text, circle

W, H = 1080, 1920
TOP, BOT = 470, 1500
STEEL, DARK, BLUE, GREEN = (178, 184, 192), (40, 42, 48), (90, 150, 235), (90, 200, 120)


def _bg(c):
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H)], [C((30, 32, 38)), C((12, 12, 16))])
    c.drawRect(skia.Rect.MakeXYWH(-400, -400, W + 800, H + 800), skia.Paint(Shader=sh))
    for x in range(0, W + 1, 60):   # cuadricula de plano tecnico
        c.drawLine(x, 0, x, H, paint((90, 110, 140), 18, stroke=1))
    for y in range(0, H + 1, 60):
        c.drawLine(0, y, W, y, paint((90, 110, 140), 18, stroke=1))


FPS = 30.0
MAX_STEP = 0.22   # dientes (o eslabones) por cuadro: con 0.5 o mas el ojo los ve quietos o al reves (efecto estroboscopico)


def safe_speed(rev_s, teeth):
    """vueltas/s que se pueden ver bien con ese numero de dientes a 30 cuadros por segundo."""
    return min(rev_s, MAX_STEP * FPS / max(1, teeth))


def drive_angle(t, w):
    """angulo del eje motor: arranca suave (sin tiron) y luego a velocidad constante w [rad/s]."""
    tau = 0.5
    return w * (t - tau * (1 - math.exp(-t / tau)))


def _num(v, lo, hi, d):
    try:
        return int(min(hi, max(lo, round(float(v)))))
    except Exception:
        return d


# ============================================================ engrane / pinon
def gear_path(cx, cy, n, r, depth, rot, sprocket=False):
    """contorno de un engrane de n dientes con radio primitivo r. Diente k centrado en rot + k*2pi/n."""
    tau = 2 * math.pi / n
    rt, rr = r + depth * (0.55 if sprocket else 1.0), r - depth * (0.75 if sprocket else 1.15)
    p = skia.Path()
    for k in range(n):
        a = rot + k * tau
        pts = [(rr, a - 0.30 * tau), (rt, a - 0.13 * tau), (rt, a + 0.13 * tau), (rr, a + 0.30 * tau)]
        for j, (rad, ang) in enumerate(pts):
            x, y = cx + rad * math.cos(ang), cy + rad * math.sin(ang)
            if k == 0 and j == 0:
                p.moveTo(x, y)
            else:
                p.lineTo(x, y)
        # fondo del hueco: arco
        for s in range(1, 4):
            ang = a + 0.30 * tau + s * 0.40 * tau / 4
            p.lineTo(cx + rr * math.cos(ang), cy + rr * math.sin(ang))
    p.close()
    return p


def draw_gear(c, cx, cy, n, r, depth, rot, rgb, sprocket=False, label=None, a=255):
    c.drawPath(gear_path(cx, cy, n, r, depth, rot, sprocket), paint(tuple(int(v * 0.55) for v in rgb), a, blur=10))
    c.drawPath(gear_path(cx, cy, n, r, depth, rot, sprocket), paint(rgb, a))
    c.drawPath(gear_path(cx, cy, n, r, depth, rot, sprocket), paint(tuple(min(255, v + 50) for v in rgb), a, stroke=2))
    inner = r - depth * 1.6
    circle(c, cx, cy, inner, tuple(int(v * 0.72) for v in rgb), a)
    holes = 5 if inner > 60 else 0
    for k in range(holes):   # aligeramientos: dejan ver el giro
        ang = rot + k * 2 * math.pi / holes
        circle(c, cx + inner * 0.58 * math.cos(ang), cy + inner * 0.58 * math.sin(ang), inner * 0.2, DARK, a)
    circle(c, cx, cy, max(10, inner * 0.22), (60, 62, 68), a)
    circle(c, cx, cy, max(10, inner * 0.22), STEEL, a, stroke=3)
    # marca para seguir el giro con la vista
    c.drawLine(cx, cy, cx + inner * 0.9 * math.cos(rot), cy + inner * 0.9 * math.sin(rot), paint(ORANGE, a, stroke=6, cap_round=True))


# ============================================================ V_chain
def _loop(x1, x2, y, r1, r2):
    """recorrido de la cadena (en sentido horario en pantalla): corona (x1, r1) a la izquierda, pinon (x2, r2) a la derecha.
    Devuelve segmentos y el largo total."""
    D = x2 - x1
    phi = math.asin((r1 - r2) / D)
    straight = math.sqrt(D * D - (r1 - r2) ** 2)
    a_top, a_bot = -(math.pi / 2 - phi), (math.pi / 2 - phi)
    segs = [("line", (x1 + r1 * math.cos(a_top), y + r1 * math.sin(a_top)), (x2 + r2 * math.cos(a_top), y + r2 * math.sin(a_top)), straight),
            ("arc", (x2, y, r2, a_top), None, r2 * (math.pi - 2 * phi)),
            ("line", (x2 + r2 * math.cos(a_bot), y + r2 * math.sin(a_bot)), (x1 + r1 * math.cos(a_bot), y + r1 * math.sin(a_bot)), straight),
            ("arc", (x1, y, r1, a_bot), None, r1 * (math.pi + 2 * phi))]
    return segs, sum(s[3] for s in segs), straight, a_top


def _at(segs, s):
    for kind, a, b, L in segs:
        if s <= L:
            if kind == "line":
                u = s / L
                return lerp(a[0], b[0], u), lerp(a[1], b[1], u)
            cx, cy, r, a0 = a
            ang = a0 + s / r
            return cx + r * math.cos(ang), cy + r * math.sin(ang)
        s -= L
    return _at(segs, 0)


def chain_layout(n_rear, n_front, pitch, D0):
    """radios primitivos con el MISMO paso (arco) y distancia entre ejes ajustada para que la cadena tenga un numero
    entero de eslabones: asi los rodillos siempre caen en los huecos de los dos pinones."""
    r1, r2 = pitch * n_rear / (2 * math.pi), pitch * n_front / (2 * math.pi)
    lo, hi = max(r1 + r2 + 2 * pitch, D0 * 0.8), D0 * 1.3
    target = None
    for _ in range(60):
        mid = (lo + hi) / 2
        L = _loop(0, mid, 0, r1, r2)[1]
        if target is None:
            target = round(_loop(0, D0, 0, r1, r2)[1] / pitch) * pitch
        if L < target:
            lo = mid
        else:
            hi = mid
    D = (lo + hi) / 2
    return r1, r2, D, int(round(target / pitch))


def drive_geom(n_rear, n_front, scale, wheel):
    pitch = 22 * scale
    r1, r2, D, links = chain_layout(n_rear, n_front, pitch, max(430, (n_rear + n_front) * 7.5) * scale)
    rw = r1 * (1.75 if wheel is True else 1.3) if wheel else r1 + pitch   # comparando: llanta mas delgada (cabe mas grande)
    return pitch, r1, r2, D, links, rw, rw + D + r2 + pitch * 0.6, 2 * rw


def draw_drive(c, t, cy, n_rear, n_front, w_front, scale, wheel=True, a=255):
    pitch, r1, r2, D, links, rw, width, _ = drive_geom(n_rear, n_front, scale, wheel)
    x1 = W / 2 - width / 2 + rw
    x2 = x1 + D
    segs, L, straight, a_top = _loop(x1, x2, cy, r1, r2)
    th_f = drive_angle(t, w_front)          # pinon (motor)
    s = th_f * r2                           # lo que avanzo la cadena (v = w2*r2)
    th_r = s / r1                           # corona (rueda): w1 = v/r1 -> w1/w2 = n_front/n_rear
    # fase: el rodillo 0 sale de la corona en a_top; los huecos de cada pinon quedan donde pasan los rodillos
    gap_rear = a_top + th_r
    gap_front = a_top - straight / r2 + th_f
    if wheel:   # rueda trasera solidaria a la corona
        circle(c, x1, cy, rw, (22, 22, 26), a)
        circle(c, x1, cy, rw - 13, (70, 70, 78), a, stroke=26 if wheel is True else 14)
        for k in range(10):
            ang = th_r + k * 2 * math.pi / 10
            c.drawLine(x1, cy, x1 + (rw - 26) * math.cos(ang), cy + (rw - 26) * math.sin(ang), paint((120, 124, 132), a * 0.8, stroke=5))
        for k in range(24):   # tacos de la llanta: se ve que gira
            ang = th_r + k * 2 * math.pi / 24
            c.drawLine(x1 + (rw - 18) * math.cos(ang), cy + (rw - 18) * math.sin(ang),
                       x1 + (rw + 2) * math.cos(ang), cy + (rw + 2) * math.sin(ang), paint((50, 50, 56), a, stroke=8))
    # pinones: diente k centrado entre dos rodillos -> rot = hueco + medio paso
    draw_gear(c, x1, cy, n_rear, r1, pitch * 0.42, gap_rear + math.pi / n_rear, STEEL, True, a=a)
    draw_gear(c, x2, cy, n_front, r2, pitch * 0.42, gap_front + math.pi / n_front, (210, 160, 90), True, a=a)
    # cadena: rodillos a paso exacto sobre el recorrido
    pts = [_at(segs, (k * pitch + s) % L) for k in range(links)]
    for k in range(links):
        p0, p1 = pts[k], pts[(k + 1) % links]
        c.drawLine(p0[0], p0[1], p1[0], p1[1], paint((90, 92, 100) if k % 2 else (140, 144, 152), a, stroke=pitch * 0.62, cap_round=True))
    for x, y in pts:
        circle(c, x, y, pitch * 0.24, (205, 210, 218), a)
    for k in range(0, links, max(6, links // 6)):   # eslabones maestros: se ve hacia donde camina la cadena
        p0, p1 = pts[k], pts[(k + 1) % links]
        c.drawLine(p0[0], p0[1], p1[0], p1[1], paint(ORANGE, a, stroke=pitch * 0.62, cap_round=True))
    return dict(x1=x1, x2=x2, r1=r1, r2=r2, rw=rw, pts=pts, gap_rear=gap_rear, gap_front=gap_front, th_r=th_r, th_f=th_f, pitch=pitch)


def V_chain(c, t, T, P):
    """params: drives: [{front: 15, rear: 42, label}] (1 o 2), wheel: true, speed: 0.4-1.6 (vueltas/s del pinon)."""
    _bg(c)
    drives = [d for d in (P.get("drives") or []) if isinstance(d, dict)][:2] or [{"front": 15, "rear": 42}]
    speed = min(1.6, max(0.4, float(P.get("speed", 0.9) or 0.9)))
    wheel = P.get("wheel", True) is not False
    n = len(drives)
    if wheel and n == 2:
        wheel = "slim"
    speed = safe_speed(speed, max(_num(d.get("front"), 10, 24, 15) for d in drives))
    k_in = ease(prog(t, 0.0, 0.4))
    top = TOP + (80 if P.get("title") else 10)
    slot = (BOT - top) / n
    kits = [(_num(d.get("front"), 10, 24, 15), _num(d.get("rear"), 28, 56, 42)) for d in drives]
    # misma escala para todas (para comparar tamanos de verdad): cabe a lo ancho y a lo alto (dejando 150 px de textos)
    scale = 3.0
    for nf, nr in kits:
        _, _, _, _, _, _, wd, hg = drive_geom(nr, nf, 1.0, wheel)
        scale = min(scale, (W - 140) / wd, (slot - 190) / hg)
    for i, (nf, nr) in enumerate(kits):
        d = drives[i]
        hg = drive_geom(nr, nf, scale, wheel)[7]
        cy = top + slot * i + 60 + hg / 2
        if d.get("label"):
            pill(c, str(d["label"]).upper()[:18], W / 2, top + slot * i + 24, ORANGE, 255 * k_in, 32)
        draw_drive(c, t, cy, nr, nf, 2 * math.pi * speed, scale * (0.6 + 0.4 * k_in), wheel, 255 * k_in)
        ratio = nr / nf
        yb = cy + hg / 2 + 46
        ka = prog(t, 0.5 + 0.2 * i, 0.4)
        if P.get("show_numbers"):   # solo si las cifras salen del guion (lo valida el director)
            text(c, f"piñón {nf}  →  corona {nr}", W / 2, yb, 40, CREAM, 255 * ka, "bold")
            text(c, f"1 vuelta de la rueda = {ratio:.2f} vueltas del piñón".replace(".", ","), W / 2, yb + 50, 32, GRAY, 255 * ka, "semi")
        elif d.get("note"):
            text(c, str(d["note"])[:40], W / 2, yb + 10, 40, CREAM, 255 * ka, "bold", maxw=W - 120)
    if P.get("title"):
        text(c, str(P["title"])[:34], W / 2, TOP + 20, 54, CREAM, 255 * prog(t, 0.1, 0.3), "black", maxw=W - 120)


# ============================================================ V_gears
def V_gears(c, t, T, P):
    """params: trains: [{teeth: [12, 36] (2-3), label}] (1 o 2), speed: vueltas/s del primero."""
    _bg(c)
    trains = [d for d in (P.get("trains") or []) if isinstance(d, dict)][:2] or [{"teeth": [12, 36]}]
    speed = min(1.5, max(0.3, float(P.get("speed", 0.8) or 0.8)))
    n = len(trains)
    k_in = ease(prog(t, 0.0, 0.4))
    for i, tr in enumerate(trains):
        teeth = [_num(x, 8, 60, 20) for x in (tr.get("teeth") or [12, 36])][:3]
        if len(teeth) < 2:
            teeth = [12, 36]
        top = TOP + (80 if P.get("title") else 10)
        area_h = (BOT - top) / n
        tot = sum(teeth)
        m = min((W - 140) / (tot + 2.4 * len(teeth)), (area_h - 60 - 130) / (max(teeth) + 2.4)) * (0.6 + 0.4 * k_in)
        cy = top + area_h * i + 60 + (max(teeth) + 2.4) * m / 2
        rs = [m * nt / 2 for nt in teeth]
        width = sum(2 * r for r in rs)
        x = W / 2 - width / 2
        cxs = []
        for r in rs:
            cxs.append(x + r); x += 2 * r
        # el mismo giro de entrada en los dos trenes (si no, la comparacion engana)
        th = drive_angle(t, 2 * math.pi * safe_speed(speed, max(_num((d.get("teeth") or [12])[0], 8, 60, 12) for d in trains)))
        rots = [th]
        for j in range(1, len(teeth)):   # engrane: diente del anterior frente a hueco del siguiente
            rots.append(math.pi - math.pi / teeth[j] - (rots[j - 1]) * teeth[j - 1] / teeth[j])
        cols = [(210, 160, 90), STEEL, (150, 170, 210)]
        for j in range(len(teeth)):
            draw_gear(c, cxs[j], cy, teeth[j], rs[j], m, rots[j], cols[j], a=255 * k_in)
            ka = prog(t, 0.4 + 0.15 * j, 0.3)
            ty = cy + max(rs) + m * 1.3 + 40
            if P.get("show_numbers"):   # solo si las cifras salen del guion (lo valida el director)
                rel = teeth[0] / teeth[j]
                text(c, f"{teeth[j]} dientes", cxs[j], ty, 34, CREAM, 255 * ka, "bold")
                text(c, ("×" + f"{rel:.2f}".rstrip("0").rstrip(".")).replace(".", ",") + " vueltas", cxs[j], ty + 42, 30,
                     ORANGE if j == 0 else GRAY, 255 * ka, "semi")
            elif j == 0 or j == len(teeth) - 1:
                other = teeth[-1] if j == 0 else teeth[0]
                lab = "igual" if teeth[j] == other else "más rápido" if teeth[j] < other else "más fuerza"
                text(c, lab, cxs[j], ty, 34, ORANGE if lab == "más rápido" else CREAM, 255 * ka, "bold")
            _spin_arrow(c, cxs[j], cy, rs[j] + m * 1.4, 1 if j % 2 == 0 else -1, t, 255 * ka)
        if tr.get("label"):
            pill(c, str(tr["label"]).upper()[:20], W / 2, top + area_h * i + 24, ORANGE, 255 * k_in, 32)
    if P.get("title"):
        text(c, str(P["title"])[:34], W / 2, TOP + 20, 54, CREAM, 255 * prog(t, 0.1, 0.3), "black", maxw=W - 120)


def _spin_arrow(c, cx, cy, r, sgn, t, a):
    """flecha curva que indica el sentido de giro (horario +1, antihorario -1)."""
    a0 = -math.pi * 0.75
    sweep = 0.9 * sgn
    rect = skia.Rect.MakeXYWH(cx - r, cy - r, 2 * r, 2 * r)
    c.drawArc(rect, math.degrees(a0), math.degrees(sweep), False, paint(ORANGE, a * 0.8, stroke=5, cap_round=True))
    ae = a0 + sweep
    ex, ey = cx + r * math.cos(ae), cy + r * math.sin(ae)
    tx, ty = -math.sin(ae) * sgn, math.cos(ae) * sgn   # tangente en el sentido del giro
    p = skia.Path(); p.moveTo(ex + tx * 18, ey + ty * 18)
    p.lineTo(ex - tx * 6 + ty * 12, ey - ty * 6 - tx * 12); p.lineTo(ex - tx * 6 - ty * 12, ey - ty * 6 + tx * 12); p.close()
    c.drawPath(p, paint(ORANGE, a * 0.8))


# ============================================================ V_engine
STROKES = ["ADMISIÓN", "COMPRESIÓN", "EXPLOSIÓN", "ESCAPE"]


def V_engine(c, t, T, P):
    """motor de 4 tiempos. params: speed (vueltas/s del ciguenal, 0.3-1.2), title."""
    _bg(c)
    speed = min(1.2, max(0.25, float(P.get("speed", 0.5) or 0.5)))
    th = drive_angle(t, 2 * math.pi * speed)             # ciguenal; 0 = piston arriba (PMS)
    cyc = th % (4 * math.pi)                              # ciclo de 720 grados
    st = int(cyc // math.pi)
    cx, crank_y = W / 2, 1290
    rc, rod = 110, 390   # biela larga: el piston nunca toca el ciguenal en el punto muerto inferior
    # biela-manivela exacta
    px_c, py_c = cx + rc * math.sin(th), crank_y - rc * math.cos(th)
    piston_y = crank_y - (rc * math.cos(th) + math.sqrt(rod * rod - (rc * math.sin(th)) ** 2))
    bore, ph = 250, 130
    top_y = crank_y - (rc + rod) - ph / 2 - 30            # culata
    # cilindro
    c.drawRect(skia.Rect.MakeLTRB(cx - bore / 2 - 26, top_y - 10, cx + bore / 2 + 26, crank_y - rc * 0.2), paint((70, 74, 82)))
    c.drawRect(skia.Rect.MakeLTRB(cx - bore / 2, top_y, cx + bore / 2, crank_y - rc * 0.2), paint((24, 24, 28)))
    # gas en la camara: color segun el tiempo
    gas = {0: (90, 150, 235), 1: (130, 170, 240), 2: (255, 140, 40), 3: (150, 150, 150)}[st]
    ga = 150 if st != 2 else int(240 * (1 - (cyc - 2 * math.pi) / math.pi) + 60)
    c.drawRect(skia.Rect.MakeLTRB(cx - bore / 2, top_y, cx + bore / 2, piston_y - ph / 2), paint(gas, ga))
    # valvulas: admision (izq) abierta en el 1er tiempo, escape (der) en el 4o (levante senoidal)
    for side, open_k, rgb in ((-1, math.sin(cyc) if st == 0 else 0, BLUE), (1, math.sin(cyc - 3 * math.pi) if st == 3 else 0, (150, 150, 150))):
        vx = cx + side * bore * 0.25
        lift = 26 * max(0.0, open_k)
        c.drawLine(vx, top_y - 120, vx, top_y + lift - 6, paint(STEEL, 255, stroke=10))
        c.drawLine(vx - 34, top_y + lift, vx + 34, top_y + lift, paint(STEEL, 255, stroke=12, cap_round=True))
        text(c, "ADMISIÓN" if side < 0 else "ESCAPE", vx + side * 40, top_y - 150, 26, rgb, 220, "bold")
        if lift > 4:   # flujo de gas por la valvula abierta
            for k in range(5):
                u = ((t * 2.2) + k / 5) % 1
                fy = top_y - 60 + u * 140 if side < 0 else top_y + 60 - u * 140
                circle(c, vx + side * 10 * math.sin(u * 6), fy, 8, rgb, 200 * math.sin(u * math.pi))
    # bujia y chispa al inicio de la explosion
    c.drawLine(cx, top_y - 110, cx, top_y + 4, paint((220, 220, 220), 255, stroke=14))
    if st == 2 and cyc - 2 * math.pi < 0.5:
        k = 1 - (cyc - 2 * math.pi) / 0.5
        circle(c, cx, top_y + 30, 70 * k + 20, (255, 240, 160), 255 * k, blur=20)
        circle(c, cx, top_y + 24, 22, (255, 255, 230), 255 * k)
    # piston
    c.drawRect(skia.Rect.MakeLTRB(cx - bore / 2 + 4, piston_y - ph / 2, cx + bore / 2 - 4, piston_y + ph / 2), paint((196, 200, 208)))
    for k in range(3):
        c.drawLine(cx - bore / 2 + 4, piston_y - ph / 2 + 18 + k * 14, cx + bore / 2 - 4, piston_y - ph / 2 + 18 + k * 14, paint((120, 124, 132), 255, stroke=4))
    circle(c, cx, piston_y + 14, 18, (90, 92, 100))
    # biela
    c.drawLine(cx, piston_y + 14, px_c, py_c, paint((150, 154, 164), 255, stroke=40, cap_round=True))
    # ciguenal con contrapeso
    circle(c, cx, crank_y, rc + 40, (52, 54, 60))
    cw = skia.Path(); cw.addArc(skia.Rect.MakeXYWH(cx - rc - 30, crank_y - rc - 30, 2 * rc + 60, 2 * rc + 60), math.degrees(th + math.pi / 2) + 30, 120)
    cw.lineTo(cx, crank_y); cw.close()
    c.drawPath(cw, paint((96, 98, 108)))
    c.drawLine(cx, crank_y, px_c, py_c, paint((170, 174, 184), 255, stroke=34, cap_round=True))
    circle(c, px_c, py_c, 22, (90, 92, 100)); circle(c, cx, crank_y, 26, (230, 160, 70))
    # tiempo actual
    for k, name in enumerate(STROKES):
        on = k == st
        x = W / 2 + (k - 1.5) * 240
        pill(c, name, x, BOT + 10, (255, 140, 40) if (on and k == 2) else ORANGE if on else (70, 70, 76), 255 if on else 140, 26 if not on else 30)
    if P.get("title"):
        text(c, str(P["title"])[:34], W / 2, TOP + 20, 54, CREAM, 255 * prog(t, 0.1, 0.3), "black", maxw=W - 120)


ONE = lambda P: [(W / 2, H / 2, 1.0)]
TEMPLATES = {"V_chain": V_chain, "V_gears": V_gears, "V_engine": V_engine}


def register():
    for k, fn in TEMPLATES.items():
        R.T2D[k] = (fn, ONE)
        R.NOCAM.add(k)
    import lab   # V_lab: animaciones fisicas a partir de una receta (las escribe Gemini segun el tema)
    R.T2D["V_lab"] = (lab.V_lab, ONE)
    R.NOCAM.add("V_lab")
