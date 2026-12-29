"""qp02: la Tierra frena de golpe (corto). El giro es el real (hacia el este: visto desde el polo norte, contra las manecillas); al frenar, cada cosa sigue
en linea recta con la rapidez que llevaba. El agua que se va a los polos es una capa de verdad sobre un globo con relieve (alturas exageradas).
La ultima escena es la toma del inicio en tiempo negativo."""
from nf28 import estrellas, noche  # noqa: F401
from qp01 import burbujas
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import world as W
import numpy as np
import random

nsm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
T0, OM, TS = 128 / 24, 1.05, 1.42      # duracion de e0, giro (rad/s) y segundo en que frena


def arbol(parent=None, at=(0, 0, 0), h=0.4, c="#4d9a4a"):
    g = empty("arbol", parent, at); cyl(h * 0.06, h * 0.45, (0, 0, h * 0.22), mat("#7a5238", 0.9), g, "z", 14); [ball(h * r, (x * h, y * h, z * h), mat(c, 0.8), g, low=True, n=3) for x, y, z, r in ((0, 0, 0.74, 0.27), (0.15, 0.05, 0.58, 0.20), (-0.15, -0.02, 0.60, 0.21))]; return g


def toma(S, off, T):   # todo gira pegado al ecuador; el suelo frena y todo sale volando
    noche(S, "#0d1838"); estrellas(140, 8, y=-3.0, w=3.4, h=6.0); O = empty("polo", None, (0, 0, -0.10), (-math.pi / 2, 0, 0)); R = 0.80; sp = empty("giro", O); E = W.Earth(sp, lon0=-95, relief=0.022, n=(360, 190)); E.g.scale = (R,) * 3; Q = []; S.light((0.4, 3.2, 0.6), (0, 0, 0), 90, 1.4)

    def pon(o, a, giro=0.0, s=1.0, v=1.0, tum=1.5):
        h = empty("sitio", O); o.parent = h; o.scale = (s,) * 3; o.rotation_euler = (0, 0, giro); o.location = (0, 0, 0); Q.append((h, math.radians(a), v, tum)); return o
    B1, B2 = Cuerpo(None, (0, 0, 0), 1.0, c="naranja"), Cuerpo(None, (0, 0, 0), 1.0, c="verde", pant="#5a3d6b", hair="#20160f"); hs = [empty("de pie"), empty("de pie")]
    for b, h in zip((B1, B2), hs):
        b.g.parent = h; b.g.location = (0, 0, 1.15)
    pon(hs[0], 268, 0, 0.27, 1.0, 2.2); pon(hs[1], 118, 0, 0.23, 1.0, -2.0); pon(cottage(None), 312, 0, 0.36, 1.0, 1.1); pon(cottage(None, c="#cfe3ee", roof="azul"), 68, 0, 0.30, 1.0, -1.2); pon(building(None, h=1.5, n=8, w=0.50), 232, 0, 0.30, 1.0, 0.8); pon(building(None, h=1.5, n=8, w=0.5, c="#c98f7a"), 164, 0, 0.26, 1.0, 1.0); pon(coche(None, c="rojo")[0], 192, math.pi, 0.15, 1.0, 1.8); pon(coche(None, c="amarillo")[0], 12, math.pi, 0.15, 1.0, -1.6); pon(arbol(None, h=1.0), 340, 0, 0.27, 1.0, 1.6); pon(arbol(None, h=1.0), 92, 0, 0.24, 1.0, 1.5); pon(palm(None, h=1.0), 142, 0, 0.30, 1.0, -1.4); pon(palm(None, h=1.0, seed=4), 40, 0, 0.28, 1.0, 1.3)
    D = burbujas(40, mat("#d8c7a4", 0.95), O, 6, 0.040); av = W.airliner(None, accent="azul", tail="azul", s=0.36); vo = Cuerpo(None, (0, 0, 0), 0.50); ve = [box((0.42, 0.010, 0.010), (0, 0, 0), mat("#ffffff", 0.5, emit=1.6), None, bevel=0) for _ in range(5)]

    @S.on
    def f(t):
        g = t + off; u = max(0.0, g - TS); ang = OM * min(g, TS) + 0.020 * math.sin(38 * u) * math.exp(-7 * u); sp.rotation_euler = (0, 0, ang)
        for h, a0, v, tum in Q:
            a = a0 + OM * min(g, TS); r = R + 0.004; er, ea = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); d = OM * (R + 0.15) * u * (1 + 0.35 * smooth(u / 0.8)); h.matrix_local = Matrix.Translation(er * (r + 0.10 * smooth(u / 0.5) * min(1, u * 2)) + ea * d) @ Matrix((ea, (0, 0, 1), er)).transposed().to_4x4() @ Matrix.Rotation(tum * u * smooth(u / 0.5), 4, "Y"); hid(h, d > 2.6)
        for b, k in ((B1, 0.0), (B2, 1.7)):
            b.flota(3.2 * g + k, 1.0) if u > 0 else b.flota(0.0, 0.0); J = b.J; q = smooth(u / 0.3); b.boca.scale = (0.9 + 0.4 * q, 0.5, 0.7 + 0.9 * q)
            for n, x in (("d", -1), ("i", 1)):
                for j in ("hombro", "codo", "cadera", "rodilla"):
                    e = J[j + n].rotation_euler; base = {"hombro": (0, -x * (0.30 + 0.35 * math.sin(3 * g + k)), 0), "codo": (0.2, 0, 0), "cadera": (0, -x * 0.07, 0), "rodilla": (0, x * 0.05, 0)}[j]; J[j + n].rotation_euler = tuple(lerp(p, z, q) for p, z in zip(base, e))
            b.ojos(1.0) if not b.par[0].hide_render else None
        for i, (o, uu, x, s, z) in enumerate(D):
            a = TAU * i / len(D) + OM * TS; w_ = u / (0.7 + 0.4 * uu); er, ea = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); o.location = er * (R + 0.03 + 0.10 * w_) + ea * 0.42 * w_ + Vector((0, 0, 0.10 * z)); o.hide_render = u <= 0 or w_ >= 1; grow(o, s * (0.5 + 1.2 * w_) * (1 - w_))
        q = g - 3.25; hid(av, q <= 0); hid(vo.g, q <= 0); av.location = (1.62 - 0.60 * q, 1.25, 0.34); av.rotation_euler = (0.10, 0.02 * math.sin(3 * q), 0); x = 2.15 - 1.12 * q; vo.g.location = (x, 1.35, -0.14 + 0.03 * math.sin(4 * q)); vo.g.rotation_euler = (0.0, math.radians(-78), 0.0); vo.flota(5 * g, 0.7)
        if q > 0:
            [setattr(e, "hide_render", False) for e in vo.par] and vo.ojos(1.0); vo.J["hombrod"].rotation_euler = (0, 2.75, 0); vo.J["hombroi"].rotation_euler = (0, -2.75 + 0.1 * math.sin(9 * g), 0); vo.J["cuello"].rotation_euler = (0, 0, 0.0)
        for i, o in enumerate(ve):
            o.hide_render = q <= 0; o.location = (x + 0.78 + 0.10 * ((i * 7) % 5) + 0.04 * math.sin(20 * g + i), 1.30, -0.36 + 0.11 * i)
    az = lambda g: 9 - 15 * g / T0
    S.camera((0, 0, -0.06), 6.5, (az(off), az(off + T)), (7, 7), lens=50); S.tag("¿Y SI FRENA?", lambda t: (0.0, 0.8, -0.55), -3 - off, t1=2.60 - off, side=0, big=True, dy=0.225); S.tag("SALES VOLANDO", lambda t: (0.0, 0.8, -0.55), 2.72 - off, side=0, big=True, dy=0.225)


