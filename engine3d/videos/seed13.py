"""seed13: vender todo en marzo de 2020. Cada moneda = 1,000 dolares; alturas y curvas a escala (Damodaran/NYU; S&P 500 con dividendos)."""
from scenes import *  # noqa: F403
from parts import *  # noqa: F403

# valor de 10,000 dolares puestos en enero de 2020, fin de cada mes de 2021 a 2023 (pipeline/data/market_monthly.json)
V22 = [14376, 14366, 14433, 15120, 15162, 14806, 14332, 14161, 14135, 12983, 12507, 12527, 13295, 12290, 11874, 12463, 12427, 12635, 13071, 12771, 13321, 13459, 14166, 14758, 14654, 14909, 14156, 14851, 15665]


def cae(L, t, t0, paso, alto=2.0, d=0.30):
    for k, (o, p, f) in enumerate(L):
        q = cl((t - t0 - k * paso) / d); o.location = (p.x, p.y, p.z + alto * (1 - q * q)); o.hide_render = q <= 0
        for c in o.children:
            c.hide_render = q <= 0


def e0(S, T, P, w):   # el dedo aprieta VENDER
    stage(S, "vino", 1.5); S.floor_ob.location.z = -0.62; g, pr = button(None, "VENDER", "rojo", (0, 0.10, -0.62), 1.18); h = hand(None, (0, 0.10, 0), 1.0); t0 = w("todo") + 0.05
    P = [(1.15, 1.35), (0.85, 1.42), (0.62, 1.22), (0.45, 1.30), (0.10, 0.62), (-0.08, 0.74), (-0.42, 0.12)]; m = mat("rojo", 0.4, emit=0.9); f = __import__("world").ribbon([(x, -1.1, z - 0.15) for x, z in P], 0.035, m); mesh("flecha", [(-0.42 - 0.16, -1.1, 0.10), (-0.42 + 0.12, -1.1, 0.02), (-0.56, -1.1, -0.26), (-0.42 - 0.16, -1.04, 0.10), (-0.42 + 0.12, -1.04, 0.02), (-0.56, -1.04, -0.26)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], m)
    top = -0.62 + 1.18 * (0.46 + 0.27)

    @S.on
    def fn(t):
        k = smooth((t - t0 + 0.55) / 0.55); p = cl((t - t0) / 0.10) * (1 - 0.75 * ramp(t, t0 + 0.55, t0 + 1.1)); pr(p); up = 0.55 * smooth((t - t0 - 0.55) / 0.9) * (1 - 0) ; h.location = (0, 0.10, top - 1.18 * 0.075 * p + 0.85 * (1 - k) + up); f(1.0)
    S.camera((0, 0, 0.20), 5.0, (16, -10), (12, 9), lens=50); S.tag("MARZO DE 2020", lambda t: (0, 0.6, -0.58), w("marzo"), side=0, big=True, dy=0.13)


def e1(S, T, P, w):   # 10 monedas de 1,000
    stage(S, "azul", 1.3); S.floor_ob.location.z = -0.50; cyl(0.95, 0.08, (0, 0, -0.46), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.012); calendar(None, "ENERO", "2020", "azul", (0.42, -0.25, 0.12), 0.98); L = pile(10, None, (-0.36, 0.22, -0.42), 0.27, 0.075); t0 = w("10") - 0.5; S.on(lambda t: cae(L, t, t0, 0.075))
    S.camera((0, 0, -0.02), 4.2, (14, -8), (12, 10), lens=50); S.tag("$10,000", lambda t: (-0.36, 0.22, 0.36), w("mil") + 0.3, side=0, big=True); S.tag("1 moneda = $1,000", lambda t: (-0.36, 0.5, -0.45), w("dolares"), side=0, color="blanco", dy=0.12)


