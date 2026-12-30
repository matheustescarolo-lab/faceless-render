"""qp03: la puerta del avion en pleno vuelo (corto). A 11,000 m la cabina empuja la puerta contra su marco con 10,700 kg (Boeing 767): unas 3.3 veces mas presion adentro
que afuera (10.92 contra 3.3 psi). La puerta es un tapon: mas ancha por dentro que su hueco. Asiana 8124 (2023) la abrio a 213 m, donde casi no hay diferencia.
La ultima escena es la toma del inicio en tiempo negativo."""
from qp01 import burbujas
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import world as W
import numpy as np
import random

T0 = 164 / 24
CIELO = "#58a9e6"
rr = lambda x0, x1, z0, z1, r, n=7: [(cx + r * math.cos(a), cz + r * math.sin(a)) for cx, cz, b in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)) for a in [math.radians(b + 90 * k / n) for k in range(n + 1)]]


def puerta(parent=None, w_=0.78, h=1.40, c="#e8722a", d=0.10):
    """puerta de avion (tapon) de pie, cara interior a +Y, centro en el origen: el lado de adentro es mas grande que el de afuera. Devuelve (grupo, palanca)."""
    g = empty("puerta", parent); A, B = rr(-w_ / 2, w_ / 2, -h / 2, h / 2, 0.10), rr(-w_ / 2 + 0.07, w_ / 2 - 0.07, -h / 2 + 0.07, h / 2 - 0.07, 0.08); n = len(A)
    mesh("tapon", [(x, d / 2, z) for x, z in A] + [(x, -d / 2, z) for x, z in B], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], mat(c, 0.5, coat=0.3), g, bevel=0.008)
    plate([rr(-w_ / 2 + 0.08, w_ / 2 - 0.08, -h / 2 + 0.08, h / 2 - 0.08, 0.07)], 0.025, mat("#f3ede2", 0.6), g, 0.006, at=(0, d / 2 + 0.012, 0)); lathe([(0.075, 0.0), (0.110, 0.0), (0.110, 0.03), (0.075, 0.03)], steel(), g, 40, at=(0, d / 2 + 0.02, 0.36)); cyl(0.080, 0.02, (0, d / 2 + 0.024, 0.36), mat("#bfe6ff", 0.1, emit=1.6), g, "y", 36)
    box((w_ - 0.22, 0.012, 0.16), (0, d / 2 + 0.030, -h / 2 + 0.22), mat("#d9d2c4", 0.7), g, bevel=0.02); box((0.34, 0.016, 0.15), (0.0, d / 2 + 0.030, 0.02), mat("#c9c2b4", 0.6), g, bevel=0.02); p = empty("palanca", g, (0.12, d / 2 + 0.05, 0.02)); cyl(0.040, 0.05, (0, 0, 0), steel(), p, "y", 28, 0.006); box((0.32, 0.035, 0.050), (-0.15, 0.035, 0), mat("rojo", 0.4, coat=0.5), p, bevel=0.012); return g, p


def cabina_avion(S, xd, z0=-0.95, z1=1.30):
    """interior: piso, pared del fondo con ventanillas por donde pasan nubes y pared lateral con el hueco de la puerta en x = xd."""
    cr, ci = mat("#dfe4ea", 0.65), mat(CIELO, 0.8, emit=1.0); box((3.6, 2.2, 0.08), (0.6, -0.10, z0 - 0.04), mat("#35507c", 0.95), None, bevel=0); box((0.02, 0.02, 0.02), (0, 0, z0), cr); L = [rr(xd - 0.1, 2.6, z0, z1 + 0.6, 0.02)] + [rr(xd + 0.42 + 0.46 * k, xd + 0.66 + 0.46 * k, 0.22, 0.56, 0.10) for k in range(6)]
    plate(L, 0.06, cr, None, 0.004, at=(0, -1.10, 0)); box((5, 0.02, 3), (0.6, -1.75, 0.2), ci, None, bevel=0); [lathe([(0.125, -0.02), (0.150, -0.02), (0.150, 0.02), (0.125, 0.02)], mat("#ffffff", 0.5), None, 36, at=(xd + 0.54 + 0.46 * k, -1.06, 0.39)).__setattr__("scale", (1.0, 1, 1.38)) for k in range(6)]
    plate([rr(-1.15, 0.55, z0, z1 + 0.6, 0.02), rr(-0.44, 0.30, z0 + 0.04, z0 + 1.40, 0.10)], 0.10, cr, None, 0.004, at=(xd - 0.05, 0, 0), rot=(0, 0, math.pi / 2)); box((3.4, 0.42, 0.30), (xd + 1.75, -0.90, 1.12), mat("#eef1f5", 0.5), None, bevel=0.05); box((3.4, 0.02, 0.03), (xd + 1.75, -0.685, 1.02), mat("#fff3d0", 0.4, emit=2.2), None, bevel=0)
    N = [(W.cloud((0, -1.55, 0.25), 0.20, None, mat("#ffffff", 0.9, emit=0.5), k), k) for k in range(5)]
    return lambda t: [setattr(c.location, "x", xd - 0.4 + (0.85 * k + 2.6 * (t + 20)) % 4.2) for c, k in N]


