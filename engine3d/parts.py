"""Modelos reutilizables hechos a mano (unidades libres, ~1 de tamaño). Frente hacia +Y, z arriba."""
import math
import random

from forge import *  # noqa: F403


def chip(parent=None, s=1.0, pins=9, name="", lid=True, glow="naranja", at=(0, 0, 0)):
    """procesador acostado: sustrato verde, patas doradas, tapa metalica o el silicio al descubierto."""
    g = empty("chip", parent, at); g.scale = (s,) * 3; gd = mat("laton", 0.28, 0.9)
    box((1.0, 1.0, 0.06), (0, 0, 0), mat("#1f6b45", 0.45), g, bevel=0.012)
    for k in range(pins):
        q = (k - (pins - 1) / 2) * 0.92 / pins
        for a in range(4):
            c, n = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
            box((0.05, 0.17, 0.022), (q * c - 0.56 * n, q * n + 0.56 * c, -0.012), gd, g, rot=(0, 0, a * math.pi / 2), bevel=0.004); box((0.05, 0.03, 0.07), (q * c - 0.64 * n, q * n + 0.64 * c, -0.045), gd, g, rot=(0, 0, a * math.pi / 2), bevel=0.004)
    for x, y in ((-0.40, -0.40), (0.40, 0.40), (-0.40, 0.40), (0.40, -0.40), (0, 0.42), (0, -0.42)):
        box((0.07, 0.035, 0.025), (x, y, 0.04), mat("#c9b48a", 0.5), g, bevel=0.004)
    if lid:
        box((0.68, 0.68, 0.05), (0, 0, 0.055), steel("#b9c0ca"), g, bevel=0.018); box((0.50, 0.50, 0.03), (0, 0, 0.085), steel("#d3d8df"), g, bevel=0.012)
        if name:
            text3d(name, 0.13, mat("#3a414d", 0.5), g, (0, 0, 0.103), 0.006, flat=True)
        ball(0.018, (0.20, 0.20, 0.10), mat(glow, 0.4, emit=2.0), g, (1, 1, 0.3))
    else:
        die(g, 0.62, glow)
    return g


def die(parent, s, glow="naranja", at=(0, 0, 0.045), seed=3):
    """silicio con sus bloques: nucleos, memoria y pistas."""
    r = random.Random(seed); g = empty("silicio", parent, at); g.scale = (s,) * 3; box((1, 1, 0.05), (0, 0, 0), mat("#23283a", 0.2, 0.6, coat=0.5), g, bevel=0.008)
    cs = [mat(c, 0.3, 0.4, emit=0.12) for c in ("#4f74c9", "#7a5fc4", "#3f9aa8", "#c98a3f")]; hot = mat(glow, 0.35, 0.2, emit=1.0)
    for i in range(6):
        for j in range(6):
            if (i, j) in ((2, 2), (3, 2), (2, 3), (3, 3)):
                continue
            x, y = (i - 2.5) * 0.152, (j - 2.5) * 0.152; q = r.random()
            if q < 0.5:
                box((0.125, 0.125, 0.03), (x, y, 0.03), r.choice(cs), g, bevel=0.005)
            else:
                for k in range(4):
                    box((0.125, 0.022, 0.024), (x, y + (k - 1.5) * 0.034, 0.03), cs[(i + j) % 4], g, bevel=0.003)
    box((0.27, 0.27, 0.045), (0, 0, 0.035), hot, g, bevel=0.01)
    return g


