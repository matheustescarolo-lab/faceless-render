"""nf24: la ley de Moore. Las duplicaciones son exactas: conteos 2^n y volumenes 2^n."""
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import world as W


def e0(S, T, P, w):   # un procesador puesto en la mesa de apuestas
    stage(S, "verde", 1.5); S.floor_ob.location.z = -0.02; cyl(1.55, 0.06, (0, 0, -0.03), mat("#1d6b4a", 0.95), None, "z", 90, 0.02); lathe([(1.50, 0), (1.62, 0), (1.66, 0.07), (1.60, 0.13), (1.52, 0.10)], mat("madera", 0.4, coat=0.4), None, 90, rot=(math.pi / 2, 0, 0))
    c = chip(None, 0.92, name="1965", at=(0, 0.05, 0.10)); tc = ["rojo", "azul", "naranja", "blanco"]; st = []
    for i, (x, y, n) in enumerate(((0.95, -0.35, 9), (0.68, -0.80, 6), (-0.92, -0.45, 11), (-0.62, -0.86, 7), (1.02, 0.35, 5))):
        for k in range(n):
            q = empty("ficha", None, (x + 0.012 * math.sin(k * 3), y + 0.012 * math.cos(k * 2), 0.028 + k * 0.052)); cyl(0.17, 0.048, (0, 0, 0), mat(tc[i % 4], 0.4), q, "z", 40, 0.006); cyl(0.105, 0.051, (0, 0, 0), mat("crema", 0.6), q, "z", 32)
            for a in range(6):
                box((0.05, 0.05, 0.0495), (0.147 * math.cos(TAU * a / 6), 0.147 * math.sin(TAU * a / 6), 0), mat("crema", 0.6), q, rot=(0, 0, TAU * a / 6), bevel=0)
            st.append((q, i * 0.12 + k * 0.05, q.location.z))
    S.on(lambda t: ([setattr(q.location, "z", z + 1.6 * (1 - ramp(t, t0, t0 + 0.32)) ** 1.0) for q, t0, z in st], setattr(c, "rotation_euler", (0, 0, 0.25 * t / T - 0.1))))
    S.camera((0, 0, 0.12), 4.7, (16, -6), (30, 26), lens=50); S.tag("NO ES UNA LEY FÍSICA", c, w("ley") + 0.3, t1=w("apuesta") - 0.1, side=0, color="blanco"); S.tag("ES UNA APUESTA", c, w("apuesta"), side=0, big=True)


def e1(S, T, P, w):   # 1965: el articulo
    stage(S, "tierra", 1.4); S.floor_ob.location.z = -0.12; table(0, mat("#7d5232", 0.45, coat=0.3), (3.0, 2.0)); g, f = typewriter(at=(0.02, -0.05, 0)); S.on(f)
    paper(None, 0.62, 0.84, (-0.92, 0.35, 0.012), -0.18, "REVISTA"); cyl(0.13, 0.03, (0.95, 0.10, 0.015), mat("negro", 0.4), None, "z", 32); tube([(0.95, 0.10, 0.03), (0.98, 0.05, 0.55), (0.80, -0.05, 0.98), (0.62, 0.02, 1.02)], 0.018, mat("laton", 0.3, 0.8)); cyl(0.17, 0.16, (0.56, 0.05, 0.95), mat("verde", 0.4), None, "z", 32, r2=0.06); ball(0.06, (0.56, 0.05, 0.90), mat("#ffe9b0", 0.3, emit=6.0))
    cyl(0.085, 0.17, (0.72, 0.52, 0.085), mat("blanco", 0.4), None, "z", 32, 0.008); cyl(0.074, 0.005, (0.72, 0.52, 0.168), mat("#3a2314", 0.2), None, "z", 32)
    S.camera((0, 0, 0.48), 4.5, (20, -8), (20, 16), lens=50); S.tag("AÑO 1965", lambda t: (0, -0.20, 1.10), w("1965"), side=0, big=True); S.tag("REVISTA TÉCNICA", lambda t: (-0.92, 0.35, 0.03), w("revista"), side=0, color="blanco", dy=0.12)