def toma(S, off, T):   # jala la palanca con todo; la puerta ni se mueve; llegan los elefantes de aire a apretarla
    stage(S, "petroleo", 2.2); S.floor_ob.location.z = -1.4; xd = -0.86; z0 = -0.95; nub = cabina_avion(S, xd); G = empty("marco", None, (xd - 0.0, -0.07, z0 + 0.72), (0, 0, -math.pi / 2)); pu, pa = puerta(G, 0.80, 1.40)
    B = Cuerpo(None, (0, 0, 0), 0.76, c="#2f7de1", pant="#2b3550", largo=True); pie = empty("pies", None, (xd + 0.20, -0.02, z0 + 0.02)); B.g.parent = pie; B.g.location = (0, 0, 1.15 * 0.76); B.g.rotation_euler = (0, 0, math.pi / 2); E = [elefante(None, (0, 0, z0), 0.84), elefante(None, (0, 0, z0), 0.84, "#9aa1ad")]; te = 4.05; D = burbujas(12, mat("#9fdcff", 0.1, coat=1.0), None, 5, 0.020); X = burbujas(16, mat("#ffffff", 0.5, emit=1.2), None, 9, 0.030)
    S.light((1.6, 2.2, 1.2), (-0.4, 0, 0), 60, 1.2)

    @S.on
    def f(t):
        g = t + off; nub(g); u = g - te - 0.55; hit = max(0.0, u); sh = 0.03 * math.exp(-7 * hit) * math.sin(45 * hit) if hit > 0 else 0; j = 0.030 * math.sin(17 * g) + 0.05 * math.sin(3.1 * g); q = smooth((g - te + 0.1) / 0.4); pie.rotation_euler = (0, 0.44 + j * (1 - 0.6 * q), 0); pie.location.z = z0 + 0.02 + abs(sh); pu.location = (0, 0.012 * max(0, math.sin(17 * g)) * (1 - q) - 0.4 * abs(sh), 0); pa.rotation_euler = (0, 0.20 * math.sin(17 * g) * (1 - q), 0); J = B.J; bpy.context.view_layer.update()
        for n, k in (("i", -0.10), ("d", -0.24)):
            agarra(B, n, pa.matrix_world @ Vector((k, 0.045, 0.0)))
        for n, x in (("d", -1), ("i", 1)):
            J["cadera" + n].rotation_euler = (0.42 + 0.10 * x, -x * 0.10, 0); J["rodilla" + n].rotation_euler = (-0.30 - 0.05 * x, 0, 0); J["pie" + n].rotation_euler = (0.25, 0, 0)
        J["cuello"].rotation_euler = (-0.10 + 0.08 * math.sin(17 * g), 0, -1.05 * (0.35 + 0.65 * q)); B.boca.scale = (1.0 + 0.4 * q, 0.5, 0.55 + 0.9 * q)
        for i, (o, h, P, O) in enumerate(E):
            z = 0.35 * i; k = cl((g - te - 0.02 - 0.10 * i) / (0.55)); x1 = xd + 0.60 + 0.96 * i; x = lerp(x1 + 2.3, x1, k * k * (2 - k)); hid(o, g < te - 0.02); o.location = (x - 0.4 * abs(sh), 0.40, z0 + abs(0.05 * math.sin(16 * g)) * (k < 1)); o.rotation_euler = (0, 0.05 * smooth(hit * 3) + 0.012 * math.sin(20 * g), 0)
            for n, p in enumerate(P):
                p.rotation_euler = (0, 0.5 * math.sin(16 * g + (0, 3.1, 3.1, 0)[n]) if k < 1 else (0.20 if n > 1 else 0.10) + 0.05 * math.sin(14 * g + n), 0)
            for e, y in O:
                e.rotation_euler = (0, 0, y * (0.35 + 0.30 * math.sin(9 * g + i)))
        c = B.H.matrix_world.translation
        for i, (o, uu, a, s, b) in enumerate(D):
            p = (uu + 1.3 * g) % 1; o.location = c + Vector((0.12 + 0.35 * p, 0.10 + 0.12 * a, 0.10 + 0.16 * b + 0.25 * p - 0.5 * p * p)); grow(o, s * (1 - p) * min(1, p * 6))
        for i, (o, uu, a, s, b) in enumerate(X):
            p = hit / (0.45 + 0.3 * uu); o.hide_render = not 0 < p < 1; o.location = (xd + 0.10 + 0.35 * p * uu, 0.1 + 0.4 * a * (0.3 + p), 0.0 + 0.8 * b * (0.4 + 0.6 * p)); grow(o, s * (1 - p))
    az = lambda g: 27 - 13 * g / T0
    S.camera((-0.13, 0.0, -0.08), 5.7, (az(off), az(off + T)), (6, 6), lens=50); S.tag("A 11,000 METROS", lambda t: (0.0, 0.6, z0), -3 - off, t1=3.30 - off, side=0, big=True, color="blanco", dy=0.18); S.tag("IMPOSIBLE", lambda t: (0.0, 0.6, z0), 3.42 - off, side=0, big=True, color="rojo", dy=0.18)


def e0(S, T, P, w):
    toma(S, 0.0, T)


