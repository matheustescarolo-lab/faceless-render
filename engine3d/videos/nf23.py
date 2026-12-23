"""nf23: efecto de anclaje (Tversky y Kahneman, 1974). Barras y marcas a escala exacta: 10/65 -> 25 % / 45 %."""
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import world as W


def gira(d, ang, v, t, t0, t1, n=3):
    """frena con friccion y cae EXACTO en el numero v."""
    k = cl((t - t0) / (t1 - t0)); d.rotation_euler = (0, ang(v) - TAU * n * (1 - k) ** 2.2, 0)


def e0(S, T, P, w):   # un contador al azar le pone precio a unos audifonos
    stage(S, "morado", 1.4); S.floor_ob.location.z = -0.85; cyl(0.62, 0.10, (0, 0, -0.80), mat("#20242d", 0.35, 0.3), None, "z", 72, 0.015); h = headphones(None, "naranja", (0, 0, 0.40), 1.05); box((1.12, 0.40, 0.46), (0, 0.05, -0.50), mat("rojo", 0.35, 0.1, coat=0.4), None, bevel=0.05); box((0.94, 0.02, 0.32), (0, 0.255, -0.50), mat("negro", 0.5), None, bevel=0.01); D = []
    for i in range(3):
        q = empty("tambor", None, (0.29 - 0.29 * i, 0.12, -0.50)); cyl(0.19, 0.26, (0, 0, 0), mat("#f5f2ea", 0.5), q, "x", 40, 0.006)
        for k in range(10):
            a = TAU * k / 10; e = empty("n", q, (0, 0, 0), (a, 0, 0)); text3d(k, 0.17, mat("#20242d", 0.5), e, (0, 0.191, 0), 0.006)
        D.append((q, (8, 3, 7)[i], 1.6 + 0.7 * i))
    S.on(lambda t: ([setattr(q, "rotation_euler", (-TAU * v / 10 - TAU * (2 + i) * (1 - cl(t / (te))) ** 2, 0, 0)) for i, (q, v, te) in enumerate(D)], setattr(h, "rotation_euler", (0, 0, 0.5 * t / T - 0.1))))
    S.camera((0, 0, 0.02), 3.9, (12, -10), (10, 8), lens=50); S.tag("NÚMERO AL AZAR", lambda t: (0, 0.27, -0.66), w("inventado") - 0.1, side=0, big=True, dy=0.17); S.tag("¿CUÁNTO PAGARÍAS?", lambda t: (0, 0.0, 1.0), w("pagar") - 0.2, side=0)


def e1(S, T, P, w):   # la ruleta de 1974
    stage(S, "azul", 1.5); S.floor_ob.location.z = -1.36; g, d, ang = fortune(at=(0, 0, 0.02)); S.on(lambda t: gira(d, ang, 40, t, -0.5, T + 1.6, 4)); S.camera((0, 0, 0.06), 5.4, (26, -4), (6, 9), lens=50); S.tag("AÑO 1974", lambda t: (0, 0.2, -1.30), w("1974"), side=0, big=True, dy=0.13)


def e2(S, T, P, w):   # trucada: solo cae en 10 o en 65
    stage(S, "vino", 1.5); S.floor_ob.location.z = -1.36; g, d, ang = fortune(at=(0, 0, 0.02)); a, b = w("10"), w("65")

    def f(t):
        h = a + 0.25
        if t < h:
            gira(d, ang, 10, t, -0.4, a, 2)
        else:
            k = smooth((t - h) / 0.80); d.rotation_euler = (0, lerp(ang(10), ang(65), k), 0)
    S.on(f); S.camera((0, 0.05, 0.10), 5.2, (10, -8), (4, 6), lens=50); h0 = a + 0.25; S.tag("10", lambda t: (0, 0.1, 0.0), a, t1=h0, side=0, big=True, color="amarillo", dy=0.10); S.tag("65", lambda t: (0, 0.1, 0.0), h0 + 0.70, side=0, big=True, color="amarillo", dy=0.10); S.tag("ESTABA TRUCADA", lambda t: (0, 0.2, -1.30), w("arreglada"), side=0, color="rojo", dy=0.13)


