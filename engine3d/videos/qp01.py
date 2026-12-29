"""qp01: el espacio sin traje (corto). El cuerpo se hincha hasta 2 veces su volumen (radio de brazos y piernas x raiz de 2), no explota ni se congela
al instante; desmayo ~10 s; accidente de la camara de vacio de la NASA de mediados de los 60. La ultima escena es la toma del inicio en tiempo negativo."""
from nf28 import estrellas, noche  # noqa: F401
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import world as W
import numpy as np
import random

T0 = 101 / 24
VAPOR = "#d9f2ff"


def burbujas(n, m, parent=None, seed=1, r=0.03):
    g = random.Random(seed); return [(ball(r, (0, 0, 0), m, parent, low=True, n=3), g.random(), g.uniform(-1, 1), g.uniform(0.6, 1.3), g.uniform(-1, 1)) for _ in range(n)]


def toma(S, off, T):   # flota sin traje sobre la Tierra; el casco se le va; se hincha cuando se dice
    noche(S); estrellas(150, 3, y=-6.0, w=5.5, h=9.5); E = W.Earth(lon0=-95, relief=0.02, n=(300, 160)); E.g.scale = (2.7,) * 3; E.g.location = (0.55, -3.1, -4.15); B = Cuerpo(None, (0, 0, 0), 1.22); cas = empty("casco"); cyl(0.135, 0.05, (0, 0, -0.18), steel(), cas, "z", 40, 0.01); ball(0.24, (0, 0, 0), mat("#eef1f6", 0.4, coat=0.5), cas); ball(0.225, (0, 0.055, 0.0), mat("#e0912f", 0.06, 0.65, coat=1.0), cas, (0.93, 0.93, 0.80)); V = burbujas(16, mat(VAPOR, 0.3, alpha=0.55), None, 5, 0.024)

    @S.on
    def f(t):
        g = t + off; k = 1.22 * smooth((g - 2.25) / 1.15); B.infla(k + 0.03 * k * math.sin(5 * g)); B.flota(1.7 * g); B.g.rotation_euler = (0.16 * math.sin(0.8 * g), math.radians(-15 + 6.5 * g), math.radians(10 - 5.5 * g)); B.g.location = (0.10 - 0.05 * g, 0, -0.10 + 0.05 * math.sin(1.1 * g)); B.boca.scale = (0.9 + 0.3 * k, 0.5, 1.15 + 0.35 * math.sin(4 * g))
        cas.location = (-0.70 - 0.030 * g, -0.10, 0.84 + 0.020 * g); cas.rotation_euler = (0.5 + 0.7 * g, 0.6 * g, 0.35 * g); E.g.rotation_euler = (0.55, 0, 0.055 * g); bpy.context.view_layer.update(); c = B.H.matrix_world @ Vector((0, 0.24, -0.12))
        for o, u, a, s, b in V:
            q = (u + 0.55 * g) % 1; o.location = c + Vector((a * 0.34 * q - 0.10 * q, 0.10 + 0.25 * q, b * 0.16 * q - 0.10 * q)); grow(o, s * (1 - q) * min(1, q * 8))
    az = lambda g: 10 - 16 * g / T0
    S.camera((0, 0, 0.0), 6.0, (az(off), az(off + T)), (3, 3), lens=50); S.tag("SIN TRAJE", lambda t: (0.0, 0.2, -0.62), -0.35 - off, t1=2.95 - off, side=0, big=True, dy=0.20); S.tag("TE INFLAS", lambda t: (0.0, 0.2, -0.62), 3.05 - off, side=0, big=True, dy=0.20)


def e0(S, T, P, w):
    toma(S, 0.0, T)