def e1(S, T, P, w):   # fuselaje en corte: adentro el aire esta apretado, afuera casi no hay
    stage(S, "#24507d", 1.9); S.floor_ob.location.z = -1.5; R = 0.80; lathe([(R, -0.22), (R + 0.055, -0.22), (R + 0.055, 0.22), (R, 0.22)], mat("#eef1f6", 0.35, 0.1, coat=0.5), None, 96); [lathe([(R - 0.035, y - 0.02), (R, y - 0.02), (R, y + 0.02), (R - 0.035, y + 0.02)], steel(), None, 96) for y in (-0.16, 0.0, 0.16)]; box((1.46, 0.42, 0.05), (0, 0, -0.30), mat("#35507c", 0.8), None, bevel=0.008); lathe([(R + 0.05, 0.0), (R + 0.062, 0.0), (R + 0.062, 0.05), (R + 0.05, 0.05)], mat("naranja", 0.4, emit=0.5), None, 96)
    for x in (-0.50, -0.30, 0.0, 0.30, 0.50):
        box((0.15, 0.16, 0.05), (x, -0.05, -0.12), mat("#c0392f", 0.8), None, bevel=0.02); box((0.15, 0.05, 0.30), (x, -0.13, 0.03), mat("#d24a3c", 0.8), None, bevel=0.02); cyl(0.012, 0.16, (x, -0.05, -0.21), steel(), None, "z", 12)
    r = random.Random(3); A = [(ball(0.026, (0, 0, 0), mat("#7fd0ff", 0.2, emit=1.3), None, low=True, n=3), r.uniform(0, TAU), 0.74 * math.sqrt(r.random()), r.uniform(1.5, 3.2), r.choice((-1, 1)), r.uniform(0.05, 0.24)) for _ in range(99)]; O = [(ball(0.026, (0, 0, 0), mat("#7fd0ff", 0.2, emit=1.3), None, low=True, n=3), TAU * k / 16 + r.uniform(-0.1, 0.1), r.uniform(0.98, 1.25), r.uniform(0, 6)) for k in range(16)]
    am, bl = mat("naranja", 0.4, emit=0.9), mat("#cfe6ff", 0.5, emit=0.5); F_ = [(flecha((0.60 * math.cos(a), 0.30, 0.60 * math.sin(a)), (0.985 * math.cos(a), 0.30, 0.985 * math.sin(a)), 0.036, am), k) for k, a in enumerate([TAU * j / 8 + 0.39 for j in range(8)])]; H = [flecha((1.12 * math.cos(a), 0.26, 1.12 * math.sin(a)), (0.99 * math.cos(a), 0.26, 0.99 * math.sin(a)), 0.017, bl) for a in [TAU * j / 8 for j in range(8)]]; t1 = w("empuja") - 0.1

    @S.on
    def f(t):
        for o, a, q, v, s, y in A:
            p = q + 0.05 * math.sin(v * 5 * t + a * 7); b = a + s * 0.35 * v * t / (0.4 + q); o.location = (p * math.cos(b), y, p * math.sin(b))
        for o, a, q, k in O:
            b = a + 0.06 * math.sin(2 * t + k); o.location = (q * math.cos(b), 0.1 + 0.1 * math.sin(k), (q + 0.05 * math.sin(3 * t + k)) * math.sin(b))
        for o, k in F_:
            grow(o, max(0.001, pop(t, t1 + 0.03 * k, 0.4)) * (1 + 0.10 * math.sin(9 * t + k)))
        for o in H:
            grow(o, pop(t, w("afuera") - 0.15, 0.3))
    S.camera((0, 0, -0.02), 6.4, (16, -9), (5, 5), lens=50); S.tag("AIRE APRETADO", lambda t: (0, 0.3, 0.30), -1, t1=w("afuera") - 0.15, side=0, big=True, dy=0.36); S.tag("AFUERA: 3 VECES MENOS", lambda t: (0.0, 0.3, 0.30), w("afuera") - 0.1, side=0, big=True, color="azul", dy=0.36)


def e2(S, T, P, w):   # la puerta acostada en la bascula con 10 pesas de una tonelada
    stage(S, "vino", 1.8); S.floor_ob.location.z = -1.05; box((1.70, 0.95, 0.12), (0, 0, -0.97), mat("#3b4452", 0.5, 0.3), None, bevel=0.03); pl = empty("plato"); box((1.60, 0.86, 0.06), (0, 0, -0.86), steel(), pl, bevel=0.015); G = empty("acostada", pl, (0, 0, -0.77), (math.pi / 2, 0, math.pi / 2)); puerta(G, 0.80, 1.52); H = mat("#4a525f", 0.45, 0.5); Q = []; t2 = w("puerta") + 0.1; r = random.Random(2); n = 0
    for f_, c in enumerate((4, 3, 2, 1)):
        for k in range(c):
            e = empty("pesa", None); lathe([(0.0, 0.0), (0.155, 0.0), (0.170, 0.02), (0.142, 0.235), (0.060, 0.262), (0.0, 0.265)], H, e, 40, rot=(math.pi / 2, 0, 0), closed=False); tube([(0.055, 0, 0.25), (0.05, 0, 0.315), (-0.05, 0, 0.315), (-0.055, 0, 0.25)], 0.014, H, e); box((0.17, 0.012, 0.13), (0, 0.152, 0.115), mat("naranja", 0.5), e, rot=(0.12, 0, 0), bevel=0.01); text3d("1 T", 0.085, mat("blanco", 0.4, emit=0.5), e, (0, 0.164, 0.115), 0.008); Q.append((e, (c - 1) * 0.177 - 0.354 * k, -0.695 + 0.288 * f_, 0.02 + (t2 - 0.45) * n / 9)); n += 1

    @S.on
    def f(t):
        s = 0
        for e, x, z, t0 in Q:
            u = cl((t + 0.55 - t0) / 0.24); e.location = (x, 0.0, z + 0.30 * (1 - u * u)); grow(e, smooth(u * 1.6)); hid(e, u <= 0.01); s += 0.012 * math.exp(-9 * max(0, t + 0.31 - t0)) * (t + 0.31 > t0)
        pl.location.z = -min(0.03, s) - 0.02 * cl(t / t2)
    kg = lambda t: int(round(10700 * smooth((t + 0.3) / (t2 + 0.3)), -2)); S.camera((0, 0, -0.10), 6.1, (17, -10), (8, 8), lens=50); S.tag(lambda t: f"{kg(t):,} KG", lambda t: (0, 0.5, -1.0), -1, side=0, big=True, dy=0.155)


