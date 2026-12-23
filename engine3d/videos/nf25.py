"""nf25: efecto latigo. Las olas de pedidos son una SIMULACION real: cada eslabon pide con promedio movil de 2 semanas y 2 de entrega,
O(t) = (1 + L/p) D(t) - (L/p) D(t-p)  (Chen, Drezner, Ryan y Simchi-Levi, 2000)."""
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
from world import ribbon

COL = ["#3fa7a0", "#e8a33a", "#d9576b", "#5a7fd6", "#8c62c9"]


def cadena_pedidos(n=14, p=2, L=2):
    import random
    r = random.Random(11); d = [100 + r.uniform(-5, 5) for _ in range(n + 5 * p)]; R = [d]
    for _ in range(3):
        q = R[-1]; R.append([max(0.0, (1 + L / p) * q[t] - (L / p) * q[max(0, t - p)]) for t in range(len(q))])
    return [x[-n:] for x in R]


def e0(S, T, P, w):   # el anaquel se vacia
    stage(S, "azul", 1.6); S.floor_ob.location.z = -1.0; g, Z = shelf(None, 1.85, 1.95, 3, (0, 0, -1.0)); K = []; o = [7, 2, 11, 5, 0, 9, 3, 10, 6, 1, 8, 4]
    for i in range(12):
        a = empty("p", None, (0.66 - 0.44 * (i % 4), 0.02, -1.0 + Z[i // 4])); pack(a, (0, 0, 0), 0.93, COL[i % 5], "PAÑALES" if i % 2 else "PAPEL"); K.append((a, a.location.copy(), 0.35 + 0.23 * o.index(i)))

    @S.on
    def f(t):
        for a, p, t0 in K:
            u = max(0.0, (t - t0) / 0.55); s = -1 if p.x < 0 else 1; k = smooth(cl(u / 0.35)); v = max(0.0, u - 0.3); a.location = (p.x + s * 3.2 * v * v, p.y + 0.55 * k, p.z + 0.10 * math.sin(math.pi * cl(u)) ); h = u > 1.4
            for c in a.children_recursive:
                c.hide_render = h
    S.camera((0, 0, 0.0), 5.6, (16, -10), (6, 8), lens=50); S.tag("ESCASEZ", lambda t: (0, 0.3, -1.0 + Z[1] + 0.32), w("escasez"), side=0, big=True, color="rojo", dy=0.08)


def e1(S, T, P, w):   # la lupa sobre los pañales
    stage(S, "petroleo", 1.4); S.floor_ob.location.z = -0.62; cyl(0.98, 0.10, (0, 0, -0.57), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.015); pack(None, (0.0, 0.10, -0.52), 1.75, COL[0]); pack(None, (0.56, -0.42, -0.52), 1.15, COL[1], rz=0.25); pack(None, (-0.58, -0.40, -0.52), 1.15, COL[2], rz=-0.2); l = magnifier(None, 0.27); S.on(lambda t: setattr(l, "location", (lerp(0.42, -0.10, smooth((t - 0.2) / 2.8)), 0.72, -0.02 + 0.10 * math.sin(t * 1.4))))
    S.camera((0, 0, -0.02), 4.7, (14, -8), (10, 8), lens=50); S.tag("PROCTER & GAMBLE", lambda t: (0, 0.1, 0.32), w("procter"), t1=w("panales") - 0.1, side=0, color="blanco"); S.tag("ALGO NO CUADRABA", lambda t: (0, 0.9, -0.55), w("extrano"), side=0, big=True, dy=0.14)


def e2(S, T, P, w):   # ritmo constante en la tienda
    stage(S, "verde", 1.5); S.floor_ob.location.z = -0.85; box((5.2, 0.56, 0.10), (0, 0, -0.20), mat("#23272f", 0.8), None, bevel=0.045); [box((5.2, 0.035, 0.16), (0, y, -0.21), steel(), None, bevel=0.01) for y in (-0.31, 0.31)]; [box((0.07, 0.07, 0.62), (x, y, -0.54), steel("hierro"), None, bevel=0.01) for x in (-0.95, 0.0, 0.95) for y in (-0.27, 0.27)]
    ro = [cyl(0.055, 0.02, (x, 0.335, -0.21), mat("laton", 0.3, 0.8), empty("r", None), "y", 6) for x in (-0.9, -0.6, -0.3, 0, 0.3, 0.6, 0.9)]; D = 0.62; K = [pack(None, (0, 0, -0.15), 1.05, COL[0]) for _ in range(8)]; v = 0.62
    li = [box((0.10, 0.012, 0.012), (0, 0.0, -0.148), mat("#5a606c", 0.7), None, bevel=0) for _ in range(0)]

    @S.on
    def f(t):
        for k, o in enumerate(K):
            o.location.x = 2.4 - ((k * D + v * t) % (8 * D))
        for r in ro:
            x, y, z = r.location; r.rotation_euler = (0, v * t / 0.055, 0)
    S.camera((0, 0, -0.10), 4.7, (12, -8), (12, 10), lens=50); S.tag("CASI SIEMPRE IGUAL", lambda t: (0, 0.3, -0.30), w("casi"), side=0, big=True, color="verde", dy=0.18)


def e3(S, T, P, w):   # la ola crece al subir por la cadena (simulacion)
    stage(S, "morado", 1.7); S.floor_ob.location.z = -0.70; R = cadena_pedidos(); n = len(R[0]); C = ["verde", "azul", "naranja", "rojo"]; B = []; ts = [0.1, w("distribuidores") - 0.3, w("proveedores") - 0.35, w("oscilaban") - 0.35]; X = lambda i: 0.93 - 1.86 * i / (n - 1); Y = lambda j: 0.72 - 0.50 * j
    for j, row in enumerate(R):
        for i, v in enumerate(row):
            q = empty("b", None, (X(i), Y(j), -0.70)); box((0.105, 0.20, 1.0), (0, 0, 0.5), mat(C[j], 0.4, coat=0.3), q, bevel=0.008); B.append((q, 0.0042 * v, ts[j] + 0.045 * i))

    @S.on
    def f(t):
        for q, h, t0 in B:
            q.scale = (1, 1, max(0.001, h * pop(t, t0, 0.4)))
    S.camera((0, -0.1, -0.22), 6.7, (16, 2), (28, 24), lens=50)
    for j, s in enumerate(("TIENDA", "DISTRIBUIDOR", "FÁBRICA", "PROVEEDOR")):
        S.tag(s, (lambda j: lambda t: (X(0) if j % 2 == 0 else X(n - 1), Y(j), -0.70 + 0.0042 * R[j][0 if j % 2 == 0 else n - 1]))(j), ts[j] + 0.1, t1=99 if j in (0, 3) else ts[min(3, j + 1)] + 0.5, side=0, color=("verde", "azul", "naranja", "rojo")[j], dy=0.0 if j else 0.30)


def e4(S, T, P, w):   # la simulacion del MIT
    stage(S, "tierra", 1.9); S.floor_ob.location.z = -0.95; g, f0 = mainframe(at=(0, -0.45, -0.95)); S.on(f0); b = empty("papel", None, (0, 0.85, -0.62), (0.45, 0, 0)); box((1.75, 0.02, 0.62), (0, 0, 0), mat("#fbf8ef", 0.9), b, bevel=0.004)
    for k in range(9):
        for z in (-0.285, 0.285):
            cyl(0.012, 0.024, (0.80 - 0.2 * k, 0, z), mat("#8a8578", 0.9), b, "y", 12)
    box((1.6, 0.004, 0.004), (0, 0.012, 0), mat("#9db4c9", 0.8), b, bevel=0); n = 160; W_ = [(0.80 - 1.6 * k / n, 0.018, (0.012 + 0.235 * (k / n) ** 1.7) * math.sin(k / n * TAU * 5.5)) for k in range(n + 1)]; r = ribbon(W_, 0.009, mat("rojo", 0.5, emit=0.3), b); t0 = w("simulado") - 0.3; S.on(lambda t: r(cl((t - t0) / 2.2)))
    S.camera((0, 0, -0.10), 6.4, (12, -8), (10, 12), lens=50); S.tag("JAY FORRESTER, MIT", lambda t: (0, -0.1, 0.85), w("jay") + 0.3, side=0, color="blanco"); S.tag("AÑO 1958", lambda t: (0, 0.95, -0.95), w("1958"), side=0, big=True, dy=0.13)


def e5(S, T, P, w):   # latigo: onda que viaja y crece hacia la punta
    stage(S, "vino", 1.6); S.floor_ob.location.z = -1.0; m = mat("#5a3420", 0.5, coat=0.4); N = 90; o = tube([(0, 0, 0)] * (N + 1), 0.030, m, None, smooth_path=False, n=4); sp = o.data.splines[0]; pv = empty("muneca", None, (0.86, 0, -0.10))
    for k in range(N + 1):
        sp.points[k].radius = 1.0 - 0.86 * k / N
    cyl(0.045, 0.42, (0.10, 0, 0), mat("negro", 0.5), pv, "x", 24, 0.012); [cyl(0.050, 0.02, (x, 0, 0), mat("laton", 0.3, 0.8), pv, "x", 24) for x in (-0.11, 0.30)]; sk = mat("piel", 0.55); ball(0.125, (0.10, -0.05, 0), sk, pv, (0.95, 0.75, 1.0))
    for k in range(4):
        tube([(0.02 + 0.055 * k, -0.06, 0.085), (0.02 + 0.055 * k, 0.05, 0.075), (0.02 + 0.055 * k, 0.085, 0.0), (0.02 + 0.055 * k, 0.05, -0.06)], 0.033, sk, pv)
    tube([(0.14, -0.10, -0.05), (0.30, -0.18, -0.30)], 0.075, sk, pv, smooth_path=False); tube([(0.29, -0.175, -0.28), (1.9, -0.55, -0.95)], 0.125, mat("#24406e", 0.8), pv, smooth_path=False); st = empty("chispa"); [box((0.035, 0.02, 0.42), (0, 0, 0), mat("amarillo", 0.3, emit=5.0), st, rot=(0, math.pi * k / 4, 0), bevel=0) for k in range(4)]; tc = w("chasquido") + 0.1; om = 5.2

    @S.on
    def f(t):
        a = 0.20 * math.sin(om * (t - tc) + 1.2); pv.rotation_euler = (0, a, 0); d = Vector((math.cos(a), 0, -math.sin(a))); base = Vector(pv.location) - d * 0.11; p = None
        for k in range(N + 1):
            s = k / N; q = smooth(s / 0.25); z = (0.62 * s ** 1.5) * math.sin(om * (t - tc) + 1.2 - 7.0 * s + 5.8 * 1); x = base.x - 1.78 * s * (1 - 0.10 * s); b = base - d * (1.78 * s); p = Vector((lerp(b.x, x, q), 0, lerp(b.z, base.z + z, q))); sp.points[k].co = (*p, 1)
        st.location = p; u = (t - tc) % (TAU / om); grow(st, max(0.0, 1 - u / 0.28) * (1 if t > tc - 0.02 else 0)); st.rotation_euler = (0, 0.6 * t, 0)
    S.camera((0, 0, 0.0), 5.9, (8, -8), (5, 5), lens=50); S.tag("GIRO LEVE", pv, w("leve"), t1=w("chasquido") - 0.1, side=0, color="blanco", dy=0.0); S.tag("CHASQUIDO GIGANTE", lambda t: (-0.55, 0, -0.62), w("chasquido"), side=0, big=True, dy=0.16)


def e6(S, T, P, w):   # cuatro engranes que se arrastran de verdad
    stage(S, "grafito", 1.6); S.floor_ob.location.z = -1.52; mod = 0.056; N = (20, 14, 20, 14); C = ("azul", "naranja", "verde", "rojo"); c = [(0.35, 0.95)]
    for i, a in enumerate((222, -42, 222)):
        d = mod * (N[i] + N[i + 1]) / 2; c.append((c[-1][0] + d * math.cos(math.radians(a)), c[-1][1] + d * math.sin(math.radians(a))))
    G = []
    for i, (x, z) in enumerate(c):
        x -= 0; g = gear(N[i], mod, 0.13, mat(C[i], 0.35, 0.35), None, (x, 0, z), 0); e = empty("num", None, (x, 0.10, z)); cyl(mod * N[i] * 0.27, 0.05, (0, 0, 0), mat("crema", 0.6), e, "y", 40, 0.008); text3d(i + 1, mod * N[i] * 0.36, mat("#20242d", 0.5), e, (0, 0.027, 0), 0.01); G.append(g)
    real = [math.atan2(c[i + 1][1] - c[i][1], c[i + 1][0] - c[i][0]) for i in range(3)]

    @S.on
    def f(t):
        a = 0.9 * t
        for i, g in enumerate(G):
            g.rotation_euler = (0, -a, 0)
            if i < 3:
                a = real[i] + math.pi + math.pi / N[i + 1] - N[i] / N[i + 1] * (a - real[i])
    S.camera((0, 0, -0.02), 6.0, (16, -10), (5, 7), lens=50); S.tag("HAU LEE, 1997", lambda t: (-0.45, 0.1, 1.02), w("1997"), side=0, color="blanco"); S.tag("4 MECANISMOS", lambda t: (0.25, 0.1, c[3][1] - 0.36), w("4"), side=0, big=True, dy=0.15)


def e7(S, T, P, w):   # cada eslabon guarda de mas
    stage(S, "azul", 1.6); S.floor_ob.location.z = -0.85; H = (3, 4, 6, 9); t0 = w("inventario") - 0.5; F = []; X = (0.81, 0.27, -0.27, -0.81); C = ("verde", "azul", "naranja", "rojo")
    for i, x in enumerate(X):
        box((0.48, 0.60, 0.07), (x, 0, -0.815), mat(C[i], 0.45), None, bevel=0.015)
        for k in range(H[i]):
            g = carton(None, (x + 0.012 * math.sin(k * 5 + i), 0.0, -0.78 + 0.185 * k), 0.185 * 1.0, rz=0.10 * math.sin(k * 3 + i), c="#c99a62" if k < 2 else "#d9714a"); g.scale = (1.7, 1.7, 1.0)
            if k >= 2:
                F.append((g, g.location.z, t0 + 0.14 * i + 0.13 * (k - 2)))

    @S.on
    def f(t):
        for g, z, a in F:
            u = cl((t - a) / 0.28); g.location.z = z + 2.2 * (1 - u * u); h = u <= 0
            for c in g.children:
                c.hide_render = h
    S.camera((0, 0, 0.14), 6.0, (14, -10), (10, 9), lens=50); S.tag("TIENDA", lambda t: (X[0], 0.3, -0.85), w("eslabon"), side=0, color="verde", dy=0.13); S.tag("PROVEEDOR", lambda t: (X[3], 0.3, -0.85), w("eslabon") + 0.3, side=0, color="rojo", dy=0.13); S.tag("INVENTARIO POR MIEDO", lambda t: (X[3], 0, -0.78 + 0.185 * 9 + 0.03), w("miedo") - 0.35, side=0, big=True)


def e8(S, T, P, w):   # un camion lleno de golpe
    stage(S, "petroleo", 1.7); S.floor_ob.location.z = -0.72; box((9, 1.15, 0.02), (0, 0, -0.715), mat("asfalto", 0.9), None, bevel=0); [box((0.36, 0.045, 0.004), (4 - 0.8 * k, 0.47, -0.703), mat("blanco", 0.7), None, bevel=0) for k in range(11)]; s = 1.02; g, ru = truck(None, (0, 0, -0.705), s, "naranja")
    for z in range(4):
        for i in range(5):
            for y in (-0.14, 0.14):
                carton(g, (0.80 - 0.265 * i, y, 0.325 + 0.255 * z), 0.25, rz=0.04 * math.sin(i * 3 + z * 5))
    fl = empty("letrero", g, (0.27, 0.32, 0.86)); t1 = w("promociones") - 0.1; box((0.92, 0.05, 0.42), (0, 0, 0), mat("rojo", 0.45), fl, bevel=0.03); text3d("PROMO 3x2", 0.155, mat("blanco", 0.5), fl, (0, 0.028, 0), 0.01); t0 = 1.9

    @S.on
    def f(t):
        k = cl(t / t0); x = 3.4 * (1 - k) ** 2; g.location.x = x; ru(x); g.rotation_euler = (0, 0.018 * math.sin(9 * max(0, t - t0)) * math.exp(-4 * max(0, t - t0)), 0); grow(fl, pop(t, t1, 0.4))
    S.camera((0, 0, -0.02), 6.4, (16, -6), (7, 9), lens=50); S.tag("TODO EN UN PEDIDO", lambda t: Vector((g.location.x + 0.26, 0, 0.72)), w("lotes") - 0.1, t1=t1 + 0.2, side=0, big=True); S.tag("SEÑAL EXAGERADA", lambda t: (0.27, 0, 0.72), w("exagera"), side=0, big=True, color="rojo")


def e9(S, T, P, w):   # todos piden el doble: la fabrica se satura
    stage(S, "tierra", 1.7); S.floor_ob.location.z = -0.95; g, B = factory(None, (0, -0.15, -0.95), 1.18); hum = [Smoke((b[0] * 1.18, -0.15 + b[1] * 1.18, -0.95 + b[2] * 1.18), None, 9, 0.075) for b in B]; O = []; t0 = w("todos") - 0.3
    for k in range(12):
        e = empty("orden"); box((0.36, 0.02, 0.44), (0, 0, 0), mat("madera", 0.6), e, bevel=0.012); box((0.31, 0.022, 0.37), (0, 0.004, -0.015), mat("#fbf8ef", 0.9), e, bevel=0); box((0.12, 0.04, 0.04), (0, 0.01, 0.21), steel(), e, bevel=0.008); text3d("PEDIDO", 0.062, mat("#20242d", 0.6), e, (0, 0.017, 0.10), 0.003); text3d("x2", 0.17, mat("rojo", 0.5), e, (0, 0.017, -0.06), 0.004); s = (1, -1, 0)[k % 3]; O.append((e, Vector((s * 0.95, 1.0, 0.75 + 0.12 * (k % 2))), Vector((s * 0.12, 0.36, -0.80)), t0 + 0.24 * k))

    @S.on
    def f(t):
        for h in hum:
            h(t)
        for e, a, b, ta in O:
            u = cl((t - ta) / 0.85); k = smooth(u); p = a.lerp(b, k); p.z += 0.35 * math.sin(math.pi * k); e.location = p; e.rotation_euler = (0, 0.35 * math.sin(6 * u), 0.8 * (1 - k) * (1 if a.x > 0 else -1)); grow(e, (0.001 if u <= 0 or u >= 1 else min(1, u * 5) * (1 - 0.55 * k)))
        j = 1 + 0.018 * math.sin(t * 21) * ramp(t, w("saturan"), w("saturan") + 0.3); g.scale = (1.18, 1.18, 1.18 * j)
    S.camera((0, 0, -0.10), 6.0, (16, -10), (8, 10), lens=50); S.tag("PIDEN EL DOBLE", lambda t: (0, 0.35, -0.95), w("doble"), side=0, big=True, color="rojo", dy=0.13)


def e10(S, T, P, w):   # sobra de todo y el precio cae
    stage(S, "verde", 1.6); S.floor_ob.location.z = -0.95; K = []; import random
    r = random.Random(4); s = 0.27; i = 0
    for z, n in enumerate((7, 6, 5, 4, 3)):
        for y in ((0.16, -0.14, -0.44) if z < 3 else (-0.14, -0.44)):
            for k in range(n):
                g = carton(None, ((n - 1) * 0.145 - 0.29 * k + r.uniform(-0.01, 0.01), y, -0.95 + s * z), s, rz=r.uniform(-0.12, 0.12), c=r.choice(["#c99a62", "#d1a56e", "#bb8a53"])); K.append((g, g.location.z, 0.05 + 0.022 * i)); i += 1
    e = empty("precio", None, (0, 0.72, 0)); a, _ = tag(e, "PRECIO", "amarillo", (0, 0, 0), 1.05); a.rotation_euler = (0, -math.pi / 2 * 0, 0); t1 = w("desploman") - 0.15

    @S.on
    def f(t):
        for g, z, a_ in K:
            u = cl((t - a_) / 0.34); g.location.z = z + 2.6 * (1 - u * u); h = u <= 0
            for c in g.children:
                c.hide_render = h
        u = max(0, t - t1); d = min(1.12, 3.2 * u * u); b = max(0, u - 0.59); e.location.z = 0.42 - d + 0.10 * abs(math.sin(9 * b)) * math.exp(-5 * b) * (b > 0); e.rotation_euler = (0, 0.10 * math.sin(2 * t) * (1 - cl(u)) - 0.16 * cl(u / 0.6), 0)
    S.camera((0, 0, -0.05), 6.0, (12, -10), (9, 10), lens=50); S.tag("SOBRA DE TODO", lambda t: (0, 0.35, -0.95), w("sobran"), t1=t1 + 0.1, side=0, big=True, dy=0.14); S.tag("SE DESPLOMAN", lambda t: Vector(e.location) + Vector((0, 0, -0.2)), w("desploman") + 0.5, side=0, big=True, color="rojo", dy=0.14)


def e11(S, T, P, w):   # megafono: ruido chico entra, onda enorme sale
    stage(S, "vino", 1.6); S.floor_ob.location.z = -1.0; g = megaphone(None, (0.42, 0, -0.10), 1.25, "naranja"); g.rotation_euler = (0, 0, math.pi); R = []
    for k in range(6):
        e = empty("onda"); lathe([(1.0, -0.028), (1.03, 0), (1.0, 0.028), (0.97, 0)], mat("amarillo", 0.4, emit=1.1), e, 72, rot=(0, 0, math.pi / 2)); R.append(e)
    b = [ball(0.030, (0, 0, 0), mat("blanco", 0.4), None, low=True) for _ in range(5)]; box((0.10, 0.10, 0.5), (0.58, 0, -0.80), mat("negro", 0.5), None, bevel=0.01); cyl(0.26, 0.05, (0.58, 0, -0.98), mat("negro", 0.5), None, "z", 40, 0.01)

    @S.on
    def f(t):
        for k, e in enumerate(R):
            u = (t * 0.42 + k / 6) % 1; r = 0.40 + 0.60 * u; e.location = (-0.16 - 1.15 * u, 0, -0.10); e.scale = (r * 0.9,) * 3 if u < 0.92 else (r * 0.9 * max(0.001, (1 - u) / 0.08),) * 3
        for k, o in enumerate(b):
            u = (t * 0.55 + k / 5) % 1; o.location = (1.45 - 0.47 * u, 0, -0.10 + 0.03 * math.sin(20 * u))
    S.camera((0, 0, -0.02), 6.2, (-24, -10), (6, 8), lens=50); S.tag("RUIDO", lambda t: (1.0, 0, -0.10), 0.3, side=0, color="blanco"); S.tag("EL MIEDO LO AMPLIFICA", lambda t: (-0.10, 0.2, -0.75), w("miedo"), side=0, big=True, color="amarillo", dy=0.20)


def fin(S, T, P, w):
    stage(S, "azul", 1.6); S.floor_ob.location.z = -1.0; q = empty("todo"); g, Z = shelf(q, 1.75, 1.85, 3, (0, 0, -1.0)); pack(q, (0.42, 0.04, -1.0 + Z[1]), 1.05, COL[0]); text3d("?", 0.46, mat("naranja", 0.4, emit=0.4), q, (-0.38, 0.05, -1.0 + Z[1] + 0.28), 0.06); [carton(q, (x, 0.02, -1.0 + Z[0]), 0.26, rz=a) for x, a in ((-0.55, 0.2),)]
    S.on(lambda t: setattr(q, "rotation_euler", (0, 0, math.radians(-16 + 32 * t / T)))); S.camera((0, 0, -0.02), 5.7, (0, 0), (8, 8), lens=50)