def e1(S, T, P, w):   # piel en corte: las gotas de agua del tejido se vuelven burbujas de vapor y levantan la piel
    stage(S, "petroleo", 1.7); S.floor_ob.location.z = -1.25; t1 = w("agua") - 0.1; L = [("#8f2f3a", -1.20, -0.62), ("#f2c25e", -0.62, 0.02), ("#f0937f", 0.02, 0.34), ("piel", 0.34, 0.42)]; M_ = [Sea(1.95, 0.9, 110, 10, top=c, side=c, alpha=1.0) for c, _, _ in L]; r = random.Random(4); D = []
    for i in range(15):
        x = 0.82 - 1.64 * ((i * 0.618) % 1); z = -0.98 + 1.16 * ((i + 0.5) / 15); D.append((x, z, t1 + r.uniform(0, 1.15), r.uniform(0.075, 0.125), ball(0.045, (0, 0, 0), mat("#2f8df0", 0.08, coat=1.0), None, (1, 0.8, 1.15), low=True, n=3), ball(1.0, (0, 0, 0), mat(VAPOR, 0.06, alpha=0.62, coat=1.0), None, low=True, n=4)))

    @S.on
    def f(t):
        K = [(x, z, R * smooth((t - a) / 0.85) * (1 + 0.05 * math.sin(7 * t + x * 9))) for x, z, a, R, _, _ in D]; q = smooth((t - t1) / 1.9)
        bump = lambda X, z0: sum(1.15 * rr * np.exp(-((X - x) / 0.17) ** 2) * max(0.0, min(1.0, (z0 - z) * 1.2 + 0.35)) for x, z, rr in K)
        for m, (c, z0, z1) in zip(M_, L):
            m.set(lambda X, Y: z1 + 0.42 * bump(X, z1) + 0.012 * np.sin(5 * X + t), (lambda X: z0 + 0.42 * bump(X, z0) + 0.012 * np.sin(5 * X + t)) if z0 > -1.1 else z0)
        for (x, z, a, R, d, b), (_, _, rr) in zip(D, K):
            zz = z + float(0.42 * bump(np.array([x]), z)[0]); d.location = (x, 0.45, zz); b.location = (x, 0.45, zz); u = smooth((t - a) / 0.5); d.hide_render = u > 0.96; d.scale = ((1 - u) * 1.0 + 0.001, (1 - u) * 0.8 + 0.001, (1 - u) * 1.15 + 0.001); b.hide_render = rr < 0.004; b.scale = (rr, rr * 0.55, rr)
    S.camera((0, 0, -0.32), 6.2, (18, -6), (14, 14), lens=50); S.tag("AGUA", lambda t: (D[8][0], 0.46, D[8][1]), 0.05, t1=w("vapor") - 0.15, side=0, big=True, color="azul", dy=-0.12); S.tag("VAPOR", lambda t: (D[8][0], 0.46, D[8][1]), w("vapor") - 0.05, side=0, big=True, dy=-0.12)


class Brazo:
    """antebrazo y mano de pie, dedos abiertos. vol(v): v = veces su volumen (el largo no cambia, el radio crece con la raiz de v)."""

    def __init__(self, at, s=1.0, sg=1):
        self.g = empty("brazo", None, at, (0, 0, 0)); self.g.scale = (s,) * 3; k = mat("piel", 0.5, coat=0.2); u = mat("#f7d3b8", 0.35, coat=0.6); self.L = []; R = (math.pi, 0, 0)
        def d(at, r, L, ay, r2=None, p=None, un=False):
            e = empty("d", p or self.g, at, (math.pi, -ay, 0)); o = capsula(r, L, k, e, r2=r2); self.L.append(o)
            if un:
                q = ball(r * 0.72, (0, -r * 0.62, -L + r * 0.05), u, e, (1, 0.55, 1.35), low=True, n=3); self.U.append((q, r))
            return e
        self.U = []; d((0, 0, -0.62), 0.150, 0.55, 0, 0.110); self.pal = loft([(-0.13, 0, 0.085, 0.105, 2.4), (-0.04, 0, 0.098, 0.165, 2.6), (0.12, 0, 0.092, 0.198, 2.8), (0.24, 0, 0.066, 0.188, 2.6), (0.28, 0, 0.040, 0.155, 2.2)], k, self.g, 24, rot=(0, -math.pi / 2, 0))
        for i, (x, a, L) in enumerate(((0.142, 0.22, 0.29), (0.050, 0.07, 0.36), (-0.046, -0.08, 0.335), (-0.138, -0.26, 0.25))):
            d((x * sg, 0, 0.25 - 0.02 * (i in (0, 3))), 0.050, L, -a * sg, un=False)
        d((0.150 * sg, 0.03, 0.02), 0.058, 0.27, -0.80 * sg); self.m = cyl(0.185, 0.16, (0, 0, -0.62), mat("naranja", 0.75), self.g, "z", 40, 0.03)

    def vol(self, v):
        q = math.sqrt(v)
        for o in self.L:
            o.scale = (q, 1, q)
        self.pal.scale = (1 + (q - 1) * 0.10, 1 + (q - 1) * 1.7, 1 + (q - 1) * 0.55); self.m.scale = (1 + (q - 1) * 0.8,) * 2 + (1,)


def e2(S, T, P, w):   # la misma mano: normal y al doble de volumen
    stage(S, "azul", 1.7); S.floor_ob.location.z = -1.02; [cyl(0.36, 0.14, (x, 0, -0.95), mat("#dfe5ee", 0.5), None, "z", 60, 0.02) for x in (0.50, -0.50)]; A = Brazo((0.50, 0, -0.18), 1.0, 1); B = Brazo((-0.50, 0, -0.18), 1.0, -1); A.vol(1); t0, t1 = 0.0, w("doble") + 0.05; v = lambda t: 1 + smooth((t - t0) / (t1 - t0))

    @S.on
    def f(t):
        B.vol(v(t)); B.g.rotation_euler = (0, 0, 0.10 * math.sin(2.2 * t)); A.g.rotation_euler = (0, 0, 0.10 * math.sin(2.2 * t + 1))
    S.camera((0, 0, -0.10), 6.0, (13, -9), (6, 6), lens=50); S.tag("NORMAL", lambda t: (0.50, 0.3, -0.98), -1, side=0, color="blanco", dy=0.155); S.tag(lambda t: f"VOLUMEN x{v(t):.1f}", lambda t: (-0.50, 0.1, 0.52), -1, side=0, big=True, dy=-0.06)


