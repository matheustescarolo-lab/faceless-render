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
        p = (t * 0.42) % 1; car.location.x = -0.18 + 0.36 * (p / 0.84 if p < 0.84 else 1 - smooth((p - 0.84) / 0.16))      # avanza y regresa en 0.4 s (sin salto)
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


def drums(parent, vals, r=0.19, w=0.26, gap=0.29, at=(0, 0, 0)):
    """contador mecanico: devuelve fn(numero) (gira los tambores de verdad, con acarreo)."""
    g = empty("contador", parent, at); D = []; n = vals; W2 = n * gap
    box((W2 + 0.25, 0.40, r * 2.4), (0, -0.07, 0), mat("rojo", 0.35, 0.1, coat=0.4), g, bevel=0.05); box((W2 + 0.07, 0.02, r * 1.7), (0, 0.135, 0), mat("negro", 0.5), g, bevel=0.01)
    for i in range(n):
        q = empty("tambor", g, (W2 / 2 - gap / 2 - gap * i, 0.190 - r, 0)); cyl(r, w, (0, 0, 0), mat("#f5f2ea", 0.5), q, "x", 40, 0.006)
        for k in range(10):
            e = empty("n", q, (0, 0, 0), (TAU * k / 10, 0, 0)); text3d(k, r * 0.9, mat("#20242d", 0.5), e, (0, r + 0.001, 0), 0.006)
        D.append(q)

    def f(v):
        for i, q in enumerate(D):
            p = 10 ** (n - 1 - i); x = v / p; b = math.floor(x); low = v / (p / 10) % 10 if p > 1 else (v % 1) * 10 + 9
            fr = cl(low - 9) if p > 1 else v % 1
            q.rotation_euler = (-TAU * ((b % 10) + fr) / 10, 0, 0)
    f.g = g
    return f


def button(parent=None, text="VENDER", c="rojo", at=(0, 0, 0), s=1.0):
    """boton de emergencia con placa. Devuelve (grupo, fn(presion 0..1))."""
    g = empty("boton", parent, at); g.scale = (s,) * 3; box((1.10, 0.90, 0.34), (0, 0, 0.17), mat("#2a2f3a", 0.4, 0.3), g, bevel=0.05); cyl(0.40, 0.06, (0, 0, 0.36), mat("amarillo", 0.45), g, "z", 64, 0.015); cyl(0.30, 0.10, (0, 0, 0.42), steel(), g, "z", 48, 0.01); b = empty("hongo", g, (0, 0, 0.46))
    cyl(0.20, 0.16, (0, 0, 0.0), mat(c, 0.35), b, "z", 40); lathe([(0.0, 0.05), (0.33, 0.05), (0.37, 0.10), (0.35, 0.18), (0.22, 0.25), (0.0, 0.27)], mat(c, 0.25, 0.05, coat=0.7), b, 64, rot=(math.pi / 2, 0, 0), closed=False)
    box((0.94, 0.02, 0.22), (0, 0.455, 0.17), mat("crema", 0.6), g, bevel=0.01); text3d(text, 0.15, mat(c if c != "amarillo" else "negro", 0.5), g, (0, 0.468, 0.165), 0.008)
    return g, lambda k: setattr(b, "location", (0, 0, 0.46 - 0.075 * cl(k)))


def hand(parent=None, at=(0, 0, 0), s=1.0, sleeve="#24406e", skin="piel"):
    """mano con el indice hacia abajo; la yema esta en el origen."""
    g = empty("mano", parent, at); g.scale = (s,) * 3; m = mat(skin, 0.55); tube([(0, 0, 0.055), (0, 0, 0.20), (0.0, -0.02, 0.36), (0.0, -0.05, 0.46)], 0.055, m, g); ball(0.055, (0, 0, 0.055), m, g); ball(0.20, (-0.12, -0.08, 0.58), m, g, (1.05, 0.62, 0.95))
    for k, (x, r) in enumerate(((-0.115, 0.058), (-0.22, 0.054), (-0.31, 0.047))):
        tube([(x, -0.05, 0.50), (x, 0.05, 0.40), (x, 0.06, 0.48), (x, 0.0, 0.54)], r, m, g)
    tube([(0.05, 0.02, 0.58), (0.03, 0.10, 0.47), (-0.07, 0.13, 0.42)], 0.056, m, g); ball(0.056, (-0.07, 0.13, 0.42), m, g); tube([(-0.12, -0.10, 0.66), (-0.13, -0.16, 0.92)], 0.125, m, g, smooth_path=False)
    q = empty("manga", g, (-0.13, -0.17, 0.92), (0.23, 0, 0)); cyl(0.155, 0.10, (0, 0, 0), mat("blanco", 0.7), q, "z", 40, 0.02); cyl(0.18, 1.4, (0, 0, 0.74), mat(sleeve, 0.8), q, "z", 40, 0.02)
    return g


def rail(P, depth=0.42, c="#3a6ea5", parent=None, z0=0.0, top="crema"):
    """montaña/tobogan macizo bajo la curva P [(x, z)...] con via encima. Devuelve fn(k) -> (x, z, pendiente) por fraccion de x."""
    from world import slab
    slab(list(P) + [(P[-1][0], z0), (P[0][0], z0)], depth, mat(c, 0.6), parent)
    for y in (-0.10, 0.10):
        tube([(x, y, z + 0.018) for x, z in P], 0.013, steel(), parent, smooth_path=False, n=3)
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    n = int(L[-1] / 0.085)

    def at(k):
        s = cl(k) * L[-1]; i = min(len(P) - 2, max(0, next((j for j in range(len(L) - 1) if L[j + 1] >= s), len(P) - 2))); q = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); a, b = P[i], P[i + 1]
        return a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, math.atan((b[1] - a[1]) / (b[0] - a[0] or 1e-9))
    for j in range(n + 1):
        x, z, a = at(j / n); box((0.030, 0.30, 0.014), (x, 0, z + 0.006), mat("madera", 0.6), parent, rot=(0, -a, 0), bevel=0)
    at.L = L[-1]
    return at


def cart(parent=None, s=1.0, c="naranja", sym="$"):
    """vagoneta con ruedas (radio 0.045) cargada de monedas; origen en la via."""
    g = empty("vagon", parent); q = empty("caja", g); q.scale = (s,) * 3; V = [(x * k, y * k, z) for z, k in ((0.07, 0.80), (0.30, 1.0)) for x, y in ((-0.19, -0.14), (0.19, -0.14), (0.19, 0.14), (-0.19, 0.14))]
    mesh("caja", V, [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], mat(c, 0.35, 0.1, coat=0.5), q, bevel=0.015); W = []
    for x in (-0.11, 0.11):
        for y in (-0.10, 0.10):
            e = empty("rueda", q, (x, y, 0.045)); cyl(0.045, 0.03, (0, 0, 0), steel("hierro"), e, "y", 24, 0.005); box((0.07, 0.034, 0.012), (0, 0, 0), mat("laton", 0.3, 0.8), e, bevel=0); W.append(e)
    text3d(sym, 0.17, mat("blanco", 0.5), q, (0, 0.128, 0.19), 0.01, rot=(math.pi / 2 - 0.12, 0, math.pi))
    for k in range(9):
        o = coin(0.075, 0.018, q, (0.10 * math.cos(k * 2.4) * (k > 0), 0.065 * math.sin(k * 2.4) * (k > 0), 0.315 + 0.012 * (k % 4)), None); o.rotation_euler = (0.4 * math.sin(k), 0.4 * math.cos(k * 1.7), 0)

    def put(at, k, d0=0.0):
        x, z, a = at(k); g.location = (x, 0, z + 0.03); g.rotation_euler = (0, -a, 0)
        for e in W:
            e.rotation_euler = (0, -at.L * k / (0.045 * s) * (1 if at(1)[0] < at(0)[0] else -1), 0)
    return g, put


def safe(parent=None, s=1.0, at=(0, 0, 0), c="#4a5568"):
    """caja fuerte hueca con puerta que gira en su bisagra. Devuelve (grupo, fn(abertura 0..1, giro del volante))."""
    g = empty("caja_fuerte", parent, at); g.scale = (s,) * 3; m = mat(c, 0.4, 0.45); d = mat("#20252f", 0.7); th = 0.10; W2, H, D = 0.62, 1.24, 0.95
    for a, b in (((2 * W2, D, th), (0, 0, th / 2)), ((2 * W2, D, th), (0, 0, H - th / 2)), ((th, D, H), (W2 - th / 2, 0, H / 2)), ((th, D, H), (-W2 + th / 2, 0, H / 2)), ((2 * W2, th, H), (0, -D / 2 + th / 2, H / 2))):
        box(a, b, m, g, bevel=0.02)
    box((2 * W2 - 0.22, 0.02, H - 0.22), (0, -D / 2 + th + 0.01, H / 2), d, g, bevel=0)
    for x in (-0.45, 0.45):
        for y in (-0.3, 0.3):
            cyl(0.06, 0.08, (x, y, -0.04), mat("negro", 0.5), g, "z", 24)
    h = empty("bisagra", g, (W2 - 0.02, D / 2, H / 2)); box((2 * W2 - 0.04, 0.12, H - 0.04), (-W2 + 0.02, 0.06, 0), m, h, bevel=0.025); box((2 * W2 - 0.26, 0.03, H - 0.26), (-W2 + 0.02, 0.125, 0), mat("#5b687d", 0.4, 0.45), h, bevel=0.01); v = empty("volante", h, (-W2 - 0.02, 0.20, 0.0)); lathe([(0.19, -0.022), (0.235, -0.022), (0.235, 0.022), (0.19, 0.022)], steel(), v, 56); cyl(0.055, 0.14, (0, -0.04, 0), steel(), v, "y", 32, 0.01)
    for k in range(5):
        a = TAU * k / 5; tube([(0, 0, 0), (0.21 * math.sin(a), 0, 0.21 * math.cos(a))], 0.016, steel(), v, smooth_path=False)
    for z in (-0.4, 0.4):
        cyl(0.045, 0.20, (0.03, 0.05, z), steel("hierro"), h, "z", 24, 0.01)
    return g, lambda k, w=0.0: (setattr(h, "rotation_euler", (0, 0, -1.95 * k)), setattr(v, "rotation_euler", (0, w, 0)))


def worker(parent=None, at=(0, 0, 0), s=1.0, c="azul", hat="amarillo"):
    g = empty("persona", parent, at); g.scale = (s,) * 3; lathe([(0.0, 0), (0.115, 0), (0.12, 0.03), (0.085, 0.20), (0.055, 0.27), (0.0, 0.28)], mat(c, 0.5), g, 24, rot=(math.pi / 2, 0, 0), closed=False); ball(0.075, (0, 0, 0.335), mat("piel", 0.6), g, low=True, n=3); lathe([(0.0, 0.425), (0.05, 0.415), (0.080, 0.36), (0.105, 0.352), (0.105, 0.345), (0.0, 0.345)], mat(hat, 0.4), g, 24, rot=(math.pi / 2, 0, 0), closed=False)
    return g


def target(parent=None, r=0.45, at=(0, 0, 0)):
    g = empty("diana", parent, at)
    for k, (q, c) in enumerate(((1.0, "blanco"), (0.8, "rojo"), (0.6, "blanco"), (0.4, "rojo"), (0.18, "amarillo"))):
        cyl(r * q, 0.06 + 0.012 * k, (0, 0, 0), mat(c, 0.6), g, "y", 64, 0.004)
    return g


def dart(parent=None, s=1.0, c="azul"):
    """dardo que apunta a -Y; la punta esta en el origen."""
    g = empty("dardo", parent); q = empty("d", g); q.scale = (s,) * 3; cyl(0.001, 0.10, (0, 0.05, 0), steel(), q, "y", 12, r2=0.010); cyl(0.022, 0.20, (0, 0.20, 0), mat("laton", 0.3, 0.8), q, "y", 24, 0.006); cyl(0.012, 0.20, (0, 0.38, 0), mat("negro", 0.5), q, "y", 16)
    for k in range(4):
        e = empty("a", q, (0, 0, 0), (0, math.pi / 4 + k * math.pi / 2, 0)); mesh("pluma", [(-0.002, 0.38, 0), (-0.002, 0.44, 0.075), (-0.002, 0.52, 0.075), (-0.002, 0.49, 0), (0.002, 0.38, 0), (0.002, 0.44, 0.075), (0.002, 0.52, 0.075), (0.002, 0.49, 0)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], mat(c, 0.5), e)
    return g


def pile(n, parent=None, at=(0, 0, 0), r=0.25, h=0.045):
    """torre de n monedas (n puede tener decimales: la ultima sale mas delgada, a escala)."""
    L = []; k = 0; z = 0.0
    while n > 1e-6:
        f = min(1.0, n); o = coin(r, h, parent, (at[0] + 0.010 * math.sin(k * 2.1), at[1] + 0.010 * math.cos(k * 1.3), at[2] + z + h * f / 2), "$" if f == 1 and n <= 1.0001 else None); o.scale = (1, 1, f); L.append((o, o.location.copy(), f)); z += h * f; n -= f; k += 1
    return L


def carton(parent=None, at=(0, 0, 0), s=0.24, c="#c99a62", rz=0.0):
    g = empty("caja", parent, at, (0, 0, rz)); box((s, s, s), (0, 0, s / 2), mat(c, 0.75), g, bevel=s * 0.03); box((s * 0.20, s * 1.006, s * 1.006), (0, 0, s / 2), mat("#e6c48f", 0.5), g, bevel=0); return g


def pack(parent=None, at=(0, 0, 0), s=1.0, c="#3fa7a0", text="PAÑALES", rz=0.0):
    """paquete de pañales generico (sin marca)."""
    g = empty("paquete", parent, at, (0, 0, rz)); g.scale = (s,) * 3; box((0.44, 0.24, 0.34), (0, 0, 0.17), mat(c, 0.35, coat=0.4), g, bevel=0.05); tube([(-0.09, 0, 0.33), (-0.06, 0, 0.42), (0.06, 0, 0.42), (0.09, 0, 0.33)], 0.013, mat("blanco", 0.5), g); box((0.38, 0.01, 0.10), (0, 0.118, 0.10), mat("blanco", 0.6), g, bevel=0.004)
    if text:
        text3d(text, 0.066, mat("#20242d", 0.5), g, (0, 0.124, 0.10), 0.004)
    cyl(0.062, 0.012, (0, 0.118, 0.235), mat("piel", 0.6), g, "y", 32); [ball(0.009, (x, 0.128, 0.245), mat("negro", 0.4), g, low=True) for x in (-0.022, 0.022)]; tube([(-0.024, 0.126, 0.222), (0, 0.126, 0.212), (0.024, 0.126, 0.222)], 0.004, mat("rojo", 0.5), g)
    return g