def e3(S, T, P, w):   # vista desde adentro: la puerta llega a su hueco y no pasa
    stage(S, "azul", 1.9); S.floor_ob.location.z = -1.22; hw, hh = 0.40, 0.72; plate([rr(-1.02, 1.02, -1.14, 1.10, 0.10), rr(-hw + 0.045, hw - 0.045, -hh + 0.045, hh - 0.045, 0.085)], 0.12, mat("#dfe4ea", 0.55), None, 0.006); box((1.5, 0.02, 1.95), (0, -0.62, 0), mat(CIELO, 0.8, emit=0.8), None, bevel=0); N = [W.cloud((0, -0.55, -0.45 + 0.42 * k), 0.24, None, mat("#ffffff", 0.9, emit=0.4), k) for k in range(3)]; gl = mat("naranja", 0.4, emit=2.4); L = rr(-hw + 0.03, hw - 0.03, -hh + 0.03, hh - 0.03, 0.09); hu = tube([(x, 0.066, z) for x, z in L], 0.011, mat("#7fd0ff", 0.4, emit=2.2), closed=True, smooth_path=False); pu, pa = puerta(None, 2 * hw + 0.10, 2 * hh + 0.10); bo = tube([(x * 1.0, 0.055, z * 1.0) for x, z in rr(-hw - 0.05, hw + 0.05, -hh - 0.05, hh + 0.05, 0.10)], 0.014, gl, pu, closed=True, smooth_path=False); t1 = w("mas") + 0.05; X = burbujas(22, mat("#ffffff", 0.6, emit=0.8), None, 3, 0.028)

    @S.on
    def f(t):
        k = cl((t + 0.25) / (t1 + 0.25)); y = lerp(1.15, 0.115, k * k); u = max(0.0, t - t1); b = 0.10 * abs(math.sin(9 * u)) * math.exp(-4.5 * u); pu.location = (0, y + b, 0.0); pu.rotation_euler = (0, 0, 0.35 * (1 - k) + 0.02 * math.sin(30 * u) * math.exp(-6 * u)); bo.data.bevel_depth = 0.010 + 0.012 * smooth(u / 0.2) * (0.6 + 0.4 * math.sin(12 * t))
        for i, c in enumerate(N):
            c.location.x = -0.62 + (0.42 * i + 1.6 * t) % 1.24; grow(c, 0.24 * smooth(6 * (0.62 - abs(c.location.x))))
        for i, (o, uu, a, s, z) in enumerate(X):
            p = u / (0.4 + 0.3 * uu); q = TAU * i / 22; o.hide_render = not 0 < p < 1; o.location = ((hw + 0.06 + 0.22 * p) * math.cos(q), 0.16 + 0.2 * p, (hh + 0.06 + 0.22 * p) * math.sin(q)); grow(o, s * (1 - p))
    S.camera((0, 0, -0.03), 6.1, (30, 12), (8, 8), lens=50); S.tag("NO CABE", lambda t: (0, 0.25, -1.0), t1, side=0, big=True, dy=0.155)


def e4(S, T, P, w):   # tina en corte: el agua sube y empuja el tapon a su hueco
    stage(S, "petroleo", 1.8); S.floor_ob.location.z = -1.30; po = mat("#f5f7fa", 0.25, coat=0.9); z = -0.52; d = 0.86
    for s in (-1, 1):
        plate([[(s * 0.115, z), (s * 0.155, z + 0.12), (s * 0.66, z + 0.12), (s * 0.80, z + 0.26), (s * 0.865, z + 1.02), (s * 1.0, z + 1.04), (s * 1.0, z + 1.12), (s * 0.80, z + 1.12), (s * 0.90 - s * 0.0, z + 1.12), (s * 0.99, z + 1.12), (s * 0.99, z + 1.0), (s * 0.93, z + 0.98), (s * 0.87, z + 0.20), (s * 0.70, z)]], d, po, None, 0.006); [cyl(0.05, 0.30, (s * 0.62, y, z - 0.15), mat("laton", 0.25, 0.9), None, "z", 24, 0.01, r2=0.075) for y in (-0.30, 0.30)]
    lathe([(0.115, 0.0), (0.145, 0.0), (0.145, -0.62), (0.115, -0.62)], mat("laton", 0.25, 0.9), None, 40, at=(0, 0.0, z), rot=(math.pi / 2, 0, 0)); g = empty("tapon", None, (0, 0.30, z)); lathe([(0.0, -0.01), (0.105, -0.01), (0.165, 0.135), (0.150, 0.155), (0.0, 0.155)], mat("naranja", 0.55, coat=0.3), g, 48, rot=(math.pi / 2, 0, 0), closed=False); lathe([(0.018, -0.008), (0.034, -0.008), (0.034, 0.008), (0.018, 0.008)], steel(), g, 24, at=(0, 0, 0.18)); c = [ball(0.013, (0, 0, 0), steel(), None, low=True, n=2) for _ in range(34)]
    m = Sea(1.60, d - 0.05, 110, 10, alpha=0.62); F_ = [flecha((x, 0.44, z + 0.52), (x, 0.44, z + 0.20), 0.034, mat("#ffffff", 0.4, emit=1.4)) for x in (-0.13, 0.0, 0.13)]; pa = empty("pato"); am = mat("amarillo", 0.4, coat=0.6); ball(0.15, (0, 0, 0.06), am, pa, (1.25, 0.95, 0.80)); ball(0.095, (-0.12, 0, 0.225), am, pa); ball(0.045, (-0.215, 0, 0.215), mat("naranja", 0.4), pa, (1.2, 1.1, 0.5), low=True, n=3); ball(0.05, (0.17, 0, 0.13), am, pa, (1.2, 0.8, 0.9), low=True, n=3); [ball(0.016, (-0.165, y, 0.255), mat("negro", 0.2, coat=1.0), pa, low=True, n=3) for y in (-0.068, 0.068)]; [ball(0.085, (0.03, y, 0.09), am, pa, (1.2, 0.4, 0.8), low=True, n=3) for y in (-0.13, 0.13)]
    t1 = w("presion") - 0.1; lv = lambda t: z + 0.45 + 0.47 * smooth((t + 0.2) / 2.6); xs = lambda Z: np.clip(0.66 + 0.14 * np.clip((Z - z - 0.12) / 0.14, 0, 1) + 0.065 * np.clip((Z - z - 0.26) / 0.76, 0, 1), 0, 0.86); B = burbujas(18, mat("#ffffff", 0.1, alpha=0.6, coat=1.0), None, 6, 0.022)

    @S.on
    def f(t):
        h = lv(t); m.set(lambda X, Y: h + 0.016 * np.sin(8 * X + 5 * t) + 0.008 * np.sin(13 * X - 7 * t + 4 * Y), lambda X: z + 0.12 + 0.14 * np.clip((np.abs(X) - 0.66) / 0.14, 0, 1)); pa.location = (0.42 + 0.10 * math.sin(0.9 * t), 0.18, h + 0.012 * math.sin(4 * t)); pa.rotation_euler = (0.05 * math.sin(3 * t), 0.09 * math.sin(4 * t + 1), 0.45); q = smooth((t - t1) / 1.0); g.location.z = z + 0.030 * (1 - q) + 0.004 * math.sin(20 * t) * (1 - q)
        for k, o in enumerate(F_):
            o.location.z = z + 0.61 + 0.03 * math.sin(9 * t); grow(o, pop(t, t1 + 0.07 * k, 0.35) * (0.8 + 0.35 * q))
        for k, o in enumerate(c):
            u = k / 33; o.location = (-0.92 * u ** 1.5 + 0.0, 0.30, lerp(g.location.z + 0.20, z + 1.14, u) - 0.10 * math.sin(math.pi * u) + 0.01 * math.sin(3 * t + 5 * u))
        for i, (o, uu, a, s, b) in enumerate(B):
            p = (uu + 0.55 * t) % 1; o.location = (0.62 * a, 0.42, lerp(z + 0.16, h - 0.02, p)); grow(o, s * math.sin(math.pi * p))
    S.camera((0, 0, -0.18), 6.2, (12, -9), (7, 7), lens=50); S.tag("MÁS PRESIÓN = MÁS CERRADA", lambda t: (0, 0.44, z - 0.62), t1, side=0, big=True, dy=0.165)


