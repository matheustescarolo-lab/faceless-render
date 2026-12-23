"""seed14: regla del 72. Conteos y tiempos exactos segun la regla: 3 % = 24 años, 6 % = 12, 12 % = 6; en 24 años 1 y 4 duplicaciones."""
from scenes import *  # noqa: F403
from parts import *  # noqa: F403


def meta(S, z0, tasa, c, fin, t0, t1, T):
    """pista de '$1' a '$2' con contador de años; devuelve k(t) lineal y el contador."""
    box((2.30, 0.70, 0.10), (0, 0, z0 - 0.05), mat(c, 0.6), None, bevel=0.02); [cyl(0.02, 0.70, (x, -0.24, z0 + 0.35), steel(), None, "z", 16) for x in (0.95, -0.95)]
    for x, s, q in ((0.95, "$1", "crema"), (-0.95, "$2", "amarillo")):
        box((0.36, 0.04, 0.24), (x, -0.22, z0 + 0.80), mat(q, 0.5), None, bevel=0.02); text3d(s, 0.17, mat("#20242d", 0.5), None, (x, -0.195, z0 + 0.80), 0.01)
    d = drums(None, 2, 0.15, 0.21, 0.23, (0, 0.10, z0 - 0.42)); return (lambda t: cl((t - t0) / (t1 - t0))), (lambda t: d(fin * cl((t - t0) / (t1 - t0))))


def e0(S, T, P, w):   # la calculadora: 72 ÷ tasa
    stage(S, "azul", 1.3); S.floor_ob.location.z = -0.675; g, K, sc = calculator(None, (0, 0, 0), 1.10); g.rotation_euler = (0.10, 0, 0); s = sc(["0", "7", "72", "72 ÷", "72 ÷ tasa", "= AÑOS"]); a, b, c = w("72"), w("entre"), w("tasa"); ev = [(a - 0.05, "7", 1), (a + 0.25, "2", 2), (b + 0.05, "÷", 3), (c, None, 4), (w("anos"), "=", 5)]

    @S.on
    def f(t):
        i = 0
        for t0, k, n in ev:
            if t >= t0:
                i = n
            if k:
                K[k].location.y = 0.07 - 0.035 * math.exp(-((t - t0) / 0.09) ** 2)
        s(i)
    S.camera((0, 0, 0.02), 4.1, (18, -10), (8, 6), lens=50); S.tag("SE DUPLICA", lambda t: (0, 0.2, -0.70), w("duplica"), side=0, big=True, dy=0.13)


def e1(S, T, P, w):   # tres bloques: 72 ÷ % = años
    stage(S, "morado", 1.4); S.floor_ob.location.z = -0.95; cyl(0.95, 0.08, (0, 0, -0.91), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.012); B = []
    for i, (s, c, z, x) in enumerate((("= AÑOS", "verde", -0.62, 0.0), ("÷ TASA", "azul", -0.10, 0.02), ("72", "naranja", 0.42, -0.02))):
        e = empty("bloque", None, (x, 0, z)); box((1.15 if i < 2 else 0.62, 0.50, 0.50), (0, 0, 0), mat(c, 0.35, coat=0.5), e, bevel=0.05); text3d(s, 0.24 if i < 2 else 0.33, mat("blanco", 0.4), e, (0, 0.255, 0), 0.02); B.append((e, z, 0.15 + 0.42 * i))

    @S.on
    def f(t):
        for e, z, t0 in B:
            u = cl((t - t0) / 0.32); v = max(0, t - t0 - 0.32); e.location.z = z + 2.2 * (1 - u * u) + 0.05 * abs(math.sin(14 * v)) * math.exp(-9 * v); e.rotation_euler = (0, 0, 0.25 * (1 - u))
    S.camera((0, 0, -0.04), 4.8, (16, -10), (10, 8), lens=50); S.tag("DE MEMORIA", lambda t: (0, 0.9, -0.90), w("memoria") - 0.1, side=0, big=True, dy=0.13)


def e2(S, T, P, w):   # 3 %: el caracol, 24 años
    stage(S, "verde", 1.5); S.floor_ob.location.z = -0.98; z0 = -0.18; k, cu = meta(S, z0, 3, "#5a9a55", 24, 0.25, w("anos") + 0.2, T); s = snail(None, 0.85); c = coin(0.12, 0.03, s, (0.05, 0.0, 0.66)); c.rotation_euler = (-math.pi / 2, 0, 0)

    @S.on
    def f(t):
        q = 1.0 + 0.05 * math.sin(t * 7); s.location = (lerp(0.66, -0.52, k(t)), 0.05, z0); s.scale = (0.85 * q, 0.85, 0.85 / q); cu(t)
    S.camera((0, 0, 0.0), 6.2, (12, -8), (10, 8), lens=50); S.tag("3% AL AÑO", lambda t: (0.0, 0.1, z0 + 0.95), w("3"), side=0, color="blanco"); S.tag("24 AÑOS", lambda t: (0, 0.35, z0 - 0.62), w("24"), side=0, big=True, dy=0.14)