def shelf(parent=None, w=1.7, h=1.7, n=3, at=(0, 0, 0)):
    """anaquel de tienda. Devuelve (grupo, [z de cada repisa])."""
    g = empty("anaquel", parent, at); m = mat("blanco", 0.45, 0.1); box((w, 0.04, h), (0, -0.26, h / 2), mat("#cdd3dc", 0.6), g, bevel=0.005); Z = [0.10 + (h - 0.10) * k / n for k in range(n)]
    for x in (-w / 2, w / 2):
        box((0.05, 0.56, h + 0.06), (x, 0, h / 2), m, g, bevel=0.01)
    for z in Z + [h]:
        box((w, 0.56, 0.035), (0, 0, z - 0.018), m, g, bevel=0.006); box((w, 0.012, 0.055), (0, 0.285, z - 0.02), mat("rojo", 0.5), g, bevel=0)
    return g, Z


def truck(parent=None, at=(0, 0, 0), s=1.0, c="azul"):
    """camion abierto que avanza hacia -X (derecha de la pantalla). Devuelve (grupo, fn(distancia))."""
    g = empty("camion", parent, at); g.scale = (s,) * 3; m = mat(c, 0.35, 0.1, coat=0.6); d = mat("#20242d", 0.5, 0.2); box((1.95, 0.44, 0.07), (0, 0, 0.24), d, g, bevel=0.01)
    plate([[(-0.98, 0.20), (-0.98, 0.52), (-0.88, 0.80), (-0.52, 0.82), (-0.50, 0.20)]], 0.56, m, g, 0.03); mesh("parabrisas", [(-0.985, -0.23, 0.54), (-0.985, 0.23, 0.54), (-0.905, 0.23, 0.76), (-0.905, -0.23, 0.76)], [(0, 1, 2, 3)], mat("#bfe3f5", 0.1, 0.2, coat=1.0), g); [box((0.24, 0.012, 0.20), (-0.72, y, 0.63), mat("#bfe3f5", 0.1, 0.2, coat=1.0), g, bevel=0.01) for y in (-0.282, 0.282)]; [box((0.02, 0.10, 0.06), (-0.985, y, 0.33), mat("#fff3c4", 0.3, emit=2.0), g, bevel=0.005) for y in (-0.19, 0.19)]
    box((1.42, 0.60, 0.05), (0.26, 0, 0.30), mat("madera", 0.6), g, bevel=0.01); [box((1.42, 0.03, 0.16), (0.26, y, 0.38), mat("madera", 0.6), g, bevel=0.006) for y in (-0.30,)]; [box((0.03, 0.60, 0.16), (x, 0, 0.38), mat("madera", 0.6), g, bevel=0.006) for x in (-0.44, 0.96)]; W = []
    for x in (-0.72, 0.45, 0.74):
        for y in (-0.25, 0.25):
            e = empty("rueda", g, (x, y, 0.145)); cyl(0.145, 0.11, (0, 0, 0), mat("goma", 0.8), e, "y", 36, 0.02); cyl(0.075, 0.118, (0, 0, 0), steel(), e, "y", 24, 0.006); [box((0.018, 0.122, 0.11), (0, 0, 0), mat("hierro", 0.4, 0.7), e, rot=(0, a, 0), bevel=0) for a in (0, math.pi / 2)]; W.append(e)
    return g, lambda x: [setattr(e, "rotation_euler", (0, x / (0.145 * s), 0)) for e in W]


def factory(parent=None, at=(0, 0, 0), s=1.0, c="#b5543f"):
    """fabrica de techo dentado con dos chimeneas. Devuelve (grupo, [bocas de chimenea])."""
    g = empty("fabrica", parent, at); g.scale = (s,) * 3; P = [(0.80, 0), (0.80, 0.55)]
    for k in range(3):
        P += [(0.80 - 0.42 * k - 0.02, 0.80), (0.80 - 0.42 * (k + 1), 0.55)]
    P += [(-0.80, 0.55), (-0.80, 0)]
    from world import slab
    slab(P, 0.80, mat(c, 0.7), g); lit = mat("#ffd98a", 0.3, emit=1.6)
    for k in range(4):
        box((0.22, 0.02, 0.15), (0.58 - 0.38 * k, 0.402, 0.36), lit, g, bevel=0.004)
    box((0.42, 0.02, 0.24), (0.0, 0.402, 0.12), mat("#3a414e", 0.5), g, bevel=0.004); B = []
    for x in (-0.55, -0.72 + 0.42):
        cyl(0.085, 0.75, (x, -0.12, 0.90), mat("crema", 0.6), g, "z", 32, r2=0.065); cyl(0.074, 0.07, (x, -0.12, 1.18), mat("rojo", 0.5), g, "z", 32); B.append((x, -0.12, 1.30))
    return g, B


class Smoke:
    def __init__(self, src, parent=None, n=9, r=0.07, c="#d9dde3"):
        self.src, self.o = src, [ball(r, (0, 0, 0), mat(c, 0.95), parent, low=True, n=2) for _ in range(n)]

    def __call__(self, t, rate=0.35, alto=0.9):
        for k, o in enumerate(self.o):
            u = (t * rate + k / len(self.o)) % 1; x, y, z = self.src; o.location = (x + 0.10 * math.sin(k * 2.3 + t) * u - 0.25 * u * u, y, z + alto * u); grow(o, (0.45 + 1.9 * u) * (1 if u < 0.75 else (1 - u) / 0.25))


def gear(n, mod=0.05, th=0.12, m=None, parent=None, at=(0, 0, 0), holes=5):
    """engrane recto en el plano XZ, eje Y. Radio primitivo = mod*n/2; con el angulo 0 hay un diente en +X."""
    R = mod * n / 2; P = []
    for k in range(n):
        a = TAU * k / n; h = TAU / n
        for u, r in ((-0.27, R - 1.2 * mod), (-0.25, R - 0.4 * mod), (-0.20, R + 0.35 * mod), (-0.11, R + 0.95 * mod), (0.11, R + 0.95 * mod), (0.20, R + 0.35 * mod), (0.25, R - 0.4 * mod), (0.27, R - 1.2 * mod)):
            P.append((r * math.cos(a + u * h), r * math.sin(a + u * h)))
    L = [P, circle(R * 0.12, 24)] + ([circle(R * 0.17, 24, R * 0.55 * math.cos(TAU * k / holes), R * 0.55 * math.sin(TAU * k / holes)) for k in range(holes)] if holes else [])
    g = empty("engrane", parent, at); plate(L, th, m or steel(), g, mod * 0.06); cyl(R * 0.20, th * 1.35, (0, 0, 0), mat("laton", 0.3, 0.85), g, "y", 32, 0.006); g["R"] = R; return g


def magnifier(parent=None, r=0.36, at=(0, 0, 0)):
    g = empty("lupa", parent, at); lathe([(r, -0.035), (r * 1.13, -0.035), (r * 1.15, 0), (r * 1.13, 0.035), (r, 0.035)], mat("laton", 0.25, 0.9), g, 72); cyl(r, 0.012, (0, 0, 0), mat("#dff2ff", 0.02, alpha=0.16, coat=1.0), g, "y", 64); a = math.radians(-50); u = Vector((-math.cos(a), 0, math.sin(a))); tube([tuple(u * r * 1.12), tuple(u * r * 1.45)], 0.032, mat("laton", 0.25, 0.9), g, smooth_path=False); tube([tuple(u * r * 1.42), tuple(u * r * 2.4)], 0.052, mat("madera", 0.4, coat=0.5), g, smooth_path=False); return g


def megaphone(parent=None, at=(0, 0, 0), s=1.0, c="rojo"):
    """megafono que apunta a +X (izquierda de la pantalla es +X); boca grande en x=+0.45."""
    g = empty("megafono", parent, at); g.scale = (s,) * 3; k = (0, 0, -math.pi / 2); lathe([(0.075, -0.42), (0.10, -0.30), (0.14, -0.05), (0.22, 0.20), (0.36, 0.42), (0.385, 0.45), (0.36, 0.45), (0.20, 0.20), (0.12, -0.05), (0.06, -0.40)], mat(c, 0.35, coat=0.6), g, 64, rot=k); lathe([(0.355, 0.40), (0.395, 0.40), (0.405, 0.45), (0.355, 0.46)], mat("blanco", 0.4), g, 64, rot=k); cyl(0.085, 0.10, (-0.45, 0, 0), mat("negro", 0.5), g, "x", 32, 0.01); tube([(-0.12, 0, -0.10), (-0.14, 0, -0.42)], 0.045, mat("negro", 0.5), g, smooth_path=False); return g


def hexes(parent=None, nx=9, ny=9, r=0.16, z=0.0, m=None, at=(0, 0, 0), ridge=0.016, seed=3):
    """costra de sal: poligonos con borde levantado, irregulares pero que encajan (vertices compartidos)."""
    import random
    m = m or mat("#f4f6f8", 0.75); g = empty("sal", parent, at); J = {}

    def j(x, y):
        k = (round(x * 1000), round(y * 1000))
        if k not in J:
            q = random.Random(k[0] * 7919 + k[1] * 104729 + seed); J[k] = (x + q.uniform(-0.16, 0.16) * r, y + q.uniform(-0.16, 0.16) * r)
        return J[k]
    V, F, L = [], [], set()
    for a in range(-nx, nx + 1):
        for b in range(-ny, ny + 1):
            cx, cy = r * math.sqrt(3) * (a + 0.5 * (b % 2)), 1.5 * r * b
            if abs(cx) > nx * r * 1.75 or abs(cy) > ny * r * 1.5:
                continue
            P = [j(cx + r * math.cos(math.pi / 6 + TAU * k / 6), cy + r * math.sin(math.pi / 6 + TAU * k / 6)) for k in range(6)]; n = len(V); V += [(x, y, z) for x, y in P]; F.append(tuple(range(n, n + 6)))
            for k in range(6):
                L.add(tuple(sorted((P[k], P[(k + 1) % 6]))))
    mesh("costra", V, F, m, g)
    VV, FF = [], []; w = ridge * 0.9
    for (x0, y0), (x1, y1) in L:
        d = math.hypot(x1 - x0, y1 - y0) or 1; nx_, ny_ = -(y1 - y0) / d * w, (x1 - x0) / d * w; n = len(VV)
        VV += [(x0 + nx_, y0 + ny_, z), (x0 - nx_, y0 - ny_, z), (x1 - nx_, y1 - ny_, z), (x1 + nx_, y1 + ny_, z), (x0, y0, z + ridge), (x1, y1, z + ridge)]; FF += [(n, n + 3, n + 5, n + 4), (n + 1, n + 4, n + 5, n + 2)]
    mesh("bordes", VV, FF, mat("#ffffff", 0.7), g); return g


def satellite(parent=None, s=1.0, at=(0, 0, 0)):
    """satelite con paneles; mira hacia -Z (hacia la Tierra)."""
    g = empty("satelite", parent, at); g.scale = (s,) * 3; box((0.34, 0.34, 0.42), (0, 0, 0), mat("#d9a441", 0.3, 0.75), g, bevel=0.02); box((0.36, 0.36, 0.06), (0, 0, 0.10), mat("#e9edf2", 0.5), g, bevel=0.01); cyl(0.10, 0.12, (0, 0, -0.26), mat("negro", 0.4, 0.3), g, "z", 40, 0.01); cyl(0.075, 0.02, (0, 0, -0.325), mat("#39d98a", 0.2, emit=1.5), g, "z", 40)
    for q in (-1, 1):
        tube([(q * 0.17, 0, 0), (q * 0.30, 0, 0)], 0.018, steel(), g, smooth_path=False); box((0.74, 0.02, 0.36), (q * 0.67, 0, 0), mat("#eef1f5", 0.4, 0.3), g, bevel=0.004)
        for a in range(5):
            for b in range(2):
                box((0.128, 0.026, 0.155), (q * (0.375 + 0.147 * a), 0, -0.085 + 0.17 * b), mat("#1f4fa8", 0.2, 0.3, coat=1.0), g, bevel=0)
    tube([(0.06, 0, 0.20), (0.06, 0, 0.32)], 0.012, steel(), g, smooth_path=False); lathe([(0.0, 0.0), (0.06, 0.012), (0.12, 0.05), (0.115, 0.058), (0.055, 0.02), (0.0, 0.008)], mat("#eef1f5", 0.4), g, 40, at=(0.06, 0, 0.32), rot=(math.pi / 2, 0, 0), closed=False); return g


def jeep(parent=None, at=(0, 0, 0), s=1.0, c="rojo"):
    """camioneta 4x4 que mira a -X, con equipaje. Devuelve (grupo, fn(distancia))."""
    g = empty("jeep", parent, at); g.scale = (s,) * 3; m = mat(c, 0.3, 0.1, coat=0.7); k = mat("negro", 0.6); v = mat("#a9d4ea", 0.08, 0.3, coat=1.0)
    loft([(-0.86, 0.36, 0.30, 0.10, 6), (-0.82, 0.38, 0.34, 0.14, 6), (-0.40, 0.40, 0.355, 0.17, 6), (0.80, 0.41, 0.355, 0.18, 6), (0.86, 0.40, 0.33, 0.14, 6)], m, g, 24, 0); loft([(-0.40, 0.60, 0.31, 0.04, 6), (-0.18, 0.72, 0.29, 0.17, 6), (0.74, 0.72, 0.29, 0.18, 6), (0.82, 0.62, 0.30, 0.06, 6)], m, g, 24, 0)
    for y in (-0.296, 0.296):
        for x, w in ((-0.05, 0.24), (0.24, 0.28), (0.56, 0.26)):
            box((w, 0.012, 0.17), (x, y, 0.74), v, g, bevel=0.006)
        box((1.5, 0.03, 0.05), (0, y * 1.2, 0.27), k, g, bevel=0.01)
    mesh("parabrisas", [(-0.375, -0.24, 0.635), (-0.375, 0.24, 0.635), (-0.215, 0.24, 0.83), (-0.215, -0.24, 0.83)], [(0, 1, 2, 3)], v, g); [cyl(0.05, 0.03, (-0.86, y, 0.40), mat("#fff3c4", 0.2, emit=1.5), g, "x", 24) for y in (-0.21, 0.21)]; box((0.06, 0.70, 0.08), (-0.89, 0, 0.27), k, g, bevel=0.015)
    box((0.80, 0.56, 0.02), (0.26, 0, 0.92), k, g, bevel=0.004); [box((a, b, h), (x, y, 0.93 + h / 2), mat(q, 0.7), g, bevel=0.02) for a, b, h, x, y, q in ((0.30, 0.24, 0.14, 0.08, 0.12, "azul"), (0.24, 0.22, 0.18, 0.40, -0.10, "madera"), (0.32, 0.20, 0.11, 0.42, 0.15, "verde"), (0.22, 0.24, 0.12, 0.10, -0.14, "amarillo"))]; W = []
    for x in (-0.52, 0.52):
        for y in (-0.31, 0.31):
            e = empty("rueda", g, (x, y, 0.185)); cyl(0.185, 0.13, (0, 0, 0), mat("goma", 0.85), e, "y", 40, 0.025); cyl(0.10, 0.138, (0, 0, 0), steel(), e, "y", 28, 0.006); [box((0.022, 0.145, 0.15), (0, 0, 0), k, e, rot=(0, a, 0), bevel=0) for a in (0, math.pi / 3, -math.pi / 3)]; W.append(e)
    return g, lambda x: [setattr(e, "rotation_euler", (0, x / (0.185 * s), 0)) for e in W]