def e5(S, T, P, w):   # corte de perfil: para salir tiene que entrar primero, y el aire la regresa
    stage(S, "morado", 1.8); S.floor_ob.location.z = -1.18; cr = mat("#dfe4ea", 0.55); xw = -0.42; box((2.1, 0.9, 0.06), (0.42, 0, -1.10), mat("#35507c", 0.9), None, bevel=0.01); ho = mat("#8894a6", 0.5, 0.4)
    for s, za, zb in ((1, 0.62, 1.12), (-1, -0.62, -1.07)):   # marco en corte con cara inclinada: mas ancho por dentro
        q = [(xw + 0.09, za + s * 0.05), (xw - 0.09, za - s * 0.05), (xw - 0.09, zb), (xw + 0.09, zb)]; plate([q], 0.80, cr, None, 0.004); plate([[(xw + 0.085, za + s * 0.052), (xw - 0.085, za - s * 0.048), (xw - 0.085, za - s * 0.02), (xw + 0.085, za + s * 0.08)]], 0.81, mat("naranja", 0.5, emit=0.5), None, 0)
    G = empty("puerta"); plate([[(xw + 0.09, 0.645), (xw - 0.09, 0.545), (xw - 0.09, -0.545), (xw + 0.09, -0.645)]], 0.78, mat("#e8722a", 0.5, coat=0.3), G, 0.006); box((0.012, 0.60, 0.95), (xw + 0.10, 0, 0), mat("#f3ede2", 0.6), G, bevel=0.01); tube([(xw + 0.10, 0.12, 0.10), (xw + 0.20, 0.12, 0.10), (xw + 0.20, 0.12, -0.14), (xw + 0.10, 0.12, -0.14)], 0.022, mat("rojo", 0.4, coat=0.5), G)
    B = Cuerpo(None, (0, 0, 0), 0.72, c="verde", largo=True); pie = empty("pies", None, (xw + 0.28, 0.14, -1.06)); B.g.parent = pie; B.g.location = (0, 0, 1.15 * 0.72); B.g.rotation_euler = (0, 0, math.pi / 2); A = burbujas(46, mat("#7fd0ff", 0.2, emit=1.1), None, 8, 0.026); gu = flecha((xw + 0.35, 0.42, 0.90), (xw + 1.15, 0.42, 0.90), 0.045, mat("verde", 0.4, emit=0.9)); t1 = w("jalarla"); F_ = [flecha((xw + 0.62, -0.28, z), (xw + 0.16, -0.28, z), 0.040, mat("#7fd0ff", 0.3, emit=1.0)) for z in (0.50, 0.17, -0.16, -0.49)]

    @S.on
    def f(t):
        k = max(0.0, math.sin(2 * math.pi * (t * 1.05 + 0.10))) ** 1.5; d = 0.085 * k; G.location.x = d + 0.004 * math.sin(38 * t) * k; pie.rotation_euler = (0, 0.36 + 0.16 * k, 0); J = B.J
        for n, y in (("i", 0.12), ("d", 0.12)):
            agarra(B, n, (xw + 0.21 + G.location.x, y, 0.04 if n == "i" else -0.07))
        for n, x in (("d", -1), ("i", 1)):
            J["cadera" + n].rotation_euler = (0.38 + 0.12 * x, -x * 0.10, 0); J["rodilla" + n].rotation_euler = (-0.28, 0, 0); J["pie" + n].rotation_euler = (0.22, 0, 0)
        J["cuello"].rotation_euler = (0.10, 0, -0.75); B.boca.scale = (1.1, 0.5, 0.5 + 0.6 * k); grow(gu, pop(t, t1 - 0.1, 0.35) * (1 + 0.08 * math.sin(10 * t)))
        for i, o in enumerate(F_):
            o.location.x = xw + 0.66 + d + 0.05 * math.sin(12 * t + i); grow(o, 1.0 + 0.12 * (1 - k))
        for i, (o, u, a, s, b) in enumerate(A):
            p = (u + 0.9 * t) % 1; o.location = (lerp(1.25, xw + 0.14 + d, p), -0.34 + 0.12 * a, 0.62 * b * (1 - 0.1 * p)); grow(o, s * min(1, 6 * p, 6 * (1 - p)))
    S.camera((0.05, 0, -0.04), 6.2, (17, 1), (5, 5), lens=50); S.tag("PRIMERO HACIA ADENTRO", lambda t: (0.0, 0.45, -1.06), t1 - 0.1, side=0, big=True, color="verde", dy=0.165)