def e3(S, T, P, w):   # 6 %: la camioneta, 12 años
    stage(S, "azul", 1.5); S.floor_ob.location.z = -0.98; z0 = -0.18; k, cu = meta(S, z0, 6, "asfalto", 12, 0.10, w("anos") + 0.05, T); g, ru = jeep(None, (0, 0.05, z0), 0.52, "rojo"); [box((0.20, 0.03, 0.004), (0.9 - 0.36 * i, 0.27, z0 + 0.002), mat("blanco", 0.6), None, bevel=0) for i in range(6)]

    @S.on
    def f(t):
        x = lerp(0.55, -0.50, k(t)); g.location.x = x; ru(x); cu(t)
    S.camera((0, 0, 0.0), 6.2, (12, -8), (10, 8), lens=50); S.tag("6% AL AÑO", lambda t: (0.0, 0.1, z0 + 0.95), w("6"), side=0, color="blanco"); S.tag("12 AÑOS", lambda t: (0, 0.35, z0 - 0.62), w("12"), side=0, big=True, dy=0.14)


def e4(S, T, P, w):   # 12 %: el cohete, 6 años
    stage(S, "morado", 1.6); S.floor_ob.location.z = -1.15; d = drums(None, 2, 0.15, 0.21, 0.23, (0, 0.62, -0.90)); r, ll = rocket(None, 0.80); t0, t1 = 0.35, w("anos") + 0.05; box((0.95, 0.62, 0.10), (0, 0, -0.98), mat("#3a414e", 0.6), None, bevel=0.02); a = empty("aro", None, (0, 0, 1.18)); lathe([(0.40, -0.03), (0.46, 0), (0.40, 0.03), (0.37, 0)], mat("amarillo", 0.35, emit=0.6), a, 64, rot=(math.pi / 2, 0, 0)); [box((0.05, 0.02, 0.014), (0.62, 0, -0.70 + 0.36 * i), mat("blanco", 0.5, emit=0.3), None, bevel=0) for i in range(7)]; hu = [ball(0.10, (0, 0, 0), mat("#e3e6ec", 0.95), None, low=True) for _ in range(14)]

    @S.on
    def f(t):
        q = cl((t - t0) / (t1 - t0)); z = -0.88 + 1.55 * q ** 1.6; r.location = (0, 0, z); ll.scale = (1, 1, 1 + 0.18 * math.sin(t * 55)); ll.hide_render = False
        for o in ll.children:
            o.hide_render = t < t0 - 0.1
        d(6 * q)
        for i, o in enumerate(hu):
            u = cl((t - t0 + 0.05 - 0.02 * i) / 0.9); an = TAU * i / 14; o.location = (0.75 * u ** 0.6 * math.cos(an), 0.45 * u ** 0.6 * math.sin(an) - 0.1, -0.88 + 0.10 * u); grow(o, 1.3 * math.sin(math.pi * u) if 0 < u < 1 else 0.001)
    S.camera((0, 0, 0.05), 6.4, (12, -8), (6, 6), lens=50); S.tag("12% AL AÑO", lambda t: (0.42, 0, 1.18), w("12"), t1=w("anos") - 0.05, side=0, color="blanco", dy=0.10); S.tag("6 AÑOS", lambda t: (0, 0.85, -1.05), w("6"), side=0, big=True, color="verde", dy=0.13)


def filas(S, n, x0, z0, h, r, dx):
    """columnas 1, 2, 4... conteo exacto."""
    return [[(o, p, f) for o, p, f in pile(2 ** i, None, (x0 - dx * i, 0, z0), r, h)] for i in range(n)]