def e3(S, T, P, w):   # el globo truena, el cuerpo no
    stage(S, "vino", 1.8); S.floor_ob.location.z = -1.16; t1 = w("aguanta") - 0.05; B = Cuerpo(None, (-0.42, 0, 0.0), 1.18); C = mat("#ff4d6d", 0.15, coat=1.0); gl = empty("globo", None, (0.62, 0.1, 0.28)); ball(0.30, (0, 0, 0), C, gl, (1, 1, 1.18)); lathe([(0.0, 0.05), (0.05, 0.0), (0.0, 0.0)], C, gl, 20, at=(0, 0, -0.40), rot=(math.pi / 2, 0, 0), closed=False); hi = tube([(0.62, 0.1, -0.12), (0.58, 0.1, -0.55), (0.64, 0.1, -1.14)], 0.008, mat("blanco", 0.6)); r = random.Random(8); Q = []
    for k in range(26):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1) * 0.6, r.gauss(0, 1))).normalized(); o = mesh("trozo", [(0, 0, 0), (0.10, 0.02, 0.03), (0.07, -0.02, 0.11), (-0.03, 0.01, 0.08)], [(0, 1, 2, 3)], C, None, sm=True, bevel=0); o.modifiers.new("s", "SOLIDIFY").thickness = 0.006; Q.append((o, d, r.uniform(1.0, 2.2), r.uniform(-9, 9)))

    @S.on
    def f(t):
        q = cl((t + 0.4) / (t1 + 0.4)); gl.scale = (0.70 + 0.62 * q ** 1.4 + 0.012 * math.sin(40 * t) * q,) * 3; hid(gl, t >= t1); u = max(0.0, t - t1); c = 1 - 0.97 * smooth(u / 0.5); hi.scale = (1, 1, c); hi.location.z = -1.14 * (1 - c)   # el hilo cae
        for o, d, v, s in Q:
            o.hide_render = t < t1 or u > 1.4; z = 0.28 + d.z * 0.30 + d.z * v * 0.30 * (1 - math.exp(-3 * u)) - 1.3 * u * u; o.location = (0.62 + d.x * (0.30 + v * 0.30 * (1 - math.exp(-3 * u))), 0.1 + d.y * 0.4, max(-1.14, z)); o.rotation_euler = (s * u * (z > -1.13), s * u, 0.7 * s)
        k = 0.62 + 0.38 * q + 0.03 * math.sin(6 * t); B.infla(k); p = smooth((t - t1) / 0.25); J = B.J; B.boca.scale = (0.9 + 0.5 * p, 0.5, 0.9 - 0.45 * p)
        for n, x in (("d", -1), ("i", 1)):
            J["hombro" + n].rotation_euler = (0.0, -x * (0.62 + 0.30 * p * abs(math.sin(5 * u))), 0); J["codo" + n].rotation_euler = (0.25, -x * 0.2, 0); J["cadera" + n].rotation_euler = (0, -x * 0.13, 0); J["rodilla" + n].rotation_euler = (0, x * 0.10, 0)
        B.g.location.z = 0.20; J["cuello"].rotation_euler = (0, 0.05 * math.sin(3 * t), 0.35 * (1 - p) + 0.12)
    S.camera((0, 0, -0.10), 6.3, (12, -10), (6, 6), lens=50); S.tag("GLOBO", lambda t: (0.62, 0.3, -0.05), -1, t1=t1, side=0, color="rojo", dy=0.155); S.tag("TU PIEL AGUANTA", lambda t: (-0.42, 0.3, -0.42), t1 + 0.02, side=0, big=True, color="verde", dy=0.215)


