"""cr16c: formato corto de cr16 (Salar de Uyuni). Pregunta y respuesta en la primera toma; bucle es la MISMA toma en tiempo negativo.
Costra de c4 a escala: 10 m contra una persona de 1.70 y una camioneta. Medidas y modelos del resto: ver cr16.py."""
from cr16 import *  # noqa: F403
import cr16 as L

T0 = 4.2              # duracion aproximada de c0: solo fija la velocidad de la camara


def toma(S, off, T, t1=99.0):   # el satelite barre el salar con pulsos laser; off = segundo global en que empieza la escena
    z0 = -0.66; salar(S, "azul", z0, n=17); s = satellite(None, 0.86); hz = cyl(0.40, 1.0, (0, 0, 0), mat("#39ff9a", 0.4, emit=0.8, alpha=0.20), None, "z", 48, r2=0.03); G = mat("#39ff9a", 0.3, emit=6.0); zt = 0.62; D = [cyl(0.032, 0.18, (0, 0, 0), G, None, "z", 16, 0.008) for _ in range(3)]
    R = [lathe([(1.0, -0.004), (1.0, 0.004), (0.90, 0.004), (0.90, -0.004)], mat("#39ff9a", 0.3, emit=2.5), empty("aro", None, (0, 0, z0 + 0.022)), 64, rot=(math.pi / 2, 0, 0)) for _ in range(3)]; j, ru = jeep(None, (0, 0.62, z0), 0.30, "rojo"); hz.scale = (1, 1, zt - z0); P = 0.75

    @S.on
    def f(t):
        g = t + off; x = 0.16 - 0.085 * g; s.location = (x, 0, 0.92 + 0.02 * math.sin(2.1 * g)); s.rotation_euler = (0.03 * math.sin(1.7 * g), 0, 0.35 + 0.05 * math.sin(1.3 * g)); hz.location = (x, 0, (zt + z0) / 2)
        for i in range(3):
            u = (g / P + i / 3) % 1; D[i].location = (x, 0, lerp(zt, z0 + 0.09, u)); q = (g / P + i / 3 + 0.02) % 1; R[i].parent.location.x = x; grow(R[i], 0.62 * q); R[i].hide_render = q > 0.93
        d = 0.66 + 0.24 * g; j.location.x = 0.66 - 0.24 * g; ru(d * -1 + 1.32)
    az = lambda g: 16 - 24 * g / T0
    S.camera((0, 0, 0.10), 6.0, (az(off), az(off + T)), (12, 12), lens=50); p = lambda t: (0.1, 1.1, z0); S.tag("LÁSER DE LA NASA", p, -0.35 - off, t1=t1, side=0, big=True, color="verde", dy=0.16); S.tag("POR PLANO", p, t1 + 0.05, side=0, big=True, dy=0.16)


def c0(S, T, P, w):
    toma(S, 0.0, T, w("plano") - 0.12)


def c1(S, T, P, w):
    L.e3(S, T, P, w)


def c2(S, T, P, w):   # un metro junto a una persona de 1.70, a escala
    salar(S, "petroleo", -0.75, 1.5); h = 0.80; z0 = -0.75; persona(None, (0.34, 0.0, z0), h, "naranja").rotation_euler = (0, 0, -0.25); r = empty("metro", None, (-0.28, 0.05, z0)); t1 = w("menos") + 0.1; box((0.17, 0.05, h), (0, 0, h / 2), mat("amarillo", 0.4, coat=0.4), r, bevel=0.008)
    for k in range(1, 20):
        q = 0.10 if k % 10 == 0 else 0.07 if k % 2 == 0 else 0.045; box((q, 0.006, 0.006), (0.085 - q / 2, 0.027, h * k / 20), mat("negro", 0.5), r, bevel=0)
    text3d("1 m", 0.075, mat("negro", 0.5), r, (-0.035, 0.028, h * 0.92), 0.004); ln = box((3.6, 0.010, 0.010), (0, -0.30, z0), mat("rojo", 0.4, emit=1.2), None, bevel=0)

    @S.on
    def f(t):
        u = max(0.02, smooth((t + 0.2) / (t1 + 0.2))); r.scale = (1, 1, u); ln.location.z = z0 + h * u
    S.camera((0, 0, -0.08), 5.0, (14, -10), (8, 7), lens=50); S.tag("MENOS DE 1 METRO", lambda t: (-0.28, 0.10, z0 + 0.03), w("menos") - 0.1, side=0, big=True, color="amarillo", dy=0.17); S.tag("EN TODO EL SALAR", lambda t: (0, 0.9, z0), 0.1, t1=w("menos") - 0.15, side=0, color="blanco", dy=0.14)