def e0(S, T, P, w):
    toma(S, 0.0, T)


def suelo(R, w_=0.9, parent=None, a=40):
    """rebanada redonda del planeta vista desde el sur: pasto, tierra, roca y la linea del ecuador."""
    g = empty("suelo", parent)
    for r0, r1, c in ((R - 0.10, R, "pasto"), (R - 0.34, R - 0.10, "tierra"), (R - 0.72, R - 0.34, "#8a6a4a"), (R - 1.7, R - 0.72, "#5c4a44")):
        lathe([(r0, -w_ / 2), (r1, -w_ / 2), (r1, w_ / 2), (r0, w_ / 2)], mat(c, 0.9), g, 220)
    lathe([(R - 0.02, 0.33), (R + 0.006, 0.33), (R + 0.006, 0.40), (R - 0.02, 0.40)], mat("naranja", 0.5, emit=0.8), g, 220); r = random.Random(4)
    for _ in range(90):
        b = r.uniform(0, TAU); q = R - r.uniform(0.40, 1.3); ball(r.uniform(0.02, 0.05), (q * math.cos(b), w_ / 2, q * math.sin(b)), mat("#a5876a", 0.9), g, (1, 0.4, 0.7), low=True, n=2)
    return g


def e1(S, T, P, w):   # el suelo y tu van juntos; las estrellas se quedan
    noche(S, "#132450", 2.4, -3.0); estrellas(110, 11, y=-2.8, w=3.2, h=6.0); R = 2.3; C = -2.72; G = empty("giro", None, (0, 0, C)); suelo(R, 0.95, G); S.light((0.6, 3.0, 1.2), (0, 0, -0.3), 110, 1.4); L = moon(None, 0.26, (-0.62, -1.2, 1.02)); v = 0.30; Q = []

    def pon(o, x, y=0.0, s=1.0, rz=0.0):
        a = -x / R; e = empty("sitio", G, (0, 0, 0), (0, -a, 0)); o.parent = e; o.location = (0, y, R); o.scale = (s,) * 3; o.rotation_euler = (0, 0, rz); return o
    B = Cuerpo(None, (0, 0, 0), 1.0); h = empty("de pie"); B.g.parent = h; B.g.location = (0, 0, 1.15); pon(h, 0.70, 0.10, 0.50); pon(cottage(None), 1.42, -0.12, 0.62); pon(palm(None, h=1.0), 0.18, -0.22, 0.72); pon(building(None, h=1.5, n=8, w=0.5), -0.36, -0.15, 0.66); pon(arbol(None, h=1.0), -0.92, 0.02, 0.62); pon(coche(None, c="rojo")[0], 2.05, 0.10, 0.30); pon(building(None, h=1.4, n=7, w=0.5, c="#c98f7a"), -1.55, -0.1, 0.6); pon(arbol(None, h=1.0), 2.55, -0.1, 0.6); pon(cottage(None, c="#cfe3ee", roof="azul"), -2.2, 0, 0.55); pon(palm(None, h=1.0, seed=5), 3.0, -0.1, 0.7)
    for k in range(5):
        c = W.cloud((0, 0, 0), 0.20, None, None, k); pon(c, 2.2 - 1.05 * k, -0.35, 0.20); c.location.z = R + 1.18 + 0.10 * (k % 2)
    ta = w("1,670"); tc = w("contigo")

    @S.on
    def f(t):
        G.rotation_euler = (0, -v * t / R, 0); q = smooth((t - tc) / 0.3); J = B.J
        for n, x in (("d", -1), ("i", 1)):
            J["hombro" + n].rotation_euler = (0.0, -x * lerp(0.22, (2.6 + 0.25 * math.sin(10 * t)) if x > 0 else 0.35, q), 0); J["codo" + n].rotation_euler = (0.15, 0, 0); J["cadera" + n].rotation_euler = (0, -x * 0.06, 0)
        B.boca.scale = (0.9 + 0.6 * q, 0.5, 0.45 + 0.3 * q); L.rotation_euler = (0, 0, 0.02 * t); bpy.context.view_layer.update()
    S.camera((0, 0, 0.02), 6.2, (7, -5), (6, 6), lens=50); S.tag(lambda t: f"{int(1670 * smooth((t - ta + 0.1) / 0.9)):,} KM/H", lambda t: (0.0, 0.48, -0.62), ta - 0.1, side=0, big=True, dy=0.20); S.tag("TÚ", lambda t: B.H.matrix_world.translation + Vector((0, 0, 0.10)), tc - 0.1, side=0, big=True, color="verde", dy=0.0)