def e4(S, T, P, w):   # el bloque de hielo se rompe: el vacio es como un termo, casi no se lleva el calor
    noche(S, "#0e1a3a"); estrellas(80, 6); B = Cuerpo(None, (0.34, 0, -0.02), 1.10); t1 = w("instante") + 0.05; r = random.Random(3); Q = []; I = mat("#bfe8ff", 0.05, alpha=0.42, coat=1.0); xs, zs = [-0.42, -0.14, 0.14, 0.42], [-1.05, -0.62, -0.20, 0.22, 0.64, 1.06]
    for i in range(3):
        for j in range(5):
            x, z = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2; g = empty("hielo"); q = 0.05; V = [(xs[i + a] - x + r.uniform(-q, q) * (0 < i + a < 3), y, zs[j + b] - z + r.uniform(-q, q) * (0 < j + b < 5)) for y in (-0.30, 0.34) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; mesh("trozo", V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], I, g, bevel=0.012); d = Vector((x * 1.6, r.uniform(0.1, 0.8), z * 0.7)); Q.append((g, x, z, d, r.uniform(-1.6, 1.6), r.uniform(-1.6, 1.6)))
    th = empty("termometro", None, (-0.74, 0.10, -0.10)); box((0.30, 0.06, 1.36), (0, -0.05, 0.08), mat("#f4f6fa", 0.5), th, bevel=0.05); cyl(0.050, 1.02, (0, 0.0, 0.14), mat("#dfeefa", 0.1, alpha=0.5, coat=1.0), th, "z", 24); ro = mat("rojo", 0.3, emit=0.9); ball(0.095, (0, 0.01, -0.42), ro, th); col = empty("col", th, (0, 0.012, -0.38)); cyl(0.036, 1.0, (0, 0, 0.5), ro, col, "z", 20, 0.001); [box((0.06, 0.012, 0.010), (0.105, -0.015, -0.28 + 0.10 * k), mat("negro", 0.5), th, bevel=0) for k in range(10)]; H = burbujas(9, mat("#ff9a3d", 0.4, emit=2.2), None, 7, 0.026)

    @S.on
    def f(t):
        B.flota(1.3 * t + 0.4, 0.35 + 0.65 * smooth((t - t1) / 0.8)); B.infla(0.55); B.g.rotation_euler = (0, math.radians(3 * math.sin(t)), math.radians(-6)); u = max(0.0, t - t1); s = 0.35 if t < t1 else 1.0
        for k in "di":
            B.J["hombro" + k].rotation_euler.y *= s if t < t1 else lerp(0.35, 1.0, smooth(u / 0.6))
        for g, x, z, d, a, b in Q:
            e = 1 - math.exp(-1.6 * u); g.location = (0.34 + x + d.x * e * 1.3, d.y * e * 1.4, z + d.z * e * 1.2); g.rotation_euler = (a * e, b * e, 0); grow(g, 1 - smooth((u - 0.7) / 0.9)); hid(g, u > 1.6)
        col.scale = (1, 1, 0.80 - 0.012 * t)
        for o, uu, a, sc, b in H:
            q = (uu + 0.16 * t) % 1; o.location = (0.30 + a * (0.25 + 0.30 * q), 0.25 + 0.2 * q, 0.1 + b * 0.6); o.hide_render = u < 0.3; grow(o, sc * math.sin(math.pi * q))
    S.camera((0, 0, 0.0), 6.0, (12, -10), (4, 4), lens=50); S.tag("NO AL INSTANTE", lambda t: (0.30, 0.3, -0.72), t1 + 0.05, t1=w("roba") - 0.1, side=0, big=True, dy=0.20); S.tag("CASI NO BAJA", lambda t: (-0.72, 0.2, 0.42), w("roba"), side=0, big=True, color="rojo", dy=-0.10)