def campo(S, z=0.0, n=8, gap=0.215):
    """transistores que se duplican de verdad: devuelve fn(cuantos, t)."""
    it = []
    for k in range(n * n):        # orden que hace que cada duplicacion llene un bloque completo
        x = y = 0
        for b in range(3):
            x |= ((k >> (2 * b)) & 1) << b; y |= ((k >> (2 * b + 1)) & 1) << b
        q = transistor(None, 0.115, ((x - (n - 1) / 2) * gap, -(y - (n - 1) / 2) * gap, z + 0.09), "negro" if (x + y) % 2 else "#2c3f66"); it.append(q)
    born = {}

    def f(c, t):
        for k, q in enumerate(it):
            if k < c and k not in born:
                born[k] = t
            grow(q, 0.115 * (1 if k < c else 0))
    return it, f


def dobla(S, T, tag, cada, t0, t1, w, back):
    stage(S, back, 1.4); S.floor_ob.location.z = -0.16; box((1.95, 1.95, 0.10), (0, 0, -0.055), mat("#1f6b45", 0.45), None, bevel=0.02); it, _ = campo(S)
    for k in range(9):
        for s in (-1, 1):
            box((0.10, 0.06, 0.02), ((k - 4) * 0.2, s * 0.985, 0.0), mat("laton", 0.3, 0.9), None, bevel=0.003)
    pasos = 6; dt_ = (t1 - t0) / pasos; at_ = [t0 + dt_ * (0 if k == 0 else math.floor(math.log2(k)) + 1) - (dt_ if k == 0 else 0) for k in range(64)]

    @S.on
    def f(t):
        for k, q in enumerate(it):
            p = pop(t, at_[k] - 0.05, 0.3) if k else 1; grow(q, 0.115 * p)
    n = lambda t: 2 ** int(cl(math.floor((t - t0) / dt_ + 0.02), 0, 6)); return n


def e2(S, T, P, w):   # 1, 2, 4, 8... cada año
    n = dobla(S, T, "", 1, 0.45, T - 0.55, w, "azul"); c, f = clock(None, 0.42, (0, -1.25, 0.62)); S.on(lambda t: f(max(0, (t - 0.45) / ((T - 1.0) / 6))))
    S.camera((0, -0.10, 0.44), 5.0, (12, -8), (36, 32), lens=50); S.tag(lambda t: f"{n(t)} transistor{'es' if n(t) > 1 else ''}", lambda t: (0, 0.98, 0.02), 0.2, side=0, big=True, dy=0.13); S.tag("× 2 CADA AÑO", lambda t: (0, -1.25, 1.02), w("duplicaba"), side=0, color="azul", dy=0.01)


def e3(S, T, P, w):   # diez años: volumen 2^n exacto
    stage(S, "morado", 1.6); S.floor_ob.location.z = 0; cs = ["#4f74c9", "#5a6fd0", "#6f66cc", "#8a5fc4", "#a85bb4", "#c45a9a", "#d9607c", "#e6705c", "#f0853f", "#ff9a1f", "#ffb22a"]; L = []; a0 = 0.078
    pos, x, z = [], 0, 0
    for n in range(11):
        L.append(a0 * 2 ** (n / 3))
    X = [0.95, 0.80, 0.62, 0.42, 0.18, -0.10, -0.44, -0.86]; Bx = []
    for n in range(11):       # fila en diagonal; el ultimo queda enorme al fondo
        k = n / 10; Bx.append(box((L[n],) * 3, (0.92 - 1.42 * k ** 1.15, 1.05 - 1.9 * k, L[n] / 2), mat(cs[n], 0.4, coat=0.3), None, bevel=0.012))
    dt_ = (T - 1.2) / 10
    S.on(lambda t: [(grow(o, pop(t, 0.15 + dt_ * n, 0.35)), setattr(o.location, "z", L[n] / 2 * max(0.001, pop(t, 0.15 + dt_ * n, 0.35)))) for n, o in enumerate(Bx)])
    yr = lambda t: int(cl(math.floor((t - 0.15) / dt_), 0, 10)); S.camera((0.05, 0, 0.30), 4.4, (24, 4), (24, 20), lens=50)
    S.tag(lambda t: f"AÑO {yr(t)}:  × {2 ** yr(t):,}", lambda t: (Bx[yr(t)].location.x, Bx[yr(t)].location.y, L[yr(t)]), 0.2, side=0, big=True)


