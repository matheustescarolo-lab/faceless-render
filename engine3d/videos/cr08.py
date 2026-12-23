"""cr08: por que los aviones curvan hacia el Polo Norte. Globo y Mercator exactos; rutas y distancias calculadas."""
from scenes import *  # noqa: F403
import world as W

A, B = "Los Ángeles", "París"
REG_ = dict(lon0=-52, lon=(-142, 38), lat=(-22, 79))


def mapa(k=0.52, z=0.0, tilt=-8, frame=True, **kw):
    """tramo de mapa de Mercator como tablero en relieve, centrado."""
    h = empty("tablero", None, (0, 0, z), (math.radians(tilt), 0, 0)); h.scale = (k,) * 3
    E = W.Earth(h, c=0.0, n=(420, 260), relief=0.030, **{**REG_, **kw}); lo, la = kw.get("lon", REG_["lon"]), kw.get("lat", REG_["lat"])
    z0, z1 = float(W.merc(np.array(math.radians(la[0])))), float(W.merc(np.array(math.radians(la[1])))); w = math.radians(lo[1] - lo[0])
    E.g.location = (math.radians((lo[0] + lo[1]) / 2 - kw.get("lon0", REG_["lon0"])), 0, -(z0 + z1) / 2)
    if frame:
        m = mat("#e9edf2", 0.4); H = z1 - z0
        box((w + 0.16, 0.10, H + 0.16), (0, -0.065, 0), m, h, bevel=0.03)
        for s in (-1, 1):
            box((0.07, 0.10, H + 0.16), (s * (w / 2 + 0.045), 0.02, 0), m, h, bevel=0.02); box((w + 0.16, 0.10, 0.07), (0, 0.02, s * (H / 2 + 0.045)), m, h, bevel=0.02)
    return h, E


def rutas(E, h=0.045, r=0.016):
    P1, N1 = E.path(A, B, "gc", h=h); P2, N2 = E.path(A, B, "rumbo", h=h)
    return (P1, N1, W.ribbon(P1, r, mat("naranja", 0.4, emit=0.6), E.g)), (P2, N2, W.ribbon(P2, r, mat("rojo", 0.4, emit=0.5), E.g))


import numpy as np  # noqa: E402


def globo(S, back, el=(30, 34), az=(8, -8), d=5.3, look=(0, 0, 0.02), relief=0.016):
    stage(S, back, 1.7); S.floor_ob.location.z = -1.5
    E = W.Earth(lon0=-58, relief=relief); S.camera(look, d, az, el, lens=50)
    return E