def e5(S, T, P, w):   # aguantar la respiracion: el aire atrapado se expande y rasga los pulmones
    stage(S, "grafito", 1.8); S.floor_ob.location.z = -1.4; G = mat("#9fd0ff", 0.12, alpha=0.13, coat=1.0); R = (0, -math.pi / 2, 0); loft([(-1.05, 0, 0.30, 0.56, 2.6), (-0.55, 0, 0.32, 0.58, 2.6), (0.10, 0, 0.33, 0.68, 2.6), (0.42, 0, 0.27, 0.72, 2.4), (0.58, 0, 0.18, 0.42, 2.2), (0.66, 0, 0.15, 0.17, 2.1), (0.86, 0, 0.14, 0.155, 2.0)], G, None, 28, rot=R); ball(0.34, (0, 0, 1.13), G, None, (0.86, 0.95, 1.05)); C = mat("#e9edf3", 0.4)
    tr = tube([(0, 0.05, 0.92), (0, 0.05, 0.36)], 0.055, C, smooth_path=False); [lathe([(0.055, -0.014), (0.068, 0.0), (0.055, 0.014)], mat("#c7cedb", 0.4), None, 24, at=(0, 0.05, 0.42 + 0.075 * k), rot=(math.pi / 2, 0, 0)) for k in range(7)]; LU = []; m1, m2 = mat("#f29aa2", 0.45, alpha=0.55, coat=0.4), mat("#c9d3e2", 0.4)
    for x in (-1, 1):
        g = empty("pulmon", None, (x * 0.12, 0.02, 0.0)); o = loft([(-0.62, 0, 0.10, 0.10, 2.2, 0), (-0.50, x * -0.20, 0.17, 0.19, 2.3), (-0.20, x * -0.20, 0.20, 0.185, 2.3), (0.10, x * -0.17, 0.18, 0.155, 2.3), (0.32, x * -0.12, 0.11, 0.10, 2.2), (0.40, x * -0.10, 0.03, 0.03, 2.0)], m1, g, 24, rot=R); tube([(-x * 0.12, 0.03, 0.36), (x * 0.05, 0.03, 0.22), (x * 0.17, 0.03, 0.02)], 0.034, m2, g)
        for a in ((0.17, 0.02, 0.24, -0.22), (0.17, 0.02, 0.10, -0.24), (0.09, 0.19, 0.20, 0.24), (0.24, -0.22, 0.28, -0.42), (0.24, -0.22, 0.16, -0.44)):
            tube([(x * a[0], 0.03, a[1]), (x * a[2], 0.03, a[3])], 0.017, m2, g, smooth_path=False)
        ra = [grieta([(x * (cx + 0.05 * (-1) ** k * (0.4 + 0.2 * k) * 0.7), 0.215 - 0.012 * abs(k - 2), cz - 0.055 * k) for k in range(5)], 0.016, mat("#8d1526", 0.4, emit=0.5), g) for cx, cz in ((0.20, 0.12), (0.25, -0.22))]; LU.append((g, x, ra))
    A = burbujas(34, mat("#7fd0ff", 0.2, emit=0.9), None, 9, 0.030); F_ = burbujas(26, mat("#ffffff", 0.2, emit=0.9, alpha=0.8), None, 12, 0.034); t1, t2 = w("aire") + 0.05, w("rompe") + 0.10; tapa = cyl(0.075, 0.05, (0, 0.05, 0.93), mat("rojo", 0.4, emit=0.6), None, "z", 32, 0.01)

    @S.on
    def f(t):
        e = smooth((t - t1) / (t2 - t1)); b = smooth((t - t2) / 0.18); k = 1 + 0.03 * math.sin(3 * t) + 0.42 * e + 0.02 * e * math.sin(38 * t) * (1 - b) - 0.10 * b
        for g, x, ra in LU:
            g.scale = (k, k, 1 + (k - 1) * 0.55); [setattr(q, "hide_render", b < 0.05) for q in ra]; [setattr(q.data, "bevel_depth", 0.004 + 0.020 * b) for q in ra]
        for i, (o, u, a, s, c) in enumerate(A):
            x = (1 if i % 2 else -1); p = 3.1 * t * (1 + 0.6 * e) + 6.28 * u; o.location = (x * (0.12 + k * (0.19 + 0.10 * a * 0.9 + 0.02 * math.sin(p))), 0.10 + 0.06 * math.cos(p), k * 0.85 * (-0.12 + 0.33 * c + 0.03 * math.sin(1.3 * p))); grow(o, s * (1 + 0.9 * e) * (1 - 0.6 * b))
        for i, (o, u, a, s, c) in enumerate(F_):
            x = (1 if i % 2 else -1); q = max(0.0, t - t2 - 0.35 * u); o.hide_render = q <= 0; h = 1 - math.exp(-1.7 * q); o.location = (x * (0.40 + 0.16 * a * h), 0.30 + 0.35 * h, (0.02 if i % 4 < 2 else -0.34) + 0.30 * c * h + 0.10 * q); grow(o, s * min(1, q * 6) * (1 - 0.45 * h))
    S.camera((0, 0, -0.02), 6.2, (16, -10), (5, 5), lens=50); S.tag("AIRE ATRAPADO", lambda t: (0.0, 0.1, 0.93), w("respiracion") - 0.1, t1=t2 - 0.05, side=0, big=True, color="rojo", dy=0.0); S.tag("SE ROMPEN", lambda t: (0.36, 0.25, -0.30), t2 + 0.05, side=0, big=True, dy=0.22)


def e6(S, T, P, w):   # sin oxigeno el cerebro se apaga en unos 10 segundos
    stage(S, "morado", 1.7); S.floor_ob.location.z = -1.3; b = brain(None, (0, 0, 0.18), 1.25); b.rotation_euler = (0, 0, math.radians(35)); t1 = w("10") + 0.12; O = burbujas(22, mat("#ff4d5e", 0.25, emit=0.8, coat=0.8), None, 4, 0.045); M_ = [m for m in {c.active_material for c in b.children_recursive if c.type == "MESH"} if m]; base = [(m, m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:]) for m in M_]; L = S.light((0.0, 1.6, 0.4), (0, 0, 0.2), 60, 0.6, (1.0, 0.75, 0.8)); k, h = clock(None, 0.34, (0, 0.55, -0.72), "naranja"); q = lambda t: 10 * cl(t / t1)

    @S.on
    def f(t):
        u = smooth((t - 0.2) / (t1 - 0.2)); b.scale = (1.25 * (1 + 0.012 * math.sin(9 * t) * (1 - u)),) * 3; b.rotation_euler = (0, 0, math.radians(35 - 5 * t)); L.data.energy = 60 * (1 - u) + 1
        for m, c in base:
            g = 0.18; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*[lerp(x, y, u * 0.85) for x, y in zip(c[:3], (0.10, 0.11, 0.20))], 1)
        for i, (o, a, x, s, z) in enumerate(O):
            p = cl((t + 0.3 - 1.25 * a) / 1.0); ang = 6.28 * a * 3 + 0.8 * t; R = 0.80 + 0.9 * p * p; o.location = (R * math.cos(ang), 0.45 + 0.1 * z, 0.18 + R * 0.72 * math.sin(ang)); grow(o, s * (1 - smooth((p - 0.4) / 0.6)))
        h(t)
    S.camera((0, 0, -0.12), 6.0, (12, -10), (5, 5), lens=50); S.tag(lambda t: f"{int(q(t) + 0.001)} SEGUNDO{'S' if int(q(t) + 0.001) != 1 else ''}", lambda t: (0, 0.6, -0.98), -1, side=0, big=True, dy=0.14)