def e4(S, T, P, w):   # 1975: fabricar se complica (una maquina de luz graba la oblea chip por chip)
    stage(S, "petroleo", 1.5); S.floor_ob.location.z = -0.45; wg, ds = wafer(None, 0.98, n=9); D, L = mat("#e3e7ec", 0.4), mat("negro", 0.4, 0.3); cyl(1.12, 0.10, (0, 0, -0.07), L, None, "z", 80, 0.015); cyl(0.3, 0.36, (0, 0, -0.28), D, None, "z", 40)
    hd = empty("cabezal"); cyl(0.20, 0.34, (0, 0, 1.18), D, hd, "z", 40, 0.02); cyl(0.20, 0.20, (0, 0, 0.92), L, hd, "z", 40, 0.01, r2=0.20); cyl(0.07, 0.16, (0, 0, 0.76), steel(), hd, "z", 32, r2=0.14); cyl(0.075, 0.70, (0, 0, 0.355), mat("#a78bff", 0.4, emit=3.0, alpha=0.35), hd, "z", 24, r2=0.045)
    box((3.4, 0.24, 0.20), (0, -0.05, 1.45), D, hd, bevel=0.03); q = wg["q"]; ro = [o for o in ds]; ro.sort(key=lambda o: (round(o.location.y / q), o.location.x * (1 if round(o.location.y / q) % 2 else -1))); hot = mat("#ffb347", 0.3, 0.4, emit=1.2); cold = [o.data.materials[0] for o in ro]
    n0 = 14; rate = 5.0

    @S.on
    def f(t):
        u = t * rate; i = int(u); k = smooth(cl((u - i) / 0.45)); a, b = ro[(n0 + i - 1) % len(ro)].location, ro[(n0 + i) % len(ro)].location; p = a.lerp(b, k); wg.location = (-p.x, -p.y, 0)
        for j, o in enumerate(ro):
            o.data.materials[0] = hot if j < n0 + i else cold[j]
    S.camera((0, 0, 0.46), 5.0, (22, 0), (24, 20), lens=50); S.tag("AÑO 1975", lambda t: (0, 0.1, 1.40), w("1975"), side=0, big=True); S.tag("CADA VEZ MÁS DIFÍCIL", lambda t: (0, 0, 0.03), w("complejidad"), side=0, color="blanco", dy=0.17)


def e5(S, T, P, w):   # ahora dos vueltas de reloj (dos años) por cada duplicacion
    n = dobla(S, T, "", 2, 0.45, T - 0.45, w, "verde"); c, f = clock(None, 0.42, (0, -1.25, 0.62), "acero"); S.on(lambda t: f(max(0, (t - 0.45) / ((T - 0.9) / 6) * 2)))
    S.camera((0, -0.10, 0.44), 5.0, (-10, 10), (36, 32), lens=50); S.tag(lambda t: f"{n(t)} transistor{'es' if n(t) > 1 else ''}", lambda t: (0, 0.98, 0.02), 0.2, side=0, color="blanco", dy=0.13); S.tag("× 2 CADA 2 AÑOS", lambda t: (0, -1.25, 1.02), w("duplicar"), side=0, big=True, color="verde", dy=0.01)