def e5(S, T, P, w):   # 3 %: una duplicacion en 24 años
    stage(S, "tierra", 1.4); S.floor_ob.location.z = -0.62; cyl(0.95, 0.08, (0, 0, -0.58), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.012); A = coin(0.32, 0.16, None, (0, 0, -0.46)); B = coin(0.32, 0.16, None, (0, 0, -0.30)); g, po = hourglass(None, (0.0, -0.55, 0.28), 0.92); t0, t1 = 0.2, w("una") + 0.1; b = B.location.copy()

    @S.on
    def f(t):
        po((t - t0) / (t1 - t0)); u = cl((t - t1 + 0.32) / 0.32); B.location.z = b.z + 1.9 * (1 - u * u); [setattr(o, "hide_render", u <= 0) for o in B.children]
    S.camera((0, 0, 0.02), 5.0, (16, -10), (12, 10), lens=50); S.tag("AL 3%", lambda t: (0, 0.35, -0.50), w("3"), side=0, color="blanco", dy=0.13, t1=w("una") - 0.1); S.tag("SE DUPLICA 1 VEZ", lambda t: (0, 0.35, -0.50), w("una"), side=0, big=True, dy=0.13)


def e6(S, T, P, w):   # 12 %: 1, 2, 4, 8, 16
    stage(S, "verde", 1.6); S.floor_ob.location.z = -0.80; h, r = 0.085, 0.185; z0 = -0.70; box((2.25, 0.62, 0.10), (0, 0, -0.75), mat("#20242d", 0.35, 0.3), None, bevel=0.02); F = filas(S, 5, 0.86, z0, h, r, 0.43); t0, t1 = 0.10, w("sobre") + 0.2
    for i, s in enumerate(("0", "6", "12", "18", "24")):
        text3d(s, 0.10, mat("blanco", 0.5), None, (0.86 - 0.43 * i, 0.315, -0.75), 0.01)

    @S.on
    def f(t):
        for i, L in enumerate(F):
            a = t0 + (t1 - t0) * i / 4
            for k, (o, p, _) in enumerate(L):
                u = cl((t - a - 0.022 * k) / 0.28); o.location = (p.x, p.y, p.z + 1.6 * (1 - u * u)); [setattr(c, "hide_render", u <= 0) for c in o.children]
    S.camera((0, 0, -0.02), 6.1, (12, -8), (9, 9), lens=50); S.tag("AL 12%: x16", lambda t: (-0.86, 0, z0 + 16 * h + 0.02), t1 + 0.25, side=0, big=True, color="verde"); S.tag("AÑOS", lambda t: (0, 0.35, -0.80), 0.5, side=0, color="blanco", dy=0.13)


def e7(S, T, P, w):   # el arbol grande
    stage(S, "azul", 1.5); S.floor_ob.location.z = -0.72; g = money_tree(None, (0, 0, -0.34), 1.45, 2, 34); t0, t1 = w("1985"), w("casi"); S.on(lambda t: (grow(g, 1.45 * lerp(0.22, 1.0, smooth((t - t0) / (t1 - t0)))), setattr(g, "location", (0, 0, -0.72 + 0.22 * g.scale[0])), setattr(g, "rotation_euler", (0.0, 0.012 * math.sin(1.6 * t), 0.35 * t / T))))
    S.camera((0, 0, 0.06), 5.2, (14, -10), (8, 7), lens=50); S.tag("1985 A 2025", lambda t: (0, 0.4, -0.72), w("1985"), t1=w("casi") - 0.1, side=0, color="blanco", dy=0.13); S.tag("CASI 12% AL AÑO", lambda t: (0, 0.4, -0.72), w("casi"), side=0, big=True, color="verde", dy=0.13)


def e8(S, T, P, w):   # la planta chica junto al arbol
    stage(S, "grafito", 1.5); S.floor_ob.location.z = -0.72; money_tree(None, (0.48, -0.35, -0.41), 1.40, 2, 34); g = money_tree(None, (-0.62, 0.25, -0.62), 0.45, 5, 5); t0 = 0.1; S.on(lambda t: grow(g, 0.45 * lerp(0.75, 1.0, smooth(t / 2.6)))); S.on(lambda t: setattr(g, "location", (-0.62, 0.25, -0.72 + 0.22 * g.scale[0])))
    S.camera((0, 0, 0.02), 5.6, (10, -8), (8, 7), lens=50); S.tag("TESORO A 3 MESES: 3%", lambda t: (-0.62, 0.45, -0.72), w("cerca"), side=0, big=True, dy=0.13)