def cactus(parent=None, at=(0, 0, 0), h=0.6, seed=1):
    """cardon del altiplano con costillas y brazos."""
    import random
    r = random.Random(seed); g = empty("cactus", parent, at); m = mat("#4f8a4c", 0.75); e = mat("#e9dfae", 0.8)

    def tr(p, h, R):
        n = 10; V, F = [], []; Z = [0, 0.1, 0.5, 0.85, 0.96, 1.0]; K = [0.85, 1, 1, 0.92, 0.6, 0.12]
        for z, k in zip(Z, K):
            for a in range(2 * n):
                q = R * k * (1.0 if a % 2 else 0.80); V.append((p[0] + q * math.cos(math.pi * a / n), p[1] + q * math.sin(math.pi * a / n), p[2] + z * h))
        for i in range(5):
            for a in range(2 * n):
                b = (a + 1) % (2 * n); F.append((i * 2 * n + a, i * 2 * n + b, (i + 1) * 2 * n + b, (i + 1) * 2 * n + a))
        F.append(tuple(range(5 * 2 * n, 6 * 2 * n))); mesh("tronco", V, F, m, g)
        for z in range(1, 8):
            for a in range(0, 2 * n, 4):
                b = math.pi * (a + 1) / n; ball(R * 0.10, (p[0] + R * 1.0 * math.cos(b), p[1] + R * math.sin(b), p[2] + h * z / 9), e, g, low=True, n=1)
    R = h * 0.115; tr((0, 0, 0), h, R)
    for q in range(2):
        s = 1 if q else -1; z = h * r.uniform(0.32, 0.5); x = s * R * 2.5; tube([(s * R * 0.7, 0, z), (x * 0.8, 0, z + 0.02 * h), (x, 0, z + h * 0.10)], R * 0.62, m, g); tr((x, 0, z + h * 0.08), h * r.uniform(0.28, 0.42), R * 0.72)
    return g


def calculator(parent=None, at=(0, 0, 0), s=1.0, c="#2b3550"):
    """calculadora de pie, 1.24 de alto. Devuelve (grupo, teclas{texto: objeto}, pantalla(lista de textos) -> fn(indice visible))."""
    g = empty("calculadora", parent, at); g.scale = (s,) * 3; box((0.86, 0.14, 1.24), (0, 0, 0), mat(c, 0.4, 0.1, coat=0.4), g, bevel=0.05); box((0.72, 0.02, 0.26), (0, 0.068, 0.42), mat("#c6dcb4", 0.35, emit=0.25), g, bevel=0.01); K = {}
    for r, row in enumerate(("789÷", "456x", "123-", "0.=+")):
        for k, ch in enumerate(row):
            e = empty("tecla", g, (0.27 - 0.18 * k, 0.07, 0.14 - 0.185 * r)); box((0.145, 0.06, 0.145), (0, 0.02, 0), mat("naranja" if k == 3 or ch == "=" else "#eef0f4", 0.45), e, bevel=0.02); text3d({"x": "×"}.get(ch, ch), 0.10, mat("#20242d" if k != 3 and ch != "=" else "blanco", 0.5), e, (0, 0.053, 0), 0.006); K[ch] = e

    def screen(L):
        O = [text3d(x, 0.17 if len(x) < 8 else 0.12, mat("#1c2a1a", 0.6), g, (0, 0.082, 0.415), 0.004) for x in L]
        return lambda i: [setattr(o, "hide_render", k != i) for k, o in enumerate(O)]
    return g, K, screen


def snail(parent=None, s=1.0, shell="#b8743a"):
    """caracol que mira a -X, apoyado en z=0."""
    g = empty("caracol", parent); g.scale = (s,) * 3; m = mat("#d9b98a", 0.5, coat=0.4); loft([(0.42, 0.02, 0.03, 0.02), (0.30, 0.045, 0.09, 0.045), (0.05, 0.06, 0.12, 0.06), (-0.20, 0.07, 0.11, 0.07), (-0.34, 0.13, 0.085, 0.10), (-0.42, 0.25, 0.075, 0.09), (-0.47, 0.31, 0.05, 0.05)], m, g, 20, 1)
    for y in (-0.045, 0.045):
        tube([(-0.44, y, 0.32), (-0.50, y * 1.5, 0.46)], 0.012, m, g, smooth_path=False); ball(0.028, (-0.505, y * 1.5, 0.475), mat("negro", 0.2, coat=1.0), g, low=True, n=3)
    P = []
    for k in range(70):
        a = 0.23 * k; r = 0.225 * math.exp(-0.105 * a); P.append((0.05 + r * math.cos(a - 0.6), 0.0, 0.33 + r * math.sin(a - 0.6), r))
    for k, (x, y, z, r) in enumerate(P[::1]):
        ball(max(0.018, r * 0.50), (x, 0.0, z), mat(shell if k % 6 < 4 else "#8f5528", 0.35, coat=0.6), g, (1, 1.35, 1), low=True, n=2)
    ball(0.055, (0.05, 0, 0.33), mat("#8f5528", 0.35, coat=0.6), g, (1, 1.5, 1), low=True, n=3); return g


def rocket(parent=None, s=1.0, c="rojo"):
    """cohete vertical con base en z=0. Devuelve (grupo, llama)."""
    g = empty("cohete", parent); g.scale = (s,) * 3; R = (math.pi / 2, 0, 0); w = mat("blanco", 0.35, 0.1, coat=0.5); lathe([(0.0, 0.10), (0.13, 0.10), (0.17, 0.25), (0.185, 0.50), (0.165, 0.78), (0.0, 0.78)], w, g, 56, rot=R, closed=False); lathe([(0.166, 0.775), (0.13, 0.92), (0.07, 1.04), (0.0, 1.10)], mat(c, 0.35, coat=0.5), g, 56, rot=R, closed=False); lathe([(0.188, 0.40), (0.190, 0.40), (0.190, 0.45), (0.186, 0.45)], mat(c, 0.35), g, 56, rot=R); cyl(0.075, 0.03, (0, 0.175, 0.62), steel(), g, "y", 40, 0.006); cyl(0.055, 0.04, (0, 0.178, 0.62), mat("#8fd0ef", 0.08, 0.2, coat=1.0), g, "y", 40)
    cyl(0.09, 0.08, (0, 0, 0.07), steel("hierro"), g, "z", 40, 0.01, r2=0.12) if False else cyl(0.12, 0.08, (0, 0, 0.07), steel("hierro"), g, "z", 40, r2=0.09)
    for k in range(3):
        a = TAU * k / 3 + math.pi / 2 * 0 + 0.0; e = empty("aleta", g, (0, 0, 0), (0, 0, a)); plate([[(0.14, 0.34), (0.32, 0.12), (0.32, -0.02), (0.13, 0.12)]], 0.03, mat(c, 0.35, coat=0.5), e, 0.008)
    f = empty("llama", g, (0, 0, 0.03)); lathe([(0.0, -0.55), (0.05, -0.32), (0.085, -0.10), (0.07, 0.0), (0.0, 0.0)], mat("naranja", 0.4, emit=4.0), f, 32, rot=(math.pi / 2, 0, 0), closed=False); lathe([(0.0, -0.34), (0.03, -0.18), (0.05, -0.05), (0.0, 0.002)], mat("#fff0b0", 0.4, emit=8.0), f, 32, rot=(math.pi / 2, 0, 0), closed=False); return g, f


def money_tree(parent=None, at=(0, 0, 0), s=1.0, seed=2, n=26, pot=True):
    """arbol que da monedas; altura ~1.0 a escala 1."""
    import random
    r = random.Random(seed); g = empty("arbol", parent, at); g.scale = (s,) * 3; b = mat("#7a4e2c", 0.85); tube([(0, 0, 0), (0.02, 0, 0.20), (-0.015, 0, 0.42), (0, 0, 0.62)], 0.045, b, g)
    for a, z, l in ((0.3, 0.34, 0.24), (2.6, 0.40, 0.26), (4.4, 0.46, 0.20)):
        tube([(0, 0, z), (l * 0.6 * math.cos(a), l * 0.6 * math.sin(a), z + 0.10), (l * math.cos(a), l * math.sin(a), z + 0.22)], 0.022, b, g)
    B = [(0, 0, 0.78, 0.25), (0.22, 0.02, 0.66, 0.19), (-0.23, 0.03, 0.68, 0.20), (0.05, 0.15, 0.62, 0.17), (-0.05, -0.15, 0.66, 0.18), (0.12, 0, 0.92, 0.15), (-0.12, 0.02, 0.94, 0.14)]
    for k, (x, y, z, q) in enumerate(B):
        ball(q, (x, y, z), mat(("#4fa35a", "#3f8f4c", "#62b56a")[k % 3], 0.8), g, low=True, n=2)
    for k in range(n):
        x, y, z, q = B[k % len(B)]; a, e = r.uniform(0.15, math.pi - 0.15), r.uniform(-0.5, 0.9); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); o = coin(0.045, 0.012, g, Vector((x, y, z)) + d * q * 1.0, None); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    if pot:
        lathe([(0.0, -0.22), (0.13, -0.22), (0.18, -0.02), (0.20, -0.02), (0.20, 0.03), (0.165, 0.03), (0.16, 0.0), (0.0, 0.0)], mat("#c4673d", 0.6), g, 48, rot=(math.pi / 2, 0, 0), closed=False)
    return g


def basket(parent=None, at=(0, 0, 0), s=1.0, c="rojo"):
    g = empty("canasta", parent, at); g.scale = (s,) * 3; m = mat(c, 0.45); z = lambda k: 0.52 * k; X, Y = (lambda k: 0.50 + 0.10 * k), (lambda k: 0.30 + 0.07 * k); box((1.0, 0.60, 0.03), (0, 0, 0.015), m, g, bevel=0.01)
    for k in (0.0, 0.33, 0.66, 1.0):
        tube([(X(k), Y(k), z(k) + 0.02), (-X(k), Y(k), z(k) + 0.02), (-X(k), -Y(k), z(k) + 0.02), (X(k), -Y(k), z(k) + 0.02)], 0.016 if k < 1 else 0.028, m, g, closed=True, smooth_path=False)
    for i in range(11):
        u = -1 + 0.2 * i; [tube([(u * X(0), q * Y(0), 0.02), (u * X(1), q * Y(1), 0.54)], 0.011, m, g, smooth_path=False) for q in (-1, 1)]
    for i in range(7):
        u = -1 + i / 3; [tube([(q * X(0), u * Y(0), 0.02), (q * X(1), u * Y(1), 0.54)], 0.011, m, g, smooth_path=False) for q in (-1, 1)]
    tube([(0.60, 0, 0.54), (0.50, 0, 0.92), (0, 0, 1.02), (-0.50, 0, 0.92), (-0.60, 0, 0.54)], 0.022, steel(), g); return g


def groceries(parent=None):
    """8 productos distintos: lista de objetos ya parados en z=0."""
    L = []
    def E(): e = empty("producto", parent); L.append(e); return e
    e = E(); plate([[(-0.10, 0), (0.10, 0), (0.10, 0.30), (0.05, 0.40), (-0.05, 0.40), (-0.10, 0.30)]], 0.18, mat("#eef3f8", 0.5), e, 0.01); box((0.205, 0.185, 0.10), (0, 0, 0.16), mat("azul", 0.5), e, bevel=0.004)
    e = E(); cyl(0.095, 0.26, (0, 0, 0.13), mat("rojo", 0.35, 0.3), e, "z", 40, 0.008); cyl(0.097, 0.10, (0, 0, 0.13), mat("crema", 0.6), e, "z", 40)
    e = E(); loft([(-0.24, 0.10, 0.06, 0.08), (-0.18, 0.11, 0.10, 0.10), (0.18, 0.11, 0.10, 0.10), (0.24, 0.10, 0.06, 0.08)], mat("#c98a4b", 0.75), e, 20, 1); e.children[0].rotation_euler = (0, -1.2, 0); e.children[0].location = (0, 0, 0.12)
    e = E(); ball(0.105, (0, 0, 0.105), mat("#d6303a", 0.3, coat=0.7), e, (1, 1, 0.92)); tube([(0, 0, 0.19), (0.01, 0, 0.245)], 0.008, mat("#6b4226", 0.8), e, smooth_path=False)
    e = E(); lathe([(0, 0), (0.075, 0), (0.08, 0.02), (0.08, 0.25), (0.03, 0.34), (0.03, 0.40), (0, 0.40)], mat("#e8b52f", 0.12, coat=1.0), e, 40, rot=(math.pi / 2, 0, 0), closed=False); cyl(0.034, 0.05, (0, 0, 0.41), mat("verde", 0.5), e, "z", 24)
    e = E(); box((0.24, 0.12, 0.34), (0, 0, 0.17), mat("naranja", 0.55), e, bevel=0.008); cyl(0.07, 0.125, (0, 0, 0.19), mat("crema", 0.6), e, "y", 32)
    e = E(); ball(0.10, (0, 0, 0.10), mat("#ef8a22", 0.55), e); ball(0.10, (0.15, 0.03, 0.10), mat("#ef8a22", 0.55), e)
    e = E(); box((0.22, 0.16, 0.12), (0, 0, 0.06), mat("#f3d35a", 0.45), e, bevel=0.012); box((0.222, 0.162, 0.05), (0, 0, 0.06), mat("azul", 0.5), e, bevel=0)
    return L


def credit_card(parent=None, at=(0, 0, 0), s=1.0, c="#37308a"):
    """tarjeta inventada, sin banco ni numero real."""
    g = empty("tarjeta", parent, at); g.scale = (s,) * 3; k = 0.09; W2, H2 = 0.80, 0.505; P = [(cx + k * math.cos(a), cz + k * math.sin(a)) for cx, cz, a0 in ((W2 - k, H2 - k, 0), (-W2 + k, H2 - k, 90), (-W2 + k, -H2 + k, 180), (W2 - k, -H2 + k, 270)) for a in [math.radians(a0 + 15 * j) for j in range(7)]]
    plate([P], 0.035, mat(c, 0.25, 0.2, coat=0.8), g, 0.004); box((0.20, 0.012, 0.15), (0.52, 0.018, 0.08), mat("#e2ab3a", 0.25, 0.9), g, bevel=0.01); [box((0.20, 0.013, 0.006), (0.52, 0.0185, 0.08 + z), mat("#8a6417", 0.5), g, bevel=0) for z in (-0.035, 0.0, 0.035)]; text3d("CRÉDITO", 0.12, mat("blanco", 0.4), g, (-0.42, 0.021, 0.34), 0.006)
    for a in range(4):
        for b in range(4):
            ball(0.018, (0.62 - 0.37 * a - 0.055 * b, 0.020, -0.12), mat("#e9ebf2", 0.35, 0.3), g, low=True)
    box((0.42, 0.006, 0.03), (0.45, 0.019, -0.33), mat("#c9cce0", 0.5), g, bevel=0); plate([[((0.10 if k % 2 == 0 else 0.045) * math.sin(TAU * k / 10) - 0.56, (0.10 if k % 2 == 0 else 0.045) * math.cos(TAU * k / 10) - 0.30) for k in range(10)]], 0.012, mat("#d9dcf0", 0.3, 0.6), g, 0, at=(0, 0.02, 0)); return g