def e0(S, T, P, w):   # la pantalla del asiento
    stage(S, "azul", 0.9); S.floor_ob.location.z = -0.9
    c1, c2, d = mat("#33598f", 0.8), mat("#22406b", 0.85), mat("#15181f", 0.35, 0.2)
    loft([(-0.40, 0.0, 0.06, 0.60, 4), (-0.34, 0.0, 0.085, 0.66, 4), (0.34, 0.0, 0.085, 0.66, 4), (0.40, 0.0, 0.06, 0.60, 4)], c1, None, 28, at=(0, -0.10, -0.15))
    loft([(-0.27, 0, 0.055, 0.13, 3.5), (-0.23, 0, 0.075, 0.16, 3.5), (0.23, 0, 0.075, 0.16, 3.5), (0.27, 0, 0.055, 0.13, 3.5)], c2, None, 24, at=(0, -0.09, 0.62)); box((0.40, 0.012, 0.17), (0, -0.018, 0.63), mat("#eef1f5", 0.9), bevel=0.004)
    box((0.62, 0.035, 0.40), (0, 0.0, -0.62), mat("#c9ced6", 0.5), bevel=0.02); box((0.07, 0.03, 0.03), (0, 0.025, -0.44), d, bevel=0.006)
    box((0.66, 0.05, 0.60), (0, 0.0, 0.10), d, bevel=0.03)
    h, E = mapa(0.185, 0.10, 0, False, relief=0) if False else mapa(0.185, 0.10, 0, False)
    h.location.y = 0.034; n = E.o.data.materials[0].node_tree; b = n.nodes["Principled BSDF"]; n.links.new(n.nodes["Image Texture"].outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.55
    (P1, N1, r1), (P2, N2, r2) = rutas(E, 0.05, 0.022); r2(0); a = W.airliner(E.g, s=0.13)
    S.on(lambda t: (r1(k := 0.08 + 0.80 * t / T), W.ride(a, P1, N1, k)))
    S.camera((0, 0, 0.06), 2.5, (20, 4), (5, 3), lens=50)
    S.tag("POLO NORTE", lambda t: (0.0, 0.05, 0.40), w("Polo"), side=0, big=True, color="azul", dy=0.02)


def e1(S, T, P, w):   # parece un rodeo
    stage(S, "petroleo", 1.5); S.floor_ob.location.z = -1.15; h, E = mapa(0.485)
    (P1, N1, r1), (P2, N2, r2) = rutas(E); a = W.airliner(E.g, s=0.14); E.pin(A, "azul", 1.4); E.pin(B, "azul", 1.4)
    S.on(lambda t: (r1(1), r2(ramp(t, w("rodeo") - 0.5, w("rodeo") + 0.5)), W.ride(a, P1, N1, 0.10 + 0.80 * t / T)))
    S.camera((0, 0, 0.0), 4.2, (14, -8), (4, 6), lens=50)
    S.tag("RUTA DEL AVIÓN", lambda t: E.g.matrix_world @ Vector(P1[48]), 0.4, side=0); S.tag("LÍNEA RECTA", lambda t: E.g.matrix_world @ Vector(P2[45]), w("rodeo") + 0.3, side=0, color="rojo", dy=0.15)


def e2(S, T, P, w):   # el globo se desenrolla hasta ser mapa
    stage(S, "morado", 1.7); S.floor_ob.location.z = -1.45; E = W.Earth(lon0=-30, relief=0.016, n=(480, 260))
    t0, t1 = 0.7, T - 0.35

    @S.on
    def f(t):
        k = ramp(t, t0, t1); E.shape(1 - k); s = lerp(1.0, 0.295, smooth(k)); E.g.scale = (s,) * 3; E.g.location = (0.154 * k, 0, lerp(0.0, -0.10, k))
        E.g.rotation_euler = (math.radians(lerp(16, 0, k)), 0, 0)
    S.camera((0, 0, 0.0), 5.0, (10, -6), (6, 4), lens=50)
    S.tag("ESFERA", lambda t: (0.0, 0.6, 0.80), 0.25, t1=t0 + 0.9, side=0, big=True); S.tag("HOJA PLANA", lambda t: (0, 0.02, 0.50), w("hoja"), side=0, big=True)


def e3(S, T, P, w):   # mapa escolar antiguo con su reticula de Mercator
    stage(S, "tierra", 1.6); S.floor_ob.location.z = -1.2; h = empty("m", None, (0, 0, 0.05), (math.radians(-7), 0, 0)); h.scale = (0.272,) * 3
    E = W.Earth(h, c=0.0, lon0=0, lat=(-70, 80), n=(480, 260), relief=0.03, paper=True, sea="#e9d8ae"); z0, z1 = [float(W.merc(np.array(math.radians(v)))) for v in (-70, 80)]; E.g.location.z = -(z0 + z1) / 2; H = z1 - z0
    wd, br = mat("madera", 0.45), mat("#6b4a22", 0.5)
    for s in (-1, 1):
        cyl(0.10, 6.9, (0, 0.0, s * (H / 2 + 0.06)), wd, h, "x", 28)
        for q in (-1, 1):
            ball(0.15, (q * 3.5, 0, s * (H / 2 + 0.06)), mat("laton", 0.3, 0.8), h)
    box((6.4, 0.03, H + 0.1), (0, -0.03, 0), mat("#d9c391", 0.8), h, bevel=0.005); tube([(-1.2, 0, H / 2 + 0.1), (0, -0.05, H / 2 + 0.9), (1.2, 0, H / 2 + 0.1)], 0.025, br, h, smooth_path=False)
    L = []
    for la in range(-60, 81, 20):
        L.append(W.ribbon([(3.14 - 6.28 * k / 20, 0.045, float(W.merc(np.array(math.radians(la)))) - (z0 + z1) / 2) for k in range(21)], 0.012, br, h))
    for lo in range(-150, 181, 30):
        L.append(W.ribbon([(-math.radians(lo), 0.045, z0 + H * k / 20 - (z0 + z1) / 2) for k in range(21)], 0.012, br, h))
    S.on(lambda t: [r(ramp(t, 0.9 + 0.09 * i, 1.7 + 0.09 * i)) for i, r in enumerate(L)])
    S.camera((0, 0, 0.05), 4.6, (16, -10), (5, 5), lens=50); S.tag("MERCATOR", lambda t: (0.0, 0.05, 0.62), w("Mercator"), side=0, big=True, dy=0.02); S.tag("AÑO 1569", lambda t: (0.0, 0.05, -0.58), w("1569"), side=0, color="blanco", dy=0.14)


def e4(S, T, P, w):   # circulos iguales en la Tierra: el mapa los infla hacia los polos (factor exacto 1/cos(latitud))
    stage(S, "vino", 1.5); S.floor_ob.location.z = -1.15; h, E = mapa(0.485); D = []
    for lo in (-118, -82, -46, -10, 22):
        for la in (-12, 12, 34, 52, 66, 75):
            if la == 75 and lo in (-118, 22, -46):
                continue
            P0, _ = E.pt(math.radians(lo), math.radians(la), 0.05); o = cyl(0.055, 0.022, tuple(P0), mat("naranja", 0.4, 0.1, emit=0.25), E.g, "y", 40, 0.004); D.append((o, 1 / math.cos(math.radians(la)), la))
    t1 = w("estira") - 0.9

    @S.on
    def f(t):
        k = ramp(t, t1, t1 + 1.5)
        for i, (o, q, la) in enumerate(D):
            s = max(0.001, pop(t, 0.05 + 0.015 * i)) * lerp(1, q, k); o.scale = (s, s, 1)
    S.camera((0, 0, 0.0), 4.2, (12, -10), (4, 6), lens=50)
    S.tag("MISMO TAMAÑO REAL", lambda t: E.g.matrix_world @ Vector(E.pt(math.radians(-46), math.radians(12), 0.06)[0]), 0.45, t1=t1 + 0.2, side=0); S.tag("EL MAPA LOS INFLA", lambda t: E.g.matrix_world @ Vector(E.pt(math.radians(-46), math.radians(66), 0.06)[0]), t1 + 0.7, side=0, big=True)


def e5(S, T, P, w):   # Groenlandia de Mercator contra su tamaño real
    stage(S, "petroleo", 1.3); S.floor_ob.location.z = -1.0
    af = W.region(W.AFRICA, 0.98, None, 0.09, mat("#c9a14e", 0.5), None); gr = W.region({"GRL"}, 0.98, "merc", 0.09, mat("#eef4f8", 0.45), None)
    ar = lambda c, f: sum(abs(sum(f(*r[i])[0] * f(*r[i - 1])[1] - f(*r[i - 1])[0] * f(*r[i])[1] for i in range(len(r)))) / 2 for r in next(x["r"] for x in W.DATA if x["iso"] == c))
    k = math.sqrt(ar("GRL", lambda lo, la: (math.radians(lo), math.sin(math.radians(la)))) / ar("GRL", lambda lo, la: (math.radians(lo), float(W.merc(np.array(math.radians(la)))))))
    t1 = w("África") - 0.25

    @S.on
    def f(t):
        q = ramp(t, t1, t1 + 1.0); s = lerp(1, k, q); gr.scale = (s,) * 3; gr.location = (lerp(0.12, 0.06, q), lerp(0.0, 0.10, q), lerp(0.56, -0.40, ramp(t, t1 + 0.5, t1 + 1.5)))
        af.location = (0, 0, lerp(-0.50, -0.42, q)); z = 0.86 * max(0.001, pop(t, 0.0, 0.5)); af.scale = (z,) * 3
    S.camera((0, 0, 0.10), 4.3, (16, -10), (5, 4), lens=50)
    S.tag("GROENLANDIA", gr, 0.3, side=0, color="blanco", dy=0.0); S.tag("ÁFRICA: 14 VECES MÁS GRANDE", lambda t: (0.0, 0.1, 0.12), w("14") - 0.1, side=0, big=True)


def e6(S, T, P, w):   # el hilo flojo se tensa sobre el globo y busca solo el camino corto
    E = globo(S, "azul"); P1, N1 = E.path(A, B, "gc", h=0.026); P2, _ = E.path(A, B, "rumbo", h=0.03, lift=0.17); o = tube([tuple(p) for p in P2], 0.011, mat("rojo", 0.6, emit=0.3), E.g, smooth_path=False, n=3); E.pin(A, "amarillo", 1.3); E.pin(B, "amarillo", 1.3)
    pt = o.data.splines[0].points; t1 = w("tensas")

    @S.on
    def f(t):
        k = ramp(t, t1, t1 + 1.6); k += 0.035 * math.sin((t - t1) * 16) * math.exp(-max(0, t - t1 - 1.3) * 3.2) * (t > t1 + 1.2)
        for q, a, b in zip(pt, P2, P1):
            q.co = (*(a + (b - a) * k), 1)
    S.tag("AMÉRICA", lambda t: E.city(A)[0], w("América"), side=0, color="amarillo", dy=0.02); S.tag("EUROPA", lambda t: E.city(B)[0], w("Europa"), side=0, color="amarillo", dy=0.02)


def e7(S, T, P, w):   # se inclina hacia el Artico
    E = globo(S, "azul", el=(34, 58), az=(8, -4)); (P1, N1, r1), _ = rutas(E, 0.026, 0.013); _[2](0); E.pin(A, "amarillo", 1.3); E.pin(B, "amarillo", 1.3); r1(1); a = W.airliner(E.g, s=0.10)
    S.on(lambda t: W.ride(a, P1 + N1 * 0.03, N1, 0.05 + 0.85 * t / T))
    S.tag("ÁRTICO", lambda t: (0, 0, 1.02), w("Ártico"), t1=w("círculo") + 0.1, side=0, color="azul"); S.tag("CÍRCULO MÁXIMO", lambda t: P1[46], w("círculo"), side=0, big=True, dy=-0.03)


def e8(S, T, P, w):   # carrera a la misma velocidad: llega antes el que curva
    E = globo(S, "morado", el=(26, 30), az=(10, -8)); (P1, N1, r1), (P2, N2, r2) = rutas(E, 0.03, 0.010); E.pin(A, "blanco"); E.pin(B, "blanco")
    a, b = W.airliner(E.g, s=0.10), W.airliner(E.g, accent="rojo", tail="rojo", s=0.10); d1, d2 = W.km(A, B), W.km(A, B, "rumbo"); v = d1 / (T * 0.74)

    @S.on
    def f(t):
        k1, k2 = min(1, t * v / d1), min(1, t * v / d2); r1(k1); r2(k2); W.ride(a, P1 + N1 * 0.03, N1, k1 * 0.985); W.ride(b, P2 + N2 * 0.03, N2, k2)
    S.tag(lambda t: f"{min(d1, t * v):,.0f} km", lambda t: P1[44], 0.3, side=0, dy=-0.02); S.tag(lambda t: f"{min(d2, t * v):,.0f} km", lambda t: P2[44], 0.3, side=0, color="rojo", dy=0.15)
    S.tag("+1,000 KM", lambda t: P2[72], w("mil") - 0.1, side=0, color="rojo", big=True, dy=0.19)


def hielo(L=24.0, seed=4):
    """mar artico con placas de hielo sueltas; se recorre sin fin."""
    import random
    r = random.Random(seed); g = empty("hielo"); W1, W2 = mat("#f4f9fd", 0.6), mat("#bfe0f2", 0.5)
    for k in range(120):
        x, y, q = r.uniform(-L / 2, L / 2), r.uniform(-22, 9), r.uniform(0.25, 1.25); n = r.randint(6, 9); pts = [(q * r.uniform(0.7, 1.1) * math.cos(TAU * i / n), q * r.uniform(0.7, 1.1) * math.sin(TAU * i / n)) for i in range(n)]; h = r.uniform(0.05, 0.16)
        V = [(a, b, 0) for a, b in pts] + [(a * 0.93, b * 0.93, h) for a, b in pts]; mesh("placa", V, [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], W1 if k % 4 else W2, g, at=(x, y, 0))
        if k % 9 == 0:
            t = [(a * 0.55, b * 0.55, h) for a, b in pts] + [(a * 0.16, b * 0.2, h + q * r.uniform(0.5, 0.9)) for a, b in pts]; mesh("iceberg", t, [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], W1, g, at=(x, y, 0))
    return g, L


def vuelo(S, back="azul"):
    stage(S, back, 3.0); S.floor_ob.hide_render = True; S.sc.world.node_tree.nodes["Background"].inputs[0].default_value = (*srgb("#6fa9dd"), 1); S.sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.75
    a = W.airliner(); g, L = hielo(); h, _ = hielo(seed=9); g.location.z = h.location.z = -4.2; box((900, 900, 0.1), (0, 0, -4.25), mat("#1f5f94", 0.3), None, bevel=0); cs = [W.cloud((0, y, z), s, seed=i) for i, (y, z, s) in enumerate([(-2.6, -1.4, 0.8), (-3.6, 0.8, 1.1), (1.5, -1.7, 0.55), (-2.2, -2.1, 0.9), (-4.5, -0.6, 1.3), (1.7, -1.2, 0.5)])]

    def f(t, v=2.2):
        x = t * v % L; g.location.x, h.location.x = x, x - L
        for i, c in enumerate(cs):
            c.location.x = (i * 3.1 + t * v * 1.25) % 15 - 9
        W.fans(a, t); a.location.z = 0.03 * math.sin(t * 1.5); a.rotation_euler = (0.03 * math.sin(t * 1.1), 0.05, 0)
    return a, f


def e9(S, T, P, w):   # sobre el hielo: menos distancia, menos horas, menos combustible
    a, f = vuelo(S); S.on(f); S.camera((0, 0, -0.10), 5.1, (-48, -30), (17, 14), lens=50)
    S.tag("MENOS KM", lambda t: (-0.7, 0, 0.12), w("acorta"), t1=w("reduce"), side=0, big=True); S.tag("MENOS HORAS", lambda t: (-0.7, 0, 0.12), w("reduce"), t1=w("ahorra"), side=0, big=True, color="azul"); S.tag("MENOS COMBUSTIBLE", lambda t: (-0.1, 0.33, -0.10), w("ahorra"), side=0, big=True, color="verde")


def e10(S, T, P, w):   # corriente en chorro: rios de aire que lo empujan por detras
    a, f = vuelo(S); R = []; m = mat("#ffffff", 0.6, emit=0.5, alpha=0.75)
    for i in range(16):
        y, z = 0.62 * math.cos(i * 2.4) * (0.7 + 0.05 * i), 0.62 * math.sin(i * 2.4) * (0.55 + 0.04 * i) + 0.05
        R.append((W.ribbon([(3.6 - 7.4 * k / 40, y + 0.07 * math.sin(k * 0.35 + i), z + 0.07 * math.cos(k * 0.3 + i)) for k in range(41)], 0.010, m), (i * 0.37) % 1))

    @S.on
    def g(t):
        f(t); a.rotation_euler = (math.radians(9) * math.sin(t * 1.0), 0.04, math.radians(5) * math.sin(t * 1.0))
        for r, p in R:
            k = (t * 0.62 + p) % 1.25; r(k, k - 0.22)
    S.camera((0, 0, -0.05), 5.1, (-34, -52), (15, 18), lens=50); S.tag("CORRIENTE EN CHORRO", lambda t: (1.1, 0.4, 0.35), w("corrientes") - 0.1, side=0, big=True, color="azul")


def e11(S, T, P, w):   # la linea mas corta
    E = globo(S, "petroleo", el=(44, 36), az=(-10, 8)); (P1, N1, r1), (P2, N2, r2) = rutas(E, 0.028, 0.013); E.pin(A, "amarillo", 1.2); E.pin(B, "amarillo", 1.2); a = W.airliner(E.g, s=0.13)
    S.on(lambda t: (r1(k := min(1, 0.05 + t / (T * 0.82))), r2(0), W.ride(a, P1 + N1 * 0.03, N1, k * 0.985)))
    S.tag("LA LÍNEA MÁS CORTA", lambda t: P1[45], w("línea"), side=0, big=True, dy=-0.03)


def fin(S, T, P, w):
    stage(S, "azul", 1.3); S.floor_ob.location.z = -0.62; a = W.airliner(gear=True, accent="azul", tail="naranja"); p = cyl(1.05, 0.06, (0, 0, -0.27), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.012); g = empty("g"); a.parent = p.parent = g
    S.on(lambda t: (setattr(g, "rotation_euler", (0, 0, math.radians(-14 + 40 * t / T))), W.fans(a, t, 0.4))); S.camera((0, 0, 0.0), 5.6, (-42, -42), (15, 15), lens=50)
