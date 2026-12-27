"""seed14c: formato corto de seed14 (regla del 72). La pregunta y la cuenta van en la primera toma; bucle es la MISMA toma en tiempo negativo.
Conteos y tiempos segun la regla: ver seed14.py."""
from seed14 import *  # noqa: F403
import seed14 as L

T0 = 4.2              # duracion aproximada de c0: solo fija la velocidad de la camara


def toma(S, off, T, t1=99.0):   # maquina duplicadora: entra 1 moneda, salen 2; off = segundo global en que empieza la escena
    stage(S, "azul", 1.6); z0 = -0.36; S.floor_ob.location.z = -0.98; p = empty("maq"); G = mat("#2b3550", 0.4, 0.2, coat=0.4); box((3.6, 0.52, 0.10), (0, 0.10, z0 - 0.06), mat("#20242d", 0.7), None, bevel=0.03); [box((3.6, 0.03, 0.16), (0, y, z0 - 0.05), steel("hierro"), None, bevel=0.006) for y in (-0.17, 0.375)]; SL = [box((0.022, 0.50, 0.008), (0, 0.10, z0 - 0.006), mat("#4a5263", 0.7), None, bevel=0) for _ in range(18)]
    [box((0.09, 0.40, 0.56), (x, 0.08, -0.70), steel("hierro"), None, bevel=0.01) for x in (-0.82, 0.82)]; box((0.98, 0.74, 0.62), (0, 0.06, z0 + 0.62), G, p, bevel=0.05); [box((0.10, 0.74, 0.34), (x, 0.06, z0 + 0.15), G, p, bevel=0.02) for x in (-0.44, 0.44)]; box((0.80, 0.03, 0.34), (0, 0.44, z0 + 0.68), mat("#c6dcb4", 0.35, emit=0.75), p, bevel=0.01); box((0.80, 0.02, 0.30), (0, -0.20, z0 + 0.15), mat("#ffb347", 0.6, emit=1.6), p, bevel=0); S.light((0, 0.10, z0 + 0.29), (0, 0.10, z0), 5, 0.3, (1.0, 0.85, 0.6)); box((0.07, 0.05, 0.36), (-0.28, 0.0, z0 + 1.05), steel("hierro"), None, bevel=0.006)
    tx = [text3d(s, z, mat("#1c2a1a", 0.6), p, (0, 0.46, z0 + 0.67), 0.006) for s, z in (("¿AÑOS?", 0.185), ("72 ÷ TASA", 0.165))]; [box((0.78, 0.012, 0.09), (0, 0.375 + 0.055, z0 + 0.37), mat("amarillo", 0.5), p, bevel=0)]; ge = [gear(n, 0.030, 0.06, mat(c, 0.35, 0.4), None, (x, 0.06, z)) for n, c, x, z in ((20, "naranja", 0.20, z0 + 1.20), (12, "laton", -0.28, z0 + 1.20))]; V = 0.62; A = 0.80
    X = [(coin(0.205, 0.065, None, (0, 0.12, z0 + 0.034)), coin(0.205, 0.065, None, (0, 0.12, z0 + 0.102))) for _ in range(5)]

    @S.on
    def f(t):
        g = t + off; d = V * g + 0.42
        for i, o in enumerate(SL):
            o.location.x = 1.8 - ((0.2 * i + d) % 3.6)
        for i, (a, b) in enumerate(X):
            x = 2.0 - ((A * i + d) % (5 * A)); a.location.x = x; b.location.x = x; k = pop(-x, -0.12, 0.28); [setattr(c, "hide_render", k <= 0.02) for c in b.children]; grow(b, k)
        for o, n, k in zip(ge, (20, 12), (1, -1)):
            spin(o, k * 1.6 * g * 20 / n + (math.pi / 12 if k < 0 else 0))
        p.scale = (1 + 0.006 * math.sin(16 * g), 1, 1 - 0.008 * math.sin(16 * g)); i = t >= t1; tx[0].hide_render, tx[1].hide_render = i, not i
    az = lambda g: 14 - 22 * g / T0; q = lambda t: (0, 0.40, z0 - 0.14)
    S.camera((0, 0, 0.06), 5.0, (az(off), az(off + T)), (15, 15), lens=50); S.tag("TU DINERO x2", q, -0.35 - off, t1=t1 - 0.05, side=0, big=True, color="amarillo", dy=0.17); S.tag("72 ÷ TU TASA", q, t1, side=0, big=True, dy=0.17)


def c0(S, T, P, w):
    toma(S, 0.0, T, w("72") - 0.05)


def c1(S, T, P, w):
    L.e2(S, T, P, w)


def c2(S, T, P, w):
    L.e3(S, T, P, w)


def c3(S, T, P, w):
    L.e4(S, T, P, w)


def c4(S, T, P, w):
    L.e5(S, T, P, w)


def c5(S, T, P, w):
    L.e6(S, T, P, con(w, sobre=w("16") - 0.35)); S.tags[0]["text"] = "AL 12%: CASI x16"


def c6(S, T, P, w):
    L.e9(S, T, P, w)


def c7(S, T, P, w):
    L.e10(S, T, P, w)


def c8(S, T, P, w):   # los tres bloques; caen de cerca para no cruzar los subtitulos
    stage(S, "morado", 1.4); S.floor_ob.location.z = -0.95; cyl(0.95, 0.08, (0, 0, -0.91), mat("#20242d", 0.35, 0.3), None, "z", 80, 0.012); B = []
    for i, (s, c, z, x) in enumerate((("= AÑOS", "verde", -0.62, 0.0), ("÷ TASA", "azul", -0.10, 0.02), ("72", "naranja", 0.42, -0.02))):
        e = empty("bloque", None, (x, 0, z)); box((1.15 if i < 2 else 0.62, 0.50, 0.50), (0, 0, 0), mat(c, 0.35, coat=0.5), e, bevel=0.05); text3d(s, 0.24 if i < 2 else 0.33, mat("blanco", 0.4), e, (0, 0.255, 0), 0.02); B.append((e, z, (-0.30, 0.28, 0.86)[i]))

    @S.on
    def f(t):
        for e, z, t0 in B:
            u = cl((t - t0) / 0.42); v = max(0, t - t0 - 0.42); e.location.z = z + 0.42 * (1 - u * u) + 0.04 * abs(math.sin(14 * v)) * math.exp(-9 * v); e.rotation_euler = (0, 0, 0.25 * (1 - u)); grow(e, smooth((t - t0) / 0.24)); [setattr(c, "hide_render", t <= t0) for c in e.children]
    S.camera((0, 0, -0.04), 4.8, (16, -10), (10, 8), lens=50); S.tag("DE MEMORIA", lambda t: (0, 0.9, -0.90), w("memoria") - 0.1, side=0, big=True, dy=0.13)


def bucle(S, T, P, w):
    toma(S, -T, T)