def hourglass(parent=None, at=(0, 0, 0), s=1.0, c="madera"):
    """reloj de arena de 1.3 de alto. Devuelve (grupo, fn(fraccion caida)) con volumen de arena conservado."""
    g = empty("reloj_arena", parent, at); g.scale = (s,) * 3; R = (math.pi / 2, 0, 0); rad = lambda z: 0.030 + 0.30 * math.sin(math.pi / 2 * min(1, abs(z) / 0.52)) ** 1.25; Z = [-0.54 + 1.08 * k / 48 for k in range(49)]
    lathe([(rad(z) + 0.012, z) for z in Z], mat("#dff2ff", 0.03, alpha=0.20, coat=1.0), g, 64, rot=R, closed=False); [cyl(0.42, 0.07, (0, 0, z), mat(c, 0.45, coat=0.4), g, "z", 64, 0.015) for z in (-0.585, 0.585)]; [cyl(0.022, 1.12, (0.36 * math.cos(a), 0.36 * math.sin(a), 0), mat("laton", 0.3, 0.8), g, "z", 20) for a in (math.radians(q) for q in (-90, 30, 150))]
    sand = mat("#e8b765", 0.9); vol = lambda a, b: sum(math.pi * rad(a + (b - a) * (i + 0.5) / 60) ** 2 * (b - a) / 60 for i in range(60)); V = 0.70 * vol(0.0, 0.54); n = 14; m = 40
    def solid():
        return mesh("arena", [(0, 0, 0)] * (m * (n + 1) + 2), [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)] + [(m * (n + 1), (j + 1) % m, j) for j in range(m)] + [(m * (n + 1) + 1, n * m + j, n * m + (j + 1) % m) for j in range(m)], sand, g, sm=True)
    A, B = solid(), solid(); st = cyl(0.010, 1.0, (0, 0, 0), sand, g, "z", 10)

    def shape(o, z0, z1, dip):
        C = []
        for i in range(n + 1):
            z = z0 + (z1 - z0) * i / n; q = rad(z) * 0.985; C += [(q * math.cos(TAU * j / m), q * math.sin(TAU * j / m), z) for j in range(m)]
        C += [(0, 0, z0), (0, 0, z1 + dip)]; o.data.vertices.foreach_set("co", [x for p in C for x in p]); o.data.update()

    def solve(f, v):
        a, b = 0.0, 0.54
        for _ in range(30):
            c_ = (a + b) / 2; a, b = (c_, b) if f(c_) < v else (a, c_)
        return a

    def pose(k):
        k = cl(k); h = solve(lambda q: vol(0.0, q), V * (1 - k)); A.hide_render = k > 0.995; shape(A, 0.0, max(h, 0.002), -min(0.06, h * 0.5)); hb = solve(lambda q: vol(-0.54, -0.54 + q), V * k); B.hide_render = k < 0.004; shape(B, -0.54, -0.54 + max(0.002, hb), min(0.07, hb * 0.4)); top = -0.54 + hb; st.scale = (1, 1, max(0.01, -top)); st.location = (0, 0, top / 2); st.hide_render = not 0.002 < k < 0.995
    return g, pose


def mug(parent=None, at=(0, 0, 0), s=1.0, c="blanco", level=0.86):
    """taza con cafe, 0.40 de alto."""
    g = empty("taza", parent, at); g.scale = (s,) * 3; R = (math.pi / 2, 0, 0); m = mat(c, 0.3, coat=0.7); lathe([(0.0, 0.0), (0.15, 0.0), (0.185, 0.03), (0.20, 0.40), (0.182, 0.41), (0.168, 0.04), (0.0, 0.03)], m, g, 64, rot=R, closed=False); cyl(0.180, 0.01, (0, 0, 0.40 * level), mat("#3a2012", 0.12, coat=1.0), g, "z", 56); tube([(0.185, 0, 0.32), (0.30, 0, 0.31), (0.31, 0, 0.18), (0.18, 0, 0.09)], 0.026, m, g); return g


class Steam:
    def __init__(self, src, parent=None, n=8, c="#ffffff"):
        self.src, self.o = src, [ball(0.035, (0, 0, 0), mat(c, 0.95, alpha=0.35), parent, low=True, n=3) for _ in range(n)]

    def __call__(self, t):
        for k, o in enumerate(self.o):
            u = (0.32 * t + k / len(self.o)) % 1; x, y, z = self.src; o.location = (x + 0.05 * math.sin(6 * u + k), y + 0.03 * math.cos(5 * u + 2 * k), z + 0.50 * u); grow(o, (0.5 + 1.6 * u) * (1 if u < 0.6 else (1 - u) / 0.4))


def alarm_clock(parent=None, at=(0, 0, 0), s=1.0, c="rojo"):
    """despertador de campanas. Devuelve (grupo, martillo, fn_hora)."""
    g = empty("despertador", parent, at); g.scale = (s,) * 3; k, f = clock(g, 0.36, (0, 0, 0.44), c); cyl(0.33, 0.20, (0, -0.10, 0.44), mat(c, 0.35, coat=0.5), g, "y", 64, 0.03)
    for q in (-1, 1):
        e = empty("campana", g, (q * 0.20, -0.05, 0.80), (0, q * 0.45, 0)); lathe([(0.0, 0.115), (0.07, 0.10), (0.125, 0.04), (0.145, -0.02), (0.13, -0.02), (0.11, 0.03), (0.0, 0.09)], mat("laton", 0.25, 0.9), e, 48, rot=(math.pi / 2, 0, 0), closed=False); tube([(q * 0.17, -0.05, 0.12), (q * 0.27, -0.03, 0.0)], 0.03, mat("laton", 0.3, 0.8), g, smooth_path=False)
    h = empty("martillo", g, (0, -0.05, 0.76)); cyl(0.012, 0.16, (0, 0, 0.08), steel(), h, "z", 12); ball(0.035, (0, 0, 0.17), steel(), h); return g, h, f


def ruido3(p):
    """ruido en 3 ejes igual en todas las maquinas (noise.noise_vector de Blender cambia entre procesos: los surcos brincaban entre trozos del render)."""
    from mathutils import noise
    return Vector((noise.noise(p), noise.noise(p + Vector((31.4, 17.2, 5.8))), noise.noise(p + Vector((-12.7, 41.3, 23.9)))))


def brain(parent=None, at=(0, 0, 0), s=1.0, c="#e79aa5"):
    """cerebro con surcos: dos hemisferios, cerebelo y tallo. Mira a -X."""
    import numpy as np
    from mathutils import noise
    g = empty("cerebro", parent, at); g.scale = (s,) * 3; m = mat(c, 0.45, coat=0.35)
    for q in (-1, 1):
        o = ball(1.0, (0, 0, 0), m, g, n=6); 
        for v in o.data.vertices:
            p = v.co.copy(); n = ruido3(p * 1.7 + Vector((7 * q, 3, 1))); d = noise.noise(p * 3.6 + n * 1.1 + Vector((q * 5, 0, 0))); w = 1.03 - 0.17 * math.exp(-(d / 0.085) ** 2); x, y, z = p.x * 0.62, p.y * 0.27, p.z * 0.46
            if z < -0.10:
                z = -0.10 + (z + 0.10) * 0.62
            if y * q < 0:
                y *= 0.35
            v.co = (x * w * (1 - 0.12 * max(0, -p.x) * max(0, -p.z)), (y * w) + q * 0.215, z * w + 0.05)
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.update()
    o = ball(1.0, (0.36, 0, -0.30), mat("#d98592", 0.5, coat=0.3), g, n=5)
    for v in o.data.vertices:
        r = 1 - 0.07 * (0.5 + 0.5 * math.sin(v.co.z * 26)); v.co = (v.co.x * 0.22 * r, v.co.y * 0.30 * r, v.co.z * 0.15 * r)
    tube([(0.12, 0, -0.20), (0.18, 0, -0.38), (0.24, 0, -0.62)], 0.085, mat("#e8b3a6", 0.5), g); return g


def molecule(kind, parent=None, s=1.0, flat=None):
    """'cafeina' o 'adenosina' en bolas y varillas con su esqueleto real (nucleo de purina en el plano XZ). C gris, N azul, O rojo; sin hidrogenos."""
    g = empty(kind, parent); g.scale = (s,) * 3; b = 0.14; A = {}; hexa = ("C6", "N1", "C2", "N3", "C4", "C5")
    for k, n in enumerate(hexa):
        a = math.radians(90 + 60 * k); A[n] = Vector((b * math.cos(a), 0, b * math.sin(a)))
    u = (A["C5"] + A["C4"]) / 2; d = u.normalized(); h = b / 2; r5 = b / (2 * math.sin(math.pi / 5)); c = u + d * (r5 * math.cos(math.pi / 5)); a0 = math.atan2((A["C4"] - c).z, (A["C4"] - c).x); sg = 1 if (((A["C5"] - c).x * (A["C4"] - c).z - (A["C5"] - c).z * (A["C4"] - c).x) > 0) else -1
    for k, n in ((1, "N9"), (2, "C8"), (3, "N7")):
        a = a0 + sg * TAU * k / 5; A[n] = c + Vector((r5 * math.cos(a), 0, r5 * math.sin(a)))
    B = [("C6", "N1"), ("N1", "C2"), ("C2", "N3"), ("N3", "C4"), ("C4", "C5"), ("C5", "C6"), ("C4", "N9"), ("N9", "C8"), ("C8", "N7"), ("N7", "C5")]; mid = lambda n, q, o=None: (A[n] - (o or Vector((0, 0, 0)))).normalized() * q + A[n]
    if kind == "cafeina":
        A["O6"], A["O2"] = mid("C6", b), mid("C2", b); A["Ca"], A["Cb"], A["Cc"] = mid("N1", b), mid("N3", b), mid("N7", b, c); B += [("C6", "O6"), ("C2", "O2"), ("N1", "Ca"), ("N3", "Cb"), ("N7", "Cc")]
    else:
        A["N6"] = mid("C6", b); p = mid("N9", b, c); A["R1"] = p; e = (p - A["N9"]).normalized(); q = p + e * r5; t = math.atan2(-e.z, -e.x)
        for k, n in ((1, "OR"), (2, "R4"), (3, "R3"), (4, "R2")):
            A[n] = q + Vector((r5 * math.cos(t + TAU * k / 5), 0, r5 * math.sin(t + TAU * k / 5)))
        A["O2'"], A["O3'"] = A["R2"] + (A["R2"] - q).normalized() * b, A["R3"] + (A["R3"] - q).normalized() * b; A["R5"] = A["R4"] + (A["R4"] - q).normalized() * b; A["O5'"] = A["R5"] + (A["R5"] - q).normalized().lerp(e, 0.6).normalized() * b
        B += [("C6", "N6"), ("N9", "R1"), ("R1", "OR"), ("OR", "R4"), ("R4", "R3"), ("R3", "R2"), ("R2", "R1"), ("R2", "O2'"), ("R3", "O3'"), ("R4", "R5"), ("R5", "O5'")]
    core = set(hexa) | {"N9", "C8", "N7"}; C = {"C": mat("#4a4f5c", 0.35, coat=0.6), "R": mat("#4a4f5c", 0.35, coat=0.6), "N": mat("#3f7be0", 0.3, coat=0.6), "O": mat("#e14b46", 0.3, coat=0.6)}
    for n, p in A.items():
        ball(0.050 if n in core else 0.044, p, C[n[0]], g, low=True, n=3)
    for x, y in B:
        tube([tuple(A[x]), tuple(A[y])], 0.017, mat("naranja" if kind == "cafeina" else "morado", 0.4), g, smooth_path=False, n=3)
    g["core"] = 1; return g


def membrane(parent=None, w=2.4, d=0.9, z=0.0, gap=()):
    """bicapa de lipidos (cabezas y colas), con huecos para receptores [(x, medio ancho)]."""
    g = empty("membrana", parent, (0, 0, z)); a, b = mat("#f0a95b", 0.45, coat=0.4), mat("#f6dca6", 0.6); st = 0.115; nx, ny = int(w / st), int(d / st)
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = -w / 2 + st * i + (st / 2 if j % 2 else 0), -d / 2 + st * j
            if any(abs(x - q) < r for q, r in gap):
                continue
            for s in (-1, 1):
                ball(0.055, (x, y, s * 0.17), a, g, low=True, n=2)
                if j == ny or j == ny - 1:
                    tube([(x + 0.018, y, s * 0.13), (x + 0.018, y, s * 0.02)], 0.010, b, g, smooth_path=False, n=2); tube([(x - 0.018, y, s * 0.13), (x - 0.018, y, s * 0.02)], 0.010, b, g, smooth_path=False, n=2)
    return g


def receptor(parent=None, at=(0, 0, 0), s=1.0, c="#4c86d8"):
    """receptor de membrana con bolsillo arriba. Devuelve (grupo, luz) ; el nucleo de la molecula encaja en z=+0.42 local."""
    g = empty("receptor", parent, at); g.scale = (s,) * 3; m = mat(c, 0.4, coat=0.5)
    for k in range(7):
        a = math.pi + math.pi * k / 6; tube([(0.25 * math.cos(a), 0.17 * math.sin(a), -0.28), (0.27 * math.cos(a), 0.18 * math.sin(a), 0.05), (0.31 * math.cos(a), 0.20 * math.sin(a), 0.44 + (0.06 if k % 2 else 0))], 0.072, m, g)
    cyl(0.20, 0.34, (0, 0.02, 0.0), m, g, "z", 40, 0.05); l = ball(0.075, (0, 0.10, -0.33), mat("verde", 0.3, emit=2.5), g); l2 = ball(0.075, (0, 0.10, -0.33), mat("#39404d", 0.5), g); cyl(0.095, 0.05, (0, 0.10, -0.30), m, g, "z", 32, 0.01)
    return g, lambda on: (setattr(l, "hide_render", not on), setattr(l2, "hide_render", bool(on)))


def bed(parent=None, at=(0, 0, 0), s=1.0):
    """cama con alguien dormido; cabecera en +X."""
    g = empty("cama", parent, at); g.scale = (s,) * 3; w = mat("madera", 0.45, coat=0.3); box((1.90, 0.90, 0.14), (0, 0, 0.20), w, g, bevel=0.02); box((0.08, 0.98, 0.72), (0.95, 0, 0.42), w, g, bevel=0.03); box((0.08, 0.98, 0.40), (-0.95, 0, 0.26), w, g, bevel=0.03); [box((0.08, 0.08, 0.16), (x, y, 0.07), w, g, bevel=0.01) for x in (-0.86, 0.86) for y in (-0.38, 0.38)]
    box((1.80, 0.86, 0.20), (0, 0, 0.36), mat("#f1f3f7", 0.8), g, bevel=0.05); loft([(0.44, 0.52, 0.30, 0.05), (0.52, 0.53, 0.34, 0.09), (0.76, 0.54, 0.34, 0.09), (0.84, 0.52, 0.30, 0.05)], mat("#ffffff", 0.85), g, 24, 1); ball(0.135, (0.62, 0, 0.70), mat("piel", 0.6), g, (1, 0.95, 0.95)); ball(0.143, (0.665, -0.01, 0.725), mat("#4a2f20", 0.8), g, (0.95, 1.0, 0.9)); q = loft([(-0.90, 0.47, 0.44, 0.06, 3), (-0.70, 0.52, 0.45, 0.13, 3), (-0.30, 0.55, 0.45, 0.17, 3), (0.20, 0.57, 0.45, 0.19, 3), (0.42, 0.55, 0.45, 0.14, 3), (0.48, 0.53, 0.44, 0.09, 3)], mat("#3d5fa8", 0.85), g, 28, 1); return g, q