def e6(S, T, P, w):   # la curva 2^n como rampa por la que sube la industria
    stage(S, "azul", 1.7); S.floor_ob.location.z = -0.95; Z = lambda u: -0.80 + 0.055 * 2 ** (u * 4.9); X = lambda u: 1.05 - 2.1 * u; m = mat("#dfe5ee", 0.45); N = 60
    for y in (-0.24, 0.24):
        tube([(X(k / N), y, Z(k / N)) for k in range(N + 1)], 0.03, mat("naranja", 0.4, 0.2, emit=0.4), None, smooth_path=False)
    V = [(X(k / N), y, Z(k / N) - 0.012) for y in (-0.24, 0.24) for k in range(N + 1)]; mesh("rampa", V, [(k, k + 1, N + 2 + k, N + 1 + k) for k in range(N)], m)
    for k in range(8):
        u = k / 7; h = Z(u) + 0.95; box((0.06, 0.42, h), (X(u), 0, Z(u) - h / 2 - 0.02), mat("#4a5a78", 0.5), None, bevel=0.006)
    cs = [chip(None, 0.26, 7, lid=k % 2 == 0) for k in range(6)]

    @S.on
    def f(t):
        for k, c in enumerate(cs):
            u = (t * 0.155 + k / 6) % 1; e = 1e-3; a = math.atan2(Z(u + e) - Z(u - e), X(u + e) - X(u - e)); c.location = (X(u) - 0.04 * math.sin(a), 0, Z(u) + 0.045); c.rotation_euler = (0, math.pi - a, 0) if False else (0, -(a - math.pi), 0); grow(c, 0.26 * min(1, u * 12, (1 - u) * 12))
    S.camera((0, 0, 0.12), 5.8, (16, -10), (12, 9), lens=50); S.tag("CADA 2 AÑOS, EL DOBLE", lambda t: (X(0.86), 0.24, Z(0.86)), w("curva"), side=0, big=True, dy=-0.02); S.tag("EL CALENDARIO DE TODOS", lambda t: (X(0.2), 0.24, Z(0.2)), w("calendario"), side=0, color="blanco", dy=0.0)


def e7(S, T, P, w):   # del cuarto entero a la muñeca
    stage(S, "vino", 1.7); S.floor_ob.location.z = -0.95; g, f = mainframe(at=(0, 0, -0.95)); r = watch(); t1 = w("encogió")

    @S.on
    def q(t):
        f(t); k = ramp(t, t1, t1 + 0.9); s = lerp(0.70, 0.02, k); grow(g, s if k < 0.99 else 0); g.location.z = lerp(-0.95, 0.0, k); grow(r, 1.12 * pop(t, t1 + 0.72, 0.5)); r.rotation_euler = (0, 0, 0.5 * (1 - ramp(t, t1 + 0.6, T)))
    S.camera((0, 0, 0.0), 4.9, (24, 8), (12, 8), lens=50); S.tag("ANTES: UN CUARTO ENTERO", lambda t: (0, 0.3, 0.28), 0.2, t1=t1, side=0); S.tag("HOY: TU MUÑECA", lambda t: (0, 0.1, 0.55), w("muñeca") - 0.25, side=0, big=True)


def e8(S, T, P, w):   # el precio por calculo se desploma
    stage(S, "petroleo", 1.4); S.floor_ob.location.z = -0.80; box((0.9, 0.9, 0.08), (0, 0, -0.76), mat("#20242d", 0.35, 0.3), None, bevel=0.015); n = 34; cs = [coin(0.30, 0.046, None) for _ in range(n)]; t0, t1 = w("precio"), w("millones") + 0.7

    @S.on
    def f(t):
        k = ramp(t, t0, t1); h = lerp(n, 1, k)
        for i, c in enumerate(cs):
            z = -0.72 + 0.026 + i * 0.049; fall = max(0, i + 1 - h); c.location = (0.010 * math.sin(i * 2.1) + (0.9 * fall * (1 if i % 2 else -1) if fall else 0) * 0.55, 0.010 * math.cos(i * 1.7) + fall * 0.3, z - 0.75 * fall ** 2); c.rotation_euler = (0, fall * 1.1 * (1 if i % 2 else -1), i * 0.7); grow(c, 1 if c.location.z > -2.4 and fall < 4.5 else 0)
    c = chip(None, 0.24, 7, at=(-0.85, 0.35, -0.70)) if False else None
    S.camera((0, 0, 0.05), 4.0, (12, -10), (12, 8), lens=50); S.tag("PRECIO POR CÁLCULO", lambda t: (0, 0.25, lerp(0.92, -0.62, ramp(t, t0, t1))), 0.25, t1=w("millones") - 0.05, side=0); S.tag("MILLONES DE VECES MENOS", lambda t: (0, 0.25, lerp(0.92, -0.62, ramp(t, t0, t1))), w("millones"), side=0, big=True)


