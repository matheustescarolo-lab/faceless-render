"""nf26: cafeina y adenosina. Moleculas con su esqueleto real; niveles exactos: 100 %, 50 % a las 5 h, 25 % a las 10 h."""
from scenes import *  # noqa: F403
from parts import *  # noqa: F403


def ocultar(g, h):
    for o in g.children_recursive:
        o.hide_render = h


def e0(S, T, P, w):   # la taza apaga la alarma
    stage(S, "azul", 1.4); S.floor_ob.location.z = -0.60; cyl(0.98, 0.10, (0, 0, -0.55), mat("#7d5232", 0.45, coat=0.3), None, "z", 80, 0.015); g, h, f = alarm_clock(None, (-0.38, 0, -0.50), 1.08); f(16.5); m = mug(None, (0.50, 0.12, -0.50), 1.25); v = Steam((0.50, 0.12, 0.02)); ma = hand(None, (0, 0, 0), 0.72); t0 = w("apaga") + 0.10

    @S.on
    def fn(t):
        on = t < t0; a = 1 if on else 0; g.location = (-0.38 + 0.010 * math.sin(75 * t) * a, 0, -0.50); g.rotation_euler = (0, 0.030 * math.sin(60 * t) * a, 0); h.rotation_euler = (0, 0.55 * math.sin(70 * t) * a, 0); v(t); k = smooth((t - t0 + 0.5) / 0.5); ma.location = (-0.38, 0.0, 0.48 + 1.3 * (1 - k)); ocultar(ma, k <= 0)
    S.camera((0, 0, -0.02), 5.3, (14, -10), (9, 8), lens=50); S.tag("NO ES ENERGÍA NUEVA", lambda t: (0.50, 0.4, -0.52), w("energia"), t1=t0 - 0.05, side=0, big=True, dy=0.15); S.tag("SOLO APAGA LA ALARMA", lambda t: (0, 0.9, -0.55), w("alarma") - 0.3, side=0, big=True, color="rojo", dy=0.14)


def e1(S, T, P, w):   # se acumula adenosina en el cerebro
    stage(S, "morado", 1.5); S.floor_ob.location.z = -0.95; b = brain(None, (0, 0, -0.02), 1.15); import random
    r = random.Random(3); M = []
    for k in range(18):
        a = TAU * k / 18 + r.uniform(-0.1, 0.1); q = r.uniform(0.78, 0.98); p = Vector((q * math.cos(a), r.uniform(0.15, 0.55), 0.02 + 0.86 * q * math.sin(a))); m = molecule("adenosina", None, 0.36); M.append((m, p, 0.4 + 0.19 * k, r.uniform(0, 6)))

    @S.on
    def f(t):
        b.rotation_euler = (0, 0, 0.45 + 0.30 * t / T)
        for m, p, t0, a in M:
            k = pop(t, t0, 0.4); grow(m, 0.36 * k); m.location = p + Vector((0.02 * math.sin(t + a), 0, 0.03 * math.sin(1.3 * t + a))); m.rotation_euler = (0.3 * math.sin(0.7 * t + a), 0.4 * t + a, 0)
    S.camera((0, 0, 0.0), 6.0, (10, -8), (8, 7), lens=50); S.tag("ADENOSINA", lambda t: M[3][0].location, w("adenosina"), side=0, big=True, color="morado"); S.tag("MÁS CADA HORA", lambda t: (0, 0.5, -0.90), w("cada"), side=0, color="blanco", dy=0.12)


def escena(S, back, xs=(0.0,), s=1.45, z=-0.55):
    stage(S, back, 1.5); S.floor_ob.location.z = -1.6; membrane(None, 3.2, 0.9, z, [(x, 0.30 * s) for x in xs]); return [receptor(None, (x, 0.12, z), s) for x in xs]


ZR = lambda s, z: z + 0.44 * s