# ---------------------------------------------------------------- nf27: rasuradora, cuchilla, candado, impresora, ajedrez
def clone(o, parent=None):
    """copia un modelo entero compartiendo mallas (para poner decenas sin peso)."""
    c = o.copy(); link(c); c.parent = parent
    for q in o.children:
        clone(q, c)
    return c


def razor(parent=None, at=(0, 0, 0), s=1.0, c="#c9ced6", grip="#c9ced6", rival=False):
    """rasuradora de seguridad antigua, sin marca, de pie: base del mango en z=0, 1.0 de alto. rival=True: cabeza de un solo filo y mango de color."""
    g = empty("rasuradora", parent, at); g.scale = (s,) * 3; M, G = mat(c, 0.22, 0.85, coat=0.4), mat(grip, 0.28 if not rival else 0.45, 0.8 if not rival else 0.05, coat=0.4)
    lathe([(0.0, 0), (0.040, 0.0), (0.050, 0.015), (0.050, 0.045), (0.038, 0.06), (0.038, 0.10), (0.046, 0.11), (0.046, 0.52), (0.038, 0.53), (0.034, 0.56), (0.044, 0.585), (0.034, 0.61), (0.026, 0.66), (0.024, 0.86), (0.0, 0.86)], G, g, 40, rot=(math.pi / 2, 0, 0), closed=False)
    for k in range(20):     # estrias del mango
        a = TAU * k / 20; box((0.007, 0.007, 0.38), (0.046 * math.cos(a), 0.046 * math.sin(a), 0.315), G, g, rot=(0, 0, a), bevel=0.002)
    h = empty("cabeza", g, (0, 0, 0.88))
    if rival:
        box((0.36, 0.13, 0.045), (0, 0.0, 0.0), M, h, bevel=0.012); box((0.36, 0.020, 0.13), (0, -0.06, 0.05), M, h, bevel=0.006); box((0.34, 0.15, 0.007), (0, 0.03, 0.045), steel("#eef2f6"), h, rot=(0.35, 0, 0), bevel=0.001); [box((0.012, 0.05, 0.02), (-0.165 + 0.030 * k, 0.082, -0.005), M, h, bevel=0.003) for k in range(12)]
        return g
    loft([(-0.215, 0, 0.115, 0.010, 2.6), (-0.205, 0, 0.130, 0.018, 2.6), (0.205, 0, 0.130, 0.018, 2.6), (0.215, 0, 0.115, 0.010, 2.6)], M, h, 20, 0, at=(0, 0, -0.012))
    for y in (-1, 1):
        [box((0.011, 0.040, 0.016), (-0.198 + 0.0264 * k, y * 0.142, -0.010), M, h, rot=(-y * 0.25, 0, 0), bevel=0.003) for k in range(16)]
    box((0.425, 0.292, 0.005), (0, 0, 0.012), steel("#f2f5f8"), h, bevel=0.0015); loft([(-0.220, 0.018, 0.095, 0.004, 2.2), (-0.200, 0.030, 0.122, 0.022, 2.2), (0.200, 0.030, 0.122, 0.022, 2.2), (0.220, 0.018, 0.095, 0.004, 2.2)], M, h, 24, 0); return g


def blade(parent=None, at=(0, 0, 0), s=1.0, c="#dfe5ec"):
    """cuchilla de doble filo, de frente a +Y, ancho 1.0 en x y 0.50 en z. Sin marca."""
    g = empty("cuchilla", parent, at); g.scale = (s,) * 3; P = [(-0.50, -0.17), (-0.44, -0.17), (-0.44, -0.25), (0.44, -0.25), (0.44, -0.17), (0.50, -0.17), (0.50, 0.17), (0.44, 0.17), (0.44, 0.25), (-0.44, 0.25), (-0.44, 0.17), (-0.50, 0.17)]
    plate([P] + [circle(0.045, 24, x, 0) for x in (-0.27, 0, 0.27)] + [[(x - 0.075, -0.012), (x + 0.075, -0.012), (x + 0.075, 0.012), (x - 0.075, 0.012)] for x in (-0.135, 0.135)], 0.020, mat(c, 0.25, 0.75, coat=0.4), g, 0.003)
    for z in (-1, 1):
        box((0.88, 0.016, 0.035), (0, 0, z * 0.238), mat("#ffffff", 0.12, 0.6, coat=1.0), g, bevel=0.004)
    return g


def padlock(parent=None, at=(0, 0, 0), s=1.0, c="laton"):
    """candado; centro del cuerpo en el origen (0.9 x 0.7). Devuelve (grupo, fn(abertura 0..1))."""
    g = empty("candado", parent, at); g.scale = (s,) * 3; box((0.90, 0.34, 0.70), (0, 0, 0), mat(c, 0.28, 0.85), g, bevel=0.07); box((0.92, 0.28, 0.06), (0, 0, 0.20), mat("#a9782a", 0.35, 0.8), g, bevel=0.01); box((0.92, 0.28, 0.06), (0, 0, -0.20), mat("#a9782a", 0.35, 0.8), g, bevel=0.01)
    cyl(0.085, 0.03, (0, 0.17, 0.04), mat("negro", 0.5), g, "y", 32); box((0.06, 0.03, 0.17), (0, 0.17, -0.05), mat("negro", 0.5), g, bevel=0.004); h = empty("arco", g, (0.26, 0, 0.30))
    tube([(0, 0, -0.22), (0, 0, 0.20)] + [(-0.26 + 0.26 * math.cos(math.pi * k / 14), 0, 0.20 + 0.26 * math.sin(math.pi * k / 14)) for k in range(1, 14)] + [(-0.52, 0, 0.20), (-0.52, 0, 0.0)], 0.062, steel("#d5dae1"), h, smooth_path=False)
    return g, lambda k: (setattr(h, "location", (0.26, 0, 0.30 + 0.17 * min(1, k * 2))), setattr(h, "rotation_euler", (0, 0, 1.15 * cl(k * 2 - 1))))


def printer(parent=None, at=(0, 0, 0), s=1.0, c="#e9ecf0"):
    """impresora casera sin marca, base en z=0, ~1.2 de ancho. Devuelve (grupo, hoja)."""
    g = empty("impresora", parent, at); g.scale = (s,) * 3; m, d = mat(c, 0.4, coat=0.3), mat("#2b313c", 0.45)
    box((1.20, 0.72, 0.34), (0, 0, 0.20), m, g, bevel=0.05); box((1.12, 0.66, 0.05), (0, -0.01, 0.395), d, g, bevel=0.02); box((0.86, 0.05, 0.11), (0, 0.35, 0.16), mat("#12151b", 0.7), g, bevel=0.01); box((0.80, 0.34, 0.025), (0, 0.50, 0.075), d, g, bevel=0.01); box((0.72, 0.03, 0.50), (0, -0.30, 0.62), d, g, rot=(0.28, 0, 0), bevel=0.01); box((0.60, 0.012, 0.44), (0, -0.275, 0.66), mat("#ffffff", 0.8), g, rot=(0.28, 0, 0), bevel=0)
    box((0.26, 0.02, 0.12), (-0.40, 0.355, 0.30), mat("#7fd3ff", 0.2, emit=0.9), g, bevel=0.006); [cyl(0.022, 0.03, (x, 0.36, 0.30), mat(k, 0.4, emit=0.4), g, "y", 20) for x, k in ((-0.19, "verde"), (-0.12, "naranja"))]
    h = empty("hoja", g, (0, 0.50, 0.10)); box((0.60, 0.42, 0.006), (0, 0, 0), mat("#ffffff", 0.8), h, bevel=0); [box((0.44 if k else 0.26, 0.022, 0.004), (0 if k else 0.09, -0.12 + 0.065 * k, 0.004), mat("#5a606c", 0.8), h, bevel=0) for k in range(5)]; return g, h


def cartridge(parent=None, at=(0, 0, 0), s=1.0, c="azul"):
    """cartucho de tinta de pie, 0.42 de alto."""
    g = empty("cartucho", parent, at); g.scale = (s,) * 3; box((0.16, 0.34, 0.34), (0, 0, 0.17), mat("negro", 0.4), g, bevel=0.015); box((0.165, 0.30, 0.22), (0, 0.012, 0.17), mat(c, 0.35, coat=0.5), g, bevel=0.01); box((0.09, 0.355, 0.15), (0, 0, 0.18), mat("blanco", 0.5), g, bevel=0.006); ball(0.034, (0, 0.18, 0.165), mat(c, 0.3), g, (1, 0.25, 1)); mesh("gota", [(-0.028, 0.183, 0.180), (0.028, 0.183, 0.180), (0, 0.183, 0.238)], [(0, 1, 2)], mat(c, 0.3), g); box((0.10, 0.10, 0.05), (0, -0.05, 0.36), mat("negro", 0.4), g, bevel=0.01); return g


def pawn(parent=None, at=(0, 0, 0), s=1.0, c="negro", king=False):
    """pieza de ajedrez torneada, base en z=0; peon 0.46 de alto, rey 0.90."""
    g = empty("pieza", parent, at); g.scale = (s,) * 3; m = mat(c, 0.28, 0.15, coat=0.6)
    if king:
        lathe([(0.0, 0), (0.17, 0), (0.18, 0.03), (0.165, 0.07), (0.13, 0.10), (0.095, 0.16), (0.070, 0.32), (0.065, 0.48), (0.11, 0.50), (0.12, 0.525), (0.075, 0.55), (0.075, 0.57), (0.10, 0.70), (0.115, 0.735), (0.095, 0.755), (0.03, 0.785), (0.0, 0.79)], m, g, 48, rot=(math.pi / 2, 0, 0), closed=False); box((0.035, 0.030, 0.13), (0, 0, 0.84), m, g, bevel=0.006); box((0.10, 0.036, 0.035), (0, 0, 0.855), m, g, bevel=0.006); return g
    lathe([(0.0, 0), (0.135, 0), (0.142, 0.025), (0.13, 0.06), (0.095, 0.085), (0.060, 0.15), (0.048, 0.24), (0.085, 0.255), (0.085, 0.272), (0.045, 0.285), (0.0, 0.29)], m, g, 40, rot=(math.pi / 2, 0, 0), closed=False); ball(0.082, (0, 0, 0.355), m, g); return g


def gift(parent=None, at=(0, 0, 0), s=1.0, c="rojo", rib="amarillo"):
    """caja de regalo abierta con su tapa y moño. Devuelve (grupo, tapa)."""
    g = empty("regalo", parent, at); g.scale = (s,) * 3; m, r = mat(c, 0.45, coat=0.3), mat(rib, 0.35, 0.1, coat=0.5); W2, H = 0.55, 0.62
    for a, b in (((1.1, 0.03, H), (0, W2 - 0.015, H / 2)), ((1.1, 0.03, H), (0, -W2 + 0.015, H / 2)), ((0.03, 1.1, H), (W2 - 0.015, 0, H / 2)), ((0.03, 1.1, H), (-W2 + 0.015, 0, H / 2)), ((1.08, 1.08, 0.03), (0, 0, 0.015))):
        box(a, b, m, g, bevel=0.006)
    box((0.15, 1.115, H - 0.01), (0, 0, H / 2 - 0.004), r, g, bevel=0.003) if False else [box((0.15, 0.012, H - 0.01), (0, y * W2, H / 2), r, g, bevel=0.003) for y in (-1, 1)]; [box((0.012, 0.15, H - 0.01), (x * W2, 0, H / 2), r, g, bevel=0.003) for x in (-1, 1)]
    t = empty("tapa", g, (0, 0, H)); box((1.18, 1.18, 0.15), (0, 0, 0.045), m, t, bevel=0.015); box((0.15, 1.19, 0.155), (0, 0, 0.046), r, t, bevel=0.004); box((1.19, 0.15, 0.155), (0, 0, 0.046), r, t, bevel=0.004)
    for q in (-1, 1):
        tube([(0, 0, 0.13), (q * 0.16, 0.02, 0.30), (q * 0.32, 0.04, 0.27), (q * 0.27, 0.05, 0.15), (0, 0.02, 0.13)], 0.038, r, t); tube([(0, 0.02, 0.14), (q * 0.12, 0.20, 0.14), (q * 0.20, 0.36, 0.135)], 0.030, r, t)
    ball(0.07, (0, 0.02, 0.15), r, t, (1, 1, 0.8)); return g, t


# ---------------------------------------------------------------- cr20: mar en corte, barco, velocimetro, casas, fenomenos
class Sea:
    """bloque de mar en corte (ancho w en x, fondo d en y). set(superficie(X, Y) -> z, fondo(X) -> z) con arreglos de numpy, en cada cuadro."""

    def __init__(self, w=2.0, d=0.8, nx=120, ny=10, parent=None, top="#4aa8ea", side="#2b7fc4", alpha=0.90, at=(0, 0, 0), x0=None):
        import numpy as np
        self.np = np; x = np.linspace(w / 2, -w / 2, nx + 1) if x0 is None else np.linspace(x0[0], x0[1], nx + 1); y = np.linspace(-d / 2, d / 2, ny + 1); self.X, self.Y = [a.ravel() for a in np.meshgrid(x, y, indexing="ij")]; a = ny + 1; N = len(self.X); F = []
        for i in range(nx):
            for j in range(ny):
                q = i * a + j; F.append((q, q + a, q + a + 1, q + 1)); F.append((N + q, N + q + 1, N + q + a + 1, N + q + a))
        nt = len(F)
        for i in range(nx):
            for j in (0, ny):
                q = i * a + j; F.append((q, q + a, N + q + a, N + q))
        for j in range(ny):
            for i in (0, nx):
                q = i * a + j; F.append((q, q + 1, N + q + 1, N + q))
        V = [(p, r, 0.0) for p, r in zip(self.X, self.Y)] + [(p, r, -1.0) for p, r in zip(self.X, self.Y)]; self.o = mesh("mar", V, F, mat(top, 0.12, alpha=min(1, alpha + 0.05), coat=1.0), parent, at=at); self.o.data.materials.append(mat(side, 0.15, alpha=alpha, coat=0.6)); P = self.o.data.polygons
        for k, p in enumerate(P):
            p.use_smooth = k < nt; p.material_index = 0 if k < nt and k % 2 == 0 else 1
        self.o.data.set_sharp_from_angle(angle=0.9)

    def set(self, sup, fondo=-1.0):
        np = self.np; z = np.broadcast_to(sup(self.X, self.Y), self.X.shape); b = fondo(self.X) if callable(fondo) else np.full_like(self.X, fondo); z = np.maximum(z, b + 0.0005); self.o.data.vertices.foreach_set("co", np.concatenate([np.stack([self.X, self.Y, z], -1), np.stack([self.X, self.Y, b], -1)]).ravel().astype(np.float32)); self.o.data.update()