def e3(S, T, P, w):   # la pregunta: que % de los paises de la ONU es africano
    stage(S, "petroleo", 1.7); S.floor_ob.location.z = -1.45; E = W.Earth(lon0=-100, relief=0.02, hi=W.AFRICA, sea="#2a6f9e"); t1 = w("África"); S.on(lambda t: setattr(E.g, "rotation_euler", (0, 0, -math.radians(118) * ramp(t, 0.0, t1 + 0.1) - 0.05 * max(0, t - t1)))); S.camera((0, 0, 0.10), 5.7, (6, -6), (8, 6), lens=50)
    S.tag("¿QUÉ % DE LA ONU?", lambda t: (0, 0.2, -1.0), w("porcentaje"), side=0, big=True, dy=0.13); S.tag("ÁFRICA", lambda t: (0, 1.0, 0.05), t1, side=0, dy=0.17)


def e4(S, T, P, w):   # la ruleta y Africa: cadena rota, no tienen nada que ver
    stage(S, "grafito", 1.6); S.floor_ob.location.z = -1.25; g, d, ang = fortune(None, 0.52, at=(0.0, 0, 0.62)); S.on(lambda t: gira(d, ang, 65, t, -0.4, w("número"), 3)); af = W.region(W.AFRICA, 0.62, None, 0.09, mat("naranja", 0.45), None); af.location = (0, 0, -0.86); a, b = Links(7, 0.055), Links(7, 0.055); t1 = w("relación") - 0.5; x = [box((0.07, 0.07, 0.44), (0, 0.42, -0.27), mat("rojo", 0.35, emit=0.5), None, rot=(0, s * math.pi / 4, 0), bevel=0.02) for s in (-1, 1)]

    @S.on
    def f(t):
        k = ramp(t, t1, t1 + 0.35)
        for l, s in ((a, 1), (b, -1)):
            m = Vector((0, 0.16, -0.22 + s * 0.02)).lerp(Vector((s * 0.26, 0.16, -0.24 - 0.10)), k); l.pose((0, 0.16, 0.16) if s > 0 else (0, 0.16, -0.56), m, 0.42)
        for o in x:
            grow(o, pop(t, t1 + 0.1, 0.35))
    S.camera((0, 0, -0.16), 5.0, (18, -8), (6, 8), lens=50); S.tag("NINGUNA RELACIÓN", lambda t: (0, 0.3, -1.18), t1 + 0.35, side=0, big=True, color="rojo", dy=0.10)


def tira(S, X, z, ancla, meta, color, t, t0, m, l, an, y=0.12):
    """la marca quiere irse lejos pero la cadena se tensa y la deja en 'meta'."""
    k = cl((t - t0) / 1.0); v = ancla + (meta - ancla) * (smooth(k)) + 2.2 * math.sin(max(0, t - t0 - 0.9) * 9) * math.exp(-max(0, t - t0 - 0.9) * 2.2) * (k > 0.9); m.location.x = X(v); return v


def e5(S, T, P, w):   # pegados al ancla
    stage(S, "azul", 1.5); S.floor_ob.location.z = -0.98; r, X = ruler(None, (0, 0, 0.62), 1.75); a = anchor(None, 0.62, (X(10), 0.10, -0.62)); a.rotation_euler = (0, 0.0, 0); m = empty("marca", None, (0, 0.10, 0.62)); box((0.10, 0.16, 0.34), (0, 0, 0), mat("naranja", 0.35, 0.1, emit=0.3), m, bevel=0.02); l = Links(15, 0.050); t0 = w("ajustar") - 0.4; z0 = -0.62; drop = lambda t: 2.0 * (1 - ramp(t, 0.0, 0.40))
    L = (Vector((X(25), 0.10, 0.45)) - Vector((X(10), 0.10, z0 + 0.47))).length

    @S.on
    def f(t):
        a.location.z = z0 + drop(t); v = tira(S, X, 0, 10, 25, 0, t, t0, m, l, a); l.pose((X(10), 0.10, a.location.z + 0.47), (m.location.x, 0.10, 0.45), L)
    S.camera((0, 0, 0.10), 5.6, (10, -6), (5, 6), lens=50); S.tag("EL ANCLA", lambda t: a.location + Vector((0, 0.05, -0.2)), w("ajustar") - 0.2, side=1, big=True, dy=0.14); S.tag("NO SE ALEJA", lambda t: Vector(m.location) + Vector((0, 0.05, 0.18)), w("pegados"), side=0, big=True, color="amarillo")


def barra(x, pct, c, esc=0.0225):
    q = empty("barra", None, (x, 0, -0.80)); b = box((0.42, 0.42, 1.0), (0, 0, 0.5), mat(c, 0.35, 0.1, coat=0.4), q, bevel=0.02); return q, pct * esc