def tobogan(S, fin, zf=-0.85):
    """alturas a escala desde el piso: 100 en el maximo de febrero, 66.1 en el minimo del 23 de marzo, 'fin' al final."""
    H = 1.45; q = lambda v: zf + H * v / 100
    if fin is None:
        P = [(1.05, q(100)), (0.72, q(100))] + [(0.72 - 1.10 * k / 24, q(100 - 33.9 * smooth(k / 24))) for k in range(1, 25)] + [(-1.05, q(66.1))]
    else:
        P = [(1.05, q(100)), (0.92, q(100))] + [(0.92 - 0.42 * k / 16, q(100 - 33.9 * smooth(k / 16))) for k in range(1, 17)] + [(0.50 - 1.05 * k / 28, q(66.1 + (fin - 66.1) * smooth(k / 28))) for k in range(1, 29)] + [(-1.05, q(fin))]
    return P, q


def e2(S, T, P, w):   # 34 % en 33 dias
    stage(S, "petroleo", 1.6); S.floor_ob.location.z = -0.85; P, q = tobogan(S, None); at = rail(P, 0.46, "#c2574a", z0=-0.85); g, put = cart(None, 1.05); t0 = w("cayo") - 0.35; D = 1.9; dr = drums(None, 2, 0.13, 0.19, 0.21, (0.62, 0.42, -0.50))

    @S.on
    def f(t):
        k = cl((t - t0) / D); u = smooth(k); put(at, 0.09 + 0.83 * u); dr(33 * k)
    S.camera((0, 0, -0.10), 5.7, (14, -8), (8, 9), lens=50); S.tag("-34%", lambda t: (-0.70, 0.24, q(66.1) + 0.42), t0 + D * 0.8, side=0, big=True, color="rojo"); S.tag("DÍAS", lambda t: (0.62, 0.60, -0.66), w("solo") - 0.3, side=0, color="blanco", dy=0.13)


def e3(S, T, P, w):   # quedan 8.4 monedas; y las vende
    stage(S, "tierra", 1.3); S.floor_ob.location.z = -0.42; cyl(0.85, 0.08, (0, 0, -0.46 + 0.04), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.012); z0 = -0.38; h = 0.085; L = pile(8.4, None, (0, 0, z0), 0.30, h); X = [coin(0.30, h * f, None, (0, 0, z0 + h * (8.4 + a)), None) for a, f in ((0.3, 0.6), (1.1, 1.0))]; t0, t1 = w("quedaban") - 0.1, w("vendiste") - 0.12
    s = empty("sello", None, (0, 0.38, 0.0)); box((1.02, 0.05, 0.30), (0, 0, 0), mat("rojo", 0.4), s, bevel=0.03); box((0.95, 0.06, 0.235), (0, 0.002, 0), mat("crema", 0.6), s, bevel=0.015); text3d("VENDIDO", 0.19, mat("rojo", 0.5), s, (0, 0.034, 0), 0.01)

    @S.on
    def f(t):
        for i, o in enumerate(X):
            u = max(0.0, t - t0 - 0.12 * (1 - i)); o.location = (-0.9 * u * (1 if i else 1.3), 0.25 * u, z0 + h * (8.4 + (0.3, 1.1)[i]) + 1.3 * u - 3.6 * u * u); o.rotation_euler = (2.2 * u, 5 * u, 0); o.hide_render = u > 1.15
            for c in o.children:
                c.hide_render = u > 1.15
        k = cl((t - t1) / 0.16); grow(s, 0.001 if k <= 0 else 1 + 0.7 * (1 - k)); s.location = (0, 0.40 + 0.5 * (1 - k), 0.02); s.rotation_euler = (0, 0.20, 0)
    S.camera((0, 0, 0.02), 4.0, (14, -10), (14, 11), lens=50); S.tag("$8,400", lambda t: (0, 0, z0 + h * 8.5), w("8") - 0.05, side=0, big=True)