def bloque(parent, wx, d, z1=0.0):
    box((wx, d, 0.09), (0, 0, z1 - 0.045), mat("pasto", 0.9), parent, bevel=0.012); box((wx, d, 0.22), (0, 0, z1 - 0.20), mat("tierra", 0.95), parent, bevel=0.012); box((wx, d, 0.20), (0, 0, z1 - 0.41), mat("#8a6a4a", 0.95), parent, bevel=0.012)


def e2(S, T, P, w):   # el pedazo de suelo se para; tu sigues hacia el este (derecha)
    stage(S, "azul", 1.8); S.floor_ob.location.z = -1.25; G = empty("bloque", None, (0, 0, -0.62)); bloque(G, 1.55, 0.85); t1 = w("detiene") + 0.10; V = 1.25; pa = palm(G, (0.55, -0.15, 0), 0.85); ar = arbol(G, (-0.60, -0.20, 0), 0.55); fa = empty("farol", G, (0.10, -0.25, 0)); tube([(0, 0, 0), (0, 0, 0.92), (-0.06, 0, 1.02), (-0.18, 0, 1.03)], 0.018, mat("#2b313c", 0.4, 0.5), fa); ball(0.05, (-0.20, 0, 1.0), mat("#ffe6a8", 0.3, emit=3), fa, (1.3, 1, 0.7), low=True, n=3)
    B = Cuerpo(None, (0, 0, 0), 0.62); zp = -0.62 + 0.62 * 1.15; so = empty("sombrero"); lathe([(0.0, 0.10), (0.075, 0.095), (0.088, 0.0), (0.155, -0.004), (0.155, -0.014), (0.0, -0.012)], mat("#e8d3a0", 0.8), so, 40, rot=(math.pi / 2, 0, 0), closed=False); lathe([(0.082, 0.045), (0.092, 0.04), (0.094, 0.004), (0.088, 0.002)], mat("rojo", 0.7), so, 40, rot=(math.pi / 2, 0, 0)); D = burbujas(26, mat("#d8c7a4", 0.95), None, 6, 0.05); ve = [(box((0.55, 0.010, 0.012), (0, 0, 0), mat("#ffffff", 0.5, emit=1.4), None, bevel=0), k) for k in range(8)]

    @S.on
    def f(t):
        u = max(0.0, t - t1); xb = 0.34 + V * max(0.0, t1 - t) + 0.015 * math.sin(40 * u) * math.exp(-8 * u); G.location.x = xb; m = V * 0.42 * (1 - math.exp(-u / 0.42)) + 0.20 * u; x = (0.34 + V * max(0.0, t1 - t)) - 0.02 - m; q = smooth(u / 0.45); k = smooth(u / 1.0); hh = 0.34 * q + 0.10 * math.sin(1.4 * u)
        B.g.location = (x, 0.18, zp + hh); B.g.rotation_euler = (0, math.radians(-62) * q - 0.30 * k * math.sin(1.7 * u), 0.10); B.flota(4.5 * t, 1.0); J = B.J; B.boca.scale = (0.9 + 0.5 * q, 0.5, 0.6 + 1.0 * q)
        for n, sx in (("d", -1), ("i", 1)):
            for j, b in (("hombro", (0, -sx * 0.25, 0)), ("codo", (0.2, 0, 0)), ("cadera", (0, -sx * 0.06, 0)), ("rodilla", (0, 0, 0))):
                e = J[j + n].rotation_euler.copy(); J[j + n].rotation_euler = tuple(lerp(p, z, q) for p, z in zip(b, e))
        so.location = (x - 0.10 * q - 0.42 * k * q, 0.20, zp + 0.62 * 0.66 + hh * 1.25 + 0.10 * k); so.rotation_euler = (0.3 * k, -2.0 * k * u, 0); grow(so, 0.95)
        for o, r in ((pa, 0.55), (ar, 0.28), (fa, 0.05)):
            o.rotation_euler = (0, -r * smooth(u / 0.18) * math.exp(-1.1 * u) * math.cos(7 * u) if u > 0 else 0, 0)
        for i, (o, uu, xx, s, z) in enumerate(D):
            c = u / (0.6 + 0.5 * uu); o.hide_render = u <= 0 or c >= 1; o.location = (0.34 - 0.80 + 0.5 * uu * (i % 3) - 0.45 * c, 0.42 * xx, -1.10 + 0.30 * c * uu); grow(o, s * (0.5 + 1.3 * c) * (1 - c))
        for o, i in ve:
            o.location = (x + 0.75 + 0.13 * (i % 3) + 0.05 * math.sin(22 * t + i), 0.1, zp + hh - 0.34 + 0.085 * i); o.scale = (q * (0.5 + 0.5 * math.exp(-0.5 * u)) + 0.001, 1, 1); o.hide_render = u <= 0.03
    S.camera((0, 0, -0.18), 6.2, (12, -9), (8, 8), lens=50); S.tag("EL SUELO SE DETIENE", lambda t: (0.34, 0.43, -0.98), t1, t1=w("disparado") - 0.1, side=0, big=True, color="blanco", dy=0.175); S.tag("HACIA EL ESTE →", lambda t: (0.1, 0.43, -0.98), w("disparado"), side=0, big=True, dy=0.175)