def suelo(S, v, z=-1.0, seed=2, pista=False):
    """campo que corre bajo el avion: parcelas, arboles, casas. Devuelve fn(t). v>0: el paisaje va hacia la derecha (el avion hacia la izquierda)."""
    lejos = lambda y: y if not pista or abs(y - 0.10) > 0.72 else y - 1.5; r = random.Random(seed); g = empty("campo", None, (0, 0, z)); L = 12.0; cs = ("#6fae58", "#8bbd5f", "#5c9a4c", "#b8b45c", "#7fb868"); Q = []; box((16, 16, 0.02), (0, -3.0, -0.03), mat("#6aa653", 0.95), g, bevel=0)
    for i in range(16):
        for j in range(7):
            o = box((L / 16 * 0.96, 0.82, 0.02), (0, 0, 0), mat(cs[r.randrange(5)], 0.95), g, bevel=0); Q.append((o, L * i / 16, 1.81 - 0.86 * j, 0.0))
    for i in range(26):
        o = empty("arbol", g); k = r.uniform(0.6, 1.1); cyl(0.012 * k, 0.06 * k, (0, 0, 0.03 * k), mat("#7a5238", 0.9), o, "z", 8); ball(0.055 * k, (0, 0, 0.10 * k), mat("#3f7f3c", 0.85), o, low=True, n=2); Q.append((o, r.uniform(0, L), lejos(r.uniform(-2.4, 1.1)), 0.01))
    for i in range(12):
        o = cottage(g, s=0.13, c=("crema", "#cfe3ee", "#e8d6c8")[i % 3], roof=("rojo", "azul", "#a0522d")[i % 3]); Q.append((o, r.uniform(0, L), lejos(r.uniform(-2.0, 1.0)), 0.01))
    return lambda t: [setattr(o, "location", ((L / 2 - (x + v * (t + 9)) % L), y, h)) for o, x, y, h in Q]


def avion_abierto(s=1.0, gear=False):
    """avion con la nariz a la izquierda de la pantalla (+X) y la salida de atras del ala izquierda abierta, con el tobogan a medio salir."""
    H = empty("vuelo"); a = W.airliner(None, accent="azul", tail="azul", s=s, gear=gear); g = empty("giro", H, (0, 0, 0), (0, 0, math.pi)); a.parent = g; x = 0.30; box((0.060, 0.010, 0.120), (x, -0.112, -0.005), mat("#10141c", 0.9), a, bevel=0.004); lathe([(0.0, 0.0), (0.001, 0.0), (0.001, 0.001)], mat("#10141c", 0.9), a, 6); f = [box((0.070, 0.006, 0.006), (x, -0.116, z), mat("naranja", 0.4, emit=2.0), a, bevel=0) for z in (0.058, -0.068)] + [box((0.006, 0.006, 0.13), (x + q, -0.116, -0.005), mat("naranja", 0.4, emit=2.0), a, bevel=0) for q in (-0.035, 0.035)]
    d = empty("hoja", a, (x + 0.05, -0.150, -0.005)); box((0.058, 0.010, 0.120), (0.03, 0, 0), mat("naranja", 0.4, emit=0.4), d, bevel=0.004); to = tube([(x, -0.115, -0.055), (x + 0.03, -0.17, -0.075), (x + 0.08, -0.19, -0.10), (x + 0.14, -0.185, -0.11)], 0.016, mat("amarillo", 0.7), a); return H, a, d, to


def e6(S, T, P, w):   # baja al suelo: la presion extra cae a casi nada
    stage(S, "#7fb9e6", 2.4); S.floor_ob.location.z = -4.0; cam = suelo(S, 1.6, -1.02); H = empty("vuelo"); a = W.airliner(None, s=0.78, gear=True); g = empty("giro", H, (0, 0, 0), (0, 0, math.pi)); a.parent = g; G, ag = gauge(None, 100, 10, 0.44, (0, 0.55, -0.42), "PRESIÓN %", izq=True); t1 = w("casi") + 0.35; N = [W.cloud((0, 0, 0), 0.20, None, mat("#ffffff", 0.9, emit=0.3), k) for k in range(5)]

    @S.on
    def f(t):
        cam(t); k = smooth((t + 0.1) / t1); ag(100 - 96 * k); H.location = (0.02 * math.sin(2 * t), -0.1, 0.98 - 0.46 * k); H.rotation_euler = (0.02 * math.sin(2.3 * t), 0.06, 0); W.fans(a, t)
        for i, c in enumerate(N):
            c.location = (-1.9 + (0.95 * i + 1.7 * t) % 4.4 * 1.0, -1.2 - 0.2 * (i % 2), 0.75 + 0.25 * (i % 3) + 0.9 * k)
    S.camera((0, 0, -0.05), 6.3, (12, -8), (9, 9), lens=50); S.tag("CASI CERO", lambda t: (0, 0.75, -0.95), w("casi"), side=0, big=True, color="verde", dy=0.15)