def e4(S, T, P, w):   # a la caja fuerte
    stage(S, "grafito", 1.6); S.floor_ob.location.z = -0.80; g, door = safe(None, 1.15, (0, 0, -0.71)); pile(8.4, g, (0.0, 0.10, 0.10), 0.27, 0.075); t0 = w("banco") - 0.5; S.on(lambda t: door(1 - smooth((t - t0) / 0.95), 5.0 * smooth((t - t0 - 0.9) / 1.0)))
    S.camera((0.05, 0, -0.02), 5.3, (-14, 4), (10, 8), lens=50); S.tag("YA NO PUEDE CAER", lambda t: (0, 0.62, -0.70), w("ya"), side=0, big=True, color="verde", dy=0.14)


def e5(S, T, P, w):   # 100 trabajadores: 14.7 sin empleo
    stage(S, "morado", 1.6); S.floor_ob.location.z = -0.60; import random
    r = random.Random(7); I = r.sample(range(100), 15); R = []; t0 = w("salto") - 0.2
    for k in range(100):
        i, j = k % 10, k // 10; x, y = 0.88 - 0.196 * i, 0.75 - 0.215 * j; g = worker(None, (x, y, -0.60), 0.78, "azul" if k not in I else "rojo", "amarillo" if k not in I else "blanco"); 
        if k in I:
            R.append((g, t0 + 0.09 * I.index(k), r.uniform(-0.5, 0.5)))

    @S.on
    def f(t):
        for g, a, z in R:
            u = cl((t - a) / 0.38); b = 1.50 * u * u - 0.10 * math.sin(math.pi * cl((t - a - 0.38) / 0.25)); g.rotation_euler = (-b if False else b, 0, z)
    S.camera((0, -0.15, -0.36), 6.6, (8, -8), (50, 46), lens=50); S.tag("14.7% SIN EMPLEO", lambda t: (0, 0.85, -0.60), w("14.7") - 0.05, side=0, big=True, color="rojo", dy=0.14); S.tag("ABRIL DE 2020", lambda t: (0, -1.25, -0.2), w("abril"), side=0, color="blanco")


def e6(S, T, P, w):   # la bolsa ya iba subiendo: 18 de agosto, record
    stage(S, "verde", 1.6); S.floor_ob.location.z = -0.85; P, q = tobogan(S, 100.4); at = rail(P, 0.46, "#4f9d69", z0=-0.85); g, put = cart(None, 0.95); t0, t1 = 0.1, w("nuevo") + 0.1; k0 = 0.36
    for k in range(16):
        box((0.085, 0.014, 0.014), (1.10 - 0.147 * k, 0.26, q(100)), mat("blanco", 0.5, emit=0.4), None, bevel=0)
    a = empty("asta", None, (-0.86, -0.30, q(100.4))); cyl(0.014, 0.62, (0, 0, 0.31), steel(), a, "z", 16); fl = mesh("bandera", [(0.012 + 0.36 * i / 10, 0, z) for i in range(11) for z in (0.40, 0.60)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(10)], mat("amarillo", 0.6), a); B = [v.co.copy() for v in fl.data.vertices]

    @S.on
    def f(t):
        put(at, lerp(k0, 0.90, smooth((t - t0) / (t1 - t0)))); u = ramp(t, t1 - 0.25, t1 + 0.35)
        for v, b in zip(fl.data.vertices, B):
            v.co = b + Vector((0, 0.045 * math.sin(9 * b.x + 7 * t) * min(1, b.x * 6), -0.36 * (1 - u)))
        fl.data.update()
    S.camera((0, 0, 0.0), 5.8, (12, -8), (8, 9), lens=50); S.tag("MÁXIMO DE FEBRERO", lambda t: (0.72, 0.26, q(100)), 0.25, t1=w("agosto") - 0.1, side=0, color="blanco"); S.tag("RÉCORD: 18 DE AGOSTO", lambda t: (-0.55, 0.3, -0.45), w("agosto"), side=0, big=True, color="amarillo", dy=0.19)