def e3(S, T, P, w):   # los edificios se cizallan, las nubes y el mar siguen de largo
    stage(S, "petroleo", 1.8); S.floor_ob.location.z = -1.30; G = empty("bloque", None, (0, -0.12, -0.55)); bloque(G, 2.0, 0.62); box((2.0, 0.42, 0.10), (0, 0.40, -1.02), mat("#e3c48d", 0.9), None, bevel=0.01); m = Sea(1.99, 0.40, 130, 8, alpha=0.80, at=(0, 0.40, 0)); F_ = []; te, ta, tm = w("edificios") - 0.1, w("aire") - 0.1, w("mar") - 0.1; cs = ("#d8c9ae", "#c98f7a", "#a9bccb"); r = random.Random(6)
    for b, (x, n) in enumerate(((0.62, 6), (0.02, 8), (-0.52, 5))):
        for k in range(n):
            e = empty("piso", None); box((0.36, 0.36, 0.142), (0, 0, 0.071), mat(cs[b], 0.7), e, bevel=0.006); box((0.375, 0.375, 0.018), (0, 0, 0.142), mat("#8d8675", 0.8), e, bevel=0.002)
            for i in (-1, 0, 1):
                box((0.075, 0.010, 0.075), (i * 0.11, 0.182, 0.072), mat("#ffe2a0", 0.3, emit=0.9) if (k * 5 + i * 3 + b) % 4 == 0 else mat("#6fa9cf", 0.12, 0.2, coat=1.0), e, bevel=0); box((0.010, 0.075, 0.075), (-0.182, i * 0.11, 0.072), mat("#6fa9cf", 0.12, 0.2, coat=1.0), e, bevel=0)
            F_.append((e, x, k, n, r.uniform(0.8, 1.2), r.uniform(-1, 1)))
    N = [(W.cloud((0, 0, 0), 0.30, None, mat("#ffffff", 0.9, emit=0.15), k), 1.15 - 0.62 * k, 0.78 + 0.13 * ((k * 2) % 3)) for k in range(5)]; g_ = burbujas(40, mat("#eaf7ff", 0.3, emit=0.4), None, 9, 0.040); D = burbujas(30, mat("#cfc3ae", 0.95), None, 5, 0.055)

    @S.on
    def f(t):
        u = max(0.0, t - te)
        for e, x, k, n, s, z in F_:
            h = k / n; uu = max(0.0, u - 0.10 * (1 - h)); dx = (0.10 + 1.25 * h ** 1.3) * s * (uu + 0.35 * uu * uu); fall = max(0.0, 1.0 * (uu - 0.25)) ** 2 * 0.9 * (h > 0); zz = -0.55 + 0.150 * k; e.location = (x - dx * (k > 0), -0.12, max(zz - fall * 0.9, -0.55 + 0.07 * (k > 0) * smooth(fall * 4)) if x - dx > -1.0 else zz - fall * 1.4); e.rotation_euler = (0.25 * z * uu * h, -(0.35 + 0.9 * h) * uu * uu * s * (k > 0), 0.3 * z * uu * h)
        a = max(0.0, t - ta)
        for c, x, z in N:
            c.location = (x + 0.10 - 0.10 * t - 1.5 * a - 0.9 * a * a, -0.25, z); c.scale = (0.30 * (1 + 0.9 * smooth(a / 0.4)), 0.30, 0.30 * (1 - 0.30 * smooth(a / 0.4)))
        q = max(0.0, t - tm); A = smooth(q / 0.45); m.set(lambda X, Y: -0.66 + 0.016 * np.sin(9 * X + 5 * t + 3 * Y) + A * (0.62 * np.clip((0.35 - X) / 1.35, 0, 1) ** 1.6 - 0.20 * np.clip((X + 0.2) / 1.2, 0, 1)), -0.97)
        for i, (o, uu, x, s, z) in enumerate(g_):
            c = q / 0.55 - uu * 0.6; o.hide_render = c <= 0 or c > 1.15; o.location = (-0.90 - 0.10 * uu - 0.42 * c * (0.4 + 0.6 * uu), 0.42 + 0.17 * x, -0.42 + 0.34 * (z + 0.6) + 0.55 * c - 0.75 * c * c); grow(o, s * (1.1 - 0.6 * c))
        for i, (o, uu, x, s, z) in enumerate(D):
            c = u / (0.9 + 0.6 * uu); o.hide_render = u <= 0 or c >= 1; o.location = (0.70 - 0.60 * (i % 3) + 0.15 * x - 0.5 * c, 0.10 + 0.05 * z, -0.52 + 0.25 * c * uu); grow(o, s * (0.4 + 1.3 * c) * (1 - c))
    S.camera((0, 0, -0.10), 6.3, (12, -8), (9, 9), lens=50); X = lambda t: (0.0, 0.6, -1.0); S.tag("EDIFICIOS", X, te, t1=ta, side=0, big=True, dy=0.16); S.tag("AIRE", X, ta + 0.02, t1=tm, side=0, big=True, color="blanco", dy=0.16); S.tag("MAR", X, tm + 0.02, side=0, big=True, color="azul", dy=0.16)