def e7(S, T, P, w):   # Asiana 8124: la salida detras del ala izquierda, abierta en el aire
    stage(S, "#86bde6", 2.6); S.floor_ob.location.z = -5.0; cam = suelo(S, 2.2, -1.75, 5); H, a, d, to = avion_abierto(1.18); t1 = w("abrio") - 0.05; r = random.Random(4); V = [(box((r.uniform(0.25, 0.6), 0.006, 0.006), (0, 0, 0), mat("#ffffff", 0.5, emit=1.5), None, bevel=0), r.random(), r.uniform(0.2, 0.7), r.uniform(-0.35, 0.7), r.uniform(1.2, 1.9)) for _ in range(22)]; Pp = [(mesh("hoja", [(-0.03, 0, -0.02), (0.03, 0, -0.02), (0.03, 0.004, 0.02), (-0.03, 0.004, 0.02)], [(0, 1, 2, 3)], mat("#ffffff", 0.7, emit=0.5)), r.random(), r.uniform(-1, 1), r.uniform(4, 9)) for _ in range(16)]; N = [W.cloud((0, 0, 0), 0.26, None, mat("#ffffff", 0.9, emit=0.3), k) for k in range(5)]

    @S.on
    def f(t):
        cam(t); W.fans(a, t); q = smooth((t - t1) / 0.3); H.location = (0.10 + 0.02 * math.sin(3 * t), 0, 0.10 + 0.03 * math.sin(2.2 * t) + 0.012 * math.sin(31 * t) * q); H.rotation_euler = (0.09 + 0.05 * math.sin(2 * t), 0.05 + 0.02 * math.sin(2.7 * t), 0.10); d.rotation_euler = (0, 0, 0.35 * q + 0.10 * q * math.sin(26 * t)); d.location.y = -0.112 - 0.040 * q; d.location.x = 0.30 - 0.03 + 0.075 * q; to.scale = (1, max(0.01, 1), 1); to.hide_render = q < 0.5; to.location = (0.004 * math.sin(28 * t), 0.004 * math.sin(33 * t), 0); bpy.context.view_layer.update(); c = a.matrix_world @ Vector((0.30, -0.13, 0.0))
        for o, u, y, z, v in V:
            p = (u + v * t) % 1; o.location = (1.8 - 3.6 * p, y, z)
        for i, (o, u, b, k) in enumerate(Pp):
            p = (u + 0.9 * t) % 1; o.hide_render = t < t1 + 0.3 * u; o.location = c + Vector((-1.2 * p, 0.10 + 0.35 * p, 0.25 * b * p + 0.05 * math.sin(9 * p))); o.rotation_euler = (k * t, k * 0.7 * t, i)
        for i, e in enumerate(N):
            e.location = (2.4 - (1.1 * i + 1.5 * t) % 5.2, -1.6, -0.55 + 0.40 * (i % 4))
    S.camera((-0.12, 0, -0.08), 5.6, (20, -4), (13, 13), lens=50); S.tag("COREA, 2023", lambda t: (0, 0.5, -0.45), 0.05, t1=w("213") - 0.1, side=0, big=True, color="blanco", dy=0.24); S.tag("A 213 METROS", lambda t: (0, 0.5, -0.45), w("213") - 0.05, side=0, big=True, dy=0.24)


def asiento(parent=None, at=(0, 0, 0), s=1.0, c="#2f5f9e"):
    g = empty("asiento", parent, at); g.scale = (s,) * 3; m = mat(c, 0.85); box((0.50, 0.48, 0.13), (0, 0.06, 0.42), m, g, bevel=0.04); box((0.50, 0.12, 0.78), (0, -0.20, 0.78), m, g, rot=(0.14, 0, 0), bevel=0.05); box((0.34, 0.10, 0.20), (0, -0.24, 1.22), mat("#f3ede2", 0.8), g, rot=(0.14, 0, 0), bevel=0.04); [box((0.05, 0.42, 0.06), (x, 0.04, 0.63), mat("#2b313c", 0.5), g, bevel=0.015) for x in (-0.29, 0.29)]; [cyl(0.020, 0.36, (x, 0.05, 0.18), steel(), g, "z", 12) for x in (-0.18, 0.18)]; return g