def e7(S, T, P, w):   # 2022: -18 %, y otra vez arriba (valores mensuales reales, a escala desde cero)
    stage(S, "azul", 1.6); S.floor_ob.location.z = -0.85; H = 1.55 / 15665; q = lambda v: -0.85 + H * v; n = len(V22); P = [(1.10 - 1.95 * k / (n - 1), q(v)) for k, v in enumerate(V22)] + [(-1.14, q(V22[-1]))]; at = rail(P, 0.46, "#4a79b8", z0=-0.85); g, put = cart(None, 0.85); i0, i1, i2 = 4, 16, 28; t1, t2 = w("18") + 0.3, w("recupero") + 0.25
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    K = [x / L[-1] for x in L]
    S.on(lambda t: put(at, lerp(K[i0], K[i1], smooth((t - 0.2) / (t1 - 0.2))) if t < t1 + 0.25 else lerp(K[i1], K[i2] + 0.055, smooth((t - t1 - 0.25) / (t2 - t1 - 0.25)))))
    for i, s in ((i0, "2021"), (i1, "2022"), (i2, "2023")):
        x = P[i][0]; text3d(s, 0.15, mat("blanco", 0.5), None, (x, 0.24, -0.70), 0.012)
    S.camera((0, 0, -0.02), 6.1, (10, -8), (8, 9), lens=50); S.tag("-18% EN 2022", lambda t: (P[i1][0], 0.2, P[i1][1] + 0.36), t1 - 0.2, t1=w("otra") + 0.2, side=0, big=True, color="rojo"); S.tag("SE RECUPERA", lambda t: (P[i2][0] - 0.14, 0.2, P[i2][1] + 0.36), w("recupero"), side=0, big=True, color="verde")


def torres(S, quieto=True):
    z0 = -0.72; h = 0.062; cyl(1.02, 0.08, (0, 0, z0 - 0.04), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.012); return z0, h


def e8(S, T, P, w):   # 23 monedas
    stage(S, "verde", 1.5); S.floor_ob.location.z = -0.80; z0, h = torres(S); L = pile(23.04, None, (0, 0, z0), 0.30, h); t0 = w("cerro") - 0.4; S.on(lambda t: cae(L, t, t0, 0.075, 2.2, 0.32)); S.camera((0, 0, 0.20), 5.5, (14, -8), (8, 7), lens=50)
    S.tag("AÑO 2025", lambda t: (0, 0.9, z0), w("2025"), side=0, color="blanco", dy=0.14); S.tag("$23,000", lambda t: (0.0, 0, z0 + h * 23.2), w("23"), side=0, big=True, color="verde")


def e9(S, T, P, w):   # 9.9 junto a 23
    stage(S, "vino", 1.5); S.floor_ob.location.z = -0.80; z0, h = torres(S); pile(23.04, None, (0.44, 0, z0), 0.30, h); L = pile(9.9, None, (-0.44, 0.05, z0), 0.30, h); t0 = w("banco") - 0.35; S.on(lambda t: cae(L, t, t0, 0.06, 1.8, 0.28)); S.camera((0, 0, 0.10), 5.0, (8, -4), (8, 7), lens=50)
    S.tag("AGUANTÓ: $23,000", lambda t: (0.44, 0, z0 + h * 23.2), 0.15, side=0, color="verde"); S.tag("VENDIÓ: $9,900", lambda t: (-0.44, 0.05, z0 + h * 10), w("9") - 0.05, side=0, big=True, color="rojo")