def transistor(parent=None, s=1.0, at=(0, 0, 0), c="negro"):
    """transistor clasico de pie: media luna negra con tres patas."""
    g = empty("transistor", parent, at); g.scale = (s,) * 3; n = 18
    pts = [(0.5 * math.cos(math.pi * k / n + math.pi), 0.5 * math.sin(math.pi * k / n + math.pi)) for k in range(n + 1)]; pts = [(x, y) for x, y in pts] + [(0.5, 0.12), (-0.5, 0.12)]
    V = [(x, y, 0) for x, y in pts] + [(x, y, 0.95) for x, y in pts]; m = len(pts)
    mesh("cuerpo", V, [tuple(range(m - 1, -1, -1)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], mat(c, 0.45), g, bevel=0.04)
    for x in (-0.27, 0, 0.27):
        cyl(0.045, 0.9, (x, -0.1, -0.43), steel(), g, "z", 8)
    return g


def wafer(parent=None, r=1.0, at=(0, 0, 0), n=11):
    """oblea de silicio con sus chips."""
    g = empty("oblea", parent, at); cyl(r, 0.03, (0, 0, 0), mat("#6d7fa8", 0.12, 0.85, coat=1.0), g, "z", 96, 0.006); q = 2 * r / n; cs = [mat(c, 0.18, 0.75, coat=0.8) for c in ("#5f86c9", "#8a6fce", "#4fa3b5", "#b58a5a")]; out = []
    for i in range(n):
        for j in range(n):
            x, y = (i - (n - 1) / 2) * q, (j - (n - 1) / 2) * q
            if max(math.hypot(x + a * q / 2, y + b * q / 2) for a in (-1, 1) for b in (-1, 1)) < r * 0.98:
                out.append(box((q * 0.88, q * 0.88, 0.014), (x, y, 0.02), cs[(i * 3 + j * 5 + i * j) % 4], g, bevel=0.002))
    g["q"] = q; return g, out


def table(z=0.0, m=None, size=(9, 6), th=0.12):
    return box((*size, th), (0, 0, z - th / 2), m or mat("madera", 0.5), None, bevel=0.03)


def coin(r=0.25, h=0.045, parent=None, at=(0, 0, 0), sym="$"):
    g = empty("moneda", parent, at); m = mat("#e2ab3a", 0.28, 0.85); cyl(r, h, (0, 0, 0), m, g, "z", 48, h * 0.18); cyl(r * 0.80, h * 1.10, (0, 0, 0), mat("#c98f28", 0.35, 0.85), g, "z", 48, h * 0.1)
    if sym:
        text3d(sym, r * 1.15, m, g, (0, 0, h * 0.58), h * 0.35, flat=True)
    return g


def clock(parent=None, r=0.5, at=(0, 0, 0), rim="laton"):
    """reloj de pared; devuelve (grupo, fn(vueltas del minutero))."""
    g = empty("reloj", parent, at); cyl(r, 0.08, (0, 0, 0), mat(rim, 0.3, 0.8), g, "y", 72, 0.02); cyl(r * 0.88, 0.09, (0, 0.002, 0), mat("#f5f2ea", 0.6), g, "y", 72, 0.004); d = mat("negro", 0.4)
    for k in range(12):
        a = TAU * k / 12; box((r * 0.035, 0.01, r * (0.16 if k % 3 == 0 else 0.08)), (r * 0.74 * math.sin(a), 0.052, r * 0.74 * math.cos(a)), d, g, rot=(0, a, 0), bevel=0)
    h, m = empty("h", g, (0, 0.062, 0)), empty("m", g, (0, 0.075, 0)); box((r * 0.06, 0.012, r * 0.46), (0, 0, r * 0.20), d, h, bevel=0.003); box((r * 0.04, 0.012, r * 0.72), (0, 0, r * 0.32), mat("naranja", 0.4), m, bevel=0.003); cyl(r * 0.06, 0.03, (0, 0.08, 0), d, g, "y", 24)
    return g, lambda v: (setattr(m, "rotation_euler", (0, -TAU * v, 0)), setattr(h, "rotation_euler", (0, -TAU * v / 12, 0)))   # visto desde +Y: horario


def mainframe(parent=None, at=(0, 0, 0)):
    """computadora de los 60: gabinetes con cintas que giran, luces y consola."""
    g = empty("mainframe", parent, at); W1, W2, D = mat("#dfe3e8", 0.45), mat("#3f6fa8", 0.45), mat("#1d222c", 0.35, 0.3); reels, leds = [], []
    for i in range(3):
        x = (i - 1) * 0.86; box((0.82, 0.62, 1.75), (x, 0, 0.875), W1, g, bevel=0.03); box((0.70, 0.03, 0.95), (x, 0.31, 1.12), D, g, bevel=0.015); box((0.70, 0.03, 0.40), (x, 0.31, 0.36), W2, g, bevel=0.015)
        if i != 1:
            for z in (0.88, 1.36):
                w = empty("cinta", g, (x, 0.345, z)); cyl(0.20, 0.035, (0, 0, 0), mat("#c7ccd4", 0.3, 0.6), w, "y", 40, 0.006); cyl(0.165, 0.045, (0, 0, 0), mat("#5a3f2a", 0.6), w, "y", 40)
                cyl(0.05, 0.055, (0, 0, 0), W1, w, "y", 24)
                for k in range(3):
                    cyl(0.032, 0.058, (0.105 * math.cos(TAU * k / 3), 0, 0.105 * math.sin(TAU * k / 3)), D, w, "y", 14)
                reels.append(w)
        else:
            for a in range(8):
                for b in range(9):
                    leds.append((ball(0.022, (x - 0.27 + a * 0.077, 0.335, 0.76 + b * 0.09), mat(("rojo", "amarillo", "verde", "blanco")[(a * 3 + b) % 4], 0.3, emit=1.6), g, low=True), (a * 7 + b * 13) % 17))
    box((1.5, 0.45, 0.06), (0, 0.85, 0.62), W1, g, bevel=0.015); box((1.3, 0.05, 0.58), (0, 0.68, 0.30), W2, g, bevel=0.01); box((0.7, 0.16, 0.03), (0, 0.95, 0.67), D, g, bevel=0.006)
    return g, lambda t: ([setattr(w, "rotation_euler", (0, t * (2.6 if k % 2 else 2.1), 0)) for k, w in enumerate(reels)], [grow(o, 1.0 if (int(t * 5) * 5 + s) % 17 < 9 else 0.35) for o, s in leds])


def watch(parent=None, at=(0, 0, 0)):
    """reloj inteligente parado, pantalla hacia +Y."""
    g = empty("smartwatch", parent, at); st, bl = mat("#2b313c", 0.25, 0.6, coat=0.6), mat("#0b0e14", 0.08, 0.2, coat=1.0); B = mat("naranja", 0.7)
    box((0.62, 0.16, 0.74), (0, 0, 0), st, g, bevel=0.07); box((0.54, 0.02, 0.66), (0, 0.078, 0), bl, g, bevel=0.05); cyl(0.05, 0.05, (-0.33, 0, 0.12), steel(), g, "x", 24, 0.008)
    for s in (-1, 1):
        V = []; n = 14
        for k in range(n + 1):
            a = math.radians(6 + 150 * k / n); y, z = -0.62 + 0.62 * math.cos(a), 0.36 + 0.62 * math.sin(a) * 0.72; V.append((y, z))
        for (y0, z0), (y1, z1) in zip(V, V[1:]):
            L = math.hypot(y1 - y0, z1 - z0); box((0.44, 0.055, L * 1.25), (0, (y0 + y1) / 2, s * (z0 + z1) / 2), B, g, rot=(-s * math.atan2(y1 - y0, z1 - z0), 0, 0), bevel=0.012)
    for k, (r, c, f) in enumerate(((0.19, "rojo", 0.8), (0.145, "verde", 0.65), (0.10, "azul", 0.5))):
        tube([(-r * math.sin(TAU * f * j / 40), 0.092, r * math.cos(TAU * f * j / 40) - 0.05) for j in range(41)], 0.016, mat(c, 0.4, emit=1.5), g, smooth_path=False)
    text3d("10:09", 0.13, mat("blanco", 0.4, emit=1.6), g, (0, 0.092, 0.235), 0.004)
    return g


def typewriter(parent=None, at=(0, 0, 0)):
    """maquina de escribir. Devuelve (grupo, fn(t)): teclas que bajan y carro que avanza."""
    g = empty("maquina", parent, at); C, D, M_ = mat("#2f7f86", 0.35, 0.1, coat=0.5), mat("negro", 0.5), steel()
    loft([(-0.62, 0.17, 0.42, 0.15, 5), (-0.56, 0.17, 0.47, 0.17, 5), (0.56, 0.17, 0.47, 0.17, 5), (0.62, 0.17, 0.42, 0.15, 5)], C, g, 28); box((1.06, 0.40, 0.03), (0, 0.42, 0.30), D, g, rot=(-0.38, 0, 0), bevel=0.01); box((0.62, 0.20, 0.10), (0, -0.05, 0.36), D, g, bevel=0.02)
    keys = []
    for r in range(4):
        for k in range(10 - (r == 3) * 1):
            x, y, z = (k - 4.5) * 0.095 + r * 0.02, 0.29 + r * 0.095, 0.385 - r * 0.040; q = empty("t", g, (x, y, z)); cyl(0.036, 0.022, (0, 0, 0), mat("crema", 0.5), q, "z", 18, 0.004); cyl(0.010, 0.07, (0, 0, -0.04), M_, q, "z", 8); keys.append((q, z))
    car = empty("carro", g, (0, -0.22, 0.47)); cyl(0.075, 1.30, (0, 0, 0), D, car, "x", 32, 0.006)
    for s in (-1, 1):
        cyl(0.095, 0.05, (s * 0.69, 0, 0), M_, car, "x", 28, 0.008)
    box((0.86, 0.012, 0.80), (0, 0.03, 0.40), mat("#fbf8ef", 0.9), car, rot=(0.16, 0, 0), bevel=0); tube([(0.68, 0, 0), (0.80, 0.10, 0.03), (0.86, 0.22, 0.05)], 0.012, M_, car)
    L = [box((0.68 * random.Random(k).uniform(0.75, 1.0), 0.006, 0.018), (0, 0.027 - 0.16 * (0.66 - k * 0.075 - 0.40) + 0.012, 0.66 - k * 0.075), mat("#4a4f5a", 0.8), car, rot=(0.16, 0, 0), bevel=0) for k in range(7)]
    order = [3, 17, 8, 25, 12, 30, 6, 21, 34, 14, 1, 27, 19, 10, 36, 5]

    def f(t, rate=7.0):
        n = int(t * rate); u = t * rate - n
        for i, (q, z) in enumerate(keys):
            q.location.z = z - (0.028 * math.sin(math.pi * u) if i == order[n % len(order)] else 0)
        car.location.x = -0.18 + 0.36 * ((t * 0.42) % 1)      # avanza letra por letra y regresa en cada renglon
        for k, o in enumerate(L):
            o.scale.x = cl(t * 1.15 - k + 0.6, 0.001, 1)
    return g, f


def calendar(parent=None, top="", big="", c="rojo", at=(0, 0, 0), s=1.0):
    """hoja de calendario de escritorio de pie."""
    g = empty("calendario", parent, at); g.scale = (s,) * 3; box((0.86, 0.05, 0.90), (0, 0, 0), mat("#fbf8ef", 0.8), g, bevel=0.015); box((0.86, 0.056, 0.24), (0, 0, 0.34), mat(c, 0.5), g, bevel=0.015)
    for k in range(7):
        tube([(-0.33 + 0.11 * k, -0.03, 0.42), (-0.33 + 0.11 * k, 0, 0.50), (-0.33 + 0.11 * k, 0.035, 0.42)], 0.011, steel(), g)
    a = text3d(top, 0.14, mat("blanco", 0.6), g, (0, 0.034, 0.335), 0.01); b = text3d(big, 0.36, mat("#20242d", 0.6), g, (0, 0.03, -0.08), 0.012)
    return g, a, b


def paper(parent=None, w=0.7, h=0.95, at=(0, 0, 0), rz=0.0, title="", lines=9, c="#fbf8ef"):
    """revista u hoja acostada en la mesa, legible desde +Y."""
    g = empty("hoja", parent, at, (0, 0, rz)); box((w, h, 0.018), (0, 0, 0), mat(c, 0.85), g, bevel=0.004)
    if title:
        text3d(title, w * 0.17, mat("rojo", 0.6), g, (0, -h * 0.38, 0.011), 0.004, flat=True)
    for k in range(lines):
        box((w * (0.78 if k % 4 != 3 else 0.5), 0.016, 0.003), (0, -h * 0.24 + k * h * 0.075, 0.0105), mat("#6b7280", 0.9), g, bevel=0)
    return g


def fortune(parent=None, r=0.9, n=21, step=5, at=(0, 0, 0)):
    """ruleta vertical numerada 0, 5, 10... 100. Devuelve (grupo, disco, fn(numero) -> angulo que lo deja bajo la flecha)."""
    g = empty("ruleta", parent, at); d = empty("disco", g); cs = [mat(c, 0.35, 0.05, coat=0.4) for c in ("#e5383b", "#f3efe4", "#2f7de1")]
    for k in range(n):
        a = TAU * k / n; q = empty("gajo", d, (0, 0, 0), (0, -a, 0)); h = math.pi / n
        pts = [(0, 0)] + [(r * math.sin(-h + 2 * h * j / 6), r * math.cos(-h + 2 * h * j / 6)) for j in range(7)]; V = [(x, 0.03, z) for x, z in pts] + [(x, -0.03, z) for x, z in pts]; m = len(pts)
        mesh("gajo", V, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], cs[k % 3], q)
        text3d(str(k * step), 0.115 * r / 0.9, mat("negro" if k % 3 == 1 else "blanco", 0.5), q, (0, 0.034, r * 0.84), 0.01); ball(0.020, (r * math.sin(h) * 0.97, 0.045, r * math.cos(h) * 0.97), mat("laton", 0.25, 0.9), q, low=True, n=3)
    lathe([(r * 0.985, -0.05), (r * 1.06, -0.05), (r * 1.08, 0), (r * 1.06, 0.05), (r * 0.985, 0.05)], mat("laton", 0.28, 0.85), d, 90); cyl(r * 0.16, 0.12, (0, 0, 0), mat("laton", 0.28, 0.85), d, "y", 48, 0.02)
    w = mat("madera", 0.45, coat=0.3)
    for s in (-1, 1):
        tube([(s * 0.10, -0.09, 0), (s * 0.55 * r, -0.12, -r * 1.42)], 0.045, w, g, smooth_path=False)
    box((1.5 * r, 0.5, 0.08), (0, -0.08, -r * 1.45), w, g, bevel=0.02); box((0.10, 0.06, 0.28), (0, -0.09, r * 1.10), w, g, bevel=0.01); mesh("flecha", [(-0.085, 0.10, r * 1.22), (0.085, 0.10, r * 1.22), (0, 0.10, r * 0.99), (-0.085, 0.02, r * 1.22), (0.085, 0.02, r * 1.22), (0, 0.02, r * 0.99)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], mat("amarillo", 0.4, emit=0.3), g)
    return g, d, lambda v: TAU * (v / step) / n