def e8(S, T, P, w):   # la cabina con el vendaval: pelo, papeles y mascarillas de lado
    stage(S, "grafito", 2.0); S.floor_ob.location.z = -1.25; cr = mat("#dfe4ea", 0.65); plate([rr(-2.2, 2.2, -1.2, 2.0, 0.02)] + [rr(-1.52 + 0.56 * k, -1.26 + 0.56 * k, 0.30, 0.68, 0.10) for k in range(6)], 0.05, cr, None, 0.004, at=(0, -1.0, 0)); box((5, 0.02, 3), (0, -1.5, 0.2), mat("#8cc7f0", 0.8, emit=1.0), None, bevel=0); box((4.4, 2.4, 0.06), (0, 0, -1.17), mat("#35507c", 0.95), None, bevel=0); box((4.2, 0.5, 0.30), (0, -0.78, 1.22), mat("#eef1f5", 0.5), None, bevel=0.05); C = []; r = random.Random(6)
    for i, (x, y, c, h) in enumerate(((0.66, 0.0, "naranja", "#3a2618"), (0.0, 0.0, "verde", "#20160f"), (-0.66, 0.0, "#c2407a", "#8a5a2b"), (0.38, -0.62, "azul", "#2a1a12"), (-0.32, -0.62, "amarillo", "#5b3a20"))):
        z = 0.12 * (y < -0.3); asiento(None, (x, y - 0.05, -1.14 + z), 0.98); B = Cuerpo(None, (x, y + 0.02, -0.15 + z), 0.80, c=c, hair=h, largo=True); C.append((B, i))
    V = [(box((r.uniform(0.3, 0.8), 0.007, 0.008), (0, 0, 0), mat("#ffffff", 0.5, emit=1.4), None, bevel=0), r.random(), r.uniform(0.2, 0.8), r.uniform(-0.8, 0.95), r.uniform(1.5, 2.4)) for _ in range(26)]; H = [(mesh("papel", [(-0.075, 0, -0.10), (0.075, 0.01, -0.10), (0.075, -0.01, 0.10), (-0.075, 0.012, 0.10)], [(0, 1, 2, 3)], mat("#ffffff", 0.7, emit=0.3), sm=False), r.random(), r.uniform(-0.35, 0.85), r.uniform(4, 9)) for _ in range(13)]

    @S.on
    def f(t):
        for B, i in C:
            J = B.J; k = 1.7 * i; g = math.sin(15 * t + k)
            for n, x in (("d", -1), ("i", 1)):
                J["cadera" + n].rotation_euler = (1.50, -x * 0.08, 0); J["rodilla" + n].rotation_euler = (-1.45, 0, 0); up = (i + (x > 0)) % 2; J["hombro" + n].rotation_euler = (1.0 + 1.0 * up + 0.10 * g, -x * (0.10 + 0.25 * up), 0); J["codo" + n].rotation_euler = (1.2 - 0.1 * up + 0.12 * g, 0, 0)
            J["cuello"].rotation_euler = (0.05 * g, -0.20 - 0.05 * g, 0.18 * math.sin(3 * t + k)); B.boca.scale = (1.2, 0.5, 1.4 + 0.2 * g); B.g.rotation_euler = (0, -0.06 + 0.02 * g, 0)
            for j, (e, a) in enumerate(B.pelo):
                e.rotation_euler = (0.2 * math.sin(21 * t + j), a * 0.45 - 1.0 + 0.28 * math.sin(24 * t + 0.9 * j + k), 0); e.scale = (1.3, 1.3, 1.9)
        for o, u, y, z, v in V:
            p = (u + v * t) % 1; o.location = (1.9 - 3.8 * p, y, z)
        for i, (o, u, z, k) in enumerate(H):
            p = (u + 1.05 * t) % 1; o.location = (1.7 - 3.4 * p, 0.45 + 0.25 * math.sin(i), z * 0.8 + 0.16 * math.sin(7 * p + i)); o.rotation_euler = (k * t, 0.6 * k * t, i)
    S.camera((0, 0, -0.08), 6.3, (12, -8), (8, 8), lens=50); S.tag("UNAS 200 PERSONAS", lambda t: (0, 0.6, -1.1), w("200") - 0.15, side=0, big=True, dy=0.13)


def e9(S, T, P, w):   # toca la pista con la salida abierta
    stage(S, "#6fb7a0", 2.6); S.floor_ob.location.z = -5.0; cam = suelo(S, 2.4, -0.62, 8, True); box((9, 1.05, 0.03), (0, 0.10, -0.60), mat("#3a3e48", 0.9), None, bevel=0); L = [box((0.34, 0.045, 0.012), (0, 0.10, -0.58), mat("#ffffff", 0.7, emit=0.3), None, bevel=0) for _ in range(12)]; [box((9, 0.03, 0.012), (0, y, -0.58), mat("#ffffff", 0.7), None, bevel=0) for y in (-0.36, 0.56)]; H, a, d, to = avion_abierto(1.12, True); t1 = 0.42; hu = burbujas(30, mat("#e8edf2", 0.95), None, 4, 0.07); C = burbujas(40, mat("#ffc233", 0.4, emit=0.8), None, 11, 0.022); D_ = burbujas(40, mat("#3fb56b", 0.4, emit=0.8), None, 12, 0.022); t2 = w("todos") - 0.1; zs = -0.585 + 0.240 * 1.12

    @S.on
    def f(t):
        s = 2.4 * t - 0.27 * t * t; cam(s / 2.4 if True else t); u = max(0.0, t - t1); H.location = (0.06, 0.10, zs + 0.24 * max(0.0, 1 - (t + 0.02) / t1) ** 1.3 + 0.022 * abs(math.sin(9 * u)) * math.exp(-4 * u)); H.rotation_euler = (0, -0.075 * (1 - smooth(u / 0.7)), 0); W.fans(a, t, 1.4); d.location = (0.345, -0.152, -0.005); d.rotation_euler = (0, 0, 0.35 + 0.05 * math.sin(20 * t)); to.location = (0.003 * math.sin(25 * t), 0, 0)
        for i, o in enumerate(L):
            o.location.x = 4.0 - (0.68 * i + s) % 8.16
        for i, (o, uu, x, k, z) in enumerate(hu):
            p = (u - 0.25 * uu) / 0.9; o.hide_render = not 0 < p < 1; o.location = (-0.02 - 1.3 * p * (0.5 + uu), 0.10 + 0.12 * (1 if i % 2 else -1) + 0.1 * x * p, -0.55 + 0.22 * p * (1 + 0.4 * z)); grow(o, k * (0.4 + 1.3 * p) * (1 - p * 0.7))
        for Q, sd in ((C, 1), (D_, -1)):
            for o, uu, x, k, z in Q:
                q = t - t2 - 0.12 * uu; o.hide_render = q <= 0; o.location = (sd * (1.05 - (1.1 + 0.6 * uu) * (1 - math.exp(-1.8 * max(q, 0)))), 0.75 + 0.2 * x, -0.45 + (1.75 + 0.5 * z) * (1 - math.exp(-2.4 * max(q, 0))) - 0.55 * max(q, 0) ** 2); o.rotation_euler = (9 * t * x, 7 * t, 0); o.scale = (k, k * 0.25, k * 0.8)
    S.camera((0, 0, -0.10), 6.4, (17, -7), (11, 11), lens=50); S.tag("PUERTA ABIERTA", lambda t: (0, 0.6, -0.65), w("puerta") - 0.1, t1=t2, side=0, big=True, dy=0.20); S.tag("TODOS VIVOS", lambda t: (0, 0.6, -0.65), t2 + 0.03, side=0, big=True, color="verde", dy=0.20)


def bucle(S, T, P, w):
    toma(S, -T, T)