def e4(S, T, P, w):   # viento de 4 veces el record: arranca el techo por tablas
    stage(S, "grafito", 1.7); S.floor_ob.location.z = -1.15; G = empty("bloque", None, (0, 0, -0.52)); bloque(G, 2.0, 1.0); cr = mat("crema", 0.75); pa = palm(None, (0.78, 0.10, -0.52), 1.05, 3); r = random.Random(12); Q = []; ho = empty("casa", None, (-0.12, -0.05, -0.52)); ma = [mat(c, 0.75) for c in ("#c0392f", "#a82f27", "#d24a3c")]
    for x in (-0.46, 0.46):
        box((0.05, 0.70, 0.60), (x, 0, 0.30), cr, ho, bevel=0.006)
    box((0.92, 0.05, 0.60), (0, -0.33, 0.30), cr, ho, bevel=0.006); box((0.92, 0.05, 0.60), (0, 0.33, 0.30), cr, ho, bevel=0.006); box((0.20, 0.03, 0.40), (0, 0.352, 0.20), mat("#6b4427", 0.6), ho, bevel=0.006); ball(0.014, (-0.06, 0.375, 0.20), mat("laton", 0.3, 0.8), ho, low=True, n=2)
    for x in (-0.29, 0.29):
        box((0.21, 0.02, 0.20), (x, 0.356, 0.34), mat("#ffffff", 0.5), ho, bevel=0.004); box((0.17, 0.026, 0.16), (x, 0.356, 0.34), mat("#9fd4f2", 0.12, 0.1, coat=1.0), ho, bevel=0.002); box((0.012, 0.03, 0.16), (x, 0.358, 0.34), mat("#ffffff", 0.5), ho, bevel=0)
    box((0.86, 0.62, 0.01), (0, 0, 0.01), mat("madera", 0.7), ho, bevel=0); box((0.30, 0.22, 0.20), (0.22, -0.12, 0.10), mat("azul", 0.7), ho, bevel=0.02)
    for k in range(9):
        for sd in (-1, 1):
            o = box((0.135, 0.50, 0.030), (0, 0, 0), ma[(k * 2 + sd) % 3], None, bevel=0.005); Q.append((o, Vector((-0.12 + 0.54 - 0.135 * k, -0.05 + sd * 0.205, -0.52 + 0.755)), -sd * 0.62, 0.02 + 0.13 * k + 0.05 * (sd > 0), r.uniform(-1, 1), r.uniform(0.7, 1.3)))
    for k in range(7):
        box((0.03, 0.025, 0.30), (0.98 - 0.16 * k, 0.44, -0.40), mat("blanco", 0.7), None, bevel=0.004)
    A = [(box((r.uniform(0.35, 0.8), 0.008, 0.009), (0, 0, 0), mat("#e8f3ff", 0.5, emit=1.2), None, bevel=0), r.uniform(0, 1), r.uniform(-0.45, 0.6), r.uniform(-0.45, 0.95), r.uniform(1.6, 2.4)) for _ in range(34)]; H = burbujas(26, mat("#7db35c", 0.8), None, 8, 0.028)

    @S.on
    def f(t):
        for o, p, b, t0, z, s in Q:
            u = max(0.0, t + 0.15 - t0); o.location = p + Vector((-(0.6 * u + 3.0 * u * u) * s, 0.10 * z * u, 0.75 * u * s - 0.35 * u * u)); o.rotation_euler = (b, -7.5 * u * s, 1.2 * z * u); o.hide_render = o.location.x < -1.7
        pa.rotation_euler = (0, -0.62 - 0.05 * math.sin(23 * t), 0); ho.rotation_euler = (0, -0.018 - 0.012 * math.sin(31 * t), 0)
        for o, uu, y, z, v in A:
            q = (uu + v * t * 0.62) % 1; o.location = (1.8 - 3.6 * q, y, z)
        for i, (o, uu, x, s, z) in enumerate(H):
            q = (uu + 1.2 * t) % 1; o.location = (1.5 - 3.0 * q, 0.3 + 0.3 * x, 0.15 + 0.55 * z + 0.08 * math.sin(12 * q + i)); o.rotation_euler = (9 * t + i, 5 * t, 0); o.scale = (s, s * 0.25, s * 0.7)
    S.camera((0, 0, -0.06), 6.2, (13, -9), (7, 7), lens=50); S.tag("4 VECES EL RÉCORD", lambda t: (0.0, 0.52, -0.95), -1, side=0, big=True, dy=0.16)