def e6(S, T, P, w):   # 10 -> 25 %, 65 -> 45 % (alturas a escala)
    stage(S, "verde", 1.5); S.floor_ob.location.z = -0.80; B1, B2 = barra(0.46, 25, "azul"), barra(-0.46, 45, "naranja"); D = [(cyl(0.21, 0.06, (x, 0.62, -0.57), mat("laton", 0.3, 0.8), None, "y", 48, 0.01), text3d(n, 0.19, mat("#20242d", 0.5), None, (x, 0.655, -0.57), 0.012)) for x, n in ((0.46, "10"), (-0.46, "65"))]; a, b, c, d = w("10"), w("25"), w("65"), w("45")

    @S.on
    def f(t):
        for (q, h), t0 in ((B1, b), (B2, d)):
            q.scale = (1, 1, max(0.001, h * pop(t, t0 - 0.35, 0.6)))
        for (o, x), t0 in zip(D, (a, c)):
            grow(o, pop(t, t0 - 0.1, 0.35)); grow(x, pop(t, t0 - 0.1, 0.35))
    S.camera((0, 0, -0.14), 4.9, (16, -10), (9, 7), lens=50); S.tag("DIJERON 25%", lambda t: (0.46, 0, -0.80 + 25 * 0.0225), b, side=0, big=True, color="azul"); S.tag("DIJERON 45%", lambda t: (-0.46, 0, -0.80 + 45 * 0.0225), d, side=0, big=True)


def e7(S, T, P, w):   # dos anclas, dos respuestas en la misma regla
    stage(S, "morado", 1.6); S.floor_ob.location.z = -0.98; r, X = ruler(None, (0, 0, 0.55), 1.80); Q = []; ts = (w("empujó") - 0.3, w("empujó") + 0.2)
    for i, (av, mv, c) in enumerate(((10, 25, "azul"), (65, 45, "naranja"))):
        a = anchor(None, 0.56, (X(av), 0.10, -0.64), "hierro"); m = empty("marca", None, (0, 0.10, 0.55)); box((0.09, 0.16, 0.34), (0, 0, 0), mat(c, 0.35, 0.1, emit=0.3), m, bevel=0.02); l = Links(14, 0.046); L = (Vector((X(mv), 0.10, 0.38)) - Vector((X(av), 0.10, -0.21))).length; Q.append((a, m, l, L, av, mv, ts[i]))

    @S.on
    def f(t):
        for a, m, l, L, av, mv, t0 in Q:
            tira(S, X, 0, av, mv, 0, t, t0, m, l, a); l.pose((X(av), 0.10, -0.21), (m.location.x, 0.10, 0.38), L)
    S.camera((0, 0, 0.10), 5.7, (8, -8), (5, 7), lens=50); S.tag("45%", lambda t: Vector(Q[1][1].location) + Vector((0, 0.05, 0.18)), w("45"), side=0, big=True); S.tag("25%", lambda t: Vector(Q[0][1].location) + Vector((0, 0.05, 0.18)), w("25"), side=0, big=True, color="azul")


def e8(S, T, P, w):   # el precio tachado
    stage(S, "vino", 1.4); S.floor_ob.location.z = -0.85; cyl(0.66, 0.12, (0, 0, -0.79), mat("#20242d", 0.35, 0.3), None, "z", 72, 0.015); headphones(None, "azul", (0, -0.05, 0.36), 1.0); a, _ = tag(None, "$2,000", "crema", (0, 0.62, -0.17), 0.86); a.rotation_euler = (0, 0.06, 0); x = box((0.95, 0.02, 0.045), (0, 0.655, -0.17), mat("rojo", 0.4, emit=0.6), None, rot=(0, 0.22, 0), bevel=0.005); b, _ = tag(None, "$999", "amarillo", (0, 0.70, -0.56), 0.98); t0, t1 = w("tachado") - 0.1, w("descuento") - 0.1

    @S.on
    def f(t):
        x.scale = (ramp(t, t0, t0 + 0.3) or 0.001, 1, 1); k = pop(t, t1, 0.45) * 0.98; grow(b, k); b.rotation_euler = (0, -0.05 + 0.03 * math.sin(t * 5), 0)
    S.camera((0, 0.1, -0.06), 4.5, (14, -8), (7, 6), lens=50); S.tag("EL ANCLA", lambda t: (0, 0.64, 0.0), t0 + 0.2, t1=w("parezca"), side=0, color="rojo"); S.tag("PARECE GANGA", lambda t: (0, 0.72, -0.74), w("parezca"), side=0, big=True, color="amarillo", dy=0.10); S.tag("precios de ejemplo", lambda t: (0, 0.72, -0.74), 0.2, t1=w("parezca") - 0.05, side=0, color="blanco", dy=0.10)