def c3(S, T, P, w):
    L.e2(S, T, P, con(w, secarse=w("seco")))


def c4(S, T, P, w):   # corte de la costra: 10 m a escala
    stage(S, "petroleo", 1.7); S.floor_ob.location.z = -1.05; k = 0.115; H = 10 * k; z0 = -0.72; zt = z0 + H; import random
    r = random.Random(4); x0, x1 = -1.02, 0.62; box((x1 - x0, 0.90, 0.30), ((x0 + x1) / 2, 0, z0 - 0.15), mat("#5b4030", 0.95), None, bevel=0.01); z = z0
    for i, h in enumerate((1.6, 1.1, 1.9, 1.3, 1.7, 1.2, 1.2)):       # capas de sal: suman 10
        box((x1 - x0 - 0.012 * (i % 2), 0.90 - 0.012 * (i % 2), h * k), ((x0 + x1) / 2, 0, z + h * k / 2), mat(("#f6f8fa", "#e3e7ea", "#eef0ee", "#dfe3e8")[i % 4], 0.7), None, bevel=0.006); z += h * k
    for _ in range(46):                                                # cristales en el corte
        ball(r.uniform(0.010, 0.026), (r.uniform(x0 + 0.05, x1 - 0.05), 0.448, r.uniform(z0 + 0.05, zt - 0.05)), mat("#ffffff", 0.15, coat=1.0), None, (1, 0.5, 1), low=True, n=1)
    g = hexes(None, 5, 3, 0.10, zt + 0.001, at=((x0 + x1) / 2, 0, 0), ridge=0.008)
    for o in g.children:
        for v in o.data.vertices:
            v.co.x, v.co.y = cl(v.co.x, -(x1 - x0) / 2, (x1 - x0) / 2), cl(v.co.y, -0.45, 0.45)
    persona(None, (0.30, 0.20, zt), k, "naranja"); j, ru = jeep(None, (0, -0.05, zt), 0.30, "rojo"); xr = 0.84; N = mat("naranja", 0.4, emit=0.8); b = cyl(0.016, 1.0, (0, 0, 0), N, None, "z", 16); t0 = 0.15; t1 = w("metros")
    M_ = [box((0.16 if i in (0, 10) else 0.09, 0.02, 0.012), (xr, 0.40, zt - i * k), N, None, bevel=0) for i in range(11)]

    @S.on
    def f(t):
        u = smooth((t - t0) / (t1 - t0)); h = max(0.001, H * u); b.scale = (1, 1, h); b.location = (xr, 0.40, zt - h / 2); [setattr(o, "hide_render", u * 10 < i - 0.01) for i, o in enumerate(M_)]; j.location.x = -0.30 - 0.10 * t; ru(-0.30 - 0.10 * t)
    S.camera((0, 0, -0.08), 6.3, (16, -8), (12, 10), lens=50); S.tag("+10 METROS DE SAL", lambda t: (0, 0.46, z0 + 0.10), w("10") - 0.1, side=0, big=True, dy=0.17)


def c5(S, T, P, w):   # la lluvia y el espejo
    L.e6(S, T, P, w); import random
    r = random.Random(2); A = mat("#dff1ff", 0.2, emit=0.6, alpha=0.75); D = [(cyl(0.0045, 0.15, (0, 0, 0), A, None, "z", 6), r.uniform(-1.4, 1.4), r.uniform(-1.6, 1.0), r.random()) for _ in range(90)]; t1 = w("espejo") - 0.5

    @S.on
    def f(t):
        for o, x, y, u in D:
            q = (u + 1.5 * t); o.location = (x, y, 1.75 - 2.2 * (q % 1)); o.hide_render = t > t1 and math.floor(q) > math.floor(u + 1.5 * t1)