def anchor(parent=None, s=1.0, at=(0, 0, 0), c="hierro"):
    g = empty("ancla", parent, at); g.scale = (s,) * 3; m = mat(c, 0.42, 0.65); cyl(0.055, 1.05, (0, 0, 0), m, g, "z", 24, 0.01); tube([(0.12 * math.cos(TAU * k / 16), 0, 0.64 + 0.12 * math.sin(TAU * k / 16)) for k in range(16)], 0.030, m, g, closed=True); tube([(-0.36, 0, 0.40), (0.36, 0, 0.40)], 0.035, m, g, smooth_path=False)
    for x in (-0.36, 0.36):
        ball(0.055, (x, 0, 0.40), m, g)
    tube([(0.56 * math.cos(math.radians(200 + 140 * k / 12)), 0, 0.02 + 0.56 * math.sin(math.radians(200 + 140 * k / 12))) for k in range(13)], 0.055, m, g)
    for q in (-1, 1):
        a = math.radians(-20 if q > 0 else 200); x, z = 0.56 * math.cos(a), 0.02 + 0.56 * math.sin(a); mesh("una", [(x - q * 0.17, 0.09, z + 0.02), (x - q * 0.17, -0.09, z + 0.02), (x + q * 0.10, 0.0, z - 0.06), (x + q * 0.03, 0, z + 0.24), (x - q * 0.10, 0.0, z - 0.06)], [(0, 1, 3), (0, 3, 2), (1, 2, 3), (0, 2, 4), (1, 4, 2), (0, 4, 1)], m, g, bevel=0.008)
    return g