def e2(S, T, P, w):   # encaja y enciende la señal de sueño
    (g, luz), = escena(S, "azul"); m = molecule("adenosina", None, 1.0); t0 = w("encaja") + 0.25; zf = ZR(1.45, -0.55) + 0.02; O = [text3d("Z", 0.16 + 0.05 * k, mat("blanco", 0.4, emit=0.6), None, (0, 0, 0), 0.02) for k in range(3)]

    @S.on
    def f(t):
        k = smooth((t - 0.1) / (t0 - 0.1)); m.location = (lerp(0.75, 0.0, k), 0.18, lerp(1.35, zf, k ** 1.5)); m.rotation_euler = (0, lerp(2.2, 0.0, k), 0.4 * (1 - k)); luz(t > t0 + 0.05)
        for i, o in enumerate(O):
            u = ((t - w("sientes")) * 0.55 - i * 0.30); u = u % 1.0 if u > 0 else 0; o.location = (-0.55 - 0.35 * u - 0.05 * i, 0.3, -0.10 + 1.0 * u + 0.1 * i); grow(o, math.sin(math.pi * u) if t > w("sientes") else 0.001)
    S.camera((0, 0, 0.12), 5.6, (12, -8), (8, 7), lens=50); S.tag("RECEPTOR", lambda t: (0.42, 0.3, -0.35), w("receptores"), t1=w("sientes"), side=0, color="azul", dy=0.17); S.tag("SUEÑO", lambda t: (0, 0.4, -1.02), w("sueno"), side=0, big=True, color="verde", dy=0.13)


def e3(S, T, P, w):   # se parecen: el mismo nucleo
    stage(S, "grafito", 1.4); S.floor_ob.location.z = -1.35; k = 1.15; a, c = molecule("adenosina", None, k), molecule("cafeina", None, k); a.location = (0.05, 0, 0.72); c.location = (0.05, 0, -0.66); t0 = w("forma"); H = []
    for m in (a, c):
        q = empty("halo", m, (0.095, -0.09, 0.0)); cyl(0.29, 0.012, (0, 0, 0), mat("amarillo", 0.5, emit=0.9, alpha=0.55), q, "y", 64); H.append(q)

    @S.on
    def f(t):
        r = 0.35 * math.sin(0.9 * t); a.rotation_euler = (0, 0, r); c.rotation_euler = (0, 0, r); u = pop(t, t0, 0.45); [grow(q, u) for q in H]
    S.camera((0.06, 0, 0.0), 5.7, (10, -8), (4, 5), lens=50); S.tag("ADENOSINA", lambda t: (-0.52, 0, 0.45), 0.15, side=0, big=True, color="morado", dy=0.13); S.tag("CAFEÍNA", lambda t: (0.05, 0, -1.02), w("cafeina"), side=0, big=True, dy=0.13); S.tag("MISMO NÚCLEO", lambda t: (0.05, 0.05, -0.36), w("parecida"), side=0, color="amarillo")


def e4(S, T, P, w):   # ocupa el asiento: la adenosina rebota
    (g, luz), = escena(S, "vino"); c = molecule("cafeina", None, 1.15); zf = ZR(1.45, -0.55) + 0.02; A = [molecule("adenosina", None, 0.85) for _ in range(2)]; t1 = w("impidiendo") + 0.3

    @S.on
    def f(t):
        k = smooth((t + 0.6) / 1.2); c.location = (0.0, 0.18, lerp(1.3, zf, k)); c.rotation_euler = (0, lerp(1.5, 0.0, k), 0); luz(False)
        for i, a in enumerate(A):
            u = t - t1 - 0.95 * i; s = 1 if i == 0 else -1; x = s * (0.10 + 0.85 * abs(u)) if u < 0 else s * (0.10 + 0.55 * u); z = 0.62 + (0.85 * abs(u) if u < 0 else 0.75 * u - 0.10 * u * u); a.location = (x, 0.30, z); a.rotation_euler = (0, 1.4 * u * s, 0); ocultar(a, u < -1.4)
    S.camera((0, 0, 0.12), 5.6, (12, -8), (8, 7), lens=50); S.tag("CAFEÍNA", lambda t: (0.10, 0.4, zf - 0.05), w("asiento"), side=0, big=True, dy=0.20); S.tag("SIN SEÑAL DE SUEÑO", lambda t: (0, 0.4, -1.02), w("avise"), side=0, color="blanco", dy=0.13)