def e5(S, T, P, w):   # la ola tapa la ciudad
    stage(S, "#274b6d", 1.8); S.floor_ob.location.z = -1.35; box((2.06, 1.0, 0.12), (0, 0, -1.02), mat("#c9b083", 0.9), None, bevel=0.012); m = Sea(2.04, 0.98, 170, 18, alpha=0.86, top="#3f9fe0", side="#1f6fb0"); r = random.Random(2); cs = ("#d8c9ae", "#c98f7a", "#a9bccb", "#dfe3e8")
    for i in range(10):
        building(None, (0.62 - 0.17 * i, -0.28 + 0.27 * (i * 2 % 3), -0.96), r.uniform(0.34, 0.66), 6, 0.135, cs[i % 4])
    Fo = burbujas(120, mat("#f4fbff", 0.6, emit=0.35), None, 17, 0.052); xf = lambda t: 0.62 - 0.52 * t; HH = 1.55

    @S.on
    def f(t):
        c = xf(t); dy = lambda Y: 0.05 * np.sin(5 * Y + 1.5 * t); h = lambda X, Y: np.where(X > c + dy(Y), HH * (0.62 + 0.38 * np.exp(-((X - c - dy(Y)) / 0.42) ** 2)), HH * np.exp(-np.clip((c + dy(Y) - X) / 0.085, 0, 30) ** 1.35)); m.set(lambda X, Y: -0.93 + h(X, Y) + 0.022 * np.sin(11 * X - 6 * t + 4 * Y), -0.955)
        for i, (o, uu, x, s, z) in enumerate(Fo):
            q = (uu + 0.9 * t) % 1; y = 0.47 * x
            if i < 84:
                X_ = c + float(dy(y)) - 0.015 - 0.20 * q + 0.10 * z * (1 - q); Z_ = -0.93 + HH * (1.0 - 0.62 * q ** 1.6) + 0.04 * z
            else:
                X_ = c + float(dy(y)) - 0.16 - 0.16 * uu; Z_ = -0.90 + 0.12 * q * (1 + z)
            o.location = (X_, y, Z_); grow(o, s * (0.75 + 0.6 * math.sin(math.pi * q)))
    S.camera((0, 0, -0.16), 6.3, (20, 2), (10, 10), lens=50); S.tag("TSUNAMI", lambda t: (xf(t) + 0.25, 0.5, -0.72), -1, side=0, big=True, dy=0.235, color="azul")


def e6(S, T, P, w):   # en el polo solo das vueltas en tu lugar
    noche(S, "#12305a", 2.0, -1.35); estrellas(90, 14); G = empty("hielo", None, (0, 0, -0.60)); lathe([(0.0, 0.0), (0.93, 0.0), (0.99, -0.05), (0.96, -0.24), (0.80, -0.36), (0.0, -0.42)], mat("#e9f6ff", 0.45, coat=0.4), G, 40, rot=(math.pi / 2, 0, 0), closed=False); r = random.Random(3)
    for k in range(12):
        a = TAU * k / 12; box((0.70, 0.010, 0.008), (0.55 * math.cos(a), 0.55 * math.sin(a), 0.004), mat("#8fc4e6", 0.5), G, rot=(0, 0, a), bevel=0)
    for k in range(6):
        a = TAU * k / 6 + 0.4; h = r.uniform(0.16, 0.34); mesh("pico", [(0.13 * math.cos(TAU * j / 5), 0.13 * math.sin(TAU * j / 5), -0.02) for j in range(5)] + [(0.03, 0.02, h)], [(j, (j + 1) % 5, 5) for j in range(5)], mat("#bfe3f7", 0.3, coat=0.7), G, at=(0.80 * math.cos(a), 0.80 * math.sin(a), 0))
    po = empty("poste", G, (0.30, -0.10, 0))
    for k in range(9):
        cyl(0.040, 0.10, (0, 0, 0.05 + 0.10 * k), mat("rojo" if k % 2 else "blanco", 0.4, coat=0.5), po, "z", 28, 0.002)
    ball(0.085, (0, 0, 0.97), mat("laton", 0.15, 0.9), po); B = Cuerpo(None, (-0.18, 0.12, -0.60 + 0.82 * 1.15), 0.82, c="rojo", pant="#3a4660", largo=True); lathe([(0.165, 0.0), (0.172, 0.03), (0.150, 0.11), (0.09, 0.18), (0.0, 0.20)], mat("azul", 0.9), B.H, 36, at=(0, -0.012, 0.055), rot=(math.pi / 2, 0, 0), closed=False); ball(0.045, (0, -0.012, 0.27), mat("blanco", 0.95), B.H, low=True, n=3); lathe([(0.075, -0.035), (0.115, -0.03), (0.115, 0.03), (0.075, 0.035)], mat("azul", 0.9), B.g, 32, at=(0, 0, 0.325), rot=(math.pi / 2, 0, 0)); [hid(e, True) for e, _ in B.pelo]
    [mesh("aurora", [(2.0 - 0.08 * k, -2.3 - 0.3 * j + 0.16 * math.sin(0.45 * k + 2 * j), z + 0.22 * math.sin(0.13 * k + 1.5 * j)) for z in (0.55 + 0.35 * j, 1.35 + 0.35 * j) for k in range(51)], [(k, k + 1, k + 52, k + 51) for k in range(50)], mat(c, 0.6, emit=1.1, alpha=0.26), None, sm=True) for j, c in enumerate(("#46e0a0", "#4aa8f0"))]; Ni = burbujas(46, mat("#ffffff", 0.8, emit=0.7), None, 4, 0.014); t1 = w("casi")

    @S.on
    def f(t):
        u = max(0.0, t - t1); a = 0.55 * min(t, t1) + 0.01 * math.sin(30 * u) * math.exp(-6 * u); G.rotation_euler = (0, 0, a); B.g.rotation_euler = (0, 0.05 * math.exp(-3 * u) * math.sin(14 * u), a - 0.35); J = B.J; q = smooth(u / 0.3)
        for n, x in (("d", -1), ("i", 1)):
            J["hombro" + n].rotation_euler = (0, -x * lerp(0.28, 0.85, q), 0); J["codo" + n].rotation_euler = (0.2 + 0.5 * q, -x * 1.1 * q, 0); J["cadera" + n].rotation_euler = (0, -x * 0.07, 0)
        J["cuello"].rotation_euler = (0, 0.12 * q * math.sin(3 * u), 0.25 * math.sin(4 * u)); B.boca.scale = (1.0 + 0.6 * q, 0.5, 0.35); p = Vector((0.30 * math.cos(a) + 0.10 * math.sin(a), 0, 0))
        for i, (o, uu, x, s, z) in enumerate(Ni):
            q2 = (uu + 0.22 * t) % 1; o.location = (1.2 * x + 0.08 * math.sin(5 * q2 + i), 0.5 * z, 1.3 - 2.3 * q2); grow(o, s)
    S.camera((0, 0, 0.0), 6.0, (10, -8), (10, 10), lens=50); S.tag("EN EL POLO: CASI NADA", lambda t: (0.0, 0.7, -0.75), -1, side=0, big=True, color="azul", dy=0.215)