class Links:
    """cadena de eslabones entre dos puntos; si esta floja cuelga. pose(a, b, largo)."""

    def __init__(self, n=14, r=0.05, c="acero", parent=None):
        self.it = []; self.r = r
        for k in range(n):
            q = empty("eslabon", parent); q.rotation_mode = "QUATERNION"; e = empty("e", q, rot=(math.pi / 2 * (k % 2), 0, 0)); R = r * 0.62; L = r * 0.75
            tube([(L + R * math.cos(math.radians(-90 + 30 * i)), 0, R * math.sin(math.radians(-90 + 30 * i))) for i in range(7)] + [(-L + R * math.cos(math.radians(90 + 30 * i)), 0, R * math.sin(math.radians(90 + 30 * i))) for i in range(7)], r * 0.24, steel(c), e, closed=True, smooth_path=False, n=3); self.it.append(q)

    def pose(self, a, b, largo):
        a, b = Vector(a), Vector(b); n = len(self.it); d = (b - a).length; sag = math.sqrt(max(0.0, largo ** 2 - d ** 2)) * 0.45; f = lambda u: a.lerp(b, u) - Vector((0, 0, 4 * sag * u * (1 - u)))
        for k, q in enumerate(self.it):
            p0, p1 = f(k / n), f((k + 1) / n); q.location = (p0 + p1) / 2; v = p1 - p0; q.rotation_quaternion = v.to_track_quat("X", "Z"); q.scale = (v.length / (self.r * 1.95),) + (1, 1)