def e9(S, T, P, w):   # quien pone el primer numero mueve el rango del acuerdo
    stage(S, "tierra", 1.5); S.floor_ob.location.z = -0.70; box((2.1, 0.95, 0.09), (0, 0, -0.45), mat("madera", 0.45, coat=0.3), None, bevel=0.02)
    for x in (-0.92, 0.92):
        for y in (-0.36, 0.36):
            box((0.08, 0.08, 0.26), (x, y, -0.60), mat("madera", 0.5), None, bevel=0.01)
    for y in (-0.05, 0.05):
        tube([(-0.92, y, -0.37), (0.92, y, -0.37)], 0.016, steel(), None, smooth_path=False)
    z = empty("rango"); box((0.62, 0.30, 0.30), (0, 0, -0.20), mat("verde", 0.25, 0.0, alpha=0.75, coat=0.5), z, bevel=0.03)
    for s in (-1, 1):
        cyl(0.05, 0.34, (s * 0.24, 0, -0.33), steel(), z, "y", 24, 0.006)
    pl = empty("placa"); cyl(0.23, 0.10, (0, 0, 0), mat("laton", 0.3, 0.8), pl, "y", 56, 0.015); text3d("1°", 0.24, mat("#20242d", 0.5), pl, (0, 0.056, 0), 0.012); l = Links(8, 0.045); t0, t1 = w("primer") - 0.1, w("mover") - 0.2

    @S.on
    def f(t):
        k = ramp(t, t0, t0 + 0.35); pl.location = (-0.68, 0.0, -0.17 + 1.6 * (1 - k) + 0.05 * abs(math.sin(max(0, t - t0 - 0.35) * 9)) * math.exp(-max(0, t - t0 - 0.35) * 4)); q = ramp(t, t1, t1 + 0.9); z.location.x = lerp(0.42, -0.10, q); l.pose((-0.50, 0.0, -0.18), (z.location.x - 0.31, 0, -0.20), lerp(0.62, 0.12, q) + 0.02)
    S.camera((0, 0, -0.16), 5.7, (14, -6), (16, 14), lens=50); S.tag("PRIMER NÚMERO", lambda t: Vector(pl.location) + Vector((0, 0, 0.22)), t0 + 0.4, side=0, big=True); S.tag("RANGO DEL ACUERDO", lambda t: Vector(z.location) + Vector((0, 0.15, -0.34)), w("rango"), side=0, color="verde", dy=0.14)


def e10(S, T, P, w):   # tu precio primero, por escrito
    stage(S, "petroleo", 1.4); S.floor_ob.location.z = -0.14; table(0, mat("#7d5232", 0.45, coat=0.3), (3.0, 2.2)); g = empty("libreta", None, (0.02, 0.10, 0.03), (0, 0, 0.10)); box((1.0, 1.25, 0.04), (0, 0, 0), mat("azul", 0.5), g, bevel=0.02); box((0.94, 1.19, 0.03), (0, 0, 0.025), mat("#fbf8ef", 0.9), g, bevel=0.005)
    for k in range(10):
        box((0.84, 0.006, 0.002), (0, -0.40 + k * 0.10, 0.041), mat("#b9cbe0", 0.9), g, bevel=0)
    for k in range(9):
        tube([(-0.40 + k * 0.10, -0.56, 0.02), (-0.40 + k * 0.10, -0.62, 0.08), (-0.40 + k * 0.10, -0.66, 0.02)], 0.010, steel(), g)
    text3d("MI PRECIO", 0.16, mat("rojo", 0.6), g, (0, -0.30, 0.043), 0.004, flat=True); ps = [(0.30, -0.06), (0.36, -0.10), (0.42, -0.04), (0.33, 0.04), (0.26, 0.10), (0.33, 0.16), (0.42, 0.11)]
    ch = [text3d(c, 0.36, mat("#1f3f8f", 0.6), g, (0.30 - 0.20 * i, 0.10, 0.044), 0.006, flat=True) for i, c in enumerate("$600")]; grow(empty("x"), 1); t0 = w("decide") - 0.2; pen = empty("pluma", g); cyl(0.026, 0.62, (0, 0, 0.40), mat("negro", 0.3, 0.2, coat=0.5), pen, "z", 20, 0.006); cyl(0.026, 0.09, (0, 0, 0.045), mat("laton", 0.3, 0.8), pen, "z", 20, r2=0.004) if False else cyl(0.004, 0.09, (0, 0, 0.045), mat("laton", 0.3, 0.8), pen, "z", 20, r2=0.026); pen.rotation_euler = (0.55, -0.45, 0)
    bg = bag(None, "rojo", (-0.30, -0.88, -0.02), 0.52)

    tb = w("ofertas") - 0.4

    @S.on
    def f(t):
        grow(bg, 0.52 * pop(t, tb, 0.4)); u = cl((t - t0) / 1.7) * 4
        for i, o in enumerate(ch):
            grow(o, 1 if u > i + 0.35 else 0)
        x = 0.40 - 0.20 * min(3.9, u); pen.location = (x + 0.04 * math.sin(t * 17) * (0 < u < 4), 0.10 + 0.10 * math.sin(t * 13) * (0 < u < 4), 0.045 + (0.10 if u in (0, 4) else 0))
    S.camera((0, -0.08, 0.05), 4.7, (14, -8), (46, 42), lens=50); S.tag("PRIMERO, TU PRECIO", lambda t: (0.02, 0.55, 0.05), w("cuenta"), side=0, big=True, dy=0.15); S.tag("DESPUÉS, LA OFERTA", lambda t: (-0.30, -0.88, 0.58), w("ofertas") - 0.2, side=0, color="blanco")