def e5(S, T, P, w):   # sigue llegando adenosina
    (g, luz), = escena(S, "petroleo"); c = molecule("cafeina", None, 1.15); zf = ZR(1.45, -0.55) + 0.02; c.location = (0, 0.18, zf); import random
    r = random.Random(9); M = []
    for k in range(15):
        m = molecule("adenosina", None, 0.50); M.append((m, Vector((0.95 - 0.475 * (k % 5) + r.uniform(-0.05, 0.05), r.uniform(-0.1, 0.3), 0.62 + 0.40 * (k // 5) + r.uniform(-0.05, 0.05))), 0.3 + 0.24 * k, r.uniform(0, 6)))

    @S.on
    def f(t):
        luz(False); c.rotation_euler = (0, 0.05 * math.sin(3 * t), 0)
        for m, p, t0, a in M:
            u = smooth((t - t0) / 0.7); m.location = p + Vector((0.03 * math.sin(1.1 * t + a), 0, 1.4 * (1 - u) + 0.03 * math.sin(1.4 * t + a))); m.rotation_euler = (0, 0.5 * math.sin(0.8 * t + a) + a, 0); ocultar(m, u <= 0)
    S.camera((0, 0, 0.26), 6.3, (12, -8), (7, 6), lens=50); S.tag("SE SIGUE ACUMULANDO", lambda t: (0, 0.4, -0.98), w("adenosina"), side=0, big=True, color="morado", dy=0.13)


def vaso(x, z0, H=1.15, r=0.30):
    e = empty("vaso", None, (x, 0, z0)); lathe([(r, 0.0), (r, H + 0.10)], mat("#dff2ff", 0.4, alpha=0.10), e, 64, rot=(math.pi / 2, 0, 0), closed=False); lathe([(r - 0.012, H + 0.09), (r + 0.012, H + 0.09), (r + 0.012, H + 0.115), (r - 0.012, H + 0.115)], mat("#eaf6ff", 0.2, coat=1.0), e, 64, rot=(math.pi / 2, 0, 0)); cyl(r + 0.02, 0.04, (0, 0, -0.015), mat("#cfe6f2", 0.15, coat=1.0), e, "z", 64, 0.01); q = empty("cafe", None, (x, 0, z0 + 0.005)); cyl(r - 0.012, 1.0, (0, 0, 0.5), mat("#5e2a0c", 0.55), q, "z", 64); return lambda k: setattr(q, "scale", (1, 1, max(0.001, k * H)))


def e6(S, T, P, w):   # 5 horas: baja a la mitad
    stage(S, "tierra", 1.5); S.floor_ob.location.z = -0.82; z0, H = -0.75, 1.25; v = vaso(0.42, z0, H, 0.36); cyl(1.0, 0.05, (0, 0, -0.80), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.01); k, f0 = clock(None, 0.42, (-0.50, 0.0, 0.10)); [box((0.10, 0.02, 0.012), (0.42 - 0.40, 0.10, z0 + H * i / 4), mat("blanco", 0.5), None, bevel=0) for i in range(5)]; t0, t1 = w("vida") - 0.1, w("horas") + 0.15; box((0.10, 0.06, 0.55), (-0.50, -0.02, -0.52), mat("laton", 0.3, 0.8), None, bevel=0.01)

    @S.on
    def f(t):
        h = 5 * smooth((t - t0) / (t1 - t0)); v(0.5 ** (h / 5)); f0(h)
    S.camera((0, 0, -0.08), 5.4, (14, -10), (9, 8), lens=50); S.tag("5 HORAS", lambda t: (-0.50, 0.1, 0.54), w("5"), side=0, big=True); S.tag("LA MITAD", lambda t: (0.42, 0.38, z0 + H * 0.5), t1 + 0.05, side=0, color="blanco", dy=0.13)


def e7(S, T, P, w):   # 100, 50, 25
    stage(S, "verde", 1.6); S.floor_ob.location.z = -0.75; z0, H = -0.62, 1.15; box((2.25, 0.75, 0.10), (0, 0, -0.70), mat("#20242d", 0.35, 0.3), None, bevel=0.02); V = [vaso(x, z0, H, 0.27) for x in (0.74, 0, -0.74)]; [text3d(s, 0.11, mat("blanco", 0.5), None, (x, 0.385, -0.70), 0.01) for s, x in (("0 h", 0.74), ("5 h", 0), ("10 h", -0.74))]; t1, t2 = w("mitad"), w("quedar"); V[0](1.0); S.on(lambda t: (V[1](0.5 * smooth((t - t1 + 0.7) / 0.8)), V[2](0.25 * smooth((t - t2 + 0.5) / 0.8))))
    S.camera((0, 0, -0.08), 6.1, (12, -8), (9, 9), lens=50); S.tag("50%", lambda t: (0, 0.2, z0 + H * 0.5), t1, side=0, big=True); S.tag("25%", lambda t: (-0.74, 0.2, z0 + H * 0.25), t2 + 0.1, side=0, big=True, color="amarillo")


def e8(S, T, P, w):   # duerme, pero menos profundo
    stage(S, "#1b2550", 1.6); S.floor_ob.location.z = -0.72; g, q = bed(None, (0.02, -0.05, -0.72), 1.10); m = mug(None, (-0.62, 0.72, -0.72), 0.85); v = Steam((-0.62, 0.72, -0.36), None, 6); lu = empty("luna", None, (0.55, -1.4, 1.15)); ball(0.24, (0, 0, 0), mat("#fff1c4", 0.6, emit=1.6), lu, n=5); [ball(0.016, (x, -1.6, z), mat("#ffffff", 0.5, emit=4.0), None, low=True) for x, z in ((-0.9, 1.3), (-0.4, 1.6), (0.0, 1.1), (1.1, 1.5), (-0.7, 0.85), (0.2, 1.75))]; O = [text3d("z", 0.16, mat("blanco", 0.4, emit=0.8), None, (0, 0, 0), 0.02) for _ in range(3)]

    @S.on
    def f(t):
        q.scale = (1, 1, 1 + 0.02 * math.sin(2.2 * t)); v(t)
        for i, o in enumerate(O):
            u = (0.35 * t + i / 3) % 1; o.location = (0.55 - 0.35 * u, 0.1, 0.25 + 0.75 * u); grow(o, math.sin(math.pi * u) * (0.8 + 0.6 * u))
    S.camera((0, 0, 0.05), 6.3, (18, -4), (12, 11), lens=50); S.tag("CAFÉ TARDE", lambda t: (-0.62, 0.72, -0.36), w("taza") - 0.1, t1=w("reducir") - 0.1, side=0, color="blanco"); S.tag("MENOS SUEÑO PROFUNDO", lambda t: (0, 0.9, -0.72), w("sueno") - 0.1, side=0, big=True, color="azul", dy=0.15)


def e9(S, T, P, w):   # se va la cafeina y entra todo de golpe
    xs = (0.82, 0.0, -0.82); s = 1.05; z = -0.62; R = escena(S, "vino", xs, s, z); zf = ZR(s, z) + 0.02; C = [molecule("cafeina", None, 0.80) for _ in xs]; A = [molecule("adenosina", None, 0.72) for _ in xs]; import random
    r = random.Random(2); X = [(molecule("adenosina", None, 0.50), Vector((0.95 - 0.38 * (k % 6), r.uniform(-0.2, 0.2), 0.95 + 0.38 * (k // 6))), r.uniform(0, 6)) for k in range(12)]; t0, t1 = w("despeja") - 0.1, w("entra") - 0.05

    @S.on
    def f(t):
        for i, x in enumerate(xs):
            u = max(0, t - t0 - 0.12 * i); C[i].location = (x + 0.9 * u * (1, 0.2, -1)[i], 0.2 + 0.4 * u, zf + 1.5 * u + 0.6 * u * u); C[i].rotation_euler = (0, 2 * u, 0); ocultar(C[i], u > 1.6); k = smooth((t - t1 - 0.06 * i) / 0.32); A[i].location = (x, 0.18, lerp(1.0, zf, k)); A[i].rotation_euler = (0, 1.2 * (1 - k), 0); ocultar(A[i], t < t1 - 0.6); R[i][1](k >= 1)
        for m, p, a in X:
            k = smooth((t - t1) / 0.5); m.location = p + Vector((0.03 * math.sin(1.3 * t + a), 0, 0.03 * math.sin(1.6 * t + a) - 0.55 * k)); m.rotation_euler = (0, a + 0.5 * math.sin(t + a), 0)
    S.camera((0, 0, 0.22), 6.4, (10, -8), (7, 6), lens=50); S.tag("SE VA LA CAFEÍNA", lambda t: (0, 0.3, zf - 0.2), t0, t1=t1 - 0.1, side=0, color="blanco", dy=0.20); S.tag("TODO DE GOLPE", lambda t: (0, 0.4, -1.05), w("golpe") - 0.2, side=0, big=True, color="rojo", dy=0.13)


def e10(S, T, P, w):   # bateria prestada
    stage(S, "azul", 1.4); S.floor_ob.location.z = -0.80; cyl(0.92, 0.08, (0, 0, -0.76), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.012); g = empty("bateria", None, (0, 0, -0.72)); lathe([(0.42, 0.0), (0.42, 1.20), (0.44, 1.20), (0.44, 0.0)], mat("#dff2ff", 0.03, alpha=0.22, coat=1.0), g, 64, rot=(math.pi / 2, 0, 0)); [cyl(0.45, 0.09, (0, 0, z), steel(), g, "z", 64, 0.015) for z in (0.03, 1.22)]; cyl(0.15, 0.10, (0, 0, 1.31), steel(), g, "z", 40, 0.015); B = [cyl(0.385, 0.20, (0, 0, 0.20 + 0.235 * k), mat("verde", 0.35, emit=0.5), g, "z", 56, 0.03) for k in range(4)]; R = cyl(0.385, 0.20, (0, 0, 0.20), mat("rojo", 0.35, emit=0.7), g, "z", 56, 0.03); e, tx = tag(g, "PRESTADA", "amarillo", (0, 0.56, 0.62), 1.0); tx.scale = (0.78, 0.78, 1); t0, t1 = w("equivale") - 0.2, w("prestada")

    @S.on
    def f(t):
        n = 4 - int(3.2 * cl((t - t0) / (t1 - t0 + 0.25)))
        for k, o in enumerate(B):
            o.hide_render = k >= n or n == 1
        R.hide_render = n != 1; e.rotation_euler = (0, 0.05 * math.sin(3 * t), 0); grow(e, 1.0 * pop(t, w("prestada") - 0.15, 0.4))
    S.camera((0, 0, -0.04), 4.7, (14, -10), (9, 8), lens=50); S.tag("LA PAGAS DESPUÉS", lambda t: (0, 0.9, -0.76), w("pedir"), side=0, big=True, color="rojo", dy=0.14)


def e11(S, T, P, w):   # el cerebro y su taza
    stage(S, "petroleo", 1.5); S.floor_ob.location.z = -0.85; p = empty("p"); cyl(1.0, 0.10, (0, 0, -0.80), mat("#20242d", 0.35, 0.3), p, "z", 80, 0.015); brain(p, (0.10, -0.05, 0.12), 1.15); mug(p, (-0.62, 0.52, -0.75), 0.90); cyl(0.06, 0.30, (0.36, -0.05, -0.62), steel(), p, "z", 24); S.on(lambda t: setattr(p, "rotation_euler", (0, 0, 0.30 - 0.50 * t / T)))
    S.camera((0, 0, -0.08), 5.6, (0, 0), (9, 9), lens=50); S.tag("EL BAJÓN DE LA TARDE", lambda t: (0, 1.0, -0.80), w("bajon"), side=0, big=True, dy=0.13)


def fin(S, T, P, w):
    stage(S, "tierra", 1.4); S.floor_ob.location.z = -0.62; p = empty("p"); cyl(0.98, 0.10, (0, 0, -0.57), mat("#7d5232", 0.45, coat=0.3), p, "z", 80, 0.015); k, f0 = clock(p, 0.44, (-0.38, -0.25, 0.02)); f0(16); box((0.10, 0.08, 0.20), (-0.38, -0.27, -0.45), mat("laton", 0.3, 0.8), p, bevel=0.01); mug(p, (0.40, 0.15, -0.52), 1.45); v = Steam((0.40, 0.15, 0.08), p); S.on(lambda t: (v(t), setattr(p, "rotation_euler", (0, 0, math.radians(-15 + 30 * t / T))))); S.camera((0, 0, -0.08), 4.9, (0, 0), (12, 12), lens=50)