def c6(S, T, P, w):   # cuadricula medida con GPS: la camioneta deja un punto en cada cruce
    z = -0.55; salar(S, "verde", z, 1.6); g, ru = jeep(None, (0, 0.35, z), 0.62, "azul"); cyl(0.02, 0.26, (0.10, 0, 1.05), steel(), g, "z", 16); lathe([(0.0, 0.0), (0.15, 0.0), (0.15, 0.03), (0.09, 0.09), (0.0, 0.11)], mat("blanco", 0.4, coat=0.5), g, 40, at=(0.10, 0, 1.17), rot=(math.pi / 2, 0, 0), closed=False); C = mat("amarillo", 0.4, emit=0.9)
    for y in (-0.95, -0.30, 0.35, 1.0):
        box((3.4, 0.014, 0.008), (0, y, z + 0.022), C, None, bevel=0)
    for i in range(-3, 4):
        box((0.014, 2.0, 0.008), (0.5 * i, 0.02, z + 0.022), C, None, bevel=0)
    x = lambda t: 0.85 - 1.25 * t / T; B = [(ball(0.055, (0.5 * i, y, z + 0.05), mat("#39ff9a", 0.3, emit=2.0), None), 0.5 * i, y) for i in range(-3, 4) for y in (-0.95, -0.30, 0.35, 1.0)]

    @S.on
    def f(t):
        g.location.x = x(t); ru(x(t))
        for o, px, y in B:
            t0 = (0.85 - px + (0.10 if y == 0.35 else 0.0)) * T / 1.25; grow(o, pop(t, t0, 0.3) if t0 > -0.5 else 1.0)
    S.camera((0, 0.05, -0.12), 6.0, (18, -6), (22, 19), lens=50); S.tag("ALTURA CON GPS", lambda t: g.matrix_world @ Vector((0.10, 0, 1.25)), w("altura") - 0.1, side=0, big=True, color="amarillo")


def c7(S, T, P, w):
    L.e8(S, T, P, con(w, pulsos=0.55))


def c8(S, T, P, w):   # dos columnas: la del GPS fija el nivel y la del laser llega al mismo
    stage(S, "azul", 1.6); z0 = -0.80; S.floor_ob.location.z = z0 - 0.10; box((1.85, 0.75, 0.10), (0, 0, z0 - 0.05), mat("#20242d", 0.35, 0.3), None, bevel=0.02); H = 1.02; t1 = w("coinciden") + 0.1; Z = lambda h: z0 + 0.04 + h; C = []
    for x, c, s in ((0.46, "amarillo", "GPS"), (-0.46, "#39ff9a", "LÁSER")):
        cyl(0.215, 1.42, (x, 0, z0 + 0.71), mat("#dff2ff", 0.03, alpha=0.18, coat=1.0), None, "z", 48, 0.01); [cyl(0.235, 0.05, (x, 0, z), steel(), None, "z", 48, 0.01) for z in (z0 + 0.025, z0 + 1.43)]; C.append((cyl(0.19, 1.0, (x, 0, 0), mat(c, 0.35, emit=0.45), None, "z", 48), x)); text3d(s, 0.15, mat("blanco", 0.5), None, (x, 0.385, z0 - 0.05), 0.012).scale = (0.62,) * 3
        [box((0.10 if i % 5 == 0 else 0.06, 0.012, 0.010), (x, 0.218, z0 + 0.05 + 0.13 * i), mat("#20242d", 0.6), None, bevel=0) for i in range(1, 11)]
    ln = box((1.50, 0.02, 0.022), (0, 0.27, Z(H)), mat("blanco", 0.4, emit=1.5), None, bevel=0.004); ck = empty("ok", None, (0, 0.30, Z(H) + 0.0)); cyl(0.17, 0.05, (0, 0, 0), mat("#2fb573", 0.35, coat=0.5), ck, "y", 48, 0.01); tube([(0.075, 0.035, 0.005), (0.02, 0.035, -0.055), (-0.085, 0.035, 0.065)], 0.018, mat("blanco", 0.4), ck, smooth_path=False)

    @S.on
    def f(t):
        a = H * min(1.0, 0.55 + 0.45 * smooth(t / 0.7)); q = cl(t / t1); b = H * (0.25 + 0.75 * smooth(q)) + 0.10 * math.sin(9 * t) * (1 - q) ** 1.2
        for (o, x), h in zip(C, (a, b)):
            o.scale = (1, 1, max(0.01, h)); o.location = (x, 0, Z(h / 2))
        ln.scale = (max(0.001, ramp(t, t1 - 0.10, t1 + 0.15)), 1, 1); grow(ck, pop(t, t1 + 0.05, 0.4))
    S.camera((0, 0, -0.10), 5.6, (15, -10), (9, 8), lens=50); S.tag("MISMA ALTURA", lambda t: (0, 0.40, z0 - 0.08), w("coinciden"), t1=w("mide") - 0.05, side=0, big=True, color="verde", dy=0.15); S.tag("MIDE BIEN", lambda t: (0, 0.40, z0 - 0.08), w("mide"), side=0, big=True, color="verde", dy=0.15)


def bucle(S, T, P, w):
    toma(S, -T, T)