def e9(S, T, P, w):   # la canasta pierde la mitad
    stage(S, "vino", 1.5); S.floor_ob.location.z = -0.70; b = basket(None, (0, 0, -0.70), 1.20); L = groceries(None); X = [(0.40, 0.08), (0.15, 0.12), (-0.10, 0.10), (-0.38, 0.10), (0.30, -0.18), (0.02, -0.18), (-0.24, -0.18), (-0.46, -0.16)]; t0, t1 = w("mitad") - 0.35, w("12") + 0.3; out = [1, 4, 6, 3]
    for e, (x, y) in zip(L, X):
        e.location = (x, y, -0.45); e.scale = (1.30,) * 3
    box((1.05, 0.62, 0.20), (0, 0, -0.56), mat("#e9e3d6", 0.9), None, bevel=0.02); d = drums(None, 2, 0.13, 0.19, 0.21, (0, 0.72, -0.55))

    @S.on
    def f(t):
        for j, i in enumerate(out):
            u = max(0.0, (t - t0 - 0.18 * j) / 0.6); s = 1 if X[i][0] > 0 else -1; L[i].location = (X[i][0] + 1.6 * s * u * u, X[i][1], -0.45 + 1.7 * u - 0.6 * u * u); L[i].rotation_euler = (0, 2.0 * s * u, 0); [setattr(c, "hide_render", u > 1.3) for c in L[i].children]
        d(12 * smooth((t - 1.6) / (t1 - 1.6)))
    S.camera((0, 0, -0.10), 5.7, (14, -10), (16, 13), lens=50); S.tag("INFLACIÓN: 6%", lambda t: (0, 0, 0.52), w("inflacion"), t1=t0 - 0.05, side=0, color="blanco"); S.tag("LA MITAD EN 12 AÑOS", lambda t: (0, 0.95, -0.70), w("mitad"), side=0, big=True, color="rojo", dy=0.13)


def e10(S, T, P, w):   # la deuda: bola que duplica su volumen
    stage(S, "grafito", 1.5); S.floor_ob.location.z = -0.80; c = credit_card(None, (0.20, -0.10, 0.52), 0.92); c.rotation_euler = (0.0, 0.10, 0.10); r = 0.34; q = 2 ** (1 / 3); b = empty("bola"); ball(r, (0, 0, 0), mat("#2a2e37", 0.35, 0.7), b, n=4); cyl(0.07, 0.10, (0, 0, r), steel("hierro"), b, "z", 24, 0.01); te = [text3d(s, 0.17, mat("blanco", 0.5), b, (0, r + 0.004, -0.02), 0.012) for s in ("x1", "x2")]; l = Links(9, 0.055, "acero"); t0, t1 = w("duplica") - 0.2, w("anos")

    @S.on
    def f(t):
        k = lerp(1.0, q, smooth((t - t0) / (t1 - t0))); b.scale = (k,) * 3; b.location = (-0.32, 0.25, -0.80 + r * k); te[0].hide_render, te[1].hide_render = t >= t1 - 0.15, t < t1 - 0.15; c.rotation_euler = (0, 0.10 + 0.06 * smooth((t - t0) / (t1 - t0)), 0.10); l.pose((-0.14, 0.0, 0.10), (-0.32, 0.25, -0.80 + 2 * r * k + 0.04), 0.62)
    S.camera((0, 0, 0.12), 6.3, (12, -8), (9, 8), lens=50); S.tag("36% AL AÑO", lambda t: (0.30, 0, 1.06), w("36") - 0.05, side=0, color="blanco"); S.tag("DEUDA x2 EN 2 AÑOS", lambda t: (-0.10, 0.6, -0.80), w("unos"), side=0, big=True, color="rojo", dy=0.13)


def e11(S, T, P, w):   # tiempo y cuenta
    stage(S, "petroleo", 1.4); S.floor_ob.location.z = -0.72; cyl(1.0, 0.08, (0, 0, -0.68), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.012); g, K, sc = calculator(None, (0.46, 0, -0.05), 0.95); g.rotation_euler = (0, 0, 0.18); sc(["72 ÷ tasa"])(0); h, po = hourglass(None, (-0.50, 0, -0.08), 0.90); S.on(lambda t: po(0.05 + 0.85 * t / T))
    S.camera((0, 0, -0.04), 5.5, (12, -10), (10, 9), lens=50); S.tag("LA MISMA CUENTA", lambda t: (0, 0.9, -0.70), w("cuenta"), side=0, big=True, dy=0.13)


def fin(S, T, P, w):
    stage(S, "azul", 1.4); S.floor_ob.location.z = -0.72; p = empty("p"); cyl(0.95, 0.08, (0, 0, -0.68), mat("#20242d", 0.35, 0.3), p, "z", 80, 0.012); g, K, sc = calculator(p, (0.10, 0, 0.03), 1.08); sc(["72 ÷ ?"])(0); pile(4, p, (-0.62, 0.30, -0.64), 0.20, 0.06); pile(2, p, (0.68, 0.38, -0.64), 0.20, 0.06); S.on(lambda t: setattr(p, "rotation_euler", (0, 0, math.radians(-18 + 36 * t / T)))); S.camera((0, 0, -0.02), 4.7, (0, 0), (9, 9), lens=50)