def ship(parent=None, at=(0, 0, 0), s=1.0, c="rojo"):
    """carguero que mira a -X; linea de flotacion en z=0; largo 1.0."""
    g = empty("barco", parent, at); g.scale = (s,) * 3; m, b = mat(c, 0.4, coat=0.4), mat("#20303f", 0.45, coat=0.3); L = [(-0.50, 0.045, 0.006, 0.075, 4), (-0.44, 0.03, 0.05, 0.09, 4), (-0.32, 0.02, 0.095, 0.10, 5), (0.36, 0.02, 0.10, 0.10, 6), (0.46, 0.025, 0.09, 0.09, 6), (0.49, 0.035, 0.075, 0.07, 6)]
    loft(L, b, g, 24, 0); loft([(x, z - 0.055, w * 1.012, 0.028, e) for x, z, w, h, e in L], m, g, 24, 0); box((0.84, 0.17, 0.012), (0.02, 0, 0.122), mat("#8a4b32", 0.7), g, bevel=0.003); C = ["#e07a3f", "#3f8fd0", "#e8c547", "#5aa866", "#c9504f", "#8a93a5"]
    for i in range(6):
        for j in range(3):
            for k in range(1 + (i * 7 + j * 3) % 3 if i else 1):
                box((0.088, 0.050, 0.048), (-0.30 + 0.095 * i, -0.054 + 0.054 * j, 0.154 + 0.050 * k), mat(C[(i * 5 + j * 2 + k * 3) % 6], 0.55), g, bevel=0.003)
    w = mat("#f4f5f7", 0.4); box((0.10, 0.17, 0.22), (0.36, 0, 0.235), w, g, bevel=0.008); box((0.11, 0.21, 0.035), (0.355, 0, 0.345), w, g, bevel=0.006); box((0.004, 0.17, 0.022), (0.300, 0, 0.350), mat("#0f1a2b", 0.1, 0.3), g, bevel=0); [box((0.06, 0.004, 0.018), (0.36, y * 0.087, z), mat("#0f1a2b", 0.1, 0.3), g, bevel=0) for y in (-1, 1) for z in (0.20, 0.25, 0.30)]; cyl(0.026, 0.11, (0.445, 0, 0.21), m, g, "z", 24); cyl(0.004, 0.10, (0.35, 0, 0.41), steel(), g, "z", 8); return g


def gauge(parent=None, vmax=900, step=100, r=0.6, at=(0, 0, 0), unit="KM/H", izq=False):
    """velocimetro de frente a +Y. Devuelve (grupo, fn(valor)): la aguja marca la escala dibujada."""
    g = empty("velocimetro", parent, at); cyl(r * 1.10, 0.10, (0, -0.05, 0), steel(), g, "y", 90, 0.03); cyl(r, 0.10, (0, -0.035, 0), mat("#141a26", 0.5), g, "y", 90, 0.005); A = lambda v: math.radians(395 - 250 * v / vmax) if izq else math.radians(-215 + 250 * v / vmax)   # izq=True: el 0 queda a la izquierda en pantalla
    for v in range(0, vmax + 1, step // 2):
        a = A(v); big = v % step == 0; q = r * (0.90 if big else 0.92); e = empty("m", g, (-q * math.cos(a) * -1, 0.018, -q * math.sin(a)), (0, a, 0)); box((r * (0.10 if big else 0.06), 0.008, r * (0.022 if big else 0.012)), (0, 0, 0), mat("naranja" if v >= vmax * 0.75 else "blanco", 0.4, emit=0.6), e, bevel=0)
        if v % (2 * step) == 0:
            text3d(v, r * 0.13, mat("blanco", 0.5, emit=0.3), g, (r * 0.70 * math.cos(a), 0.018, -r * 0.70 * math.sin(a)), 0.004)
    text3d(unit, r * 0.13, mat("#9fb0c8", 0.5), g, (0, 0.018, -r * 0.42), 0.004); n = empty("aguja", g, (0, 0.045, 0)); mesh("aguja", [(r * 0.86, 0, 0), (0, 0, r * 0.035), (-r * 0.16, 0, 0), (0, 0, -r * 0.035), (0, 0.02, 0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)], mat("rojo", 0.4, emit=1.2), n); cyl(r * 0.075, 0.05, (0, 0.01, 0), steel(), g, "y", 32, 0.006)
    return g, lambda v: setattr(n, "rotation_euler", (0, A(v), 0))


def cottage(parent=None, at=(0, 0, 0), s=1.0, c="crema", roof="rojo", rz=0.0):
    """casa sencilla de un piso: base 1.0 x 0.8, 1.0 de alto."""
    g = empty("casa", parent, at, (0, 0, rz)); g.scale = (s,) * 3; box((0.92, 0.72, 0.56), (0, 0, 0.28), mat(c, 0.7), g, bevel=0.01); mesh("techo", [(0.54, -0.44, 0.54), (-0.54, -0.44, 0.54), (-0.54, 0.44, 0.54), (0.54, 0.44, 0.54), (0.54, 0, 1.0), (-0.54, 0, 1.0)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5), (0, 3, 2, 1)], mat(roof, 0.65), g, bevel=0.012); box((0.17, 0.02, 0.34), (0.0, 0.362, 0.17), mat("#6b4427", 0.6), g, bevel=0.005)
    for x in (-0.29, 0.29):
        box((0.20, 0.02, 0.19), (x, 0.362, 0.32), mat("#ffffff", 0.5), g, bevel=0.004); box((0.16, 0.026, 0.15), (x, 0.362, 0.32), mat("#9fd4f2", 0.12, 0.1, coat=1.0), g, bevel=0.002)
    box((0.11, 0.11, 0.30), (0.28, -0.18, 0.90), mat("#9b5a44", 0.8), g, bevel=0.005); return g


def building(parent=None, at=(0, 0, 0), h=1.5, n=10, w=0.44, c="#d8c9ae"):
    """edificio de n pisos iguales, alto exacto h."""
    g = empty("edificio", parent, at); box((w, w, h), (0, 0, h / 2), mat(c, 0.7), g, bevel=0.008); f = h / n
    for k in range(n):
        box((w * 1.02, w * 1.02, f * 0.10), (0, 0, f * k + f * 0.05), mat("#b9a888", 0.7), g, bevel=0.001)
        for i in range(3):
            for e, rz in ((((i - 1) * w * 0.29, w * 0.502, 0), 0), ((-w * 0.502, (i - 1) * w * 0.29, 0), math.pi / 2), ((w * 0.502, (i - 1) * w * 0.29, 0), math.pi / 2)):
                box((w * 0.19, 0.008, f * 0.52), (e[0], e[1], f * (k + 0.55)), mat("#ffe2a0", 0.3, emit=0.8) if (k * 5 + i * 3) % 7 < 2 else mat("#6fa9cf", 0.12, 0.2, coat=1.0), g, rot=(0, 0, rz), bevel=0)
    return g


def palm(parent=None, at=(0, 0, 0), h=0.6, seed=1):
    """palmera con hojas curvas."""
    import random
    r = random.Random(seed); g = empty("palmera", parent, at); b = r.uniform(-0.12, 0.12) * h; P = [(b * (k / 8) ** 2, 0, h * k / 8) for k in range(9)]; tube(P, h * 0.035, mat("#8a6238", 0.85), g); [lathe([(h * 0.037, -0.004), (h * 0.045, 0.004), (h * 0.037, 0.010)], mat("#6d4c2a", 0.9), g, 16, at=P[k], rot=(math.pi / 2, 0, 0)) for k in range(1, 8)]
    for k in range(8):
        a = TAU * k / 8 + r.uniform(-0.2, 0.2); L = h * r.uniform(0.48, 0.58); V = []; e = empty("hoja", g, P[-1], (0, 0, a))
        for j in range(9):
            u = j / 8; x, z, q = L * u * (1 - 0.12 * u), L * (0.42 * u - 0.95 * u * u), h * 0.075 * math.sin(math.pi * (0.08 + 0.92 * u) ** 0.8); V += [(x, -q, z - q * 0.5), (x, 0, z), (x, q, z - q * 0.5)]
        mesh("hoja", V, [(3 * j + c, 3 * j + c + 1, 3 * j + c + 4, 3 * j + c + 3) for j in range(8) for c in (0, 1)], mat(("#4d9a4a", "#5fae55")[k % 2], 0.6), e, sm=True)
    [ball(h * 0.045, (P[-1][0] + 0.05 * h * math.cos(q), 0.05 * h * math.sin(q), h * 0.96), mat("#6b4427", 0.6), g, low=True, n=2) for q in (0.5, 2.6, 4.4)]; return g


def fish(parent=None, at=(0, 0, 0), s=1.0, c="naranja"):
    """pez que mira a -X, largo ~1."""
    g = empty("pez", parent, at); g.scale = (s,) * 3; m = mat(c, 0.35, coat=0.6); loft([(-0.40, 0, 0.02, 0.03), (-0.30, 0.0, 0.07, 0.11), (-0.10, 0, 0.10, 0.18), (0.14, 0, 0.07, 0.13), (0.32, 0, 0.025, 0.045), (0.36, 0, 0.012, 0.03)], m, g, 20, 1); mesh("cola", [(0.32, 0.012, 0), (0.56, 0.006, 0.18), (0.50, 0.006, 0), (0.56, 0.006, -0.18), (0.32, -0.012, 0), (0.56, -0.006, 0.18), (0.50, -0.006, 0), (0.56, -0.006, -0.18)], [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m, g); mesh("aleta", [(-0.16, 0.008, 0.16), (0.12, 0.008, 0.12), (0.10, 0.004, 0.26), (-0.16, -0.008, 0.16), (0.12, -0.008, 0.12), (0.10, -0.004, 0.26)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], m, g); [ball(0.026, (-0.27, y * 0.072, 0.035), mat("blanco", 0.3), g, low=True, n=2) for y in (-1, 1)]; [ball(0.014, (-0.283, y * 0.092, 0.036), mat("negro", 0.2), g, low=True, n=2) for y in (-1, 1)]; return g


def volcano(parent=None, at=(0, 0, 0), s=1.0):
    """volcan con lava; base en z=0, 0.8 de alto."""
    import random
    r = random.Random(3); g = empty("volcan", parent, at); g.scale = (s,) * 3; n = 22; R = [(0.62, 0), (0.44, 0.22), (0.30, 0.45), (0.19, 0.68), (0.15, 0.76), (0.10, 0.70)]; V = [(q * (1 + r.uniform(-0.07, 0.07) * (i < 4)) * math.cos(TAU * k / n), q * (1 + r.uniform(-0.07, 0.07) * (i < 4)) * math.sin(TAU * k / n), z) for i, (q, z) in enumerate(R) for k in range(n)]
    mesh("cono", V, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(R) - 1) for k in range(n)], mat("#5f4a44", 0.9), g); L = mat("#ff6a1a", 0.4, emit=3.0); cyl(0.12, 0.02, (0, 0, 0.71), L, g, "z", 24)
    for a, e in ((1.35, 0.30), (2.2, 0.48), (0.55, 0.42)):
        tube([(q * 1.02 * math.cos(a + 0.25 * math.sin(6 * z)), q * 1.02 * math.sin(a + 0.25 * math.sin(6 * z)), z) for q, z in ((0.145, 0.765), (0.20, 0.68), (0.25, 0.56), (0.31, 0.45), (0.38, 0.33), (0.44, 0.23)) if z > e], 0.026, L, g)
    return g


def twister(parent=None, at=(0, 0, 0), s=1.0, n=11):
    """tornado de anillos; punta en z=0. Devuelve (grupo, fn(t))."""
    g = empty("tornado", parent, at); g.scale = (s,) * 3; K = []
    for k in range(n):
        u = k / (n - 1); r = 0.05 + 0.34 * u ** 1.5; q = empty("aro", g, (0, 0, 0.03 + 0.95 * u)); lathe([(r * 0.72, -0.030), (r, -0.036), (r * 1.06, 0.0), (r, 0.036), (r * 0.72, 0.030)], mat(("#aeb8c6", "#8e9aac")[k % 2], 0.85), q, 40, rot=(math.pi / 2, 0, 0)); K.append((q, u))
    return g, lambda t: [setattr(q, "location", (0.055 * math.sin(3.2 * t - 5 * u) * (0.35 + u), 0.045 * math.cos(3.2 * t - 5 * u) * (0.35 + u), 0.03 + 0.95 * u)) for q, u in K]


def hid(o, h):
    """esconde o muestra un modelo entero."""
    o.hide_render = h
    for c in o.children_recursive:
        c.hide_render = h