class Agua:
    """capa de agua sobre el globo de radio 1. set(k): 0 = repartida como hoy; 1 = sin giro, junta en los polos y con el ecuador seco (exagerado)."""

    def __init__(self, parent, n=(180, 100)):
        lo, la = np.meshgrid(np.linspace(0, TAU, n[0], endpoint=False), np.linspace(-math.pi / 2, math.pi / 2, n[1] + 1)); self.U = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1).reshape(-1, 3); self.la, self.lo = la.ravel(), lo.ravel(); a = n[0]; self.o = mesh("agua", self.U, [(j * a + i, j * a + (i + 1) % a, (j + 1) * a + (i + 1) % a, (j + 1) * a + i) for j in range(n[1]) for i in range(a)], mat("#2f86d6", 0.38, alpha=0.93, coat=0.15), parent, sm=True)

    def set(self, k, t=0.0):
        s2 = np.sin(self.la) ** 2; r = 1.012 + k * (-0.050 + 0.150 * s2) + 0.0035 * np.sin(9 * self.lo + 14 * self.la - 3 * t) * np.cos(self.la) + 0.030 * (1 - k) * nsm((-np.sin(self.la) - 0.50) / 0.42); self.o.data.vertices.foreach_set("co", (self.U * r[:, None]).ravel().astype(np.float32)); self.o.data.update()


def e7(S, T, P, w):   # sin giro, el mar del ecuador se escurre hacia los polos
    noche(S, "#0f1d44"); estrellas(110, 18); G = empty("globo", None, (0, 0, 0.0), (0.12, 0, 0)); G.scale = (0.98,) * 3; W.Earth(G, lon0=-60, relief=0.034, n=(420, 220), sea="#c7a16a"); A = Agua(G); t0, t1 = 0.10, w("polos") + 0.35; S.light((0.4, 3.0, 0.8), (0, 0, 0), 90, 1.4); F_ = []; af = mat("#ffffff", 0.4, emit=1.3)
    for s in (1, -1):
        for lo in (-0.62, 0.0, 0.62):
            p = [Vector((math.sin(lo) * math.cos(a), math.cos(lo) * math.cos(a), math.sin(a))) * 1.085 for a in [s * lerp(0.06, 0.86, j / 24) for j in range(25)]]; F_.append((W.ribbon(p, 0.013, af, G), p, cyl(0.045, 0.10, (0, 0, 0), af, G, "z", 20, r2=0.001)))

    @S.on
    def f(t):
        k = smooth((t - t0) / (t1 - t0)); A.set(k, t)
        for r, p, co in F_:
            r(k); i = min(23, int(24 * k)); q = 24 * k - i; co.location = p[i].lerp(p[i + 1], q); co.rotation_mode = "QUATERNION"; co.rotation_quaternion = (p[i + 1] - p[i]).to_track_quat("Z", "Y"); co.hide_render = k < 0.02
    S.camera((0, 0, 0.0), 6.3, (14, -12), (4, 4), lens=50); S.tag("EL MAR → POLOS", lambda t: (0.0, 0.62, -0.78), -1, side=0, big=True, color="azul", dy=0.205)


def e8(S, T, P, w):   # el mapa: un cinturon de tierra seca entre dos oceanos
    stage(S, "verde", 1.7); S.floor_ob.location.z = -1.15; K = 0.315; G = empty("mapa", None, (0, 0, 0.10)); la0, la1 = -66, 76; E = W.Earth(G, lon0=0, lat=(la0, la1), n=(420, 200), relief=0.10, sea="#c7a16a", c=0.0); E.g.scale = (K,) * 3; me = lambda d: float(W.merc(np.array(math.radians(d)))) * K; z0, z1 = me(la0), me(la1); X = math.pi * K; box((2 * X + 0.10, 0.06, z1 - z0 + 0.10), (0, -0.045, (z0 + z1) / 2), mat("madera", 0.6), G, bevel=0.012); m = mat("#2f86d6", 0.12, alpha=0.95, coat=1.0); PL = []
    for s, zb in ((1, z1), (-1, z0)):
        b = me(33 * s); e = empty("oceano", G, (0, 0.022, zb)); L_ = zb - b; pts = [(X - 2 * X * k / 60, -L_ + 0.028 * math.sin(0.55 * k + s) + 0.016 * math.sin(1.3 * k + 2 * s)) for k in range(61)]; W.slab(pts + [(-X, 0.0), (X, 0.0)], 0.060, m, e); PL.append(e)
    [box((0.05, 0.05, 1.0), (x, -0.10, -0.90), mat("madera", 0.6), None, bevel=0.01) for x in (-0.6, 0.6)]; bo = [tube([(X - 2 * X * k / 60, 0.062, me(33 * s) + 0.028 * math.sin(0.55 * k + s) + 0.016 * math.sin(1.3 * k + 2 * s)) for k in range(61)], 0.010, mat("naranja", 0.4, emit=2.2), G, smooth_path=False) for s in (1, -1)]; t1 = w("queda") + 0.1; t2 = w("solo") - 0.05

    @S.on
    def f(t):
        k = 0.45 + 0.55 * smooth((t + 0.1) / t1); [setattr(e, "scale", (1, 1, k)) for e in PL]; q = smooth((t - t2) / 0.3)
        for o, s in zip(bo, (1, -1)):
            o.hide_render = q < 0.02; o.data.bevel_depth = 0.010 * q * (1 + 0.25 * math.sin(9 * t)) + 1e-4
        G.rotation_euler = (-0.10, 0, 0)
    S.camera((0, 0, -0.02), 5.9, (14, -10), (6, 6), lens=50); S.tag("OCÉANO", lambda t: (0.45, 0.1, 0.62), 0.05, side=0, color="azul", dy=-0.0); S.tag("UN SOLO CONTINENTE", lambda t: (0, 0.1, 0.08), t2, side=0, big=True, dy=0.285)


