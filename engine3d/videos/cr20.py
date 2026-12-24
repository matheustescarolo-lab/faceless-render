"""cr20: tsunamis. La ola obedece a la fisica de aguas someras: rapidez = raiz(g * profundidad) y altura = profundidad^(-1/4) (ley de Green).
Datos: NOAA JetStream y NWS (800 km/h, ~1 m en mar abierto, 30-50 km/h en la costa, casi todos < 3 m, extremos > 30 m). El dibujo exagera la altura en mar abierto para que se vea."""
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import world as W
import numpy as np

ARENA = "#e3c48d"
G = lambda x, c, s: np.exp(-((x - c) / s) ** 2)


def hid(o, h):
    o.hide_render = h
    for c in o.children_recursive:
        c.hide_render = h


def nsm(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def rizo(X, Y, t, a=0.008):
    return a * (np.sin(9 * X + 2.1 * t + 3 * Y) + 0.7 * np.sin(-6 * X + 1.7 * t + 7 * Y))


def e0(S, T, P, w):   # el pulso pasa por debajo y el barco apenas sube
    stage(S, "#2b5f86", 1.7); S.floor_ob.location.z = -1.0; box((2.02, 0.92, 0.10), (0, 0, -0.95), mat(ARENA, 0.9), None, bevel=0.02); m = Sea(2.0, 0.9, 130, 12, alpha=0.72); b = ship(None, (0, 0.05, 0), 0.98); lz = mat("naranja", 0.4, emit=2.2, alpha=0.85); p = [box((0.05, 0.86, 1.0), (0, 0, 0), lz, None, bevel=0.01) for _ in range(3)]; t0, t1 = 0.35, T + 0.1; X0 = lambda t: lerp(1.25, -1.25, (t - t0) / (t1 - t0))

    @S.on
    def f(t):
        c = X0(t); z = lambda X, Y: 0.10 + rizo(X, Y, t) + 0.045 * G(X, c, 0.42); m.set(z, -0.90); h = float(0.045 * G(0.0, c, 0.42)); b.location.z = 0.075 + h; b.rotation_euler = (0.015 * math.sin(1.9 * t), 0.012 * math.sin(1.5 * t), 0)
        for k, o in enumerate(p):
            x = c + 0.14 * k; o.location = (x, 0, -0.90 + 0.485); o.scale = (1, 1, 0.97); o.hide_render = abs(x) > 0.96
    S.camera((0, 0, -0.10), 6.3, (16, -10), (13, 12), lens=50); S.tag("EL TSUNAMI PASA ABAJO", lambda t: (max(-0.9, min(0.9, X0(t))), 0.46, -0.78), w("tsunami") - 0.2, side=0, big=True, dy=0.17)


def e1(S, T, P, w):   # viento: solo arriba. tsunami: toda la columna
    stage(S, "petroleo", 1.7); S.floor_ob.location.z = -1.05; box((2.02, 0.62, 0.10), (0, 0, -1.0), mat(ARENA, 0.9), None, bevel=0.02); m = Sea(2.0, 0.6, 130, 8, alpha=0.46); t1 = w("tsunami") - 0.25; Q = []; H = 1.05; top = 0.10
    for i in range(11):
        for j in range(8):
            Q.append((ball(0.026, (0, 0, 0), mat("#ffe9a8" if j else "#ffffff", 0.4, emit=0.8), None, low=True, n=2), 0.86 - 0.172 * i, top - 0.05 - 0.128 * j))
    N_ = [W.cloud((0.55, -0.1, 0.62), 0.30, None, mat("#ffffff", 0.9, emit=0.2), 2)]; R = [W.ribbon([(0.30 - 0.055 * k, 0.0, 0.62 + dz + 0.025 * math.sin(k * 0.7)) for k in range(16)], 0.012, mat("blanco", 0.5, emit=0.6)) for dz in (-0.05, 0.05, 0.15)]

    @S.on
    def f(t):
        q = smooth((t - t1) / 0.6); k, om = 7.5, 5.0; K, OM = 1.5, 2.4; a = 0.050 * (1 - q); A = 0.085 * q; m.set(lambda X, Y: top + a * np.cos(k * X + om * t) + A * np.cos(K * X + OM * t), -0.95)
        for o, x, z in Q:
            d = math.exp(k * (z - top)); f1 = k * x + om * t; f2 = K * x + OM * t; hz = (z + 0.95) / H; o.location = (x - a * d * math.sin(f1) - 0.135 * q * math.sin(f2), 0.24, z + a * d * math.cos(f1) + A * hz * math.cos(f2))
        g = 1 - smooth((t - t1) / 0.35); grow(N_[0], 0.30 * g)
        for i, r in enumerate(R):
            u = (t * 0.9 + i * 0.31) % 1; r(u * g, max(0, u - 0.45)); r.o.hide_render = g < 0.05
    S.camera((0, 0, -0.18), 6.3, (12, -8), (7, 7), lens=50); S.tag("VIENTO: SOLO ARRIBA", lambda t: (0, 0.32, -1.0), w("viento") + 0.1, t1=t1, side=0, big=True, color="blanco", dy=0.13); S.tag("TSUNAMI: TODA EL AGUA", lambda t: (0, 0.32, -1.0), t1 + 0.15, side=0, big=True, dy=0.13)


def e2(S, T, P, w):   # la falla levanta el fondo y el agua de encima
    stage(S, "tierra", 1.7); S.floor_ob.location.z = -1.10; t0 = w("levanta") + 0.05; C = ("#c99a62", "#a9713f", "#7d4e2c"); L = []; U = 0.17
    for k, c in enumerate(C):
        z1, z0 = -0.42 - 0.20 * k, -0.62 - 0.20 * k; z0 = z0 if k < 2 else -1.5; f = lambda z: 0.10 + 0.25 * (z + 0.72)
        W.slab([(1.0, z0), (1.0, z1), (f(z1), z1), (f(z0), z0)], 0.80, mat(c, 0.9)); g = empty("placa"); W.slab([(f(z0) - 0.006, z0), (f(z1) - 0.006, z1), (-1.02, z1), (-1.02, z0)], 0.80, mat(c, 0.9), g); L.append(g)
    W.slab([(0.10 + 0.25 * 0.30 + 0.012, -0.42), (0.10 + 0.25 * 0.30 - 0.012, -0.42), (0.10 - 0.25 * 0.78 - 0.012, -1.5), (0.10 - 0.25 * 0.78 + 0.012, -1.5)], 0.815, mat("#ff5a1f", 0.4, emit=3.0)); m = Sea(1.99, 0.79, 140, 10, alpha=0.80); bk = 0.10 + 0.25 * 0.30

    @S.on
    def f(t):
        u = max(0.0, t - t0); q = smooth(u / 0.28)
        for g in L:
            g.location = (0.25 * U * q, 0, U * q)
        c = 0.62; s = 0.26; xc = bk - 0.42; fr = lambda X: -0.42 + U * q * (0.5 - 0.5 * np.tanh((X - bk - 0.25 * U * q) * 60)); h = lambda X: 0.62 * U * q * (0.5 * G(X, xc - c * u, s) + 0.5 * G(X, xc + c * u, s)) * 1.6
        m.set(lambda X, Y: 0.28 + rizo(X, Y, t, 0.005) + h(X), fr)
    S.camera((0, 0, -0.24), 6.3, (16, -8), (10, 10), lens=50); S.tag("SISMO", lambda t: (0.05, 0.42, -0.80), w("sismo"), t1=t0 + 0.4, side=0, big=True, color="rojo", dy=0.18); S.tag("EL FONDO SUBE", lambda t: (-0.45, 0.42, -0.60), t0 + 0.45, side=0, big=True, dy=0.20)


def e3(S, T, P, w):   # la ola y el avion van a la misma velocidad; lo demas pasa de largo
    stage(S, "azul", 1.8); S.floor_ob.location.z = -1.02; m = Sea(2.1, 0.9, 130, 12, alpha=0.92); a = W.airliner(None, s=0.62); a.location = (0, 0, 0.52); dr = drums(None, 3, 0.125, 0.18, 0.20, (0, 0.62, -0.62)); t0, t1 = 0.2, w("800") + 0.1; N_ = [(W.cloud((0, y, z), k, None, mat("#ffffff", 0.95, emit=0.25), sd), x) for x, y, z, k, sd in ((0.0, -1.1, 0.80, 0.34, 1), (1.6, -1.3, 0.30, 0.28, 2), (3.0, -0.9, 0.95, 0.30, 4))]; B = []
    for k in range(3):
        e = empty("boya"); lathe([(0.0, -0.05), (0.075, -0.03), (0.085, 0.02), (0.05, 0.05), (0.022, 0.16), (0.0, 0.17)], mat("rojo", 0.4, coat=0.5), e, 24, rot=(math.pi / 2, 0, 0), closed=False); B.append((e, k * 0.9, -0.15 if k % 2 else 0.12))
    v = 1.05

    @S.on
    def f(t):
        z = lambda X, Y: -0.30 + rizo(X + 0, Y, t * 1.0 + v * t * 4, 0.006) + 0.15 * G(X, 0.05, 0.30); m.set(z, -0.92); W.fans(a, t); a.location.z = 0.52 + 0.012 * math.sin(2 * t); a.rotation_euler = (0.03 * math.sin(1.3 * t), 0, 0); dr(800 * smooth((t - t0) / (t1 - t0)))
        for o, x in N_:
            o.location.x = -2.3 + ((x + 0.8 * v * t) % 4.6)
        for o, x, y in B:
            p = -1.35 + ((x + v * t) % 2.7); o.location = (p, y, -0.28 + 0.15 * float(G(p, 0.05, 0.30))); grow(o, smooth((1.0 - abs(p)) / 0.15))
    S.camera((0, 0, 0.0), 6.5, (12, -8), (8, 8), lens=50); S.tag("+800 KM/H", lambda t: (0, 0.80, -0.80), t1, side=0, big=True, dy=0.13)


def flecha(p, q, m, r=0.012):
    """cota con dos puntas entre p y q."""
    p, q = Vector(p), Vector(q); d = (q - p).normalized(); tube([tuple(p + d * 0.05), tuple(q - d * 0.05)], r, m, None, smooth_path=False); g = []
    for a, s in ((p, 1), (q, -1)):
        o = cyl(r * 3.2, 0.075, a + d * s * 0.0375, m, None, "z", 24, r2=0.001); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (-d * s).to_track_quat("Z", "Y"); g.append(o)
    return g


def e4(S, T, P, w):   # muy larga y muy baja
    stage(S, "verde", 1.7); S.floor_ob.location.z = -0.78; box((2.12, 0.92, 0.08), (0, 0, -0.74), mat(ARENA, 0.9), None, bevel=0.02); m = Sea(2.1, 0.9, 150, 12, alpha=0.90); e = empty("boya"); lathe([(0.0, -0.07), (0.12, -0.05), (0.135, 0.02), (0.08, 0.07), (0.035, 0.27), (0.0, 0.28)], mat("rojo", 0.4, coat=0.5), e, 32, rot=(math.pi / 2, 0, 0), closed=False); ball(0.035, (0, 0, 0.31), mat("amarillo", 0.4, emit=2.5), e, low=True, n=3)
    r = empty("regla", None, (-0.36, 0.30, 0)); box((0.075, 0.03, 0.34), (0, 0, 0.17 - 0.115), mat("amarillo", 0.4), r, bevel=0.005); [box((0.05 if k % 5 == 0 else 0.03, 0.006, 0.006), (0.012 if k % 5 == 0 else 0.022, 0.017, -0.10 + 0.032 * k), mat("negro", 0.5), r, bevel=0) for k in range(10)]; A = 0.055; t1 = w("cientos") - 0.1; nar = mat("naranja", 0.4, emit=1.2); ob0 = set(S.sc.objects); flecha((1.0, 0.52, -0.30), (-1.0, 0.52, -0.30), nar); fl = [o for o in S.sc.objects if o not in ob0]

    @S.on
    def f(t):
        q = lambda X: A * np.cos(math.pi * X + 1.35 * t); m.set(lambda X, Y: 0.02 + rizo(X, Y, t, 0.004) + q(X), -0.70); e.location = (0.12, 0.05, 0.05 + float(q(np.float64(0.12)))); e.rotation_euler = (0.04 * math.sin(2 * t), 0.05 * math.sin(1.6 * t), 0)
        for o in fl:
            o.hide_render = t < t1
    S.camera((0, 0, -0.10), 6.4, (12, -8), (12, 11), lens=50); S.tag("SOLO 1 METRO", lambda t: (-0.36, 0.30, 0.23), w("1") - 0.1, side=0, big=True, color="amarillo", dy=-0.02); S.tag("CIENTOS DE KILÓMETROS", lambda t: (0, 0.52, -0.30), t1 + 0.1, side=0, big=True, dy=0.22)


def e5(S, T, P, w):   # tres profundidades: la rapidez es la raiz de la profundidad
    stage(S, "morado", 1.8); S.floor_ob.location.z = -1.12; D = (0.64, 0.29, 0.075); Z = (0.64, -0.29, -0.87); C = ("#4aa8ea", "#45bfae", "#86d3a0"); M_ = []; v0 = 1.9 / 1.55; t0 = 0.35
    for d, z, c in zip(D, Z, C):
        box((2.06, 0.62, 0.05), (0, 0, z - d - 0.028), mat(ARENA, 0.9), None, bevel=0.01); s = Sea(2.0, 0.56, 130, 8, top=c, side=c, alpha=0.80); M_.append((s, d, z)); b = ball(0.055, (0, 0, 0), mat("naranja", 0.35, emit=0.7, coat=0.6), None); M_[-1] += (b,)
        [box((0.035, 0.05, z - d - 0.05 + 1.12), (x, -0.24, (z - d - 0.05 - 1.12) / 2), steel("hierro"), None, bevel=0.004) for x in (-0.97, 0.97)] if d > 0.6 else None

    @S.on
    def f(t):
        for s, d, z, b in M_:
            v = v0 * math.sqrt(d / D[0]); c = 0.90 - v * max(0.0, t - t0); q = lambda X: 0.075 * G(X, c, 0.14) * (1 - smooth((-c - 0.90) / 0.25)); s.set(lambda X, Y: z + q(X), z - d); x = max(-0.90, c); b.location = (x, 0.05, z + float(q(np.float64(x))) + 0.045)
    S.camera((0, 0, -0.18), 6.7, (12, -6), (9, 9), lens=50); S.tag("HONDO: RÁPIDO", lambda t: (0.55, 0.30, Z[0] - 0.62), w("hondo"), side=0, big=True, dy=0.055); S.tag("BAJO: LENTO", lambda t: (0.3, 0.32, Z[2] - 0.10), w("rapido"), side=0, big=True, color="verde", dy=0.12)


def playa(z0=0.0, h0=0.62, h1=0.035, xa=0.45, xb=-0.72, n=400):
    """fondo del mar en rampa y tiempo de viaje exacto tau(x) = integral dx / raiz(g h)."""
    x = np.linspace(1.1, -1.1, n); h = np.where(x > xa, h0, np.where(x < xb, h1, h1 + (h0 - h1) * ((x - xb) / (xa - xb)) ** 1.25)); h = np.maximum(h, h1); g = 0.72; c = np.sqrt(g * h); tau = np.concatenate([[0], np.cumsum(np.abs(np.diff(x)) * 0.5 * (1 / c[1:] + 1 / c[:-1]))]); xr, hr, tr = x[::-1], h[::-1], tau[::-1]
    return (lambda X: z0 - np.interp(X, xr, hr)), (lambda X: np.interp(X, xr, hr)), (lambda X: np.interp(X, xr, tr)), (lambda t: float(np.interp(t, tau, x)))


def costa(S, fondo, zb=-1.0, d=0.8, palmas=True, z0=0.0):
    pts = [(1.05, zb)] + [(float(x), float(fondo(np.float64(x)))) for x in np.linspace(1.05, -0.80, 40)] + [(-0.92, z0 + 0.05), (-1.0, z0 + 0.13), (-1.22, z0 + 0.16), (-1.22, zb)]; W.slab(pts, d, mat(ARENA, 0.95))
    if palmas:
        palm(None, (-1.10, 0.15, z0 + 0.14), 0.42, 2); cottage(None, (-1.09, -0.20, z0 + 0.145), 0.17, "crema", "rojo", 0.3)


def e6(S, T, P, w):   # el velocimetro cae mientras la ola sube la rampa
    stage(S, "vino", 1.8); z0 = -0.28; S.floor_ob.location.z = -1.05; fo, hh, tau, xt = playa(z0); costa(S, fo, -0.99, 0.8, True, z0); m = Sea(d=0.79, nx=150, ny=8, alpha=0.86, x0=(1.045, -0.84)); g, ag = gauge(None, 900, 100, 0.52, (0, -0.05, 0.60)); [box((0.04, 0.04, 1.5), (x, -0.45, -0.30), steel("hierro"), None, bevel=0.006) for x in (-0.2, 0.2)]; t0, t1 = 0.15, w("50") + 0.15; ta, tb = float(tau(np.float64(0.80))), float(tau(np.float64(-0.70))); h1 = 0.035

    @S.on
    def f(t):
        s = ta + (tb - ta) * max(0.0, (t - t0) / (t1 - t0)); x = xt(s); h = float(hh(np.float64(x))); A = 0.055 * (0.62 / hh(m.X)) ** 0.25; m.set(lambda X, Y: z0 + A * np.exp(-((tau(X) - s) / 0.20) ** 2) * (1 - 0.9 * nsm((-X - 0.70) / 0.12)), lambda X: np.minimum(fo(X), z0 - 0.003)); k = (math.sqrt(h) - math.sqrt(h1)) / (math.sqrt(0.62) - math.sqrt(h1)); ag(50 + 750 * cl(k) + 3 * math.sin(20 * t))
        f.x = x; f.z = z0 + 0.055 * (0.62 / h) ** 0.25
    f(0.0); S.camera((-0.05, 0, 0.0), 6.7, (10, -8), (8, 8), lens=50); S.tag("FRENA A 50 KM/H", lambda t: (-0.10, 0.42, -0.95), w("50") - 0.1, side=0, big=True, dy=0.12)


def e7(S, T, P, w):   # las crestas se juntan y crecen (ley de Green)
    stage(S, "petroleo", 1.8); z0 = 0.02; S.floor_ob.location.z = -0.86; fo, hh, tau, xt = playa(z0, 0.62, 0.030); costa(S, fo, -0.80, 0.9, True, z0); m = Sea(d=0.89, nx=220, ny=8, alpha=0.88, x0=(1.045, -0.86)); dt = 0.62; F_ = [box((0.012, 0.90, 1.0), (0, 0, 0), mat("naranja", 0.4, emit=1.4, alpha=0.75), None, bevel=0) for _ in range(6)]; A0 = 0.075; v = 0.52

    @S.on
    def f(t):
        s = 1.15 + v * t; amp = A0 * (0.62 / hh(m.X)) ** 0.25 * (1 + 0.55 * nsm((0.25 - hh(m.X)) / 0.25)); z = sum(np.exp(-((tau(m.X) - (s - k * dt)) / 0.15) ** 2) for k in range(6)); lim = 1 - 0.85 * nsm((-m.X - 0.70) / 0.12); m.set(lambda X, Y: z0 + amp * z * lim, lambda X: np.minimum(fo(X), z0 - 0.003))
        for k, o in enumerate(F_):
            q = s - k * dt; x = xt(q) if 0 < q < float(tau(np.float64(-0.70))) else None; o.hide_render = x is None or x > 1.0
            if x is not None:
                h = float(hh(np.float64(x))); o.location = (x, 0.006, z0 - h / 2); o.scale = (1, 1, h)
    S.camera((-0.05, 0, -0.18), 6.6, (14, -8), (10, 9), lens=50); S.tag("ATRÁS SIGUE LLEGANDO", lambda t: (0.55, 0.46, -0.66), w("atras"), t1=w("amontona") - 0.1, side=0, big=True, color="blanco", dy=0.15); S.tag("LA OLA CRECE", lambda t: (-0.50, 0.46, -0.66), w("ola") - 0.2, side=0, big=True, dy=0.15)


def e8(S, T, P, w):   # 3 m contra 30 m, a escala
    stage(S, "grafito", 1.8); z0 = -1.0; S.floor_ob.location.z = z0; u = 1.55 / 30; box((2.15, 0.9, 0.03), (0, 0, z0 + 0.015), mat("#6f9a5b", 0.9), None, bevel=0.01); z = z0 + 0.03; building(None, (-0.18, -0.08, z), 30 * u, 10, 0.44); cottage(None, (0.42, 0.05, z), 6 * u, "crema", "rojo", 0.15); worker(None, (0.64, 0.30, z), 1.7 * u / 0.425, "naranja", "naranja"); a = Sea(d=0.62, nx=40, ny=12, alpha=0.80, x0=(1.05, 0.74)); b = Sea(d=0.62, nx=60, ny=14, alpha=0.74, x0=(-0.54, -1.07)); fa = Sea(d=0.625, nx=40, ny=12, top="#f4fbff", side="#f4fbff", alpha=0.93, x0=(1.052, 0.738)); fb = Sea(d=0.625, nx=60, ny=14, top="#f4fbff", side="#f4fbff", alpha=0.93, x0=(-0.538, -1.072)); t0, t1 = w("3") - 0.45, w("extremos") - 0.05; t2 = w("30") + 0.05
    r = empty("regla", None, (-0.47, 0.34, z)); [box((0.045 if k % 10 else 0.10, 0.012, 0.010), (0, 0, k * u), mat("amarillo", 0.4, emit=0.6), r, bevel=0) for k in range(0, 31, 5)]; box((0.012, 0.012, 30 * u), (-0.03, 0, 15 * u), mat("amarillo", 0.4, emit=0.6), r, bevel=0)

    @S.on
    def f(t):
        h1 = 3 * u * smooth((t - t0) / 0.6); h2 = 30 * u * smooth((t - t1) / (t2 - t1)); a.o.hide_render = h1 < 0.002; b.o.hide_render = h2 < 0.004; fa.o.hide_render = h1 < 0.05; fb.o.hide_render = h2 < 0.05; za = lambda X, Y: z + h1 * (0.55 + 0.45 * nsm((X - 0.74) / 0.14)) + rizo(X, Y, 2 * t, 0.004) * (h1 > 0.05); zb = lambda X, Y: z + h2 * (0.80 + 0.20 * np.sqrt(nsm((-X - 0.54) / 0.24))) + rizo(X * 2.2, Y * 1.8, 2 * t, 0.016) * min(1, h2)
        a.set(za, z); b.set(zb, z); fa.set(lambda X, Y: za(X, Y) + 0.004, lambda X: za(X, 0.31) - 0.018 - 0.010 * np.sin(50 * X + 3 * t)); fb.set(lambda X, Y: zb(X, Y) + 0.006, lambda X: zb(X, 0.31) - 0.055 - 0.022 * np.sin(38 * X + 3 * t) - 0.012 * np.sin(71 * X - 2 * t))
    S.camera((0, 0, -0.18), 6.7, (12, -8), (8, 8), lens=50); S.tag("3 METROS", lambda t: (0.88, 0.32, z0), t0 + 0.4, t1=t2 - 0.35, side=0, big=True, color="azul", dy=0.13); S.tag("MÁS DE 30 METROS", lambda t: (-0.70, 0.32, z0), t2 - 0.3, side=0, big=True, color="rojo", dy=0.13)


def e9(S, T, P, w):   # entra como inundacion que no para
    stage(S, "azul", 1.8); z0 = -0.62; S.floor_ob.location.z = z0 - 0.12; box((2.2, 1.5, 0.12), (0, 0, z0 - 0.06), mat("#7aa565", 0.9), None, bevel=0.02); box((2.2, 0.34, 0.012), (0, 0.42, z0 + 0.002), mat("asfalto", 0.9), None, bevel=0); [box((0.14, 0.022, 0.004), (0.95 - 0.27 * k, 0.42, z0 + 0.010), mat("blanco", 0.6), None, bevel=0) for k in range(8)]
    for x, y, s, c, r, q in ((0.66, -0.18, 0.46, "crema", "rojo", 0.05), (0.05, -0.22, 0.50, "#bcd7e6", "#7d4b36", -0.05), (-0.60, -0.16, 0.45, "#f0c9a0", "#3f6f8f", 0.06)):
        cottage(None, (x, y, z0), s, c, r, q)
    [palm(None, (x, y, z0), h, sd) for x, y, h, sd in ((0.36, -0.42, 0.74, 1), (-0.30, -0.45, 0.80, 4), (-0.95, -0.30, 0.66, 3), (0.99, -0.42, 0.70, 6))]; m = Sea(2.19, 1.49, 160, 26, alpha=0.84); t0 = w("entra") - 0.7; foam = Sea(2.19, 1.49, 160, 26, top="#f4fbff", side="#f4fbff", alpha=0.93)

    @S.on
    def f(t):
        u = max(0.0, t - t0); fr = 1.35 - 1.15 * u; L = 0.075 + 0.045 * u; h = lambda X, Y: L * (1 / (1 + np.exp(-(X - fr - 0.05 * np.sin(5 * Y + 2 * t)) * 16))); hid(m.o, u <= 0); hid(foam.o, u <= 0); m.set(lambda X, Y: np.where(h(X, Y) < 0.006, z0 - 0.02, z0 + h(X, Y) + 0.35 * rizo(X, Y, 2 * t, 0.012) * (h(X, Y) > 0.03)), z0 - 0.03); q = lambda X, Y: np.exp(-((X - fr - 0.05 * np.sin(5 * Y + 2 * t) + 0.09) / 0.07) ** 2); foam.set(lambda X, Y: np.where(q(X, Y) > 0.12, z0 + h(X, Y) + 0.022 * q(X, Y) + 0.006 * np.sin(40 * X + 31 * Y), z0 - 0.02), z0 - 0.03)
    S.camera((0, 0, -0.32), 6.6, (14, -8), (22, 20), lens=50); S.tag("SUBE Y NO PARA", lambda t: (0, 0.75, z0 - 0.08), w("inundacion"), side=0, big=True, dy=0.13)


def e10(S, T, P, w):   # el mar se va y deja el fondo a la vista
    stage(S, "tierra", 1.8); S.floor_ob.location.z = -0.86; bz = lambda x: -0.64 + 0.38 * smooth((0.95 - x) / 1.9) ; pts = [(1.08, -0.80)] + [(1.08 - 2.16 * k / 40, bz(1.08 - 2.16 * k / 40)) for k in range(41)] + [(-1.08, -0.80)]; W.slab(pts, 1.3, mat(ARENA, 0.95)); m = Sea(2.15, 1.29, 160, 16, alpha=0.86); t0, t1 = w("retira") - 0.3, w("vista") + 0.1; import random
    r = random.Random(6)
    for k in range(15):
        x, y = r.uniform(-0.15, 0.80), r.uniform(-0.55, 0.55); s = r.uniform(0.03, 0.085); ball(s, (x, y, bz(x) + s * 0.3), mat(r.choice(["#8a8178", "#6f6a66", "#a39789"]), 0.9), None, (1.2, 1, 0.7), low=True, n=1)
    for x, y, c, a in ((0.42, 0.30, "#e8573f", 0.3), (0.05, 0.46, "#f0913a", 1.0), (0.62, 0.02, "#d94f86", 0.6)):
        s5 = [(0.085 * (1 if k % 2 == 0 else 0.42) * math.sin(math.pi * k / 5 + a), 0.085 * (1 if k % 2 == 0 else 0.42) * math.cos(math.pi * k / 5 + a)) for k in range(10)]; plate([s5], 0.026, mat(c, 0.7), None, 0.006, at=(x, y, bz(x) + 0.016), rot=(-math.pi / 2, 0, 0))
    F_ = [(fish(None, (x, y, bz(x) + 0.045), 0.24, c), i) for i, (x, y, c) in enumerate(((0.25, 0.12, "naranja"), (0.72, 0.36, "azul"), (-0.10, 0.22, "amarillo")))]; b = empty("lancha", None, (0.12, -0.28, 0)); loft([(-0.30, 0.10, 0.01, 0.05), (-0.22, 0.075, 0.075, 0.075), (0.0, 0.065, 0.11, 0.075), (0.22, 0.07, 0.10, 0.075), (0.26, 0.075, 0.09, 0.07)], mat("#2f7de1", 0.4, coat=0.5), b, 20, 0); box((0.40, 0.165, 0.02), (0.0, 0, 0.128), mat("#e9d3a6", 0.7), b, bevel=0.005); [box((0.05, 0.20, 0.02), (x, 0, 0.145), mat("madera", 0.6), b, bevel=0.004) for x in (-0.08, 0.12)]; palm(None, (-0.93, -0.30, bz(-0.93)), 0.72, 2); palm(None, (-0.78, -0.50, bz(-0.78)), 0.55, 5)

    @S.on
    def f(t):
        q = smooth((t - t0) / (t1 - t0)); L = lerp(-0.355, -0.597, q); B = lambda X: np.array([bz(float(x)) for x in X[::17]]).repeat(17); bb = B(m.X); lv = L + rizo(m.X, m.Y, 2 * t, 0.004) + 0.02 * np.sin(4 * m.Y + 2 * t) * 0.3; m.set(lambda X, Y: np.where(lv > bb, lv, bb - 0.012), lambda X: bb - 0.014); b.location.z = max(L - 0.02, bz(0.12) - 0.005); b.rotation_euler = (0.16 * smooth((q - 0.5) / 0.3), 0.02 * math.sin(3 * t) * (1 - q) + 0.05 * q, 0)
        for o, i in F_:
            j = max(0.0, math.sin(9 * t + 2 * i)) * smooth((q - 0.75) / 0.2); o.location.z = bz(o.location.x) + 0.028 + 0.05 * j; o.rotation_euler = (1.35 * smooth((q - 0.5) / 0.3), 0.25 * j, 0.4 * i)
    S.camera((0, 0, -0.36), 6.7, (16, -8), (24, 22), lens=50); S.tag("EL MAR SE RETIRA", lambda t: (0.2, 0.66, -0.70), w("retira"), side=0, big=True, color="rojo", dy=0.14)


def e11(S, T, P, w):   # subir al cerro
    stage(S, "verde", 1.8); z0 = -0.92; S.floor_ob.location.z = z0; K = 7; ST = [(0.62 - 0.24 * k, z0 + 0.10 + 0.20 * k) for k in range(K)]; pts = [(1.08, z0)] + [(1.08, z0 + 0.03), (0.76, z0 + 0.03)]
    for x, z in ST:
        pts += [(x + 0.12, z), (x - 0.12, z)]
    pts += [(-1.08, ST[-1][1]), (-1.08, z0)]; W.slab(pts, 0.34, mat("#c9a878", 0.9)).location.y = 0.22; cerro = [(1.08, z0), (0.72, z0 + 0.10), (0.40, z0 + 0.42), (0.10, z0 + 0.66), (-0.25, z0 + 0.98), (-0.62, z0 + 1.30), (-0.80, z0 + 1.32), (-1.08, z0 + 1.34), (-1.08, z0)]; c = W.slab(cerro, 0.62, mat("#6fa257", 0.95)); c.location.y = -0.27; [palm(None, (x, -0.25, z), h, sd) for x, z, h, sd in ((0.28, z0 + 0.50, 0.40, 2), (-0.22, z0 + 0.93, 0.36, 5))]; m = Sea(d=1.1, nx=30, ny=12, alpha=0.90, x0=(1.45, 0.86)); t0, t1 = w("sube") - 0.25, T - 0.15; L = [worker(None, (0, 0.22, 0), s, c_, c_) for s, c_ in ((0.62, "naranja"), (0.62, "azul"), (0.44, "amarillo"))]; X_ = [0.80] + [x for x, _ in ST[:-1]] + [ST[-1][0] - 0.12]; Z_ = [z0 + 0.03] + [z for _, z in ST]
    p = empty("letrero", None, (0.88, 0.52, z0)); cyl(0.016, 0.80, (0, 0, 0.40), steel(), p, "z", 16); box((0.36, 0.03, 0.36), (0, 0.02, 0.80), mat("#1f6fd0", 0.45), p, bevel=0.02); wt = mat("blanco", 0.5, emit=0.3); mesh("fl", [(0.02, 0.040, 0.90), (-0.13, 0.040, 0.93), (-0.10, 0.040, 0.78), (-0.055, 0.040, 0.825)] , [(0, 1, 2)], wt, p); tube([(0.12, 0.040, 0.68), (-0.075, 0.040, 0.87)], 0.014, wt, p, smooth_path=False); tube([(0.14 - 0.035 * k, 0.040, 0.665 + 0.012 * math.sin(k * 1.6)) for k in range(9)], 0.009, mat("#9fe0ff", 0.4, emit=0.4), p)

    @S.on
    def f(t):
        m.set(lambda X, Y: z0 + 0.045 + rizo(X, Y, 2 * t, 0.008), z0 + 0.002); n = len(X_) - 1
        for i, o in enumerate(L):
            v = cl((t - t0) / (t1 - t0) * (1 + 0.32 * 1) - 0.16 * i) * (n - (0.0 if i == 0 else 0.62 * i)); k = min(n - 1, int(v)); q = v - k; a = smooth(q); o.location = (lerp(X_[k], X_[k + 1], a) + 0.0, 0.22, lerp(Z_[k], Z_[k + 1], smooth(q / 0.55)) + 0.05 * math.sin(math.pi * q) * (v > 0))
    S.camera((0, 0, -0.10), 6.8, (14, -8), (9, 9), lens=50); S.tag("NO TE ACERQUES", lambda t: (1.0, 0.5, z0), w("no"), t1=t0 + 0.1, side=0, big=True, color="rojo", dy=0.13); S.tag("LUGAR ALTO", lambda t: (-0.94, 0.3, ST[-1][1] + 0.28), w("lugar") - 0.1, side=0, big=True, color="verde", dy=0.0)


def fin(S, T, P, w):   # que fenomeno sigue
    stage(S, "morado", 1.7); S.floor_ob.location.z = -0.86; q = empty("todo"); cyl(1.02, 0.10, (0, 0, -0.79), mat("#20242d", 0.35, 0.3), q, "z", 90, 0.015); volcano(q, (0.44, -0.12, -0.74), 0.86); g, tw = twister(q, (-0.52, -0.05, -0.74), 0.98); hu = Smoke((0.44, -0.12, -0.02), q, 7, 0.055, "#5a5560"); n = W.cloud((0.02, 0.48, -0.26), 0.34, q, mat("#c9d2de", 0.95), 5); ry = empty("rayo", q, (0.02, 0.48, -0.24)); m = mat("amarillo", 0.3, emit=4.0); W.slab([(0.05, 0.0), (-0.05, 0.0), (0.0, -0.17), (-0.055, -0.17), (0.055, -0.46), (0.025, -0.24), (0.075, -0.24)], 0.035, m, ry)

    @S.on
    def f(t):
        q.rotation_euler = (0, 0, math.radians(-16 + 32 * t / T)); tw(t); hu(t, 0.35, 0.65); grow(ry, 1.0 if (t % 1.3) > 0.22 else 0.001) if False else None; n.location.z = -0.26 + 0.012 * math.sin(2 * t); ry.location.z = -0.24 + 0.012 * math.sin(2 * t)
    S.camera((0, 0, -0.18), 5.7, (0, 0), (14, 14), lens=50)