def e11(S, T, P, w):   # el ancla se hunde con el numero
    stage(S, "#0f4a78", 1.7); S.floor_ob.location.z = -1.30; g = empty("todo"); a = anchor(g, 1.0, (0, 0, -0.35)); l = Links(12, 0.075); p = empty("num", g, (0, 0.16, 0.05)); cyl(0.30, 0.08, (0, 0, 0), mat("naranja", 0.35, 0.2, coat=0.4), p, "y", 56, 0.015); text3d("65", 0.27, mat("blanco", 0.4), p, (0, 0.046, 0), 0.014); bs = [(ball(0.02 + 0.018 * (k % 4), (0, 0, 0), mat("#cfeeff", 0.05, alpha=0.45, coat=1.0), None, low=True, n=3), k) for k in range(26)]
    import random
    r = random.Random(2)
    for k in range(16):
        q = empty("alga", None, (r.uniform(-1.6, 1.6), r.uniform(-1.6, -0.3), -1.30)); h = r.uniform(0.4, 1.0); tube([(0.07 * math.sin(j * 1.1), 0, h * j / 6) for j in range(7)], 0.028, mat("#2f8f6a", 0.6), q)
    for k in range(9):
        ball(r.uniform(0.12, 0.30), (r.uniform(-1.6, 1.6), r.uniform(-1.4, 0.2), -1.28), mat("piedra", 0.8), None, (1, 0.8, 0.6), low=True, n=2)

    @S.on
    def f(t):
        z = 0.95 - 1.15 * t / T; s = 0.10 * math.sin(t * 1.3); g.location = (0, 0, z); g.rotation_euler = (0, s, 0.25 * math.sin(t * 0.6)); l.pose(g.matrix_basis @ Vector((0, 0, 0.42)) if False else (0.42 * math.sin(s), 0, z + 0.42), (0.0, -0.1, 2.6), 2.4)
        for o, k in bs:
            u = (t * (0.22 + 0.02 * (k % 5)) + k / 26) % 1; o.location = (0.55 * math.sin(k * 2.4) + 0.04 * math.sin(t * 4 + k), 0.35 * math.cos(k * 1.7), -1.2 + 3.0 * u)
    S.camera((0, 0, 0.02), 4.7, (14, -10), (4, 7), lens=50); S.tag("NO ES NEUTRAL", lambda t: p.matrix_world.translation + Vector((0, 0, -0.32)), w("neutral") - 0.1, side=0, big=True, dy=0.20)


def fin(S, T, P, w):
    stage(S, "morado", 1.4); S.floor_ob.location.z = -0.62; p = empty("p"); cyl(0.95, 0.07, (0, 0, -0.585), mat("#20242d", 0.35, 0.3), p, "z", 80, 0.012); bag(p, "rojo", (0.40, 0.05, -0.55), 0.80); bag(p, "azul", (-0.42, -0.10, -0.55), 0.95, "$"); headphones(p, "naranja", (-0.02, 0.48, -0.20), 0.62); tag(p, "¿GANGA?", "amarillo", (0.05, 0.74, -0.40), 0.55)
    S.on(lambda t: setattr(p, "rotation_euler", (0, 0, math.radians(-20 + 40 * t / T)))); S.camera((0, 0, -0.10), 5.2, (0, 0), (14, 14), lens=50)