def e9(S, T, P, w):   # el canal ya mide unos cuantos atomos y los electrones se escapan
    stage(S, "morado", 1.3); S.floor_ob.location.z = -0.62; si, ga, el = mat("#6fa3e8", 0.25, 0.1, coat=0.6), mat("naranja", 0.3, 0.4, coat=0.4), mat("#ffe14d", 0.3, emit=4.0); r = 0.092; jig = []
    box((2.2, 1.5, 0.12), (0, 0, -0.52), mat("#2a3550", 0.5), None, bevel=0.02)
    for i in range(15):
        for j in range(3):
            for k in range(5):
                if (i + j + k) % 2 == 0:
                    jig.append((ball(r, ((i - 7) * 0.135, (j - 1) * 0.135, -0.40 + k * 0.135), si, low=True, n=3), i * 1.7 + j * 2.9 + k))
    for y in (-0.34, 0.34):
        box((0.62, 0.20, 0.86), (0, y, -0.06), ga, None, bevel=0.03)
    box((0.62, 0.88, 0.20), (0, 0, 0.45), ga, None, bevel=0.03); es = [ball(0.042, (0, 0, 0), el, low=True, n=2) for _ in range(12)]; base = [(o, Vector(o.location), p) for o, p in jig]

    @S.on
    def f(t):
        for o, b, p in base:
            o.location = b + Vector((math.sin(t * 9 + p), math.cos(t * 8 + p * 2), math.sin(t * 10 + p * 3))) * 0.006
        for i, o in enumerate(es):
            u = (t * 0.55 + i / 12) % 1; o.location = (1.05 - 2.1 * u, 0.24 * math.cos(i * 2.4) + 0.02 * math.sin(t * 11 + i), -0.13 + 0.30 * math.sin(i * 1.9))
            if i % 4 == 0:          # efecto tunel: algunos atraviesan la compuerta
                o.location = (0.10 * math.sin(i), 0.95 * u, -0.05 + 0.3 * u)
    S.camera((0, 0, -0.02), 3.5, (44, 26), (22, 18), lens=50); S.tag("ÁTOMOS", lambda t: (0.95, 0.13, 0.12), w("átomos") - 0.05, side=0, big=True, color="azul"); S.tag("SE ESCAPAN ELECTRONES", lambda t: (0.0, 0.62, 0.10), w("física"), side=0, color="amarillo", dy=0.17)