def e9(S, T, P, w):   # una vuelta al Sol sin girar: un dia = un ano
    S.key = 0.55; noche(S, "#0b1330"); estrellas(120, 21, y=-3.2, w=3.6, h=6.4); R = 0.80; su = ball(0.27, (0, 0, 0), mat("#ff9a1c", 0.6, emit=1.7)); l = bpy.data.lights.new("sol", "POINT"); l.energy, l.color, l.shadow_soft_size = 130, (1.0, 0.86, 0.62), 0.25; link(bpy.data.objects.new("sol", l)); tube([(R * math.cos(TAU * k / 90), R * math.sin(TAU * k / 90), 0) for k in range(90)], 0.007, mat("#8fb4ff", 0.5, emit=1.4), closed=True, smooth_path=False)
    E = W.Earth(None, lon0=-95, relief=0.03, n=(200, 110)); E.g.scale = (0.21,) * 3; B = Cuerpo(None, (0, 0, 0), 0.16, c="naranja"); B.flota(0, 0); H = burbujas(14, mat("#ffcf5a", 0.4, emit=3.0), None, 2, 0.03); t1 = w("ano") + 0.1

    @S.on
    def f(t):
        k = cl((t + 0.05) / (T + 0.05)); a = math.radians(60) + TAU * 0.98 * k; p = Vector((R * math.cos(a), R * math.sin(a), 0)); E.g.location = p; B.g.location = p + Vector((0, 0.02, 0.21 + 0.16 * 1.13)); B.J["hombrod"].rotation_euler = (0, 2.4 + 0.3 * math.sin(12 * t), 0); B.J["hombroi"].rotation_euler = (0, -0.4, 0)
        [setattr(B.J[j + n], "rotation_euler", (0, 0, 0)) for j in ("cadera", "rodilla") for n in "di"]
        for i, (o, uu, x, s, z) in enumerate(H):
            q = (uu + 0.8 * t) % 1; b = TAU * i / 14; o.location = Vector((math.cos(b), 0, math.sin(b))) * (0.27 + 0.20 * q); grow(o, s * (1 - q))
    S.camera((0, 0, 0.02), 5.6, (8, -6), (46, 46), lens=50); S.tag("1 DÍA = 1 AÑO", lambda t: (0, 0.75, -0.25), -1, side=0, big=True, dy=0.20)


def e10(S, T, P, w):   # hoy: 2 milesimas de segundo por siglo
    stage(S, "azul", 1.7); S.floor_ob.location.z = -1.04; g, h, hora = alarm_clock(None, (0, 0.1, -1.02), 1.55, "naranja"); t1, t2 = w("2") - 0.05, w("siglo") - 0.1; E = W.Earth(None, lon0=-95, relief=0.022, n=(240, 130)); E.g.scale = (0.25,) * 3; E.g.location = (0.0, -0.35, 0.88); L = moon(None, 0.085, (0, 0, 0)); B = burbujas(12, mat("#ffd36b", 0.4, emit=1.6), None, 3, 0.022)

    @S.on
    def f(t):
        hora(0.4 * t); E.g.rotation_euler = (0.35, 0, 0.9 * t); a = 0.7 * t + 0.9; L.location = Vector((0.0 + 0.44 * math.cos(a), -0.35 + 0.44 * math.sin(a), 0.86 + 0.10 * math.sin(a))); g.rotation_euler = (0, 0.012 * math.sin(6 * t), 0)
        u = t - t1
        for i, (o, uu, x, s, z) in enumerate(B):
            q = cl(u / 0.8); b = TAU * i / 12; o.hide_render = not 0 < q < 1; o.location = Vector((0.80 * math.cos(b) * (0.75 + 0.35 * q), 0.45, -0.34 + 0.80 * math.sin(b) * (0.75 + 0.35 * q))); grow(o, s * (1 - q))
    S.camera((0, 0, -0.14), 6.0, (12, -10), (5, 5), lens=50); S.tag(lambda t: "+0.002 SEGUNDOS" if t < t2 else "+0.002 s POR SIGLO", lambda t: (0, 0.5, -0.75), t1, side=0, big=True, dy=0.225)


def bucle(S, T, P, w):
    toma(S, -T, T)