def e10(S, T, P, w):   # seis hojas de calendario y sigue debajo de 10
    stage(S, "tierra", 1.3); S.floor_ob.location.z = -0.62; z0 = -0.54; h = 0.085; cyl(0.92, 0.08, (0, 0, z0 - 0.04), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.012); pile(9.9, None, (-0.36, 0.10, z0), 0.28, h); q = z0 + h * 10
    for x in (-0.72, 0.0):
        cyl(0.016, h * 10 + 0.16, (x, 0.10, z0 + (h * 10 + 0.16) / 2), steel(), None, "z", 16)
    box((0.80, 0.03, 0.012), (-0.36, 0.41, q + 0.006), mat("rojo", 0.4, emit=0.8), None, bevel=0); box((0.03, 0.34, 0.012), (-0.72, 0.25, q + 0.006), mat("rojo", 0.4, emit=0.8), None, bevel=0); box((0.03, 0.34, 0.012), (0.0, 0.25, q + 0.006), mat("rojo", 0.4, emit=0.8), None, bevel=0); C = []
    for i, y in enumerate(range(2020, 2027)):
        if y > 2025:
            break
        e = empty("hoja", None, (0.44, -0.10 - 0.03 * i, z0 + 0.88)); g, _, _ = calendar(e, "AÑO", y, "rojo", (0, 0, -0.48), 0.86); C.append(e)

    @S.on
    def f(t):
        for i, e in enumerate(C):
            u = 0 if i == 5 else ramp(t, 0.15 + 0.24 * i, 0.15 + 0.24 * i + 0.34); e.rotation_euler = (2.6 * u, 0, 0); hid = u >= 0.999
            for o in e.children_recursive:
                o.hide_render = hid
    S.camera((0, 0, 0.02), 4.3, (12, -8), (10, 8), lens=50); S.tag("LO QUE TENÍAS: $10,000", lambda t: (-0.20, 0.42, q), w("ni"), side=0, big=True, color="rojo"); S.tag("$9,900", lambda t: (-0.36, 0.38, z0 + 0.10), w("recupero"), side=0, color="blanco", dy=0.13)


def e11(S, T, P, w):   # acertar dos veces: salir y volver
    stage(S, "petroleo", 1.5); S.floor_ob.location.z = -0.95; A = [target(None, 0.46, (0, 0, z)) for z in (0.52, -0.52)]
    for x in (-0.30, 0.30):
        box((0.07, 0.07, 2.05), (x, -0.10, 0.05), mat("madera", 0.5), None, bevel=0.01)
    D = [dart(None, 1.15, c) for c in ("azul", "naranja")]; E = [(Vector((0.02, 0.05, 0.53)), w("salir") - 0.05), (Vector((-0.60, 0.05, -0.18)), w("volver") - 0.05)]

    @S.on
    def f(t):
        for i, (d, (p, t0)) in enumerate(zip(D, E)):
            u = cl((t - t0 + 0.32) / 0.32); v = max(0, t - t0)
            if i == 0:
                d.location = p + Vector((0.25, 2.6, 0.25)) * (1 - u); d.rotation_euler = (0.05 * math.sin(40 * v) * math.exp(-9 * v), 0, 0)
            else:                                   # falla: pasa de largo junto a la diana
                s = (t - t0 + 0.32) / 0.32; d.location = p + Vector((0.18, 2.6, 0.22)) * (1 - s); d.location.y = max(-3.2, d.location.y)
            hid = t < t0 - 0.32
            for o in d.children_recursive:
                o.hide_render = hid
    S.camera((0, 0, 0.22), 5.8, (16, 6), (5, 6), lens=50); S.tag("1. CUÁNDO SALIR", lambda t: (0, 0.1, 1.06), w("salir"), side=0, big=True, color="azul", dy=0.02); S.tag("2. CUÁNDO VOLVER", lambda t: (0, 0.1, -0.92), w("volver"), side=0, big=True, dy=0.14)


def fin(S, T, P, w):
    stage(S, "vino", 1.5); S.floor_ob.location.z = -0.62; p = empty("p"); cyl(1.02, 0.08, (0, 0, -0.58), mat("#20242d", 0.35, 0.3), p, "z", 80, 0.012); a, pa = button(p, "VENDER", "rojo", (0.47, 0.12, -0.54), 0.74); b, pb = button(p, "AGUANTAR", "verde", (-0.47, 0.12, -0.54), 0.74)
    for o in (a, b):
        o.rotation_euler = (0, 0, 0)
    S.on(lambda t: (setattr(p, "rotation_euler", (0, 0, math.radians(-14 + 28 * t / T))), pa(0.5 + 0.5 * math.sin(t * 2.4)), pb(0.5 - 0.5 * math.sin(t * 2.4)))); S.camera((0, 0, -0.30), 5.2, (0, 0), (20, 20), lens=50)