def headphones(parent=None, c="naranja", at=(0, 0, 0), s=1.0):
    g = empty("audifonos", parent, at); g.scale = (s,) * 3; C, D = mat(c, 0.35, 0.05, coat=0.5), mat("negro", 0.75); R = 0.46
    P = [(R * math.cos(math.radians(a)), 0, 0.12 + R * 1.06 * math.sin(math.radians(a))) for a in range(-4, 185, 8)]; tube(P, 0.040, C, g); tube([(x * 0.93, 0, z * 0.96 - 0.005) for x, _, z in P[5:-5]], 0.052, D, g)
    for q in (-1, 1):
        e = empty("copa", g, (q * R, 0, -0.02), (0, 0, 0)); cyl(0.215, 0.11, (q * 0.045, 0, 0), C, e, "x", 48, 0.03); cyl(0.13, 0.015, (q * 0.105, 0, 0), steel(), e, "x", 40, 0.004); lathe([(0.12, -0.05), (0.19, -0.05), (0.215, 0), (0.19, 0.05), (0.12, 0.05)], D, e, 48, at=(-q * 0.055, 0, 0), rot=(0, 0, math.pi / 2)); tube([(0, 0, 0.16), (0, 0, 0.27)], 0.028, steel(), e)
    return g


def tag(parent=None, text="", c="crema", at=(0, 0, 0), s=1.0, tc="#20242d"):
    """etiqueta de precio con ojal."""
    g = empty("etiqueta", parent, at); g.scale = (s,) * 3; plate([[(-0.50, -0.20), (0.38, -0.20), (0.52, -0.08), (0.52, 0.08), (0.38, 0.20), (-0.50, 0.20)], circle(0.035, 16, 0.42, 0)], 0.03, mat(c, 0.6), g, 0.003); t = text3d(text, 0.23, mat(tc, 0.5), g, (-0.06, 0.018, 0), 0.008); return g, t