def e10(S, T, P, w):   # chips especializados y apilados en vertical
    stage(S, "azul", 1.4); S.floor_ob.location.z = -0.40; box((1.75, 1.55, 0.10), (0, 0, -0.30), mat("#1f6b45", 0.45), None, bevel=0.02); box((1.50, 1.30, 0.06), (0, 0, -0.22), mat("#39404e", 0.35, 0.5), None, bevel=0.01); P_ = [(0.42, 0.30, "azul"), (0.42, -0.32, "verde"), (-0.40, 0.30, "morado"), (-0.40, -0.32, "naranja")]; pc = []
    for i, (x, y, c) in enumerate(P_):
        q = empty("pieza", None, (x, y, -0.15)); box((0.62, 0.52, 0.08), (0, 0, 0), mat(c, 0.3, 0.35, coat=0.4), q, bevel=0.012)
        for k in range(4):
            box((0.50, 0.05, 0.012), (0, (k - 1.5) * 0.11, 0.044), mat("#dfe5ee", 0.4, 0.4), q, bevel=0.002)
        pc.append((q, 0.10 + i * 0.35))
    t2 = w("vertical") - 0.35; ly = []
    for n in range(1, 5):
        q = empty("capa", None, (-0.40, 0.30, 0)); box((0.62, 0.52, 0.06), (0, 0, 0), mat(("#9c86e6", "#7d5ad6")[n % 2], 0.3, 0.35, coat=0.4), q, bevel=0.01)
        for a in range(6):
            for b in range(4):
                cyl(0.014, 0.085, (-0.24 + a * 0.096, -0.17 + b * 0.113, -0.065), mat("cobre", 0.3, 0.9), q, "z", 8)
        ly.append((q, n, t2 + (n - 1) * 0.24))
    S.on(lambda t: ([setattr(q.location, "z", -0.15 + 1.3 * (1 - ramp(t, t0, t0 + 0.42))) for q, t0 in pc], [(setattr(q.location, "z", -0.15 + n * 0.135 + 1.2 * (1 - ramp(t, t0, t0 + 0.36))), grow(q, 1 if t > t0 else 0)) for q, n, t0 in ly]))
    S.camera((0, 0, 0.05), 4.9, (30, 8), (28, 24), lens=50); S.tag("ESPECIALIZADOS", lambda t: (0.42, 0.30, -0.10), w("especializados"), t1=t2 + 0.3, side=0, big=True); S.tag("APILADOS", lambda t: (-0.40, 0.5, 0.25), t2 + 0.5, side=0, big=True, color="morado")


def e11(S, T, P, w):   # una metrica que enciende a toda la industria al mismo ritmo
    stage(S, "grafito", 1.7); S.floor_ob.location.z = -0.10; box((2.7, 2.7, 0.08), (0, 0, -0.05), mat("#17523a", 0.5), None, bevel=0.03); c = chip(None, 0.62, name="× 2", at=(0, 0, 0.04)); R = []; md = []
    for i in range(8):
        a = TAU * i / 8 + 0.2; x, y = 0.98 * math.cos(a), 0.98 * math.sin(a); p = [(0.40 * math.cos(a), 0.40 * math.sin(a), 0.0), (0.62 * math.cos(a), 0.62 * math.sin(a), 0.0), (x * 0.86, y * 0.86, 0.0)]
        for o in (-0.05, 0, 0.05):
            R.append(W.ribbon([(u[0] - o * math.sin(a), u[1] + o * math.cos(a), 0.0) for u in p], 0.010, mat("amarillo", 0.4, emit=1.6)))
        q = empty("modulo", None, (x, y, 0)); h = 0.12 + 0.10 * (i % 3); box((0.34, 0.34, h), (0, 0, h / 2), mat(["azul", "naranja", "verde", "morado", "rojo", "acero", "cobre", "blanco"][i], 0.35, 0.3, coat=0.3), q, rot=(0, 0, a), bevel=0.02); md.append(q)
    per = 1.2

    @S.on
    def f(t):
        u = (t % per) / per
        for r in R:
            r(min(1, u * 1.8), max(0, u * 1.8 - 0.7))
        for q in md:
            q.scale = (1, 1, 1 + 0.55 * math.exp(-((u - 0.62) / 0.10) ** 2))
    S.camera((0, 0, 0.02), 6.1, (22, -4), (36, 32), lens=50); S.tag("UNA META CLARA", c, w("métrica"), side=0, big=True); S.tag("TODA UNA INDUSTRIA", lambda t: (md[1].location.x, md[1].location.y, 0.25), w("industria"), side=0, color="blanco", dy=0.13)


def fin(S, T, P, w):
    stage(S, "vino", 1.3); S.floor_ob.location.z = -0.45; p = empty("p"); cyl(0.80, 0.07, (0, 0, -0.24), mat("#20242d", 0.35, 0.3), p, "z", 80, 0.012); c = chip(p, 0.95, lid=False, at=(0, 0, 0.0)); c.rotation_euler = (math.radians(-32), 0, 0); c.location.z = 0.18
    S.on(lambda t: setattr(p, "rotation_euler", (0, 0, math.radians(-24 + 48 * t / T)))); S.camera((0, 0, 0.05), 3.9, (0, 0), (22, 22), lens=50)