def camara(S, back="tierra"):
    """camara de vacio en corte: cilindro de acero con costillas, cupula, mirilla, tubos y manometro. Devuelve (fn aguja, punto de la manguera)."""
    stage(S, back, 1.9); S.floor_ob.location.z = -1.32; st, dk, wh = mat("#8f9bab", 0.35, 0.65), mat("#4c5665", 0.45, 0.6), mat("#c9d2de", 0.4, 0.35); R, z0, z1, n = 0.88, -1.12, 1.06, 48; a = [math.radians(168 + 204 * k / n) for k in range(n + 1)]; ri = R - 0.05; V = [(q * math.cos(b), q * math.sin(b), z) for q, z in ((R, z0), (R, z1), (ri, z1), (ri, z0)) for b in a]; N = n + 1
    mesh("pared", V, [(j * N + i, j * N + i + 1, ((j + 1) % 4) * N + i + 1, ((j + 1) % 4) * N + i) for j in range(4) for i in range(n)] + [(0, N, 2 * N, 3 * N), (n, 3 * N + n, 2 * N + n, N + n)], wh, sm=True).data.set_sharp_from_angle(angle=0.7)
    for z in (-1.10, -0.55, 0.0, 0.55, 1.06):
        tube([(R * 1.02 * math.cos(b), R * 1.02 * math.sin(b), z) for b in a[::3]], 0.040, st, smooth_path=False)
    for x in (-1, 1):
        b = a[0] if x < 0 else a[-1]; box((0.09, 0.10, z1 - z0 + 0.1), ((R - 0.02) * math.cos(b), (R - 0.02) * math.sin(b), (z0 + z1) / 2), dk, bevel=0.015); [cyl(0.020, 0.03, ((R - 0.02) * math.cos(b), (R - 0.02) * math.sin(b) + 0.06, z0 + 0.15 + 0.27 * k), steel(), None, "y", 16) for k in range(8)]
    cyl(R + 0.05, 0.10, (0, 0, z0 - 0.05), dk, None, "z", 64, 0.01); cyl(R + 0.05, 0.09, (0, 0, z1 + 0.05), dk, None, "z", 64, 0.01); [box((1.5, 0.025, 0.02), (0, -0.55 + 0.16 * k, z0 + 0.01), st, bevel=0.003) for k in range(8)]
    e = empty("mirilla", None, (0, -ri + 0.02, 0.30)); lathe([(0.19, -0.02), (0.27, -0.02), (0.27, 0.05), (0.19, 0.05)], st, e, 48); cyl(0.20, 0.02, (0, 0.0, 0), mat("#ffe6b0", 0.2, emit=2.4), e, "y", 40); [cyl(0.014, 0.03, (0.232 * math.cos(TAU * k / 10), 0.055, 0.232 * math.sin(TAU * k / 10)), steel(), e, "y", 12) for k in range(10)]
    for x, c in ((-0.55, "rojo"), (0.55, "azul")):
        tube([(x, -0.62, z1 - 0.02), (x, -0.62, 0.62), (x * 1.18, -0.50, 0.40), (x * 1.18, -0.50, -0.6)], 0.028, mat(c, 0.4, coat=0.4))
    S.light((0, 0.9, 1.9), (0, 0, -0.2), 110, 0.9, (1.0, 0.96, 0.9)); S.light((0.3, 2.4, 0.5), (0, 0, 0.1), 45, 0.9); g, ag = gauge(None, 100, 10, 0.25, (0.60, 0.42, 0.70), "AIRE %", izq=True); return ag


def e7(S, T, P, w):   # la manguera se zafa y el aire del traje se escapa
    ag = camara(S, "tierra"); B = Cuerpo(None, (-0.10, 0.02, -0.04), 0.92, traje=True); B.J["cuello"].rotation_euler = (0, 0, 0); t1 = w("paso") - 0.05; m = mat("naranja", 0.45, coat=0.4); con_ = Vector((-0.02, 0.24, -0.08)); hs = [tube([(0, 0, 0)] * 6, 0.030, m) for _ in range(1)][0]; bo = cyl(0.045, 0.07, (0, 0, 0), steel(), None, "y", 24, 0.006); A = burbujas(34, mat("#e8f6ff", 0.4, emit=0.9, alpha=0.75), None, 3, 0.030)

    @S.on
    def f(t):
        u = max(0.0, t - t1); q = smooth(u / 0.25); lib = Vector((0.42 + 0.10 * math.sin(9 * u) * math.exp(-0.5 * u), 0.45 + 0.08 * math.cos(11 * u), -0.40 + 0.16 * math.sin(13 * u) * math.exp(-0.5 * u))); p = con_.lerp(lib, q); a = Vector((0.80, 0.10, 0.18)); pts = [a, a + Vector((-0.10, 0.12, -0.45)), a.lerp(p, 0.5) + Vector((0.08, 0.10, -0.42)), p + Vector((0.16, 0.08, -0.16)), p + Vector((0.05, 0.05, -0.02)), p]
        for b, v in zip(hs.data.splines[0].bezier_points, pts):
            b.co = v; b.handle_left_type = b.handle_right_type = "AUTO"
        bo.location = p; ag(100 * (1 - smooth((t - t1) / 0.9))); J = B.J; e = smooth(u / 0.35)
        for n, x in (("d", -1), ("i", 1)):
            J["hombro" + n].rotation_euler = (0.5 + 0.9 * e, -x * (0.30 + 0.12 * math.sin(7 * u) * e), 0); J["codo" + n].rotation_euler = (0.5 + 0.7 * e, x * 0.45 * e, 0); J["cadera" + n].rotation_euler = (0, -x * 0.12, 0); J["rodilla" + n].rotation_euler = (0, x * 0.08, 0)
        B.g.rotation_euler = (0, 0.03 * math.sin(8 * u) * e, 0.18); B.boca.scale = (0.9, 0.5, 0.9 + 0.7 * e); B.infla(0.35 * smooth(u / 1.2))
        for o, uu, x, s, z in A:
            c = (uu + 1.5 * u) % 1; o.hide_render = u <= 0.02; src = con_ if uu < 0.55 else p; d = Vector((0.55 * x - 0.1, 0.75, 0.45 * z)) * c; o.location = src + d; grow(o, s * (1 - c) * min(1, c * 7) * (1 - smooth((u - 1.2) / 1.0)) + 0.001)
    S.camera((0, 0, -0.05), 6.6, (13, -9), (7, 7), lens=50); S.tag("CÁMARA DE VACÍO", lambda t: (0, 0.9, -1.13), w("camara") - 0.1, side=0, big=True, dy=0.115)