def bag(parent=None, c="rojo", at=(0, 0, 0), s=1.0, sym="%"):
    g = empty("bolsa", parent, at); g.scale = (s,) * 3; m = mat(c, 0.55); V = [(x * k, y * k * 0.55, z) for z, k in ((0, 0.40), (0.95, 0.46)) for x, y in ((-1, -0.7), (1, -0.7), (1, 0.7), (-1, 0.7))]
    mesh("bolsa", V, [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, g); box((0.84, 0.30, 0.01), (0, 0, 0.90), mat("negro", 0.9), g, bevel=0)
    for y in (-0.175, 0.175):
        tube([(-0.18, y, 0.93), (-0.14, y, 1.14), (0, y, 1.21), (0.14, y, 1.14), (0.18, y, 0.93)], 0.014, mat("crema", 0.6), g)
    text3d(sym, 0.42, mat("blanco", 0.5), g, (0, 0.176, 0.48), 0.012, rot=(math.pi / 2 - 0.02, 0, math.pi)); return g


def ruler(parent=None, at=(0, 0, 0), L=2.0, c="crema"):
    """regla 0-100 horizontal: el 0 a la izquierda de la pantalla. Devuelve (grupo, x(valor))."""
    g = empty("regla", parent, at); X = lambda v: L / 2 - L * v / 100; box((L + 0.16, 0.08, 0.20), (0, 0, 0), mat(c, 0.5), g, bevel=0.015); d = mat("#20242d", 0.6)
    for v in range(0, 101, 5):
        h = 0.09 if v % 10 == 0 else 0.05; box((0.010, 0.012, h), (X(v), 0.041, 0.095 - h / 2), d, g, bevel=0)
        if v % 20 == 0:
            text3d(str(v), 0.075, d, g, (X(v), 0.043, -0.045), 0.004)
    return g, X
