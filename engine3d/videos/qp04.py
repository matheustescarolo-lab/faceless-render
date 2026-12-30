"""qp04: el cable del elevador (corto). 4 a 8 cables y uno solo basta; regulador centrifugo que se traba, cuñas que muerden los rieles, contrapeso = cabina vacia + 40-50 % de la carga;
Empire State 1945: se cortaron los 6 cables y el del freno, 75 pisos de caida, aire atrapado y cables amontonados. La ultima escena es la toma del inicio en tiempo negativo."""
from qp01 import burbujas
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import world as W
import numpy as np
import random

T0, TS = 108 / 24, 0.42      # duracion de e0 y segundo en que truena el cable
CB = "#8f99a8"


def cabina(parent=None, s=1.0, at=(0, 0, 0), c="#c9893f", luz=2.2):
    """cabina de elevador abierta al frente: 0.92 x 0.72 x 1.42, piso en z=0, bastidor de acero con travesano arriba (z=1.52)."""
    g = empty("cabina", parent, at); g.scale = (s,) * 3; m, st = mat(c, 0.55, coat=0.2), mat("#aab3c0", 0.35, 0.6); box((0.92, 0.72, 0.06), (0, 0, -0.03), mat("#4b5262", 0.6), g, bevel=0.01); box((0.84, 0.66, 0.01), (0, 0, 0.004), mat("#7a2f35", 0.9), g, bevel=0); box((0.92, 0.72, 0.06), (0, 0, 1.44), mat("#4b5262", 0.6), g, bevel=0.01); box((0.92, 0.04, 1.42), (0, -0.34, 0.71), m, g, bevel=0); [box((0.04, 0.72, 1.42), (x, 0, 0.71), m, g, bevel=0) for x in (-0.44, 0.44)]
    [box((0.24, 0.012, 1.10), (x, -0.315, 0.74), mat("#dba35c", 0.5, coat=0.3), g, bevel=0.012) for x in (-0.27, 0.0, 0.27)]; box((0.50, 0.40, 0.02), (0, 0, 1.40), mat("#fff1cf", 0.4, emit=luz), g, bevel=0.005); tube([(-0.38, -0.27, 0.62), (0.38, -0.27, 0.62)], 0.014, st, g, smooth_path=False); box((0.012, 0.13, 0.34), (-0.414, 0.10, 0.80), st, g, bevel=0.004); [ball(0.013, (-0.404, 0.07 + 0.055 * (k % 2), 0.68 + 0.075 * (k // 2)), mat("#ffe9b0", 0.4, emit=1.2), g, low=True, n=2) for k in range(8)]
    [box((0.05, 0.10, 1.62), (x, 0, 0.72), st, g, bevel=0.006) for x in (-0.49, 0.49)]; box((1.06, 0.12, 0.10), (0, 0, 1.55), st, g, bevel=0.01); [box((0.07, 0.14, 0.10), (x * 0.545, 0, z), mat("#2b313c", 0.5, 0.4), g, bevel=0.008) for x in (-1, 1) for z in (1.50, -0.03)]; box((0.56, 0.16, 0.05), (0, 0, 1.62), mat("#2b313c", 0.5, 0.4), g, bevel=0.008); return g


def cubo(S, z0=-3.0, z1=3.2, paso=1.75, luz=True):
    """cubo del elevador: muro con puertas de cada piso que pasan, rieles. Devuelve fn(p): p = lo que ha subido la cabina."""
    mu = mat("#434c5a", 0.9); Q = []; n = int((z1 - z0) / paso) + 2
    for k in range(n):
        g = empty("piso"); box((1.56, 0.06, paso), (0, -0.58, 0), mu, g, bevel=0); box((1.56, 0.20, 0.10), (0, -0.50, -paso / 2 + 0.05), mat("#535b68", 0.9), g, bevel=0.006); box((0.80, 0.03, 1.20), (0, -0.54, -0.16), mat("#39404c", 0.8), g, bevel=0.01); [box((0.35, 0.03, 1.12), (x, -0.525, -0.17), mat("#56627a", 0.45, 0.35), g, bevel=0.006) for x in (-0.182, 0.182)]; [box((0.10, 0.03, 0.05), (x, -0.545, 0.60), mat("#ffcf7a", 0.4, emit=2.5), g, bevel=0.006) for x in (0.0,)]; [box((0.10, 0.70, paso * 0.96), (x, -0.25, 0), mat("#5d6674", 0.95), g, bevel=0) for x in (-0.80, 0.80)]; [box((0.12, 0.70, 0.035), (x, -0.25, -paso / 2 + 0.03), mat("naranja", 0.6), g, bevel=0) for x in (-0.795, 0.795)]; Q.append((g, k))
    [box((0.035, 0.10, z1 - z0), (x, -0.02, (z0 + z1) / 2), steel(), None, bevel=0) for x in (-0.64, 0.64)]; [box((0.10, 0.02, z1 - z0), (x * 1.06, -0.08, (z0 + z1) / 2), steel(), None, bevel=0) for x in (-0.64, 0.64)]; H = n * paso
    return lambda p: [setattr(g.location, "z", z0 + (k * paso - p) % H) for g, k in Q]


def soga(r, L, m, parent=None, n=6, paso=0.42, at=(0, 0, 0)):
    """cable de acero torcido: n torones en helice alrededor de un alma; de z=0 a z=L."""
    g = empty("soga", parent, at); q = r * 0.50; N = max(12, int(L / paso * 14)); tube([(0, 0, 0), (0, 0, L)], r * 0.5, m, g, smooth_path=False, n=3); [tube([(q * 1.15 * math.cos(TAU * (L * j / N / paso + k / n)), q * 1.15 * math.sin(TAU * (L * j / N / paso + k / n)), L * j / N) for j in range(N + 1)], q, m, g, smooth_path=False, n=3) for k in range(n)]; return g


def flojo(o, P):
    for b, v in zip(o.data.splines[0].bezier_points, P):
        b.co = v; b.handle_left_type = b.handle_right_type = "AUTO"


def parado(B, t, susto=0.0, lado=1.0):
    J = B.J
    for n, x in (("d", -1), ("i", 1)):
        J["hombro" + n].rotation_euler = (lerp(0.05, 0.9, susto), -x * lerp(0.16, 1.15 + 0.10 * math.sin(16 * t + x), susto), 0); J["codo" + n].rotation_euler = (lerp(0.25, 1.1, susto), 0, 0); J["cadera" + n].rotation_euler = (0.06 * susto, -x * lerp(0.06, 0.20, susto), 0); J["rodilla" + n].rotation_euler = (-0.10 * susto, 0, 0); J["pie" + n].rotation_euler = (0, 0, 0)
    B.boca.scale = (lerp(1.1, 1.0, susto), 0.5, lerp(0.35, 1.5, susto))


def toma(S, off, T):   # la cabina sube; un cable se deshilacha y truena; los otros cinco la sostienen
    stage(S, "azul", 2.4); S.floor_ob.location.z = -3.4; cu = cubo(S); z0 = -1.10; C = cabina(None, 0.98, (0, 0, z0)); B = Cuerpo(C, (0.0, 0.04, 0.005 + 1.15 * 0.72), 0.72, c="verde", pant="#2b3f66", largo=True); m, mr = mat(CB, 0.35, 0.7), mat("#ffa45c", 0.35, 0.3, emit=0.35); zc = z0 + 1.62; xs = [-0.23, -0.138, -0.046, 0.138, 0.23]; ok = [soga(0.017, 2.4, m, None, 5, 0.20, (x, 0, zc)) for x in xs]; zb = 0.98; X0 = 0.046
    lo, up = tube([(X0, 0.02, zc + (zb - zc) * k / 5) for k in range(6)], 0.017, mr), tube([(X0, 0.02, zb + 2.0 * k / 5) for k in range(6)], 0.017, mr); St = [tube([(X0, 0.02, zb)] * 3, 0.0065, mr) for _ in range(12)]; Ch = burbujas(34, mat("#ffb545", 0.4, emit=4.0), None, 7, 0.013); S.light((0.3, 2.6, 0.9), (0, 0, 0), 60, 1.0); r = random.Random(2); an = [(TAU * k / 6 + r.uniform(-0.3, 0.3), r.uniform(0.7, 1.2)) for k in range(12)]

    @S.on
    def f(t):
        g = t + off; u = max(0.0, g - TS); p = 0.85 * min(g, TS) + 0.85 * 0.30 * (1 - math.exp(-u / 0.30)); cu(p + 8); sac = 0.55 * math.sin(13 * u) * math.exp(-3.2 * u) if u > 0 else 0.0; C.location = (0.012 * sac, 0, z0 - 0.05 * sac + 0.004 * math.sin(9 * g)); C.rotation_euler = (0, 0.022 * sac, 0); q = smooth(u / 0.18) * (1 - 0.55 * smooth((g - 2.4) / 0.6)); parado(B, g, q); B.J["cuello"].rotation_euler = (0.32 * (1 - smooth((g - 2.4) / 0.6)), 0.05 * math.sin(3 * g), 0.12); B.g.location.z = 0.005 + 1.15 * 0.72 + 0.05 * max(0, sac)
        for i, o in enumerate(ok):
            o.location = (xs[i] + 0.004 * math.sin(30 * g + i) * (0.3 + math.exp(-3 * u) * (u > 0)), 0, zc - 0.05 * sac)
        k = 1 - math.exp(-3.2 * u); w_ = math.exp(-1.1 * u); L = zb - zc; fr = smooth((g + 1.5) / 1.5)
        flojo(lo, [(X0 + 0.45 * k * (j / 5) ** 1.3 + 0.12 * k * w_ * math.sin(9 * u - 1.1 * j), 0.02 + 0.30 * k * (j / 5), zc - 0.05 * sac + L * (j / 5) * (1 - k) + k * L * 0.62 * math.sin(math.pi * 0.86 * j / 5)) for j in range(6)]); flojo(up, [(X0 - 0.05 * k + 0.16 * k * w_ * math.sin(8 * u + 1.2 * (5 - j)) * (1 - j / 5), 0.02 + 0.10 * k * (1 - j / 5), zb + 2.0 * j / 5 + 0.62 * k * (1 - j / 5)) for j in range(6)]); a, b = lo.data.splines[0].bezier_points[5].co, up.data.splines[0].bezier_points[0].co
        for i, o in enumerate(St):
            z, e = an[i]; h = -1 if i % 2 else 1; src = a if i % 2 else b; l = 0.16 * e * (0.35 + 0.65 * fr); wv = 0.25 * math.sin(22 * g + i); flojo(o, [src + Vector((0, 0, h * 0.10 * (1 - 0.6 * k))), src + Vector((0.45 * l * math.cos(z), 0.45 * l * math.sin(z), h * 0.02)), src + Vector((l * math.cos(z + wv), l * math.sin(z + wv), -h * l * 0.55 * (0.4 + fr)))]); o.hide_render = fr < 0.12 * (i // 2) * 0.9
        for i, (o, uu, x, s, z) in enumerate(Ch):
            c = ((g + 3) * 2.4 + uu) % 1 if g < TS else u / (0.35 + 0.4 * uu); n = TAU * i / 34; v = 0.30 if g < TS else 0.75; o.hide_render = c >= 1 or (g < TS and i > 34 * (0.25 + 0.6 * fr)); o.location = (X0 + v * c * math.cos(n) * (0.5 + uu), 0.05 + 0.25 * c * abs(x), zb + v * c * math.sin(n) - 0.55 * c * c); grow(o, s * (1 - c))
        for o in (m,):
            o.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.50, 0.12, 1); o.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.1 * smooth((g - 3.0) / 0.25) * (0.7 + 0.3 * math.sin(9 * g))
    az = lambda g: 12 - 14 * g / T0
    X = lambda t: (0.0, 0.36, z0); S.camera((0, 0, -0.06), 6.0, (az(off), az(off + T)), (4, 4), lens=50); S.tag("SE ROMPE UN CABLE", X, -1.6 - off, t1=1.72 - off, side=0, big=True, color="rojo", dy=0.185); S.tag("NO TE CAES", X, 1.84 - off, t1=3.02 - off, side=0, big=True, color="verde", dy=0.185); S.tag("DE 4 A 8 CABLES", X, 3.12 - off, side=0, big=True, dy=0.185)


def e0(S, T, P, w):
    toma(S, 0.0, T)


def e1(S, T, P, w):   # cabina llena colgada de un solo cable torcido
    stage(S, "vino", 2.2); S.floor_ob.location.z = -1.75; G = empty("cuelga", None, (0, 0, 2.6)); C = cabina(G, 0.92, (0, 0, -3.72)); zc = -3.72 + 1.64 * 0.92; so = soga(0.050, 2.6, mat("#b9c3d0", 0.28, 0.85), G, 6, 0.36, (0, 0, zc)); lathe([(0.0, 0.0), (0.10, 0.0), (0.085, 0.10), (0.06, 0.16), (0.0, 0.16)], mat("naranja", 0.4, 0.3), G, 40, at=(0, 0, zc - 0.02), rot=(math.pi / 2, 0, 0), closed=False); r = random.Random(3)
    for x in (-0.20, -0.12, 0.12, 0.20):   # los otros, rotos
        h = r.uniform(0.16, 0.30); d = 1 if x > 0 else -1; tube([(x, 0, zc), (x + 0.01 * d, 0, zc + h), (x + 0.07 * d, 0.03, zc + h + 0.05), (x + 0.13 * d, 0.05, zc + h - 0.03)], 0.015, mat(CB, 0.35, 0.7), G); [tube([(x + 0.12 * d, 0.05, zc + h - 0.02), (x + 0.16 * d + 0.03 * j * d, 0.06 + 0.02 * j, zc + h - 0.09 + 0.03 * j)], 0.005, mat(CB, 0.35, 0.7), G, smooth_path=False) for j in range(3)]
    Pp = [Cuerpo(C, (x, y, 0.005 + 1.15 * s), s, c=c, hair=h, largo=True) for x, y, s, c, h in ((0.24, 0.16, 0.66, "naranja", "#3a2618"), (-0.24, 0.16, 0.68, "azul", "#20160f"), (0.0, 0.20, 0.60, "amarillo", "#8a5a2b"), (0.13, -0.14, 0.74, "verde", "#2a1a12"), (-0.13, -0.14, 0.73, "#c2407a", "#5b3a20"))]; t1 = w("aguanta") - 0.1; HA = [tube([(0.16 * math.cos(a) * 1.0, 0.06, 0), (0.24 * math.cos(a), 0.06, 0)], 0.01, mat("naranja", 0.4, emit=2.0), None) for a in ()]

    @S.on
    def f(t):
        G.rotation_euler = (0, 0.030 * math.sin(2.1 * t + 0.4), 0); C.location.z = -3.72 + 0.010 * math.sin(7 * t); so.rotation_euler = (0, 0, 0.15 * math.sin(1.5 * t))
        for i, B in enumerate(Pp):
            parado(B, t + i, 0.0); q = smooth((t - t1 - 0.05 * i) / 0.3); B.J["cuello"].rotation_euler = (0.34 * (1 - q), 0.08 * math.sin(2.5 * t + i), 0.2 * math.sin(1.7 * i)); B.boca.scale = (1.0 + 0.6 * q, 0.5, 0.55); x = 1 if i in (0, 3) else -1; n = "i" if x > 0 else "d"
            if i < 2:
                B.J["hombro" + n].rotation_euler = (1.75 * q, -x * 0.16, 0); B.J["codo" + n].rotation_euler = (0.25 + (0.7 + 0.25 * math.sin(11 * t + i)) * q, 0, 0)
    S.camera((0, 0, -0.10), 6.0, (13, -9), (4, 4), lens=50); S.tag("1 SOLO CABLE BASTA", lambda t: (0, 0.4, -1.14), 0.35, side=0, big=True, dy=0.185)


def e2(S, T, P, w):   # se cortan todos: la cabina cae y los pisos suben volando
    stage(S, "grafito", 2.4); S.floor_ob.location.z = -3.4; cu = cubo(S); z0 = -1.08; C = cabina(None, 0.98, (0, 0, z0)); B = Cuerpo(C, (0, 0.06, 0.74), 0.64, c="naranja", largo=True); zc = z0 + 1.62; m = mat("#c6cfdb", 0.3, 0.8); xs = [-0.23, -0.138, -0.046, 0.046, 0.138, 0.23]; K = [tube([(x, 0, zc)] * 6, 0.016, m) for x in xs]; r = random.Random(5); V = [(box((0.010, 0.008, r.uniform(0.35, 0.9)), (0, 0, 0), mat("#ffffff", 0.5, emit=1.4), None, bevel=0), r.random(), r.uniform(-0.74, 0.74), r.uniform(0.40, 0.55), r.uniform(1.0, 1.6)) for _ in range(18)]; Ch = burbujas(30, mat("#ffb545", 0.4, emit=4.0), None, 3, 0.014); t1 = w("todos") - 0.35; tel = box((0.055, 0.012, 0.11), (0, 0, 0), mat("#20252f", 0.2, 0.3, coat=1.0), C, bevel=0.008); S.light((0.3, 2.6, 0.9), (0, 0, 0), 60, 1.0)

    @S.on
    def f(t):
        u = max(0.0, t - t1); cu(40 - 0.4 * min(t, t1) - 0.8 * u - 2.2 * u * u); q = smooth(u / 0.35); C.location = (0.010 * math.sin(41 * t) * q, 0, z0 - 0.06 * q + 0.03 * math.sin(3 * u) * q); C.rotation_euler = (0, 0.012 * math.sin(33 * t) * q, 0); parado(B, t, q); B.g.location.z = 0.005 + 1.15 * 0.64 + 0.12 * smooth(u / 0.9); B.g.rotation_euler = (0.12 * q, 0.10 * math.sin(2 * u) * q, 0); B.J["cuello"].rotation_euler = (0.1, 0, 0.15 * math.sin(4 * t))
        for n, x in (("d", -1), ("i", 1)):
            B.J["hombro" + n].rotation_euler = (0.3 * q, -x * lerp(0.16, 1.85 + 0.18 * math.sin(14 * t + x), q), 0); B.J["rodilla" + n].rotation_euler = (-0.7 * q, 0, 0)
        for i, (o, e) in enumerate(B.pelo):
            o.rotation_euler = (0, e * (1 - 0.5 * q), 0); o.scale = (1, 1, 1 + 0.7 * q)
        tel.location = (0.27, 0.20, 0.72 + 0.35 * smooth(u / 0.9)); tel.rotation_euler = (3 * u, 2 * u, 0)
        for i, o in enumerate(K):
            d = max(0.0, u - 0.035 * i); k = 1 - math.exp(-4 * d); s = 1 if xs[i] > 0 else -1; flojo(o, [(xs[i] + s * 0.10 * k * (j / 5) + (0.07 + 0.02 * i) * k * math.sin(13 * d - 1.2 * j + i) * (j / 5), 0.12 * k * (j / 5) * math.cos(i), zc - 0.06 * q + lerp(2.3, 0.55 + 0.08 * i, k) * j / 5) for j in range(6)])
        for i, (o, uu, x, s, z) in enumerate(Ch):
            c = u / (0.35 + 0.4 * uu); a = TAU * i / 30; o.hide_render = not 0 < c < 1; o.location = (0.3 * x + 0.5 * c * math.cos(a), 0.2, 1.10 + 0.5 * c * math.sin(a) - 0.3 * c * c); grow(o, s * (1 - c))
        for o, uu, x, y, v in V:
            c = (uu + v * 1.2 * t) % 1; o.location = (x, y, -1.9 + 3.6 * c); o.scale = (1, 1, 0.02 + q); o.hide_render = q < 0.05
    S.camera((0, 0, -0.06), 6.0, (-8, 9), (4, 4), lens=50); S.tag("SIN CABLES", lambda t: (0, 0.36, z0 - 0.03), t1, side=0, big=True, color="rojo", dy=0.185)


def e3(S, T, P, w):   # regulador centrifugo: las pesas se abren y se atoran en el anillo dentado
    stage(S, "petroleo", 1.9); S.floor_ob.location.z = -1.35; t1 = w("traba") + 0.10; O = (0, 0, 0.12); a0 = [TAU * k / 180 for k in range(180)]; D = lambda a, n=24, r=0.70: r + 0.045 * ((a * n / TAU) % 1)
    plate([circle(0.86, 90)] + [[(D(a) * math.cos(a), D(a) * math.sin(a)) for a in a0]], 0.16, mat("#64718a", 0.45, 0.3), None, 0.006, at=(0, 0.02, 0.12)); cyl(0.86, 0.05, (0, -0.14, 0.12), mat("#2f3744", 0.6, 0.2), None, "y", 90, 0.01); box((0.70, 0.30, 0.16), (0, -0.05, -0.86), mat("#3f4857", 0.5, 0.4), None, bevel=0.02); box((1.10, 0.44, 0.08), (0, -0.05, -0.97), mat("#2f3744", 0.5, 0.4), None, bevel=0.02); G = empty("rueda", None, O); cyl(0.50, 0.10, (0, 0.0, 0), mat("#d9dee6", 0.35, 0.5), G, "y", 80, 0.01); lathe([(0.52, 0.05), (0.46, 0.05), (0.42, 0.0), (0.46, -0.05), (0.52, -0.05)], steel(), G, 80, at=(0, -0.04, 0)); cyl(0.09, 0.20, (0, 0.03, 0), steel(), G, "y", 40, 0.012)
    [cyl(0.055, 0.012, (0.33 * math.cos(TAU * k / 5 + 0.3), 0.052, 0.33 * math.sin(TAU * k / 5 + 0.3)), mat("#5b6676", 0.6), G, "y", 30) for k in range(5)]; PV = []; na = mat("naranja", 0.4, 0.2, coat=0.5)
    for s in (1, -1):
        e = empty("pesa", G, (s * 0.10, 0.10, s * 0.36), (0, 0 if s > 0 else math.pi, 0)); q = [(0.0, 0.055)] + [(0.42 * math.cos(a) - 0.10, 0.42 * math.sin(a) - 0.36) for a in [math.radians(75 - 11 * k) for k in range(12)]] + [(0.27 * math.cos(a) - 0.10, 0.27 * math.sin(a) - 0.36) for a in [math.radians(-46 + 11 * k) for k in range(12)]] + [(-0.055, 0.0)]; plate([q], 0.07, na, e, 0.008); cyl(0.035, 0.11, (0, 0, 0), steel(), e, "y", 24, 0.005); PV.append(e)
    ca = [tube([(x, -0.04, 0.12), (x, -0.04, -2.6)], 0.022, mat(CB, 0.4, 0.6), None, smooth_path=False) for x in (-0.47, 0.47)]; ma = [box((0.030, 0.045, 0.05), (0, 0, 0), mat("#e6edf6", 0.4, emit=0.4), None, bevel=0.004) for _ in range(18)]; Ch = burbujas(36, mat("#ffb545", 0.4, emit=4.0), None, 7, 0.018); th = lambda t: 3.0 * t + 8.0 * t ** 3 / (3 * t1 * t1); an = mat("rojo", 0.4, emit=0.0001)

    @S.on
    def f(t):
        u = max(0.0, t - t1); a = th(min(t, t1)) + 0.06 * math.exp(-10 * u) * math.sin(50 * u); G.rotation_euler = (0, a, 0); q = smooth(min(t, t1) / t1) * 0.75 + 0.25 * smooth((t - t1 + 0.12) / 0.12)
        for e, s in zip(PV, (1, -1)):
            e.rotation_euler = (0, (0 if s > 0 else math.pi) - 0.44 * q, 0)
        d = a * 0.47
        for i, o in enumerate(ma):
            x = -0.47 if i % 2 else 0.47; z = (0.33 * (i // 2) + (d if x < 0 else -d)) % 2.97; o.location = (x, -0.04, 0.05 - z); o.hide_render = z > 2.4
        for i, (o, uu, x, s, z) in enumerate(Ch):
            c = u / (0.30 + 0.35 * uu); sd = 1 if i % 2 else -1; b = -a - 0.50 + (0 if sd > 0 else math.pi) + 0.5 * x; o.hide_render = not 0 < c < 1; o.location = (0.70 * math.cos(b) + sd * 0.25 * c * uu, 0.16 + 0.3 * c, 0.12 + 0.70 * math.sin(b) + 0.35 * c * z - 0.3 * c * c); grow(o, s * (1 - c))
    S.camera((0, 0, -0.10), 6.0, (15, -8), (5, 5), lens=50); S.tag("REGULADOR", lambda t: (0, 0.2, -0.90), 0.2, t1=t1 - 0.02, side=0, big=True, dy=0.185); S.tag("¡SE TRABA!", lambda t: (0, 0.2, -0.90), t1, side=0, big=True, color="rojo", dy=0.185)


def e4(S, T, P, w):   # cuñas contra el riel, en corte
    stage(S, "morado", 1.9); S.floor_ob.location.z = -2.6; t0, t1 = w("muerden") - 0.15, w("detenerla") + 0.32; ri = box((0.15, 0.22, 5.0), (0, 0, 0), mat("#c3cbd7", 0.25, 0.85), None, bevel=0.004); box((0.60, 0.05, 5.0), (0, -0.16, 0), mat("#8a94a3", 0.35, 0.7), None, bevel=0.004); M_ = []
    for k in range(10):
        e = empty("junta"); box((0.62, 0.02, 0.03), (0, -0.125, 0), mat("#59616e", 0.5, 0.5), e, bevel=0); [cyl(0.030, 0.05, (x, -0.12, z), mat("laton", 0.3, 0.8), e, "y", 6) for x in (-0.20, 0.20) for z in (-0.09, 0.09)]; box((0.152, 0.224, 0.018), (0, 0, 0), mat("#59616e", 0.5, 0.5), e, bevel=0); M_.append(e)
    ho = mat("#3f4857", 0.45, 0.45); na = mat("naranja", 0.35, 0.25, coat=0.6); za, zb = -0.52, 0.42; sl = 0.16; cu = []
    for s in (1, -1):   # caja con cara inclinada: mas angosta arriba
        plate([[(s * 0.62, za), (s * (0.075 + 0.055 + 0.15 + sl), za), (s * (0.075 + 0.055 + 0.15), zb), (s * 0.62, zb)]], 0.40, ho, None, 0.012); box((0.10, 0.42, 1.10), (s * 0.66, 0, -0.05), steel(), None, bevel=0.012); [cyl(0.032, 0.05, (s * 0.54, 0.21, z), steel(), None, "y", 6) for z in (0.30, -0.05, -0.40)]
        e = empty("cuña"); h = 0.62; k_ = sl / (zb - za); plate([[(0, 0), (s * (0.15 + k_ * h * 0.5 + 0.145), 0), (s * (0.15 - k_ * h * 0.5 + 0.145), h), (0, h)]], 0.30, na, e, 0.008); [box((0.010, 0.31, 0.022), (s * 0.002, 0, 0.05 + 0.058 * j), mat("#2b313c", 0.4, 0.6), e, bevel=0) for j in range(10)]; cyl(0.022, 0.80, (s * 0.11, 0, -0.38), steel(), e, "z", 20); cu.append((e, s))
    box((1.42, 0.42, 0.10), (0, 0, -0.98), steel(), None, bevel=0.015); Ch = burbujas(80, mat("#ffb545", 0.4, emit=4.5), None, 9, 0.016); ro = [box((0.012, 0.23, 0.66), (s * 0.080, 0, 0.62), mat("#ff5a1f", 0.5, emit=2.6), None, bevel=0) for s in (1, -1)]; V0 = 5.2

    @S.on
    def f(t):
        q = smooth((t - t0) / 0.28); fr = cl((t - t0 - 0.2) / (t1 - t0 - 0.2)); d = V0 * (min(t, t0 + 0.2) + (t1 - t0 - 0.2) * (fr - fr * fr / 2)); vv = 1 - fr
        for i, e in enumerate(M_):
            e.location.z = -2.6 + (0.62 * i + d) % 6.2
        for e, s in cu:
            z = za - 0.30 + 0.34 * q; gap = 0.052 * (1 - q); e.location = (s * (0.076 + gap) + 0.004 * math.sin(60 * t) * q * vv, 0, z)
        for i, (o, uu, x, s, z) in enumerate(Ch):
            sd = 1 if i % 2 else -1; c = (uu + 2.3 * t) % 1; o.hide_render = q < 0.7 or uu > vv * 1.15; o.location = (sd * (0.10 + 0.55 * c * abs(x)), 0.16 + 0.35 * c * uu, -0.05 + 0.4 * z * 0.6 + 1.05 * c - 0.55 * c * c); grow(o, s * (1 - c))
        for o in ro:
            o.hide_render = q < 0.7; o.scale = (1, 1, 0.15 + 0.85 * vv); o.location.z = 0.30 + 0.33 * o.scale[2]
    S.camera((0, 0, -0.12), 5.9, (15, -9), (6, 6), lens=50); X = lambda t: (0, 0.22, -0.98); S.tag("CUÑAS DE ACERO", X, 0.2, t1=t1 - 0.12, side=0, big=True, dy=0.185); S.tag("SE DETIENE", X, t1 - 0.08, side=0, big=True, color="verde", dy=0.185)


def polea(S, n=9):
    """polea arriba, cabina a la izquierda de la pantalla y contrapeso a la derecha. fn(h): la cabina sube h y el contrapeso baja h."""
    R = 0.40; zp = 0.58; G = empty("polea", None, (0, 0, zp)); lathe([(0.0, -0.07), (R + 0.03, -0.07), (R + 0.03, -0.055), (R, -0.05), (R, 0.05), (R + 0.03, 0.055), (R + 0.03, 0.07), (0.0, 0.07)], mat("#6f7c90", 0.4, 0.4), G, 90, closed=False); [cyl(0.062, 0.146, (0.24 * math.cos(TAU * k / 6), 0, 0.24 * math.sin(TAU * k / 6)), mat("#2b313c", 0.6), G, "y", 30) for k in range(6)]; cyl(0.075, 0.24, (0, 0, 0), mat("naranja", 0.4, 0.3), G, "y", 40, 0.01); [box((0.09, 0.06, 0.50), (0, y, zp + 0.22), mat("#3f4857", 0.5, 0.4), None, bevel=0.01) for y in (-0.15,)]
    C = cabina(None, 0.54); Q = empty("contrapeso"); st, hi = steel(), mat("#59616e", 0.55, 0.5); [box((0.03, 0.17, 0.86), (x, 0, 0.43), st, Q, bevel=0.004) for x in (-0.205, 0.205)]; [box((0.44, 0.18, 0.05), (0, 0, z), st, Q, bevel=0.006) for z in (0.02, 0.86)]; pl = [box((0.36, 0.22, 0.074), (0, 0, 0.09 + 0.080 * k), hi, Q, bevel=0.010) for k in range(n)]; m = mat("#c6cfdb", 0.3, 0.8); ro = [[tube([(sx * R, y, 0), (sx * R, y, 1.0)], 0.010, m, None, smooth_path=False) for y in (-0.036, -0.012, 0.012, 0.036)] for sx in (1, -1)]; [tube([(R * math.cos(math.pi * k / 24), y, zp + R * math.sin(math.pi * k / 24)) for k in range(25)], 0.010, m, None, smooth_path=False) for y in (-0.036, -0.012, 0.012, 0.036)]; [box((0.018, 0.05, 2.9), (x, -0.10, -0.68), mat("#77818f", 0.4, 0.6), None, bevel=0) for x in (0.72, 0.08, -0.68, -0.12)]

    def pon(h, zc, zq):
        G.rotation_euler = (0, h / R, 0); C.location = (R, 0, zc + h); Q.location = (-R, 0, zq - h)
        for o, z in [(o, zc + h + 1.62 * 0.54) for o in ro[0]] + [(o, zq - h + 0.88) for o in ro[1]]:
            o.location.z = z; o.scale = (1, 1, max(0.01, zp - z))
    return pon, C, Q, pl, zp, R


def e5(S, T, P, w):   # el contrapeso: placas de hierro que pesan mas que la cabina vacia
    stage(S, "azul", 1.9); S.floor_ob.location.z = -1.75; pon, C, Q, pl, zp, R = polea(S); t1, t2 = w("contrapeso") - 0.1, w("pesa") + 0.05; na = mat("naranja", 0.4, emit=1.2); fl = [flecha((-R, 0.30, -1.02), (-R, 0.30, -1.30), 0.045, na)]

    @S.on
    def f(t):
        h = 0.12 * smooth((t - t2) / 0.6) + 0.012 * math.sin(6 * t) * smooth((t - t2) / 0.6); pon(h, -0.92, -0.78)
        for k, o in enumerate(pl):
            u = cl((t + 0.25 - 0.085 * k) / 0.22); o.location.z = 0.09 + 0.080 * k + 0.22 * (1 - u * u); grow(o, smooth(1.7 * u)); hid(o, u <= 0)
        grow(fl[0], pop(t, t2, 0.35) * (1 + 0.10 * math.sin(10 * t)))
    S.camera((0, 0, -0.10), 5.4, (13, -8), (5, 5), lens=50); S.tag("CONTRAPESO", lambda t: (-R, 0.2, -0.90), t1, side=0, big=True, dy=0.285); S.tag("VACÍA", lambda t: (R, 0.2, -0.88), w("vacia") - 0.15, side=0, big=True, color="blanco", dy=0.185)


def e6(S, T, P, w):   # una sola persona y sin frenos: el contrapeso gana y la cabina sube
    stage(S, "verde", 1.9); S.floor_ob.location.z = -1.85; pon, C, Q, pl, zp, R = polea(S); B = Cuerpo(C, (0, 0.05, 0.005 + 1.15 * 0.72), 0.72, c="naranja", largo=True); t1 = w("frenos") - 0.25; fr = []; ro = mat("rojo", 0.45, coat=0.4)
    for s in (1, -1):
        e = empty("zapata", None, (0, 0.0, zp)); plate([[((R + 0.045) * math.cos(a), (R + 0.045) * math.sin(a)) for a in [math.radians(28 + 4 * k) for k in range(9)]] + [((R + 0.13) * math.cos(a), (R + 0.13) * math.sin(a)) for a in [math.radians(60 - 4 * k) for k in range(9)]]], 0.16, ro, e, 0.008); e.rotation_euler = (0, 0, 0 if s > 0 else math.pi); fr.append((e, s))
    V = [(box((0.012, 0.010, r_), (0, 0, 0), mat("#ffffff", 0.5, emit=1.3), None, bevel=0), u, x) for r_, u, x in ((0.30, 0.1, 0.16), (0.22, 0.6, 0.30), (0.34, 0.35, 0.52), (0.25, 0.8, 0.64))]; g_ = flecha((0.90, 0.25, -0.55), (0.90, 0.25, 0.05), 0.050, mat("verde", 0.4, emit=1.0)); Ch = burbujas(20, mat("#ffb545", 0.4, emit=4.0), None, 7, 0.013)

    @S.on
    def f(t):
        u = max(0.0, t - t1); h = 0.62 * smooth(u / 2.4) if u < 2.4 else 0.62; pon(h, -1.36, -0.72); q = smooth(u / 0.25); parado(B, t, 0.75 * q); B.J["cuello"].rotation_euler = (0.25 * q, 0, 0.1); C.location.x += 0.004 * math.sin(40 * t) * q
        for e, s in fr:
            e.location = (s * 0.09 * q, 0, zp + 0.07 * q)
        for o, uu, x in V:
            c = (uu + 1.5 * t) % 1; o.location = (x, 0.28, -0.35 + h - 1.1 * c); o.scale = (1, 1, 0.02 + q * (1 - c)); o.hide_render = q < 0.1
        grow(g_, pop(t, w("arriba") - 0.35, 0.35) * (1 + 0.08 * math.sin(11 * t))); g_.location.z = -0.70 + h
        for i, (o, uu, x, s, z) in enumerate(Ch):
            c = u / (0.3 + 0.3 * uu); o.hide_render = not 0 < c < 1; sd = 1 if i % 2 else -1; o.location = (sd * (0.36 + 0.4 * c * uu), 0.12, zp + 0.36 + 0.25 * c * z - 0.2 * c * c); grow(o, s * (1 - c))
    S.camera((0.08, 0, -0.16), 5.6, (-7, 10), (5, 5), lens=50); S.tag("SIN FRENOS", lambda t: (0.1, 0.25, -1.44), 0.2, t1=w("te") - 0.05, side=0, big=True, color="rojo", dy=0.15); S.tag("¡HACIA ARRIBA!", lambda t: (0.1, 0.25, -1.44), w("te"), side=0, big=True, color="verde", dy=0.15)


def bombardero(parent=None, s=1.0):
    """bimotor de los 40 sin insignias: nariz de cristal hacia -X, doble timon."""
    g = empty("bimotor", parent); g.scale = (s,) * 3; v = mat("#6b7446", 0.6); gr = mat("#9aa3a8", 0.5); cr = mat("#bfe3f5", 0.1, 0.2, coat=1.0); loft([(-0.50, 0, 0.03, 0.03), (-0.46, 0, 0.065, 0.07), (-0.36, 0.005, 0.080, 0.088), (-0.10, 0.01, 0.085, 0.098), (0.15, 0.01, 0.075, 0.085), (0.42, 0.025, 0.040, 0.045), (0.52, 0.03, 0.022, 0.026)], v, g, 24, 1); ball(0.066, (-0.465, 0, 0), cr, g, (0.8, 1, 1), low=True, n=3); ball(0.055, (-0.24, 0, 0.085), cr, g, (1.7, 0.95, 0.7), low=True, n=3); P = []
    for y in (-1, 1):
        mesh("ala", [(-0.20, 0, 0.03), (0.04, 0, 0.03), (-0.17, y * 0.30, 0.055), (0.03, y * 0.30, 0.055), (-0.09, y * 0.68, 0.045), (0.00, y * 0.68, 0.045)], [(0, 1, 3, 2), (2, 3, 5, 4)], v, g).modifiers.new("s", "SOLIDIFY").thickness = 0.028; e = empty("motor", g, (-0.18, y * 0.235, 0.03)); lathe([(0.0, -0.10), (0.052, -0.10), (0.060, 0.0), (0.050, 0.16), (0.018, 0.30), (0.0, 0.30)], v, e, 28, rot=(0, 0, -math.pi / 2), closed=False); h = empty("helice", e, (-0.115, 0, 0)); ball(0.020, (0, 0, 0), gr, h, (1.4, 1, 1), low=True, n=3); [box((0.006, 0.020, 0.13), (0, 0.065 * math.sin(a), 0.065 * math.cos(a)), mat("#2b313c", 0.4), h, rot=(-a, 0.3, 0), bevel=0) for a in (0, TAU / 3, 2 * TAU / 3)]; P.append(h)
        box((0.12, 0.018, 0.17), (0.49, y * 0.20, 0.075), v, g, bevel=0.008)
    box((0.10, 0.42, 0.014), (0.49, 0, 0.045), v, g, bevel=0.004); return g, P


def torre(parent=None, z0=-1.40, H=2.25, c="#cbbd9f"):
    """rascacielos escalonado de los años 30, inventado: 102 pisos en H, con un corte al frente que deja ver el cubo del elevador. Devuelve fn(piso) = altura."""
    g = empty("torre", parent, (0, 0, z0)); m = mat(c, 0.8); Pz = lambda p: H * 0.90 * p / 102; B_ = [(1.02, 0.72, 0, 10), (0.80, 0.60, 10, 30), (0.62, 0.50, 30, 72), (0.52, 0.42, 72, 88), (0.38, 0.32, 88, 98), (0.24, 0.22, 98, 102)]; V, F, V2, F2 = [], [], [], []
    for a, b, p0, p1 in B_:
        z, h = Pz(p0), Pz(p1) - Pz(p0); sl = 0.075; [box(((a / 2 - sl), b, h), (s * (a / 2 + sl) / 2, 0, z + h / 2), m, g, bevel=0.004) for s in (-1, 1)]; box((2 * sl, b - 0.16, h), (0, -0.08, z + h / 2), mat("#2a2f3a", 0.9), g, bevel=0); n = max(2, int((a / 2 - sl) / 0.045))
        for s in (-1, 1):
            for k in range(n):
                x = s * (sl + (a / 2 - sl) * (k + 0.5) / n)
                for f_ in range(int(p0) + 1, int(p1), 2):
                    zz = Pz(f_); q = 0.011; L, G_ = (V2, F2) if (f_ * 7 + k * 5 + (s > 0) * 3) % 5 == 0 else (V, F); i = len(L); L += [(x - q, b / 2 + 0.003, zz), (x + q, b / 2 + 0.003, zz), (x + q, b / 2 + 0.003, zz + 0.022), (x - q, b / 2 + 0.003, zz + 0.022)]; G_.append((i, i + 3, i + 2, i + 1))
    mesh("ventanas", V, F, mat("#4a5a70", 0.2, 0.2, coat=1.0), g); mesh("luces", V2, F2, mat("#ffd98a", 0.4, emit=1.6), g); lathe([(0.0, 0.0), (0.075, 0.0), (0.06, 0.07), (0.03, 0.09), (0.012, 0.11), (0.006, H * 0.10), (0.0, H * 0.10)], mat("#dfe5ee", 0.3, 0.5), g, 32, at=(0, 0, Pz(102)), rot=(math.pi / 2, 0, 0), closed=False); return lambda p: z0 + Pz(p)


def e7(S, T, P, w):   # 1945, niebla: el bimotor choca entre los pisos 78 y 80 y se cortan los cables
    stage(S, "#33455e", 2.4); S.floor_ob.location.z = -1.42; pz = torre(); tc, t2, t3 = w("choco") + 0.12, w("corto") + 0.15, w("cables") + 0.10; A, H = bombardero(None, 0.62); r = random.Random(8); zi = pz(79); [building(None, (x, y, -1.42), h, 8, 0.24, c) for x, y, h, c in ((0.82, -0.7, 0.75, "#9aa4b2"), (-0.80, -0.6, 0.95, "#a8adb8"), (0.62, 0.42, 0.38, "#b5aa98"), (-0.70, 0.45, 0.46, "#a3907f"), (1.10, -0.1, 0.5, "#8f98a6"), (-1.10, 0.0, 0.62, "#97a0ad"))]; N = [(W.cloud((0, 0, 0), 0.26, None, mat("#e9eef4", 0.95, emit=0.25, alpha=0.88), k), k) for k in range(9)]; hu = [(ball(0.11, (0, 0, 0), mat(c, 0.95), None, low=True, n=3), r.random(), r.uniform(-1, 1), r.uniform(-1, 1)) for c in ("#59616e", "#787f8b", "#3f4550") for _ in range(12)]; Ch = burbujas(50, mat("#ff9a3d", 0.4, emit=3.5), None, 4, 0.020); De = [(box((0.03, 0.03, 0.03), (0, 0, 0), mat("#b5a88b", 0.9), None, bevel=0.003), r.random(), r.uniform(-1, 1), r.uniform(-1, 1)) for _ in range(26)]
    c = empty("cabinita"); box((0.105, 0.05, 0.13), (0, 0, 0), mat("naranja", 0.4, emit=1.5), c, bevel=0.006); box((0.075, 0.01, 0.09), (0, 0.026, 0), mat("#fff1cf", 0.4, emit=2.6), c, bevel=0); yq = 0.27; ro = mat("#ffd34d", 0.4, emit=1.6); K = [tube([(x, yq, 0), (x, yq, 1)], 0.0038, ro, None, smooth_path=False) for x in (-0.036, -0.022, -0.007, 0.007, 0.022, 0.036)]; zt = pz(97); ag = ball(0.10, (0.24, 0.16, zi), mat("#22262f", 0.95), None, (0.35, 1.0, 1.0), low=True, n=3); br = ball(0.075, (0.262, 0.16, zi), mat("#ff7a2a", 0.5, emit=2.4), None, (0.3, 0.9, 0.9), low=True, n=3)

    @S.on
    def f(t):
        k = t / tc; x = lerp(1.12, 0.42, k); A.location = (x, 0.16, zi + 0.03 * math.sin(2.4 * t) * (1 - cl(k))); A.rotation_euler = (0.10 * math.sin(1.9 * t), 0.03, 0); hid(A, t >= tc); [setattr(h, "rotation_euler", (1.9 * 24 * t, 0, 0)) for h in H]; u = max(0.0, t - tc); [hid(o, t < tc) for o in (ag, br)]; grow_ = 1 + 0.15 * math.sin(11 * t); br.scale = (0.3, 0.9 * grow_, 0.9 * grow_)
        for i, (o, uu, a, b) in enumerate(hu):
            p = (u - 0.5 * uu) / 2.6 if u < 9 else 0; p = p if p < 1 else (p % 1); o.hide_render = p <= 0; o.location = (0.30 + 0.20 * a * p + 0.42 * p + 0.06 * a, 0.20 + 0.25 * b * p, zi + 0.05 * b + 0.55 * p * (0.4 + 0.6 * uu)); grow(o, (0.55 + 1.6 * p) * (1 - p ** 3))
        for i, (o, uu, a, s, b) in enumerate(Ch):
            p = u / (0.4 + 0.5 * uu); n = TAU * i / 50; o.hide_render = not 0 < p < 1; o.location = (0.32 + 0.55 * p * (0.3 + abs(math.cos(n))), 0.20 + 0.3 * p * abs(a), zi + 0.50 * p * math.sin(n) - 0.35 * p * p); grow(o, s * (1 - p))
        for o, uu, a, b in De:
            p = max(0.0, u - 0.1 * uu); o.hide_render = p <= 0; z = zi + 0.25 * b * p + 0.2 * p - 1.1 * p * p; o.location = (0.30 + 0.30 * p * (0.4 + uu), 0.24 + 0.22 * p * abs(a), max(-1.40, z)); o.rotation_euler = (7 * p * a, 6 * p, 0); grow(o, 0.5 + 0.9 * uu)
        for o, i in N:
            o.location = (-1.6 + (0.62 * i + 0.16 * t) % 3.4, (0.75, -0.75, -0.62)[i % 3], (-1.12 + 0.14 * (i // 3)) if i % 3 == 0 else -0.45 + 0.42 * (i % 4)); 
        q = max(0.0, t - t2); zc = pz(80) - 0.5 * 1.9 * max(0.0, t - t3) ** 2 + 0.006 * math.sin(40 * t) * (0 < u < 0.6) - 0.012 * smooth(q * 4) ; c.location = (0, yq, max(-1.28, zc)); ro.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 0.12 if q > 0 else 0.62, 0.08, 1); ro.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0 if q > 0 else 1.6
        for i, o in enumerate(K):   # cada cable se corta y su punta cae
            d = max(0.0, q - 0.13 * i); top = zc + 0.065 + (zt - pz(80) - 0.065) * math.exp(-5 * d); o.location.z = c.location.z + 0.065; o.scale = (1, 1, max(0.02, top - c.location.z - 0.065))
    S.camera((0.05, 0, -0.14), 5.7, (13, -9), (6, 4), lens=50); X = lambda t: (0, 0.42, -1.30); S.tag("NUEVA YORK, 1945", X, 0.05, t1=t2 - 0.1, side=0, big=True, color="blanco", dy=0.15); S.tag("SE CORTAN LOS 6 CABLES", X, t2, side=0, big=True, color="rojo", dy=0.15)


def e8(S, T, P, w):   # 75 pisos contados uno por uno
    stage(S, "#243447", 2.2); S.floor_ob.location.z = -1.62; z0, z1 = -1.16, 0.78; Z = lambda p: z0 + (z1 - z0) * p / 80; mu = mat("#4d5868", 0.9); box((0.60, 0.05, z1 - z0 + 0.10), (0, -0.22, (z0 + z1) / 2), mat("#313a48", 0.95), None, bevel=0); [box((0.09, 0.46, z1 - z0 + 0.10), (x, 0, (z0 + z1) / 2), mu, None, bevel=0.004) for x in (-0.345, 0.345)]; box((0.78, 0.46, 0.08), (0, 0, z0 - 0.04), mu, None, bevel=0.004)
    for p in range(0, 81):
        b = p % 25 == 0 and p > 0; box((0.60, 0.015, 0.006 if not b else 0.012), (0, -0.19, Z(p)), mat("naranja" if b else "#7f8b9c", 0.6, emit=0.9 if b else 0.15), None, bevel=0)
        if b:
            text3d(p, 0.13, mat("blanco", 0.4, emit=0.8), None, (0.52, 0.20, Z(p)), 0.012); box((0.07, 0.02, 0.012), (0.40, 0.235, Z(p)), mat("naranja", 0.5, emit=1.0), None, bevel=0)
    C = cabina(None, 0.235, luz=3.0); B = Cuerpo(C, (0, 0.08, 0.86), 0.72, c="rojo", pant="#5a1f2a", largo=True); m = mat("#c6cfdb", 0.3, 0.8); K = [tube([(0, 0, 0)] * 6, 0.0065, m) for _ in range(6)]; t0, t1 = 0.0, w("pisos") + 0.42; r = random.Random(4); V = [(box((0.007, 0.006, r.uniform(0.12, 0.30)), (0, 0, 0), mat("#ffffff", 0.5, emit=1.5), None, bevel=0), r.random(), r.uniform(-0.26, 0.26)) for _ in range(12)]; Po = burbujas(34, mat("#d9dee6", 0.95), None, 5, 0.045); piso = lambda t: 75 * (1 - (lambda k: k * k * (1.9 - 0.9 * k))(cl((t + 0.25) / (t1 + 0.25)))); S.light((0.2, 2.4, 0.2), (0, 0, 0), 60, 1.2)

    @S.on
    def f(t):
        p = piso(t); u = max(0.0, t - t1); q = 1 - smooth((t - t1 + 0.1) / 0.2); z = Z(p) + 0.03 + 0.03 * abs(math.sin(11 * u)) * math.exp(-5 * u) * (u > 0); C.location = (0.004 * math.sin(50 * t) * q, 0, z); parado(B, t, 0.9 * q + 0.1); B.g.location.z = 0.83 + 0.14 * q
        if q < 0.5:
            B.J["hombroi"].rotation_euler = (0, -2.5 + 0.25 * math.sin(12 * t), 0); B.boca.scale = (1.4, 0.5, 0.6)
        for i, o in enumerate(K):
            x = -0.05 + 0.02 * i; zt = z + 0.385; flojo(o, [(x + 0.035 * math.sin(16 * t + 1.1 * j + i) * j / 5, 0.03 * math.cos(13 * t + j + 2 * i) * j / 5, zt + (0.25 + 0.02 * i) * (j / 5) * (0.35 + 0.65 * q)) for j in range(6)])
        for o, uu, x in V:
            c = (uu + 2.2 * t) % 1; o.location = (x, 0.16, z + 0.1 + 0.75 * c); o.hide_render = q < 0.5 or t < 0.1 or o.location.z > z1 + 0.1; o.scale = (1, 1, 1 - c)
        for i, (o, uu, a, s, b) in enumerate(Po):
            c = (u - 0.1 * uu) / 0.9; o.hide_render = not 0 < c < 1; n = math.pi * i / 33; o.location = ((0.20 + 0.45 * c) * math.cos(n) * (1 if i % 2 else 0.8), 0.24 + 0.25 * c * uu, z0 + 0.05 + 0.30 * c * math.sin(n) * uu); grow(o, s * (0.4 + 1.0 * c) * (1 - c))
    S.camera((0.06, 0, -0.14), 5.6, (12, -8), (3, 3), lens=50); X = lambda t: (0, 0.25, z0 - 0.04); S.tag(lambda t: f"PISO {int(math.ceil(piso(t) - 0.001))}" if t < t1 else "75 PISOS", X, -1, t1=w("sobrevivio") - 0.02, side=0, big=True, color="rojo", dy=0.175); S.tag("¡SOBREVIVIÓ!", X, w("sobrevivio") + 0.03, side=0, big=True, color="verde", dy=0.175)


def e9(S, T, P, w):   # el fondo: el aire apretado y los cables enrollados como resorte
    stage(S, "tierra", 2.0); S.floor_ob.location.z = -1.60; mu = mat("#6d7684", 0.9); box((1.62, 0.06, 3.6), (0, -0.52, 0.30), mu, None, bevel=0); [box((0.14, 0.80, 3.6), (x, -0.12, 0.30), mat("#5d6674", 0.95), None, bevel=0) for x in (-0.80, 0.80)]; box((1.74, 0.94, 0.12), (0, -0.08, -1.42), mat("#4a5260", 0.95), None, bevel=0.01); [box((1.62, 0.02, 0.05), (0, -0.485, z), mat("naranja", 0.6), None, bevel=0) for z in (0.95,)]; ya, yb = 0.02, w("cables") + 0.25; C = cabina(None, 0.86, c="#a8793f"); B = Cuerpo(C, (0, 0.05, 0.83), 0.72, c="rojo", pant="#5a1f2a", hair="#6b3a1e", largo=True); lathe([(0.15, 0.0), (0.155, 0.05), (0.13, 0.09), (0.0, 0.10)], mat("#7a2f35", 0.8), B.H, 36, at=(0, -0.02, 0.10), rot=(math.pi / 2 - 0.12, 0, 0), closed=False); [hid(e, True) for e, _ in B.pelo]
    m = mat("#c6cfdb", 0.3, 0.8); R_ = [tube([(0, 0, 0)] * 61, 0.030, m, None, smooth_path=False) for _ in range(3)]; N = 60; A = burbujas(70, mat("#8fd8ff", 0.3, emit=1.4), None, 6, 0.030); bl = mat("#8fd8ff", 0.3, emit=1.2); F_ = [flecha((x, 0.42, -1.24), (x, 0.42, -0.90), 0.036, bl) for x in (-0.46, 0.46)]; zb = -1.36

    @S.on
    def f(t):
        k = smooth((t - ya) / (yb - ya)); u = max(0.0, t - yb); z = lerp(-0.28, -0.96, k) + 0.045 * math.sin(9 * u) * math.exp(-2.6 * u); C.location = (0.004 * math.sin(45 * t) * (1 - k), 0, z); q = 1 - smooth((t - yb) / 0.5); parado(B, t, 0.25 + 0.6 * q); B.J["cuello"].rotation_euler = (-0.05, 0.05 * math.sin(4 * t), 0.15)
        h = max(0.10, z - 0.08 - zb)
        for j, o in enumerate(R_):
            rr_ = 0.30 - 0.075 * j
            for n, p in enumerate(o.data.splines[0].points):
                v = n / N; a = TAU * 3.5 * v + 2.1 * j; x = rr_ * (1 + 0.10 * math.sin(3 * a + j)); p.co = (x * math.cos(a) * 1.35, x * math.sin(a), zb + 0.03 + (min(h, 0.60) - 0.05) * v * (1 - 0.10 * j), 1)
        for i, (o, uu, a, s, b) in enumerate(A):
            sd = 1 if i % 2 else -1; c = (uu + (0.9 + 0.5 * uu) * t) % 1
            if i < 44:
                o.location = (0.60 * a, 0.36 + 0.06 * b, zb + 0.06 + (h - 0.08) * (0.5 + 0.5 * b * math.cos(5 * t + i))); grow(o, s * (1.15 - 0.3 * k))
            else:
                o.location = (sd * (0.56 + 0.05 * math.sin(9 * c)), 0.36, zb + h + 1.75 * c); grow(o, s * (1 - c) * (1 - 0.7 * smooth(u / 0.6)))
        for i, o in enumerate(F_):
            grow(o, pop(t, w("aire") - 0.1, 0.3) * (1 + 0.10 * math.sin(12 * t + i)) * (1 - smooth((t - yb + 0.1) / 0.3)) + 0.001); o.hide_render = False; o.location.z = -1.30 
    S.camera((0, 0, -0.24), 6.0, (12, -9), (6, 6), lens=50); X = lambda t: (0, 0.42, -1.42); S.tag("AIRE ATRAPADO", X, w("aire") - 0.1, t1=w("cables") - 0.12, side=0, big=True, color="azul", dy=0.155); S.tag("CABLES COMO RESORTE", X, w("cables") - 0.05, side=0, big=True, dy=0.155)


def bucle(S, T, P, w):
    toma(S, -T, T)