def e8(S, T, P, w):   # la saliva hierve en la lengua
    stage(S, "vino", 1.6); S.floor_ob.location.z = -3.0; sk = mat("piel", 0.7); lp = mat("#d2606a", 0.3, coat=0.6); nn = 72; X = lambda a, r: (r * 0.98 * math.cos(a), r * 0.88 * math.sin(a) - 0.05)
    V, F = [], []; pr = [(0.74, -0.04), (0.86, 0.03), (1.10, -0.02), (1.6, -0.16), (2.4, -0.45), (4.5, -1.3)]
    for r, y in pr:
        V += [(X(TAU * k / nn, r)[0], y, X(TAU * k / nn, r)[1]) for k in range(nn)]
    F = [(i * nn + k, i * nn + (k + 1) % nn, (i + 1) * nn + (k + 1) % nn, (i + 1) * nn + k) for i in range(len(pr) - 1) for k in range(nn)]; mesh("cara", V, F, sk, sm=True); tube([(X(TAU * k / 40, 0.70)[0], 0.04, X(TAU * k / 40, 0.70)[1] * (1 + 0.03 * math.cos(2 * TAU * k / 40))) for k in range(40)], 0.105, lp, closed=True)
    pw = [(0.76, 0.0), (0.72, -0.25), (0.62, -0.60), (0.40, -0.90), (0.02, -1.0)]; mesh("dentro", [(X(TAU * k / nn, r)[0], y, X(TAU * k / nn, r)[1]) for r, y in pw for k in range(nn)], [(i * nn + k, i * nn + (k + 1) % nn, (i + 1) * nn + (k + 1) % nn, (i + 1) * nn + k) for i in range(len(pw) - 1) for k in range(nn)], mat("#6a1826", 0.6), sm=True); ball(0.09, (0, -0.72, 0.22), mat("#c9505f", 0.35, coat=0.6), None, (0.7, 0.7, 1.5)); ball(0.30, (0, 0.14, 1.24), sk, None, (1.0, 0.85, 0.85)); loft([(1.15, 0, 0.26, 0.20, 2.0, 0.05), (1.5, 0, 0.22, 0.17, 2.0, -0.02), (2.0, 0, 0.17, 0.15, 2.0, -0.12), (2.7, 0, 0.12, 0.20, 2.0, -0.30)], sk, None, 24, rot=(0, -math.pi / 2, 0)); [ball(0.20, (q * 0.24, 0.02, 1.17), sk, None, (0.85, 0.9, 0.75)) for q in (-1, 1)]; [ball(0.09, (q * 0.15, 0.27, 1.05), mat("#5b2f22", 0.9), None, (1.0, 0.8, 0.55)) for q in (-1, 1)]; dt = mat("#fbf8ee", 0.2, coat=0.9)
    for k in range(9):
        a = math.radians(90 + 13.5 * (k - 4)); x, z = X(a, 0.585); box((0.118, 0.09, 0.20), (x, -0.08 - 0.10 * abs(k - 4) / 4, z - 0.055), dt, rot=(0, math.radians(13.5 * (k - 4)) * -0.7, 0), bevel=0.030)
    LN = ball(1.0, (0, 0, 0), mat("#e8697a", 0.28, coat=0.9), None, n=5); P0 = [v.co.copy() for v in LN.data.vertices]
    for v, p in zip(LN.data.vertices, P0):
        ro = math.hypot(p.x, p.y) + 1e-6; ex = (abs(p.x / ro) ** 3 + abs(p.y / ro) ** 3 + 1e-6) ** (-1 / 3) if ro > 1e-4 else 1.0; x, y = p.x * ex * 0.50, p.y * ex * 0.55 - 0.12; z = p.z * 0.15 - 0.37 - 0.10 * cl((y - 0.05) / 0.45) ** 2 - (0.045 * math.exp(-(x / 0.06) ** 2) if p.z > 0 else 0); v.co = (x, y, z)
    LN.data.polygons.foreach_set("use_smooth", [True] * len(LN.data.polygons)); LN.data.update(); G = burbujas(46, mat("#e2f5ff", 0.04, alpha=0.50, coat=1.0), None, 21, 0.055); H = burbujas(16, mat("#ffffff", 0.9, alpha=0.30), None, 5, 0.10); t1 = w("saliva")

    @S.on
    def f(t):
        k = 0.25 + 0.75 * smooth((t - t1 + 0.4) / 0.8)
        for i, (o, u, a, s, c) in enumerate(G):
            q = (u + (0.55 + 0.35 * u) * t) % 1; x, y = 0.38 * a, 0.02 + 0.30 * c; z = -0.37 + 0.15 * math.sqrt(max(0.02, 1 - (x / 0.46) ** 2 - ((y + 0.12) / 0.62) ** 2)) - 0.10 * cl((y - 0.05) / 0.45) ** 2; o.location = (x + 0.012 * math.sin(9 * t + i), y, z + 0.012 + 0.16 * max(0, q - 0.55)); o.hide_render = i > 46 * k; grow(o, s * k * (smooth(q / 0.5) if q < 0.86 else max(0.0, (1 - q) / 0.14)))
        for o, u, a, s, c in H:
            q = (u + 0.42 * t) % 1; o.location = (0.32 * a + 0.05 * math.sin(4 * q + a), 0.15 + 0.25 * q, -0.22 + 0.75 * q); grow(o, s * (0.4 + 1.1 * q) * math.sin(math.pi * q) * k)
        LN.location = (0, 0, 0.012 * math.sin(5 * t))
    S.camera((0, 0, -0.05), 5.0, (12, -10), (12, 12), lens=50); S.tag("SALIVA HIRVIENDO", lambda t: (0, 0.35, -0.42), t1 - 0.05, side=0, big=True, dy=0.21)


