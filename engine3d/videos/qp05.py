"""qp05: arena movediza (corto). Densidad 2 contra 1 -> flotas hasta la cintura; al patalear se vuelve liquida, luego se compacta; sacar un pie a 1 cm/s = levantar un coche;
salir: de espaldas, piernas despacio, entra agua. El peligro real es la marea. La ultima escena es la toma del inicio en tiempo negativo."""
from qp01 import burbujas
from qp04 import flojo, parado
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import numpy as np
import random

T0 = 117 / 24
AR, AR2, AGUA = "#e0b06a", "#b9803f", "#3f9be8"
_N = [0]


def granos(c, rough=0.95, alpha=1.0, k=0.45, esc=55.0, coat=0.0):
    """arena: color con manchitas y relieve de grano."""
    _N[0] += 1; m = mat(c, rough, 0.0, 0.0, alpha, coat + 0.0001 * _N[0]); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = esc; n.inputs["Detail"].default_value = 3.0; r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value, r.inputs["From Max"].default_value, r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 0.35, 0.65, 1 - k, 1 + k * 0.35
    h = nt.nodes.new("ShaderNodeVectorMath"); h.operation = "SCALE"; h.inputs[0].default_value = srgb(c); nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs["Value"]); nt.links.new(r.outputs[0], h.inputs["Scale"]); nt.links.new(h.outputs[0], b.inputs["Base Color"]); bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.35; bu.inputs["Distance"].default_value = 0.01; nt.links.new(n.outputs[0], bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"]); return m


class Arena(Sea):
    """bloque de arena movediza en corte: arriba opaca, el frente deja ver las piernas."""

    def __init__(self, w=3.6, d=0.95, z=-0.55, y=-0.12, alpha=0.50, top=AR, side=AR2, nx=150, ny=26):
        super().__init__(w, d, nx, ny, None, top, side, alpha, (0, y, z)); self.o.data.materials[0], self.o.data.materials[1] = granos(top, 0.55, coat=0.35), granos(side, 0.8, alpha, 0.30, 38); self.z = z; self.y0 = y; self.atras = box((w, 0.04, 3.2), (0, y - d / 2 + 0.03, z - 0.06 - 1.6), granos('#a87437', 0.9, k=0.25, esc=24), None, bevel=0)

    def onda(self, t, x0=0.0, a=0.05, hoyo=0.06, r0=0.20, fondo=-1.9, extra=None):
        def f(X, Y):
            r = np.hypot(X - x0, (Y + self.y0) * 1.1); z = -hoyo * np.exp(-((r - r0) / 0.16) ** 2) + a * np.exp(-1.9 * r) * np.sin(13 * r - 9 * t) + 0.012 * np.sin(3.1 * X + 1.0) * np.cos(4 * Y); return z + (extra(X, Y) if extra is not None else 0)
        self.set(f, fondo)


def base(S, back, z, u=2.4):
    stage(S, back, u); S.floor_ob.location.z = z


def mata(at, s=1.0, seed=1, c="#7fae4e"):
    r = random.Random(seed); g = empty("mata", None, at); m = mat(c, 0.8)
    for k in range(9):
        a = TAU * k / 9 + r.uniform(-0.3, 0.3); q = r.uniform(0.10, 0.20) * s; h = r.uniform(0.18, 0.34) * s; tube([(0, 0, 0), (0.35 * q * math.cos(a), 0.35 * q * math.sin(a), h * 0.7), (q * math.cos(a), q * math.sin(a), h)], 0.010 * s, m, g)
    return g


def letrero(at, s=1.0, rz=0.0):
    g = empty("letrero", None, at, (0, 0, rz)); g.scale = (s,) * 3; ma = mat("madera", 0.8); box((0.07, 0.05, 1.0), (0, 0, 0.10), ma, g, bevel=0.008); box((0.62, 0.05, 0.40), (0, 0.035, 0.52), mat("#e8b23a", 0.6), g, bevel=0.02); box((0.035, 0.012, 0.17), (0, 0.066, 0.57), mat("negro", 0.5), g, bevel=0.006); ball(0.024, (0, 0.066, 0.435), mat("negro", 0.5), g, (1, 0.4, 1)); return g


def hunde(B, z, d, s, x=0.0, y=0.0):
    B.g.location = (x, y, z + 1.15 * s - d * s)


def patea(B, t, k, f=11.0):
    for n, x in (("d", -1), ("i", 1)):
        q = math.sin(f * t + (0 if x < 0 else math.pi)); B.J["cadera" + n].rotation_euler = (0.55 * k * q + 0.10 * k, -x * 0.08, 0); B.J["rodilla" + n].rotation_euler = (-k * (0.45 + 0.40 * math.sin(f * t + 0.9 + (0 if x < 0 else math.pi))), 0, 0)


def brazos(B, t, k, f=10.0):
    """k = 0 abajo, 1 = arriba manoteando."""
    for n, x in (("d", -1), ("i", 1)):
        B.J["hombro" + n].rotation_euler = (0.25 * k * math.sin(f * t + x), -x * lerp(0.16, 2.05 + 0.32 * math.sin(f * t + 1.3 * x), k), 0); B.J["codo" + n].rotation_euler = (0.25 + 0.35 * k + 0.25 * k * math.sin(f * 1.1 * t + x), 0, 0)


def splash(Ch, u, x0, z0, v=0.8, y=0.1):
    for i, (o, uu, x, s, z) in enumerate(Ch):
        c = (u + uu) % 1 if u >= 0 else -1; a = math.pi * (i + 0.5) / len(Ch); o.hide_render = c < 0; o.location = (x0 + (0.22 + v * c * (0.4 + 0.6 * uu)) * math.cos(a), y + 0.25 * x * c, z0 + v * 1.25 * c * math.sin(a) * (0.5 + 0.5 * uu) - 1.1 * v * c * c); grow(o, s * (1 - 0.8 * c))


S0, ZA = 0.98, -0.62


def hondo(g):   # pies bajo la superficie (en unidades del cuerpo): entra caminando, se hunde y se queda en la cintura
    if g < -1.9:
        return 0.0
    if g < 2.0:
        k = (g + 1.9) / 3.9; return 0.99 * (1 - (1 - k) ** 1.7)
    u = g - 2.0; return 0.95 + 0.04 * math.cos(3.4 * u) * math.exp(-0.5 * u)


def toma(S, off, T):
    base(S, "azul", -3.7); A = Arena(4.4, 1.5, ZA, -0.35, 0.42); B = Cuerpo(None, (0, 0, 0), S0, c="naranja", pant="#2b3f66"); Ch = burbujas(40, granos(AR, 0.9), None, 4, 0.020); letrero((-0.86, -0.62, ZA + 0.36), 0.86, -0.10); mata((0.95, -0.70, ZA - 0.02), 1.3, 2); mata((0.70, -0.92, ZA - 0.02), 1.0, 5); mata((-1.18, -0.80, ZA - 0.02), 1.1, 7); S.light((0.3, 2.8, 0.9), (0, 0, 0), 60, 1.2); r = random.Random(4); P_ = [(ball(r.uniform(0.018, 0.04), (0, 0, 0), granos("#8c5f2e", 0.9, k=0.2), None, low=True, n=2), r.uniform(-1.3, 1.3), r.uniform(-0.3, 0.32), r.uniform(-1.7, -0.25), r.random()) for _ in range(46)]

    @S.on
    def f(t):
        g = t + off; d = hondo(g); mov = 1.0 if g < 2.0 else max(0.0, 1 - (g - 2.0) / 0.45); ent = smooth((g + 2.0) / 0.5); k = ent * mov
        x = 0.42 * (1 - smooth((g + 3.1) / 1.2)) ; hunde(B, ZA, d, S0, x, 0.02); B.g.rotation_euler = (0.05 * math.sin(6 * g) * k, 0.07 * math.sin(7.3 * g) * k, 0.12 * math.sin(1.3 * g) * (1 - k))
        brazos(B, g, k); patea(B, g, 0.55 * k)
        if g < -1.9:
            c = 1 - ent; q = math.sin(9 * g) * c * (1 - smooth((g + 2.4) / 0.4)); [setattr(B.J["cadera" + n], "rotation_euler", (0.42 * q * x_, 0, 0)) for n, x_ in (("d", -1), ("i", 1))]
        if g > 2.0:   # se da cuenta: ya no baja
            q = smooth((g - 2.3) / 0.5)
            for n, x_ in (("d", -1), ("i", 1)):
                B.J["hombro" + n].rotation_euler = (0.30 * q, -x_ * lerp(2.05 + 0.32 * math.sin(10 * g + 1.3 * x_), 0.95 + 0.05 * math.sin(3 * g), q), 0); B.J["codo" + n].rotation_euler = (0.5, 0, 0)
        B.J["cuello"].rotation_euler = (lerp(0.0, 0.35 * smooth((g - 2.2) / 0.4) * (1 - smooth((g - 3.4) / 0.4)), 1), 0.10 * math.sin(5 * g) * k, 0.10 * math.sin(2.1 * g)); s = smooth((g - 3.4) / 0.4); B.boca.scale = (lerp(0.7 + 0.5 * k, 1.5, s), 0.5, lerp(0.35 + 1.1 * k, 0.55, s)); B.ojos(1.0 + 0.12 * k)
        A.onda(g, x, 0.018 + 0.040 * k, 0.05 * min(1, d * 3), 0.20, -3.0)
        for i, (o, uu, a, s_, b) in enumerate(Ch):
            c = (g * 1.5 + uu + 9) % 1; n = math.pi * (i + 0.5) / 40; o.hide_render = i > 40 * k; o.location = (x + (0.20 + 0.75 * c * (0.4 + 0.6 * uu)) * math.cos(n), 0.10 + 0.25 * a * c, ZA + 0.75 * c * math.sin(n) * (0.5 + 0.5 * uu) - 0.75 * c * c); grow(o, s_ * (1 - 0.7 * c))
        for o, px, py, pz, uu in P_:
            o.location = (px + 0.05 * k * math.sin(5 * g + 9 * uu), py, ZA + pz + 0.04 * k * math.sin(7 * g + 7 * uu))
    az = lambda g: 11 - 14 * g / T0
    S.camera((0, 0, -0.10), 6.0, (az(off), az(off + T)), (7, 7), lens=50); S.tag("ARENA MOVEDIZA", lambda t: (0, 0.42, ZA - 0.62), -1.75 - off, t1=1.98 - off, side=0, big=True, color="rojo", dy=0.175); S.tag("NO TE TRAGA", lambda t: (0, 0.42, ZA - 0.62), 2.06 - off, t1=3.06 - off, side=0, big=True, color="verde", dy=0.175); S.tag("HASTA LA CINTURA", lambda t: (0.0, 0.42, ZA), 3.16 - off, side=0, big=True, dy=0.335)


def e0(S, T, P, w):
    toma(S, 0.0, T)


def cubo_yo(parent, a, at):
    g = empty("yo", parent, at); box((a, a, a), (0, 0, 0), mat("piel", 0.5, coat=0.15), g, bevel=0.035)
    for x in (-1, 1):
        ball(0.052, (x * 0.10, a / 2, 0.05), mat("#ffffff", 0.25, coat=0.8), g, (0.95, 0.5, 1.15), low=True, n=3); ball(0.025, (x * 0.10, a / 2 + 0.020, 0.05), mat("negro", 0.2, coat=1.0), g, (1, 0.6, 1.1), low=True, n=3)
    ball(0.045, (0, a / 2, -0.085), mat("#7a2430", 0.5), g, (1.3, 0.3, 0.55), low=True, n=3); return g


def e1(S, T, P, w):   # balanza: 1 cubo de arena = 2 cubos del mismo tamaño de ti
    base(S, "petroleo", -1.50); st, na = steel(), mat("laton", 0.3, 0.7); lathe([(0.0, -0.06), (0.46, -0.06), (0.46, 0.0), (0.20, 0.06), (0.0, 0.08)], na, None, 56, at=(0, -0.1, -1.44), rot=(math.pi / 2, 0, 0), closed=False); cyl(0.045, 1.95, (0, -0.1, -0.45), na, None, "z", 28); H = 0.52; V = empty("viga", None, (0, -0.1, H)); box((1.62, 0.07, 0.09), (0, 0, 0), na, V, bevel=0.02); cyl(0.09, 0.16, (0, 0, 0), st, V, "y", 36, 0.01); PL = []; a = 0.42
    for x in (0.74, -0.74):
        g = empty("plato", None); lathe([(0.0, 0.0), (0.33, 0.0), (0.37, 0.05), (0.35, 0.05), (0.31, 0.02), (0.0, 0.02)], st, g, 48, rot=(math.pi / 2, 0, 0), closed=False); [tube([(0.34 * math.cos(q), 0.34 * math.sin(q), 0.04), (0, 0, 1.12)], 0.008, na, g, smooth_path=False) for q in (0.5, 2.6, 4.7)]; PL.append((g, x))
    ar = box((a, a, a), (0, 0, 0.02 + a / 2), granos(AR, 0.95), PL[0][0], bevel=0.012); y1 = cubo_yo(PL[1][0], a, (0, 0, 0.02 + a / 2)); y2 = cubo_yo(PL[1][0], a, (0, 0, 0)); t1 = max(0.35, w("doble") - 0.10)

    @S.on
    def f(t):
        u = t - t1 - 0.32; q = 0.30 * (1 - smooth(u / 0.35)) if u > 0 else 0.30; q += 0.07 * math.sin(11 * max(0, u - 0.3)) * math.exp(-3.5 * max(0, u - 0.3)) + 0.012 * math.sin(4 * t); V.rotation_euler = (0, q, 0)
        for g, x in PL:
            g.location = (x * math.cos(q), -0.1, H - x * math.sin(q) - 1.12); g.rotation_euler = (0, 0.03 * math.sin(4 * t), 0)
        k = cl((t - t1) / 0.32); y2.hide_render = t < t1; hid(y2, t < t1); y2.location = (0, 0, 0.02 + 1.5 * a + 0.34 * (1 - k * k)); q2 = lerp(0.35, 1, min(1, k * 2)); y2.scale = (q2,) * 3
    S.camera((0, 0, -0.35), 5.6, (9, -7), (5, 5), lens=50); S.tag("ARENA: 2", lambda t: (PL[0][0].location.x, 0.3, PL[0][0].location.z - 0.02), 0.05, side=0, big=True, dy=0.165); S.tag("TÚ: 1", lambda t: (PL[1][0].location.x, 0.3, PL[1][0].location.z - 0.02), 0.05, side=0, big=True, color="azul", dy=0.165)


def e2(S, T, P, w):   # una mano lo empuja y sale como corcho
    base(S, "vino", -3.7); A = Arena(4.4, 1.5, ZA, -0.35, 0.42); B = Cuerpo(None, (0, 0, 0), 0.94, c="verde", pant="#33405c"); ho = hand(None, (0, 0, 0), 0.62); cyl(0.18, 3.0, (-0.13, -0.80, 3.55), mat('#24406e', 0.8), ho, 'z', 40).rotation_euler = (0.23, 0, 0); fl = [flecha((x, 0.30, ZA - 1.20), (x, 0.30, ZA - 0.62), 0.045, mat("verde", 0.4, emit=0.9)) for x in (-0.52, 0.52)]; Ch = burbujas(30, granos(AR, 0.9), None, 9, 0.022); t1 = w("completo") - 0.42; S.light((0.3, 2.8, 0.9), (0, 0, 0), 60, 1.2)

    @S.on
    def f(t):
        u = t - t1; e = 0.30 * smooth((t - 0.10) / 0.7); d = 0.95 + (e if u < 0 else 0.30 * math.cos(8.5 * u) * math.exp(-3.0 * u)); hunde(B, ZA, d, 0.94); q = 1 - smooth(u / 0.3) if u > 0 else 1.0
        parado(B, t, 0.35 + 0.35 * q); B.J["cuello"].rotation_euler = (0.18 * q * smooth(t / 0.4), 0, 0.08 * math.sin(3 * t)); B.ojos(lerp(1.0, 0.55, q * smooth(t / 0.5))); B.boca.scale = (lerp(1.7, 0.8, q), 0.5, lerp(0.9, 0.5, q)); top = ZA + (1.15 - d + 0.31 + 0.215 + 0.185) * 0.94
        ho.location = (0.0, 0.0, top + (0.0 if u < 0 else 2.3 * smooth(u / 0.40)) + 0.10 * (1 - smooth(t / 0.12)) - 0.02); A.onda(t, 0, 0.022 + 0.05 * math.exp(-2.5 * max(0, u)) * (u > 0), 0.05, 0.20, -3.0)
        for i, o in enumerate(fl):
            k = 0.75 + 0.35 * smooth((t - 0.2) / 0.6) + 0.05 * math.sin(12 * t); grow(o, k)
        splash(Ch, u / 0.8 if 0 < u < 0.8 else -1, 0, ZA, 0.75) if u < 0.8 else [setattr(o, "hide_render", True) for o, *_ in Ch]
        for i, (o, uu, *_r) in enumerate(Ch):
            if 0 < u < 0.8:
                c = u / 0.8; n = math.pi * (i + 0.5) / 30; o.location = ((0.2 + 0.8 * c * (0.4 + uu)) * math.cos(n), 0.15, ZA + 0.9 * c * math.sin(n) * (0.4 + uu) - 1.0 * c * c); grow(o, 1.2 * (1 - c))
    S.camera((0, 0, -0.10), 6.0, (-9, 6), (6, 6), lens=50); S.tag("TE EMPUJA HACIA ARRIBA", lambda t: (0, 0.42, ZA - 0.70), 0.15, side=0, big=True, color="verde", dy=0.175)


def campo(n, x0, x1, z0, z1, y, r, seed, m):
    g = random.Random(seed); L = []
    for i in range(n):
        L.append((ball(r * g.uniform(0.75, 1.2), (0, 0, 0), m[i % len(m)], None, low=True, n=2), g.uniform(x0, x1), g.uniform(z0, z1), y + g.uniform(-0.10, 0.10), g.random()))
    return L


def e3(S, T, P, w):   # quieto: granos quietos. patalea: todo fluye y baja
    base(S, "tierra", -3.7); z = -0.38; A = Arena(4.4, 1.5, z, -0.35, 0.34); s = 0.98; B = Cuerpo(None, (0, 0, 0), s, c="azul", pant="#7a3b2a"); G = campo(330, -1.35, 1.35, -1.85, -0.08, -0.28, 0.034, 5, [granos(c, 0.9, k=0.15) for c in ("#f0c987", "#d49a52", "#a8713a")]); G2 = campo(60, -1.3, 1.3, -1.85, -0.10, 0.30, 0.030, 8, [granos("#f3d29a", 0.9, k=0.15)]); t1, t2 = w("pataleas") - 0.12, w("liquida") - 0.1; Ch = burbujas(30, granos(AR, 0.9), None, 9, 0.020); li = mat(AGUA, 0.15, alpha=0.55, coat=0.8); W_ = campo(80, -1.0, 1.0, -1.75, -0.12, 0.02, 0.040, 11, [li]); S.light((0.3, 2.8, 0.6), (0, 0, -0.6), 70, 1.4); F_ = flecha((0.72, 0.34, z - 0.15), (0.72, 0.34, z - 0.75), 0.05, mat("rojo", 0.4, emit=0.9)); Fi = np.zeros(1)

    @S.on
    def f(t):
        k = smooth((t - t1) / 0.3); u = max(0.0, t - t1); d = 0.62 + 0.36 * smooth(u / (T - t1 - 0.1)) ; hunde(B, z, d, s, 0, 0.02); patea(B, t, 0.85 * k, 12); brazos(B, t, 0.25 + 0.60 * k); B.g.rotation_euler = (0, 0.05 * math.sin(8 * t) * k, 0); B.J["cuello"].rotation_euler = (0.35 * (1 - k), 0.1 * math.sin(6 * t) * k, 0); B.boca.scale = (0.8 + 0.5 * k, 0.5, 0.4 + 1.0 * k); A.onda(t, 0, 0.006 + 0.055 * k, 0.05, 0.20, -3.0)
        for L, am in ((G, 1.0), (G2, 0.7)):
            for o, x, zz, y, uu in L:
                q = math.exp(-1.1 * abs(x)) * k * am; r_ = 3.0 * u + TAU * uu; o.location = (x + 0.20 * q * math.sin(r_ * 1.3 + 4 * zz), y, z + max(-1.95, zz + 0.16 * q * math.cos(r_ * 1.5 + 5 * x) - 0.03 * q))
        fl = smooth((t - t2) / 0.4)
        for o, x, zz, y, uu in W_:
            o.hide_render = fl < 0.02; o.location = (x + 0.22 * math.sin(2.6 * t + TAU * uu), 0.10 + y, z + zz * 0.95 + 0.14 * math.cos(3.1 * t + TAU * uu)); grow(o, fl * (0.7 + 0.6 * uu))
        for i, (o, uu, a, s_, b) in enumerate(Ch):
            c = (1.6 * t + uu) % 1; n = math.pi * (i + 0.5) / 30; o.hide_render = i > 30 * k; o.location = ((0.20 + 0.75 * c * (0.4 + 0.6 * uu)) * math.cos(n), 0.12, z + 0.75 * c * math.sin(n) * (0.5 + 0.5 * uu) - 0.75 * c * c); grow(o, s_ * (1 - 0.7 * c))
        q = pop(t, w("bajas") - 0.15, 0.3); grow(F_, q); hid(F_, q <= 0.001)
    S.camera((0, 0, -0.14), 6.0, (9, -8), (4, 4), lens=50); X = lambda t: (0, 0.42, z - 0.95); S.tag("QUIETO: FIRME", X, 0.10, t1=t1, side=0, big=True, color="verde", dy=0.170); S.tag("SI PATALEAS: LÍQUIDA", X, t1 + 0.1, side=0, big=True, color="rojo", dy=0.170)


def piernas(parent=None, pant="#2b3f66", s=1.0):
    g = empty("piernas", parent); g.scale = (s,) * 3; sk, pa = mat("piel", 0.5, coat=0.15), mat(pant, 0.8)
    for x in (-0.17, 0.17):
        capsula(0.135, 1.9, pa, g, (x, 0, 2.25), r2=0.135); lathe([(0.128, 0), (0.150, 0.02), (0.150, 0.10), (0.128, 0.12)], mat("#1f2e4d", 0.85), g, 40, at=(x, 0, 0.32), rot=(math.pi / 2, 0, 0)); capsula(0.098, 0.72, sk, g, (x, 0, 0.36), r2=0.072); ball(0.115, (x, 0.07, -0.42), sk, g, (0.80, 1.75, 0.72)); [ball(0.034 - 0.003 * k, (x + (0.055 - 0.028 * k) * (1 if x > 0 else -1) * -1, 0.255 - 0.006 * k, -0.435), sk, g, low=True, n=3) for k in range(5)]
    return g


def e4(S, T, P, w):   # acercamiento a las piernas: los granos se cierran y el agua sube
    base(S, "grafito", -2.3); L = piernas(None, s=1.05); L.location = (0, 0, -0.05); r = random.Random(6); ms = [granos(c, 0.9, k=0.15) for c in ("#e9bd78", "#c98f49", "#9c6733")]; G = []; t1, t2 = w("compacta") - 0.45, w("piernas") + 0.1; ra = 0.062; row = 0; zz = -1.62
    while zz < 0.42:   # acomodo hexagonal final (compacto) alrededor de las piernas
        x = -1.30 + (row % 2) * ra
        while x < 1.32:
            for y in (0.02, -0.16):
                en = any(abs(x - px) < 0.155 and zz > -0.53 for px in (-0.18, 0.18))
                if not (en and y > -0.1):
                    G.append((ball(ra * r.uniform(0.94, 1.03), (0, 0, 0), ms[r.randrange(3)], None, low=True, n=3), x, y, zz, r.uniform(-1, 1), r.uniform(-1, 1), r.random()))
            x += 2 * ra
        zz += ra * 1.74; row += 1
    ag = Sea(3.2, 0.75, 90, 10, None, "#4aa8ea", "#2f86d6", 0.62, (0, -0.12, 0)); C = (0, 0, -0.35); fl = [(flecha((s * 1.02, 0.30, z), (s * 0.52, 0.30, z), 0.048, mat("naranja", 0.4, emit=0.9)), s) for s in (-1, 1) for z in (-0.18, -0.72)]; S.light((0.2, 2.8, 0.3), (0, 0, -0.3), 60, 1.4)

    @S.on
    def f(t):
        k = smooth((t - t1) / (t2 - t1)); a = 1 - k
        for o, x, y, z, u, v, q in G:
            e = 1 + 0.13 * a; o.location = (x * (1 + 0.16 * a) + 0.055 * a * u + 0.035 * a * math.sin(3 * t + 6 * q), y + 0.03 * a * v, -1.62 + (z + 1.62) * e + 0.05 * a * v + 0.035 * a * math.cos(3.4 * t + 6 * q))
        top = 0.40 + 0.56 * a * 0.93; w1 = 0.40 + 0.20 * k; ag.set(lambda X, Y: w1 + 0.06 * a + 0.014 * np.sin(6 * X - 5 * t) + 0.008 * np.sin(11 * X + 4 * t + 3 * Y), 0.44 - 0.02 * k if k > 0.35 else w1 - 0.02); ag.o.hide_render = k < 0.35
        L.rotation_euler = (0, 0.05 * math.sin(7 * t) * a, 0)
        for i, (o, s) in enumerate(fl):
            p = pop(t, t1 + 0.25 + 0.05 * i, 0.3); grow(o, p * (1 + 0.06 * math.sin(10 * t))); hid(o, p <= 0.001)
    S.camera((0, 0, -0.12), 4.6, (10, -8), (4, 4), lens=50); S.tag("ARENA COMPACTA", lambda t: (0, 0.3, -0.95), t1 + 0.25, side=0, big=True, dy=0.165)


def e5(S, T, P, w):   # el pie sube 1 cm por segundo; del otro lado de la polea cuelga un coche
    base(S, "azul", -2.15); z = -0.86; box((0.86, 0.78, 0.03), (-0.56, 0, z - 1.045), granos("#a87437", 0.9, k=0.25, esc=24), None, bevel=0); A = Arena(0.86, 0.80, 0, 0, 0.27, nx=70, ny=18); A.o.location = (-0.56, 0, z); A.y0 = 0; A.atras.scale = (1, 1, 1.0 / 3.2); A.atras.location = (-0.56, -0.37, z - 0.56); m = steel(); cb = mat("#c6cfdb", 0.3, 0.8); vg = mat("#e8a23a", 0.45, 0.2); H = 0.60
    box((2.04, 0.14, 0.12), (0.0, -0.10, H + 0.20), vg, None, bevel=0.015); [box((0.10, 0.12, 3.0), (x, -0.42, H - 1.25), vg, None, bevel=0.012) for x in (-1.04, 1.04)]; [box((0.10, 0.46, 0.10), (x, -0.24, H + 0.20), vg, None, bevel=0.01) for x in (-1.0, 1.0)]; R = 0.13; xs = (-0.56, 0.52); RU = []
    for x in xs:
        e = empty("polea", None, (x + (R if x < 0 else -R), 0.02, H)); lathe([(0.03, 0.05), (R + 0.02, 0.05), (R - 0.005, 0.0), (R + 0.02, -0.05), (0.03, -0.05)], mat("rojo", 0.4, 0.2), e, 44); [box((R * 1.5, 0.108, 0.022), (0, 0, 0), m, e, rot=(0, q, 0), bevel=0.003) for q in (0.4, 0.4 + math.pi / 2)]; box((0.05, 0.03, 0.26), (x + (R if x < 0 else -R), 0.09, H + 0.11), m, None, bevel=0.005); RU.append(e)
    tube([(xs[0] + R, 0.02, H + R), (xs[1] - R, 0.02, H + R)], 0.014, cb, None, smooth_path=False); ang = [math.pi / 2 * k / 8 for k in range(9)]; tube([(xs[0] + R - R * math.sin(a), 0.02, H + R * math.cos(a)) for a in ang], 0.014, cb, None, smooth_path=False); tube([(xs[1] - R + R * math.sin(a), 0.02, H + R * math.cos(a)) for a in ang], 0.014, cb, None, smooth_path=False)
    s = 0.66; B = Cuerpo(None, (0, 0, 0), s, c="naranja", pant="#2b3f66"); [tube([(x, 0.0, 0.12), (x * 0.95, 0.145, 0.10), (x * 0.6, 0.12, 0.28), (0.0, -0.10, 0.40)], 0.016, mat("amarillo", 0.6), B.g) for x in (-0.17, 0.17)]; c1, c2 = tube([(xs[0], 0.02, H), (xs[0], 0.02, 0)], 0.014, cb, None, smooth_path=False), tube([(xs[1], 0.02, H), (xs[1], 0.02, 0)], 0.014, cb, None, smooth_path=False); K = empty("carga"); Q, cu, ru = coche(K, (0, 0, -0.95), 0.46, "rojo"); [tube([(0, 0.02, -0.18), (x, y, zz), (x, y * 1.35, zz - 0.10)], 0.010, cb, K, smooth_path=False) for x, zz in ((-0.30, -0.70), (0.34, -0.62)) for y in (-0.15, 0.17)]; lathe([(0.045, -0.012), (0.065, 0), (0.045, 0.012), (0.03, 0)], m, K, 28, at=(0, 0.02, -0.13))
    RG = empty("regla", None, (-0.94, 0.41, z)); box((0.12, 0.02, 0.66), (0, 0, 0.33), mat("crema", 0.6), RG, bevel=0.006); [box((0.07 if k % 5 == 0 else 0.04, 0.008, 0.008), (-0.025 if k % 5 == 0 else -0.04, 0.013, 0.05 * k + 0.02), mat("negro", 0.6), RG, bevel=0) for k in range(13)]; ma = box((0.15, 0.03, 0.018), (0, 0.02, 0), mat("rojo", 0.4, emit=0.8), RG, bevel=0.003); S.light((0.3, 2.8, 0.6), (0, 0, -0.2), 60, 1.4)

    @S.on
    def f(t):   # misma velocidad en los dos lados de la cuerda
        d = 0.022 * t; ti = 0.004 * math.sin(38 * t); B.g.location = (xs[0] + ti, -0.02, z - 0.42 + 1.15 * s + d); parado(B, t, 0.3); zc = 0.24 - d; B.g.rotation_euler = (0, 0, 0.10 + 0.04 * math.sin(2 * t)); B.J["caderai"].rotation_euler = (1.25 + 0.06 * math.sin(6 * t), -0.25, 0); B.J["rodillai"].rotation_euler = (-1.5, 0, 0); B.J["caderad"].rotation_euler = (0, 0, 0); B.J["cuello"].rotation_euler = (0.15, 0.06 * math.sin(3 * t), -0.35); B.ojos(0.75 + 0.25 * math.sin(2.2 * t)); B.boca.scale = (1.5, 0.5, 0.6 + 0.2 * math.sin(9 * t))
        K.location = (xs[1], 0, zc); K.rotation_euler = (0, 0.020 * math.sin(2.2 * t), 0.10 * math.sin(1.1 * t)); c1.data.splines[0].points[1].co = (xs[0], -0.06, B.g.location.z + 0.40 * s, 1); c2.data.splines[0].points[1].co = (xs[1], 0.02, zc - 0.10, 1); [setattr(e, "rotation_euler", (0, d / R, 0)) for e in RU]; ma.location.z = 0.12 + d
        A.onda(t, 0.10 * s, 0.010, -0.04, 0.10, -1.05)
    S.camera((0, 0, -0.22), 5.9, (8, -7), (4, 4), lens=50); S.tag("1 CM POR SEGUNDO", lambda t: (xs[0], 0.42, z - 0.45), w("centimetro") - 0.1, t1=w("fuerza") - 0.05, side=0, big=True, color="amarillo", dy=0.165); S.tag("= LEVANTAR UN COCHE", lambda t: (xs[1], 0.3, K.location.z - 0.92), w("fuerza") + 0.05, side=0, big=True, color="rojo", dy=0.200)


def e6(S, T, P, w):   # dos amigos jalan y no sale
    base(S, "vino", -3.7); z = -0.55; A = Arena(4.6, 1.5, z, -0.35, 0.42); s = 0.86; B = Cuerpo(None, (0, 0, 0), s, c="amarillo", pant="#2b3f66"); am = [Cuerpo(None, (0, 0, 0), 0.80, c=c, pant=p, hair=h, largo=True) for c, p, h in (("azul", "#3b3f4a", "#20160f"), ("#c2407a", "#2d3a55", "#7a4a22"))]; [box((0.62, 0.62, 0.06), (x, 0.0, z + 0.04), mat("madera", 0.8), None, bevel=0.012) for x in (-0.96, 0.96)]; ro = [tube([(0, 0, 0)] * 2, 0.018, mat("crema", 0.8), None, smooth_path=False) for _ in range(2)]; t1 = w("jale") - 0.15; X_ = empty("x", None, (0, 0.45, 0.66)); [box((1.5, 0.05, 0.15), (0, 0, 0), mat("rojo", 0.4, emit=0.8), X_, rot=(0, a, 0), bevel=0.02) for a in (0.75, -0.75)]; S.light((0.3, 2.8, 0.9), (0, 0, 0), 60, 1.2)

    @S.on
    def f(t):
        j = max(0.0, math.sin(6.5 * t)) ** 2; hunde(B, z, 0.95 - 0.03 * j, s); B.g.scale = (s, s, s * (1 + 0.03 * j)); parado(B, t, 0.2); B.J["cuello"].rotation_euler = (-0.12, 0.10 * math.sin(6.5 * t), 0.0); B.boca.scale = (1.3, 0.5, 1.3); B.ojos(1.15)
        for i, (Q, x) in enumerate(zip(am, (-1, 1))):
            le = 0.20 + 0.12 * j; Q.g.rotation_euler = (0, x * le, -x * 0.55); Q.g.location = (x * (0.86 + 0.24 * le), 0.02, z + 0.07 + 1.15 * 0.80 * math.cos(le)); parado(Q, t, 0.0); Q.boca.scale = (1.2, 0.5, 0.8)
            for n, xx in (("d", -1), ("i", 1)):
                Q.J["cadera" + n].rotation_euler = (0.0, x * le * 0.9 - xx * 0.10, 0)
            ma, mb = Vector((x * (0.40 + 0.02 * j), 0.17, z + 0.62 + 0.02 * j)), Vector((x * (0.62 + 0.05 * j), 0.20, z + 0.74)); agarra(B, "d" if x < 0 else "i", ma); agarra(Q, "i" if x < 0 else "d", mb); agarra(Q, "d" if x < 0 else "i", mb + Vector((x * 0.10, 0.02, 0.03))); p = ro[i].data.splines[0].points; p[0].co = (*(ma - Vector((x * 0.05, 0, 0.0))), 1); p[1].co = (*(mb + Vector((x * 0.30, 0.02, 0.06))), 1)
        A.onda(t, 0, 0.012 + 0.02 * j, 0.05, 0.20, -3.0); q = pop(t, t1, 0.25); X_.scale = (q * 0.42 + 0.001,) * 3; hid(X_, q <= 0.001)
    S.camera((0, 0, -0.14), 6.5, (-7, 7), (5, 5), lens=50); S.tag("QUE NO TE JALEN", lambda t: (0, 0.42, z - 0.75), 0.15, side=0, big=True, color="rojo", dy=0.165)


def lado(S, back, c0, T, k0, k1, agua=False, t_ag=0.0, w=None):
    """vista de lado: del torso derecho a acostado. k = 0 de pie y atorado, 0.55 recostado con piernas adentro, 1 flotando."""
    base(S, back, -3.7); z = -0.62; A = Arena(4.6, 1.5, z, -0.35, 0.36); s = 0.94; B = Cuerpo(None, (0, 0, 0), s, c="naranja", pant="#2b3f66"); Ch = [(ball(0.030, (0, 0, 0), mat("#7cc7ff", 0.1, emit=0.35, alpha=0.85, coat=1.0), None, low=True, n=3), random.Random(i).random(), random.Random(i + 99).uniform(-1, 1)) for i in range(70)] if agua else []; S.light((0.3, 2.8, 0.9), (0, 0, 0), 60, 1.2); G = campo(150, -1.4, 1.4, -1.6, -0.10, -0.30, 0.034, 5, [granos(c, 0.9, k=0.15) for c in ("#f0c987", "#d49a52", "#a8713a")])

    def f(t):
        k = k0(t); inc = smooth(k / 0.55) * 1.36; ha = lerp(0.20, 0.03, smooth(k / 0.55)) - 0.02 * smooth((k - 0.55) / 0.45); hip = Vector((-0.10 + 0.05 * k, 0.03, z - ha + 0.13 * smooth(k / 0.55))); R = Matrix.Rotation(math.pi / 2, 3, "Z") @ Matrix.Rotation(inc, 3, "X"); B.g.rotation_euler = R.to_euler(); B.g.location = hip - R @ Vector((0, 0, -0.36 * s)); fl = smooth((k - 0.55) / 0.45); mv = k1(t)
        for n, x in (("d", -1), ("i", 1)):
            ph = 2.6 * t + (0 if x < 0 else math.pi); pd = lerp(0.0, 0.62, smooth(k / 0.55)) * (1 - fl) ; wr = -(inc - pd) ; ca = lerp(wr * 0 + (inc - pd) * -1, -0.05, fl)
            B.J["cadera" + n].rotation_euler = (-(inc - (math.pi / 2 - 0.15) * 0) * (1 - fl) * 0.62 + 0.20 * mv * math.sin(ph), -x * (0.06 + 0.08 * mv), 0); B.J["rodilla" + n].rotation_euler = (-(0.10 + 0.25 * mv * (1 + math.cos(ph)) * 0.6), 0, 0); B.J["pie" + n].rotation_euler = (0, 0, 0)
            B.J["hombro" + n].rotation_euler = (0.10, -x * lerp(0.3, 0.42 if x > 0 else 1.45, smooth(k / 0.5)), 0); B.J["codo" + n].rotation_euler = (0.15, 0, 0)
        B.J["cuello"].rotation_euler = (0.22 * smooth(k / 0.5), 0, -0.55); B.boca.scale = (1.0 + 0.6 * fl, 0.5, 0.5); A.onda(t, 0.0, 0.010 + 0.012 * mv, 0.03 * (1 - fl), 0.25, -3.0); bpy.context.view_layer.update()
        for o, x, zz, y, uu in G:
            q = mv * math.exp(-1.4 * abs(x + 0.35)); o.location = (x + 0.10 * q * math.sin(2.2 * t + TAU * uu), y, z + zz + 0.09 * q * math.cos(2.5 * t + TAU * uu) - 0.10 * fl * abs(zz) * 0.5)
        if agua:
            H_ = [(B.J["cadera" + n].matrix_world.translation, B.J["rodilla" + n].matrix_world.translation, B.J["pie" + n].matrix_world.translation) for n in "di"]; q = smooth((t - t_ag) / 0.5)
            for i, (o, uu, a) in enumerate(Ch):
                h, r_, p = H_[i % 2]; c = (uu + 0.55 * t) % 1; v = h.lerp(r_, min(1, c * 2)) if c < 0.5 else r_.lerp(p, (c - 0.5) * 2); o.location = v + Vector((0.10 * a, 0.12 + 0.05 * math.sin(9 * uu), 0.13 * math.sin(17 * uu + 2 * t))); grow(o, q * (0.7 + 0.7 * uu) * smooth(c / 0.12) * smooth((1 - c) / 0.15)); o.hide_render = q < 0.02 or o.location.z > z + 0.05
    S.on(f); return A, B, z


def e7(S, T, P, w):
    a, b = 0.10, w("espaldas") + 0.45; t2 = w("piernas") - 0.35; lado(S, "petroleo", None, T, lambda t: 0.06 + 0.49 * smooth((t - a) / (b - a)), lambda t: smooth((t - t2) / 0.5)); X = lambda t: (-0.1, 0.42, -1.45); S.camera((0, 0, -0.14), 6.0, (9, -7), (6, 6), lens=50); S.tag("DE ESPALDAS", X, w("acuestate") - 0.05, t1=t2 - 0.02, side=0, big=True, color="verde", dy=0.165); S.tag("PIERNAS DESPACITO", X, t2 + 0.1, side=0, big=True, dy=0.165)


def e8(S, T, P, w):
    a, b = w("afloja") - 0.1, w("flotando") + 0.35; lado(S, "verde", None, T, lambda t: 0.55 + 0.45 * smooth((t - a) / (b - a)), lambda t: 1.0 - 0.7 * smooth((t - b) / 0.5), True, 0.05); X = lambda t: (-0.1, 0.42, -1.45); S.camera((0, 0, -0.14), 6.0, (-7, 8), (6, 6), lens=50); S.tag("ENTRA AGUA", X, w("agua") - 0.35, t1=w("sales") - 0.05, side=0, big=True, color="azul", dy=0.165); S.tag("¡SALES FLOTANDO!", X, w("sales") + 0.03, side=0, big=True, color="verde", dy=0.165)


def e9(S, T, P, w):   # atorado en la playa y el mar sube
    base(S, "#1b2f5e", -3.7); z = -0.80; A = Arena(4.6, 1.5, z, -0.35, 0.50, top="#cfa05e", side="#8f6433"); s = 0.98; B = Cuerpo(None, (0, 0, 0), s, c="rojo", pant="#2b3f66"); M = Sea(4.6, 1.46, 150, 24, None, "#4aa8ea", "#2f7fcf", 0.50, (0, -0.35, 0)); lu = moon(None, 0.30, (0.62, -2.6, 0.72)); t1, t2 = w("marea") - 0.35, w("atorado"); S.light((0.3, 2.8, 0.9), (0, 0, 0), 60, 1.2)

    @S.on
    def f(t):
        k = 0.10 + 0.26 * smooth(t / t1) * 0.5 + 0.66 * smooth((t - t1) / (T - 0.35 - t1)); h = lerp(z + 0.02, z + 0.67, min(1.0, k)); hunde(B, z, 0.95, s, 0, 0.02); q = smooth((t - t1) / 0.6); brazos(B, t, 0.15 + 0.80 * q, 7.0); patea(B, t, 0.25 * q, 6); B.J["cuello"].rotation_euler = (-0.28 * smooth((t - t2) / 0.6), 0.10 * math.sin(3 * t), 0.5 * math.sin(1.9 * t) * (1 - q)); B.boca.scale = (1.0, 0.5, 0.5 + 0.9 * q); B.ojos(1.0 + 0.15 * q); A.onda(t, 0, 0.008, 0.04, 0.20, -3.0)
        M.set(lambda X, Y: h + 0.030 * np.sin(4.2 * X + 3.4 * t) + 0.016 * np.sin(8.3 * X - 4.6 * t + 3 * Y), z + 0.004)
    S.camera((0, 0, -0.12), 6.0, (8, -8), (6, 6), lens=50); S.tag("EL PELIGRO: LA MAREA", lambda t: (0.55, 0.42, z + 0.10), t1 + 0.05, side=0, big=True, color="rojo", dy=0.330)


def bucle(S, T, P, w):
    toma(S, -T, T)