def moon(parent=None, r=0.5, at=(0, 0, 0), seed=4, craters=130, n=(220, 110)):
    """Luna con crateres en relieve y mares oscuros (inventados al azar, no es un mapa)."""
    import numpy as np
    g = np.random.default_rng(seed); lo, la = np.meshgrid(np.linspace(0, TAU, n[0], endpoint=False), np.linspace(-math.pi / 2, math.pi / 2, n[1])); lo, la = lo.ravel(), la.ravel()
    U = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1); H = np.zeros(len(U)); C = np.full(len(U), 0.60); V = g.normal(size=(craters, 3)); V /= np.linalg.norm(V, axis=1, keepdims=True)
    M_ = g.normal(size=(9, 3)) + np.array([0, 0.9, 0.2]); M_ /= np.linalg.norm(M_, axis=1, keepdims=True)
    for v in M_:
        d = np.arccos(np.clip(U @ v, -1, 1)); s = g.uniform(0.22, 0.42); C -= 0.20 * np.clip((s - d) / 0.12, 0, 1) * (C > 0.35)
    for v in V:
        d = np.arccos(np.clip(U @ v, -1, 1)); s = 0.035 + 0.17 * g.random() ** 3; q = d / s; H += s * 0.16 * np.where(q < 1, q * q - 1 + 0.35 * q ** 6, 0.35 * np.exp(-((q - 1) / 0.28) ** 2)); C += 0.13 * np.exp(-((q - 1.05) / 0.25) ** 2) - 0.07 * (q < 0.85)
    P = U * (r * (1 + H))[:, None]; a, b = n; F = [(j * a + i, j * a + (i + 1) % a, (j + 1) * a + (i + 1) % a, (j + 1) * a + i) for j in range(b - 1) for i in range(a)]
    m = bpy.data.materials.new("luna"); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new("ShaderNodeVertexColor"); t.layer_name = "c"; nt.links.new(t.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"]); nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    o = mesh("luna", P, F, m, parent, sm=True, at=at); c = o.data.color_attributes.new("c", "FLOAT_COLOR", "POINT"); C = np.clip(C, 0.16, 0.80); c.data.foreach_set("color", np.stack([C, C * 0.985, C * 0.95, np.ones_like(C)], 1).ravel().astype(np.float32)); return o


def rayado(a="#fbf8ef", b="#c9c1ae", step=0.012, duty=0.72, rough=0.85, axis="Z", emit=0.0, hojas=None):
    """hojas=N: rayas fijas a la pieza (N hojas en su alto), para bloques que GIRAN; se cambia con pon_hojas(m, N). Sin eso, material de hojas apiladas: rayas parejas segun la altura en el mundo; al crecer la pila aparecen hojas, no se estiran."""
    m = bpy.data.materials.new("hojas"); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; ge = nt.nodes.new("ShaderNodeNewGeometry"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); L(ge.outputs["Position"], s.inputs[0])
    q = nt.nodes.new("ShaderNodeMath"); q.operation = "DIVIDE"; q.inputs[1].default_value = step
    if hojas:
        tc = nt.nodes.new("ShaderNodeTexCoord"); L(tc.outputs["Object"], s.inputs[0]); q.operation = "MULTIPLY_ADD"; q.inputs[1].default_value = hojas; q.inputs[2].default_value = 0.5 * hojas; q.name = "hojas"
    L(s.outputs[axis], q.inputs[0]); f = nt.nodes.new("ShaderNodeMath"); f.operation = "FRACT"; L(q.outputs[0], f.inputs[0]); k = nt.nodes.new("ShaderNodeMath"); k.operation = "GREATER_THAN"; k.inputs[1].default_value = duty; L(f.outputs[0], k.inputs[0])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs["A"].default_value = (*srgb(a), 1); x.inputs["B"].default_value = (*srgb(b), 1); L(k.outputs[0], x.inputs["Factor"]); bs = nt.nodes["Principled BSDF"]; L(x.outputs["Result"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough; L(x.outputs["Result"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emit; return m



def pon_hojas(m, n):
    q = m.node_tree.nodes["hojas"]; q.inputs[1].default_value, q.inputs[2].default_value = n, 0.5 * n


class Pila:
    """bloque de papel de base z0 y altura variable: h(altura)."""

    def __init__(self, w, d, at, m, parent=None):
        self.g = empty("pila", parent, at); self.o = box((w, d, 1.0), (0, 0, 0.5), m, self.g, bevel=0)

    def h(self, v):
        self.g.scale = (1, 1, max(0.0005, v)); self.o.hide_render = v < 0.0006


def persona(parent=None, at=(0, 0, 0), s=1.0, c="azul", pant="#2b3550", skin="piel", hair="#3a2618"):
    """persona de pie de 1.70 de alto a escala 1, sin rasgos de nadie; mira a +Y."""
    g = empty("persona", parent, at); g.scale = (s,) * 3; sk, sh, pa, za = mat(skin, 0.55), mat(c, 0.75), mat(pant, 0.8), mat("blanco", 0.5); R = (0, -math.pi / 2, 0)
    for x in (-1, 1):
        tube([(x * 0.095, 0, 0.90), (x * 0.10, 0.015, 0.48), (x * 0.105, -0.01, 0.09)], 0.072, pa, g); loft([(-0.11, 0.035, 0.035, 0.03), (-0.03, 0.045, 0.045, 0.045), (0.10, 0.04, 0.050, 0.038), (0.17, 0.025, 0.03, 0.02)], za, g, 14, at=(x * 0.105, 0, 0), rot=(0, 0, math.pi / 2))
        tube([(x * 0.175, 0, 1.35), (x * 0.235, -0.01, 1.12), (x * 0.235, 0.055, 0.90)], 0.045, sh, g); ball(0.047, (x * 0.235, 0.065, 0.86), sk, g, (0.9, 0.9, 1.25)); ball(0.052, (x * 0.172, 0, 1.355), sh, g)
    loft([(0.84, 0, 0.115, 0.165, 2.6), (0.95, 0, 0.115, 0.165, 2.6), (1.15, 0, 0.115, 0.17, 2.6), (1.33, 0, 0.11, 0.195, 2.6), (1.41, 0, 0.08, 0.135, 2.3), (1.45, 0, 0.055, 0.065, 2.2)], sh, g, 20, rot=R); cyl(0.05, 0.12, (0, 0, 1.46), sk, g, "z", 20)
    ball(0.105, (0, 0, 1.585), sk, g, (0.92, 1.0, 1.10)); ball(0.111, (0, -0.018, 1.605), mat(hair, 0.8), g, (0.95, 0.98, 0.98)); ball(0.018, (0, 0.103, 1.575), sk, g)
    for x in (-0.037, 0.037):
        ball(0.011, (x, 0.098, 1.60), mat("negro", 0.3), g)
    return g


class Llanta:
    """llanta de coche ('plana') o de moto ('redonda'), radio 0.5. Eje en X, rueda hacia +Y. pose(lado, avance, x): inclina en grados hacia +X
    con el punto de apoyo exacto (perfil redondo = circulo de radio RHO; plano = esquina de radio RE) y gira lo que avanza. self.cx = x del apoyo."""
    R, RHO, RE, ME = 0.5, 0.165, 0.030, 0.150

    def __init__(self, kind, parent=None, s=1.0, rim="acero", at=(0, 0, 0)):
        self.k, self.s = kind, s; self.base = empty("llanta", parent, at); self.g = empty("inclina", self.base); self.g.scale = (s,) * 3; self.sp = empty("giro", self.g); a = empty("eje", self.sp, (0, 0, 0), (0, 0, math.pi / 2)); G = mat("#26282f", 0.78); N = mat("#08080a", 0.95); R, P = self.R, []
        if kind == "redonda":
            r = self.RHO; W2, ri = 0.105, 0.315; P = [(ri, -W2), (ri + 0.045, -W2 - 0.030)] + [(R - r + r * math.cos(q), r * math.sin(q)) for q in [math.radians(-70 + 5 * k) for k in range(29)]] + [(ri + 0.045, W2 + 0.030), (ri, W2)]; self.P = P[2:-2]
            for k in range(20):
                for sg in (-1, 1):
                    q = [math.radians(sg * (8 + 9.5 * j)) for j in range(6)]; tube([((R - r + (r + 0.0005) * math.cos(b)) * math.cos(TAU * (k + 0.25 * (sg + 1)) / 20 + 0.045 * j), (r + 0.0005) * math.sin(b), (R - r + (r + 0.0005) * math.cos(b)) * math.sin(TAU * (k + 0.25 * (sg + 1)) / 20 + 0.045 * j)) for j, b in enumerate(q)], 0.0058, N, a, n=1)
        else:
            e, m = self.RE, self.ME; W2, ri = 0.135, 0.325; sh = [(R - e + e * math.sin(q), -m - e * math.cos(q)) for q in [math.pi / 2 * k / 6 for k in range(7)]]; P = [(ri, -W2), (0.38, -m - 0.030), (0.44, -m - 0.034)] + sh
            for c in (-0.078, 0.0, 0.078):
                P += [(R, c - 0.012), (R - 0.020, c - 0.009), (R - 0.020, c + 0.009), (R, c + 0.012)]
            P += [(x, -y) for x, y in reversed(sh)] + [(0.44, m + 0.034), (0.38, m + 0.030), (ri, W2)]; self.P = [(R - e + e * math.sin(q), -m - e * math.cos(q)) for q in [math.pi / 2 * k / 6 for k in range(7)]]; self.P += [(x, -y) for x, y in reversed(self.P)]
            for k in range(44):
                b = TAU * k / 44; [box((0.004, 0.046, 0.010), ((R - 0.0012) * math.cos(b), y, (R - 0.0012) * math.sin(b)), N, a, rot=(0.0, -b, 0), bevel=0) for y in (-0.120, -0.039, 0.039, 0.120)]
        lathe(P, G, a, 96); M = steel(rim) if rim == "acero" else mat(rim, 0.3, 0.6, coat=0.4); w = W2; lathe([(ri + 0.012, -w), (ri + 0.012, w), (ri - 0.012, w * 0.96), (ri - 0.030, w * 0.5), (ri - 0.030, -w * 0.5), (ri - 0.012, -w * 0.96)], M, a, 80); cyl(0.062, w * 1.5, (0, 0, 0), M, a, "y", 32, 0.008)
        for k in range(5 if kind == "redonda" else 10):
            b = TAU * k / (5 if kind == "redonda" else 10); L = ri - 0.07; box((L, 0.05, 0.062 if kind == "redonda" else 0.036), ((0.045 + L / 2) * math.cos(b), 0.04 if kind != "redonda" else 0, (0.045 + L / 2) * math.sin(b)), M, a, rot=(0, -b, 0), bevel=0.010)
        self.pose(0, 0)

    def pose(self, lado, avance=0.0, x=0.0):
        th, R, s = math.radians(lado), self.R, self.s; sg = 1 if th >= 0 else -1; q = abs(th); r, m = (self.RHO, 0.0) if self.k == "redonda" else (self.RE, self.ME * min(1.0, q / 0.002))
        ro = r * q if self.k == "redonda" else 0.0; cx = x + sg * s * ro      # el perfil rueda sobre el piso al inclinarse
        # centro del circulo de apoyo -> centro de la rueda
        dx, dz = -m, R - r; self.g.location = (cx + sg * s * (dx * math.cos(q) + dz * math.sin(q)), 0, s * (r + dz * math.cos(q) - dx * math.sin(q))); self.g.rotation_euler = (0, th, 0); self.sp.rotation_euler = (-avance / (s * R), 0, 0); self.cx = cx + (sg * s * m * 0 if self.k == "redonda" else 0); return self.cx


def coche(parent=None, at=(0, 0, 0), s=1.0, c="azul"):
    """coche compacto inventado que mira a -X, largo 2.0. Devuelve (grupo, carroceria, fn(distancia))."""
    g = empty("coche", parent, at); g.scale = (s,) * 3; q = empty("carroceria", g); C = mat(c, 0.28, 0.15, coat=0.7); V = mat("#14202e", 0.06, 0.3, coat=1.0); D = mat("negro", 0.5); M_ = steel()
    loft([(-1.0, 0.30, 0.30, 0.08, 5), (-0.95, 0.32, 0.38, 0.14, 5), (-0.70, 0.355, 0.42, 0.175, 5), (-0.30, 0.375, 0.43, 0.19, 5), (0.55, 0.385, 0.43, 0.20, 5), (0.88, 0.37, 0.41, 0.18, 5), (0.98, 0.34, 0.35, 0.12, 5)], C, q, 28)
    loft([(-0.46, 0.55, 0.30, 0.03, 4), (-0.24, 0.65, 0.335, 0.115, 4), (0.05, 0.69, 0.34, 0.155, 4), (0.50, 0.68, 0.335, 0.150, 4), (0.80, 0.60, 0.31, 0.085, 4), (0.90, 0.55, 0.28, 0.03, 4)], V, q, 28); loft([(-0.10, 0.828, 0.24, 0.008, 4), (0.05, 0.845, 0.285, 0.014, 4), (0.50, 0.835, 0.28, 0.014, 4), (0.66, 0.795, 0.23, 0.008, 4)], C, q, 24)
    for y in (-1, 1):
        for a, b in (((-0.42, 0.315, 0.56), (-0.08, 0.262, 0.825)), ((0.24, 0.345, 0.56), (0.24, 0.278, 0.84)), ((0.84, 0.300, 0.56), (0.62, 0.250, 0.81))):
            tube([(a[0], y * a[1], a[2]), (b[0], y * b[1], b[2])], 0.022, C, q, smooth_path=False)
        ball(0.055, (-0.945, y * 0.27, 0.39), mat("#fff3cf", 0.1, emit=3.0), q, (0.5, 1.3, 0.7)); box((0.03, 0.14, 0.05), (0.965, y * 0.27, 0.43), mat("rojo", 0.3, emit=2.0), q, bevel=0.008); ball(0.05, (-0.30, y * 0.44, 0.57), C, q, (0.7, 1.1, 0.8)); box((0.10, 0.012, 0.018), (0.12, y * 0.432, 0.47), M_, q, bevel=0.004); box((0.004, 0.006, 0.26), (0.24, y * 0.432, 0.40), D, q, bevel=0)
    box((0.03, 0.40, 0.09), (-0.985, 0, 0.27), D, q, bevel=0.008); W_ = []
    for x in (-0.62, 0.62):
        for y in (-1, 1):
            cyl(0.205, 0.10, (x, y * 0.385, 0.20), D, q, "y", 40, 0.01); e = empty("rueda", g, (x, y * 0.40, 0.17)); lathe([(0.10, -0.065), (0.155, -0.070), (0.17, -0.055), (0.17, 0.055), (0.155, 0.070), (0.10, 0.065)], mat("goma", 0.8), e, 48); cyl(0.105, 0.115, (0, 0, 0), M_, e, "y", 32, 0.008); [box((0.085, 0.13, 0.026), (0.055 * math.cos(TAU * k / 5), 0, 0.055 * math.sin(TAU * k / 5)), D, e, rot=(0, -TAU * k / 5, 0), bevel=0.003) for k in range(5)]; W_.append(e)
    return g, q, (lambda d: [setattr(e, "rotation_euler", (0, -d / 0.17, 0)) for e in W_])


def piloto(parent=None, c="rojo", casco="blanco"):
    """piloto con casco para la clase Moto (misma posicion y escala: mira a -X)."""
    g = empty("piloto", parent); m, n, h = mat(c, 0.5, coat=0.3), mat("#1d2230", 0.6), mat(casco, 0.2, coat=0.9)
    loft([(-0.20, 0, 0.15, 0.11, 2.6), (-0.02, 0, 0.165, 0.12, 2.6), (0.20, 0.0, 0.195, 0.13, 2.6), (0.34, 0.0, 0.16, 0.10, 2.4), (0.40, 0, 0.08, 0.05)], m, g, 20, at=(0.21, 0, 1.03), rot=(0, math.radians(180 + 46), 0))
    for y in (-1, 1):
        tube([(-0.03, y * 0.18, 1.27), (-0.13, y * 0.33, 1.10), (-0.30, y * 0.335, 1.01)], 0.052, m, g); ball(0.052, (-0.31, y * 0.335, 1.00), n, g, (1.0, 1.25, 0.9)); ball(0.075, (-0.03, y * 0.175, 1.265), m, g)
        tube([(0.27, y * 0.10, 0.93), (0.08, y * 0.20, 0.84), (-0.11, y * 0.235, 0.74)], 0.078, n, g); tube([(-0.11, y * 0.235, 0.74), (0.05, y * 0.235, 0.54), (0.17, y * 0.215, 0.37)], 0.060, n, g); ball(0.082, (-0.11, y * 0.235, 0.74), m, g); loft([(-0.12, 0.0, 0.04, 0.032), (0.0, 0.01, 0.05, 0.045), (0.10, 0.02, 0.045, 0.05)], mat("negro", 0.5), g, 14, at=(0.15, y * 0.215, 0.325))
    ball(0.142, (-0.15, 0, 1.44), h, g, (1.08, 0.92, 1.02)); ball(0.128, (-0.195, 0, 1.445), mat("#0b1524", 0.05, 0.4, coat=1.0), g, (0.95, 0.93, 0.52)); cyl(0.07, 0.10, (-0.09, 0, 1.31), n, g, "z", 20); return g


def con(w, **k):
    """para pasar un largo a corto: los mismos modelos con otros segundos. k = palabra (o _numero) -> segundo."""
    k = {a.lstrip("_"): v for a, v in k.items()}
    return lambda q, n=0, default=None: k[str(q)] if str(q) in k else w(q, n, default)


def capsula(r, L, m, parent=None, at=(0, 0, 0), r2=None, n=28):
    """extremidad con puntas redondas que cuelga hacia -Z desde at. Se infla con scale = (q, 1, q) (su largo es el eje Y local)."""
    r2 = r if r2 is None else r2; P = [(r * math.sin(a), -r * math.cos(a)) for a in [math.pi / 2 * k / 7 for k in range(8)]] + [(r2 * math.cos(a), L + r2 * math.sin(a)) for a in [math.pi / 2 * k / 7 for k in range(8)]]
    return lathe(P, m, parent, n, at=at, rot=(-math.pi / 2, 0, 0), closed=False)


class Cuerpo:
    """persona de caricatura articulada (1.7 de alto a escala 1, origen en el pecho, mira a +Y) que se puede inflar: infla(k), ojos(k), J = articulaciones.
    traje=True: traje blanco con casco de cristal (self.casco) y mochila. largo=True: manga larga, pantalon largo y zapatos."""

    def __init__(self, parent=None, at=(0, 0, 0), s=1.0, c="naranja", pant="#2b3f66", skin="piel", hair="#3a2618", traje=False, largo=False):
        g = self.g = empty("cuerpo", parent, at); g.scale = (s,) * 3; W_ = mat("#eef1f6", 0.55); sk = mat(skin, 0.5, coat=0.15); sh = W_ if traje else mat(c, 0.75); pa = W_ if traje else mat(pant, 0.8); br = W_ if traje else sk; ba, bp, za = (sh, pa, mat("#2a2d36", 0.6)) if largo else (br, br, mat("#3b4a66", 0.6) if traje else sk); F = 1.22 if traje else 1.0; self.L, self.B, self.J = [], [], {}
        R = (0, -math.pi / 2, 0); self.T = loft([(-0.275, 0, 0.137 * F, 0.188 * F, 2.6), (-0.262, 0, 0.140 * F, 0.190 * F, 2.6), (-0.15, 0, 0.132 * F, 0.182 * F, 2.6), (0.0, 0, 0.125 * F, 0.175 * F, 2.6), (0.17, 0, 0.125 * F, 0.205 * F, 2.6), (0.27, 0, 0.09 * F, 0.15 * F, 2.4), (0.32, 0, 0.055, 0.065, 2.2)], sh, g, 24, rot=R); self.P = loft([(-0.40, 0, 0.09 * F, 0.12 * F, 2.4), (-0.34, 0, 0.122 * F, 0.166 * F, 2.6), (-0.19, 0, 0.105 * F, 0.150 * F, 2.6)], pa, g, 24, rot=R)
        for x in (-1, 1):
            q = "d" if x < 0 else "i"; a = self.J["hombro" + q] = empty("hombro", g, (x * 0.205, 0, 0.215)); self.L.append(capsula(0.062 * F, 0.23, sh, a, r2=0.056 * F)); b = self.J["codo" + q] = empty("codo", a, (0, 0, -0.24)); self.L.append(capsula(0.050 * F, 0.20, ba, b, r2=0.040 * F))
            m = self.J["mano" + q] = empty("mano", b, (0, 0, -0.27)); self.B.append((ball(0.058 * F, (0, 0, -0.01), mat("#3b4a66", 0.6) if traje else sk, m, (0.62, 1.0, 1.05), low=True, n=3), 0.40)); mm = mat("#3b4a66", 0.6) if traje else sk
            for k in range(4):
                d = empty("dedo", m, (0, 0.040 - 0.027 * k, -0.055), (0.16 - 0.11 * k, 0, 0)); self.L.append(capsula(0.0155 * F, (0.050, 0.062, 0.058, 0.045)[k], mm, d, n=16))
            d = empty("pulgar", m, (0, 0.050, -0.005), (0.95, 0, 0)); self.L.append(capsula(0.0175 * F, 0.045, mm, d, n=16))
            a = self.J["cadera" + q] = empty("cadera", g, (x * 0.095, 0, -0.36)); self.L.append(capsula(0.088 * F, 0.33, pa, a, r2=0.068 * F)); b = self.J["rodilla" + q] = empty("rodilla", a, (0, 0, -0.36)); self.L.append(capsula(0.060 * F, 0.30, bp, b, r2=0.046 * F))
            p = self.J["pie" + q] = empty("pie", b, (0, 0, -0.36)); self.B.append((ball(0.068 * F, (0, 0.045, -0.025), za, p, (0.78, 1.65, 0.70), low=True, n=3), 0.35))
        n = self.J["cuello"] = empty("cuello", g, (0, 0, 0.31)); self.L.append(cyl(0.052, 0.14, (0, 0, 0.03), sk, n, "z", 24)); self.L[-1]["eje"] = 1; h = self.H = empty("cabeza", n, (0, 0, 0.215)); ball(0.150, (0, 0, 0), sk, h, (0.95, 0.95, 1.08)); H = mat(hair, 0.8); ball(0.156, (0, -0.026, 0.030), H, h, (0.99, 0.97, 1.02)); self.pelo = []
        for k in range(7):
            a = -1.1 + 0.37 * k; e = empty("pelo", h, (0.135 * math.sin(a), 0.03, 0.03 + 0.140 * math.cos(a)), (0, a, 0)); lathe([(0.0, 0.10), (0.018, 0.055), (0.034, 0.0), (0.0, -0.02)], H, e, 16, rot=(math.pi / 2, 0, 0), closed=False); self.pelo.append((e, a))
        self.oj, self.par, self.cach = [], [], []; neg, bl = mat("negro", 0.2, coat=1.0), mat("#ffffff", 0.25, coat=0.8)
        for x in (-1, 1):
            e = empty("ojo", h, (x * 0.056, 0.128, 0.018)); ball(0.034, (0, 0, 0), bl, e, (0.95, 0.55, 1.15), low=True, n=3); ball(0.0165, (0, 0.0135, 0), neg, e, (1, 0.6, 1.1), low=True, n=3); ball(0.0055, (0.005, 0.0235, 0.007), mat("#ffffff", 0.3, emit=1.5), e, low=True, n=2); self.oj.append(e); q = ball(0.0375, (x * 0.056, 0.128, 0.018), sk, h, (1.0, 0.62, 1.15), low=True, n=3); q.hide_render = True; self.par.append(q); ball(0.028, (x * 0.148, 0, -0.005), sk, h, (0.5, 0.9, 1.2), low=True, n=3); tube([(x * 0.030, 0.146, 0.077), (x * 0.056, 0.149, 0.086), (x * 0.082, 0.134, 0.077)], 0.0075, H, h, n=2); self.cach.append((ball(0.062, (x * 0.072, 0.084, -0.062), sk, h, (0.8, 0.75, 0.8), low=True, n=3), x))
        ball(0.020, (0, 0.150, -0.015), sk, h, low=True, n=3); self.boca = ball(0.030, (0, 0.128, -0.082), mat("#7a2430", 0.5), h, (0.9, 0.5, 0.9), low=True, n=3)
        if traje:
            box((0.34, 0.16, 0.48), (0, -0.20, 0.02), mat("#d5dbe4", 0.5), g, bevel=0.03); box((0.20, 0.05, 0.13), (0, 0.155, 0.03), mat("#c3cbd8", 0.4, 0.2), g, bevel=0.012); [ball(0.014, (x, 0.184, 0.05), mat(cc, 0.3, emit=1.2), g, low=True, n=2) for x, cc in ((-0.055, "rojo"), (0.0, "verde"), (0.055, "amarillo"))]; cyl(0.125, 0.045, (0, 0, 0.335), steel(), g, "z", 40, 0.01); self.casco = ball(0.245, (0, 0, 0.545), mat("#cfe9ff", 0.05, alpha=0.20, coat=1.0), g)
        self.infla(0)

    def infla(self, k):
        """k = 0 normal, 1 = cerca del doble de volumen (extremidades x1.41 de radio)."""
        q = 1 + 0.41 * k
        for o in self.L:
            o.scale = (q, q, 1) if o.get("eje") else (q, 1, q)
        for o, f in self.B:
            b = o.get("b") or list(o.scale); o["b"] = list(b); o.scale = (b[0] * (1 + 0.75 * k), b[1] * (1 + 0.22 * k), b[2] * (1 + 0.22 * k))
        self.T.scale = (1 + 0.06 * k, 1 + 0.72 * k, 1 + 0.42 * k); self.P.scale = (1 + 0.04 * k, 1 + 0.62 * k, 1 + 0.36 * k); self.H.scale = (1 + 0.13 * k, 1 + 0.10 * k, 1 + 0.05 * k)
        for o, x in self.cach:
            o.scale = (0.8 + 0.42 * k,) * 3; o.location = (x * (0.072 + 0.022 * k), 0.084 + 0.010 * k, -0.062)

    def ojos(self, k):
        """1 = bien abiertos, 0 = cerrados."""
        for e, p in zip(self.oj, self.par):
            e.scale = (1, 1, max(0.02, k)); e.hide_render = False; p.hide_render = k > 0.12; [setattr(c, "hide_render", k <= 0.12) for c in e.children]

    def flota(self, t, f=1.0):
        """brazos y piernas a la deriva, sin peso."""
        J, s = self.J, math.sin
        for q, x in (("d", -1), ("i", 1)):
            p = 0.9 * x; J["hombro" + q].rotation_euler = (0.25 * s(1.5 * t + p) * f, -x * (1.25 + 0.28 * s(1.9 * t + p) * f), 0); J["codo" + q].rotation_euler = (0.45 + 0.30 * s(2.1 * t + 2 * p) * f, -x * 0.35, 0); J["cadera" + q].rotation_euler = (0.30 * s(1.6 * t + 1.8 * p) * f, -x * (0.34 + 0.08 * s(1.3 * t + p)), 0); J["rodilla" + q].rotation_euler = (-0.55 - 0.30 * s(1.7 * t + 2.2 * p) * f, 0, 0)
        J["cuello"].rotation_euler = (0.08 * s(1.4 * t), 0.10 * s(1.1 * t + 0.5), 0)
        for i, (e, a) in enumerate(self.pelo):
            e.rotation_euler = (0.25 * s(2.3 * t + i), a + 0.14 * s(1.9 * t + 0.8 * i), 0)


def agarra(B, q, P):
    """lleva la mano de un Cuerpo (q = 'd' o 'i') hasta el punto P del mundo, doblando hombro y codo. Llamar despues de colocar B.g."""
    a, b, h = 0.24, 0.30, B.J["hombro" + q]; bpy.context.view_layer.update(); d = B.g.matrix_world.inverted() @ Vector(P) - h.location; L = max(0.10, min(a + b - 0.002, d.length)); e = math.acos(cl((L * L - a * a - b * b) / (2 * a * b), -1, 1)); v = Vector((0, b * math.sin(e), -(a + b * math.cos(e)))); h.rotation_euler = v.rotation_difference(d).to_euler(); B.J["codo" + q].rotation_euler = (e, 0, 0)


def flecha(a, b, r, m, parent=None):
    """flecha gorda de a hasta b (origen en a: con grow o scale crece desde la cola)."""
    a, b = Vector(a), Vector(b); L = (b - a).length; g = empty("flecha", parent, a); g.rotation_mode = "QUATERNION"; g.rotation_quaternion = (b - a).to_track_quat("Z", "Y"); h = min(L * 0.5, r * 3.2); cyl(r, L - h, (0, 0, (L - h) / 2), m, g, "z", 24); cyl(r * 2.3, h, (0, 0, L - h / 2), m, g, "z", 32, r2=r * 0.05); return g


def elefante(parent=None, at=(0, 0, 0), s=1.0, c="#8d95a3"):
    """elefante africano de caricatura: 1.0 de alto y 1.3 de largo a escala 1, patas en z=0, la cabeza hacia -X. Devuelve (grupo, cabeza, patas, orejas)."""
    g = empty("elefante", parent, at); g.scale = (s,) * 3; m, d = mat(c, 0.85), mat("#757d8b", 0.9); ball(0.33, (0.10, 0, 0.62), m, g, (1.28, 0.92, 0.98)); ball(0.27, (-0.16, 0, 0.66), m, g, (1.0, 0.95, 1.0)); P, O = [], []
    for x, y in ((-0.17, 0.15), (-0.17, -0.15), (0.34, 0.15), (0.34, -0.15)):
        e = empty("pata", g, (x, y, 0.46)); lathe([(0.0, -0.46), (0.098, -0.46), (0.100, -0.40), (0.085, -0.28), (0.110, 0.0), (0.0, 0.06)], m, e, 28, rot=(math.pi / 2, 0, 0), closed=False); [ball(0.024, (-0.075 * math.cos(a), 0.085 * math.sin(a), -0.445), mat("#e8e0cf", 0.6), e, (1, 1, 0.8), low=True, n=2) for a in (-0.7, 0, 0.7)]; P.append(e)
    h = empty("cabeza", g, (-0.40, 0, 0.76)); ball(0.205, (0, 0, 0), m, h, (0.95, 0.95, 1.08)); q = [(-0.14, -0.02, 0.092), (-0.215, -0.14, 0.080), (-0.225, -0.27, 0.066), (-0.185, -0.39, 0.055), (-0.125, -0.47, 0.046), (-0.075, -0.49, 0.040)]
    for (x0, z0, r0), (x1, z1, r1) in zip(q, q[1:]):
        for k in range(6):
            ball(lerp(r0, r1, k / 6), (lerp(x0, x1, k / 6), 0, lerp(z0, z1, k / 6)), m, h, low=True, n=3)
    for y in (-1, 1):
        o = empty("oreja", h, (0.06, y * 0.16, 0.03)); ball(0.215, (0.11, y * 0.055, -0.03), m, o, (0.85, 0.13, 1.05)); ball(0.165, (0.11, y * 0.068, -0.03), mat("#c79aa0", 0.85), o, (0.85, 0.13, 1.05)); O.append((o, y)); ball(0.030, (-0.135, y * 0.120, 0.055), mat("#ffffff", 0.3, coat=0.8), h, low=True, n=3); ball(0.018, (-0.155, y * 0.133, 0.055), mat("negro", 0.2, coat=1.0), h, low=True, n=3); tube([(-0.12, y * 0.10, -0.10), (-0.20, y * 0.125, -0.19), (-0.29, y * 0.115, -0.18)], 0.020, mat("#fbf3df", 0.35, coat=0.5), h)
    tube([(0.50, 0, 0.70), (0.57, 0, 0.55), (0.56, 0, 0.38)], 0.014, m, g); ball(0.030, (0.56, 0, 0.36), d, g, (0.8, 0.8, 1.5), low=True, n=2); return g, h, P, O


def grieta(P, r, m, parent=None):
    return tube(P, r, m, parent, smooth_path=False, n=2)