def e9(S, T, P, w):   # vuelve el aire: se levanta ileso
    ag = camara(S, "verde"); B = Cuerpo(None, (0, 0, 0), 0.92, traje=True); t1, t2 = w("aire") - 0.25, w("ileso") - 0.15; A = burbujas(60, mat("#8fd8ff", 0.3, emit=1.3), None, 14, 0.028)

    @S.on
    def f(t):
        k = smooth((t - t1 - 0.1) / (t2 - t1)); p = smooth((t - t2 + 0.15) / 0.35); ag(100 * smooth((t - t1) / 0.8)); J = B.J; ca, ro = 1.95 * (1 - k), -2.1 * (1 - k); B.g.location = (-0.02, 0.10, -1.10 + 0.92 * (0.435 + 0.36 * math.cos(ca) + 0.36 * math.cos(ca + ro))); B.g.rotation_euler = (0, 0, 0.15); B.J["cuello"].rotation_euler = (-0.55 * (1 - k), 0, 0); B.ojos(smooth((t - t1) / 0.4)); B.boca.scale = (0.9 + 0.7 * p, 0.5, 0.35 + 0.35 * p); B.infla(0.35 * (1 - k))
        for n, x in (("d", -1), ("i", 1)):
            J["cadera" + n].rotation_euler = (1.95 * (1 - k), -x * 0.13, 0); J["rodilla" + n].rotation_euler = (-2.1 * (1 - k), x * 0.08, 0); J["pie" + n].rotation_euler = (0.15 * (1 - k), 0, 0); J["hombro" + n].rotation_euler = (0.4 * (1 - p), -x * lerp(0.22, 2.55 + 0.12 * math.sin(9 * t), p), 0); J["codo" + n].rotation_euler = (0.5 * (1 - p), 0, 0)
        for i, (o, u, a, s, c) in enumerate(A):
            q = (u + 0.62 * max(0, t - t1)) % 1; x = -0.55 if i % 2 else 0.55; ang = 5 * q + 6.28 * u; r = 0.08 + 0.42 * q; o.location = (x * (1 - 0.6 * q) + r * math.sin(ang) * 0.7, -0.15 + 0.45 * q + 0.1 * c, 0.95 - 1.9 * q); o.hide_render = t < t1; grow(o, s * math.sin(math.pi * q) * smooth((t - t1) / 0.3))
    S.camera((0, 0, -0.05), 6.6, (11, -9), (7, 7), lens=50); S.tag("VUELVE EL AIRE", lambda t: (0, 0.9, -1.13), t1, t1=t2 - 0.05, side=0, big=True, color="azul", dy=0.115); S.tag("ILESO", lambda t: (0, 0.9, -1.13), t2 + 0.02, side=0, big=True, color="verde", dy=0.115)


def bucle(S, T, P, w):
    toma(S, -T, T)
