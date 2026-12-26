"""cr20c: formato corto de cr20 (tsunamis). La respuesta (corre como un avion) se ve en el cuadro 1 y se dice antes del segundo 4; bucle es la MISMA toma
del inicio en tiempo negativo. Medidas y modelos: ver cr20.py. La altura en mar abierto esta exagerada para que se vea."""
from cr20 import *  # noqa: F403
import cr20 as L

T0 = 2.6              # duracion aproximada de c0: solo fija la velocidad de la camara


def toma(S, off, T):   # el avion y la ola van parejos; nubes, boyas y estelas pasan de largo. off = segundo global en que empieza la escena
    stage(S, "azul", 1.8); S.floor_ob.location.z = -1.10; box((2.12, 0.94, 0.08), (0, 0, -1.04), mat(ARENA, 0.9), None, bevel=0.02); m = Sea(2.1, 0.92, 170, 16, alpha=0.90); foam = Sea(2.1, 0.92, 170, 16, top="#f4fbff", side="#f4fbff", alpha=0.95); a = W.airliner(None, s=0.80); v = 1.5; c0 = 0.05
    N_ = [(W.cloud((0, y, z), k, None, mat("#ffffff", 0.95, emit=0.25), sd), x) for x, y, z, k, sd in ((0.3, -1.1, 0.98, 0.34, 1), (2.2, -1.3, 0.22, 0.28, 2), (3.7, -0.9, 1.05, 0.30, 4))]; B = []; Z = -0.40
    for k in range(3):
        e = empty("boya"); lathe([(0.0, -0.05), (0.075, -0.03), (0.085, 0.02), (0.05, 0.05), (0.022, 0.16), (0.0, 0.17)], mat("rojo", 0.4, coat=0.5), e, 24, rot=(math.pi / 2, 0, 0), closed=False); B.append((e, k * 0.9, (0.30, -0.20, 0.05)[k]))
    est = mat("blanco", 0.4, emit=1.2); E_ = [(box((0.42, 0.012, 0.012), (0, y, z), est, None, bevel=0.004), x) for x, y, z in ((0.0, 0.42, 0.46), (0.9, -0.55, 0.74), (1.7, 0.50, 0.12), (0.5, 0.52, -0.10), (2.1, -0.40, 0.36))]
    q = lambda X: 0.30 * np.exp(-(np.where(X < c0, (X - c0) / 0.17, (X - c0) / 0.42)) ** 2)   # frente mas parado que la espalda (avanza hacia -X)

    @S.on
    def f(t):
        g = t + off; z = lambda X, Y: Z + q(X + 0.03 * np.sin(4 * Y)) + rizo(X, Y, g + 40, 0.006) + 0.006 * np.sin(11 * (X - v * g) + 2 * Y); m.set(z, -1.0); W.fans(a, t + off + 40)
        cr = lambda X, Y: np.exp(-((X + 0.03 * np.sin(4 * Y) - c0 + 0.02 + 0.02 * np.sin(17 * Y + 3 * g)) / 0.10) ** 2); foam.set(lambda X, Y: np.where(cr(X, Y) > 0.35, z(X, Y) + 0.012 + 0.008 * np.sin(30 * Y + 5 * g), z(X, Y) - 0.03), lambda X: z(X, m.Y) - 0.035)
        a.location = (0.02, 0, 0.44 + 0.014 * math.sin(2 * g)); a.rotation_euler = (0.04 * math.sin(1.3 * g), 0.02 * math.sin(1.1 * g), 0)
        for o, x in N_:
            o.location.x = -2.4 + ((x + 0.7 * v * g) % 4.8)
        for o, x, y in B:
            p = -1.35 + ((x + v * g) % 2.7); o.location = (p, y, Z + 0.02 + float(q(np.float64(p)))); grow(o, smooth((1.0 - abs(p)) / 0.15))
        for o, x in E_:
            p = -1.5 + ((x + 2.2 * v * g) % 3.0); o.location.x = p; o.scale.x = max(0.001, smooth((1.4 - abs(p)) / 0.4))
    az = lambda g: 14 - 18 * g / T0
    S.camera((0, 0, -0.04), 6.2, (az(off), az(off + T)), (8, 8), lens=50); S.tag("TSUNAMI", lambda t: (c0, 0.48, -0.55), -0.35 - off, side=0, big=True, dy=0.17)


def c0(S, T, P, w):
    toma(S, 0.0, T)


def c1(S, T, P, w):   # mar profundo: el velocimetro sube a mas de 800
    stage(S, "vino", 1.8); S.floor_ob.location.z = -1.12; box((2.12, 0.82, 0.06), (0, 0, -1.07), mat(ARENA, 0.9), None, bevel=0.02); m = Sea(2.1, 0.80, 160, 10, alpha=0.88); g, ag = gauge(None, 900, 100, 0.60, (0, -0.05, 0.56)); [box((0.04, 0.04, 1.2), (x, -0.45, -0.40), steel("hierro"), None, bevel=0.006) for x in (-0.2, 0.2)]; t1 = w("800") + 0.12; v = 1.6

    @S.on
    def f(t):
        c = 1.5 - ((0.9 + v * t) % 3.0); m.set(lambda X, Y: -0.24 + rizo(X, Y, t, 0.005) + 0.10 * G(X, c, 0.24), -1.04); ag(830 * smooth((t + 0.25) / (t1 + 0.25)) + 4 * math.sin(21 * t))
    S.camera((0, 0, -0.02), 6.6, (-10, 10), (8, 8), lens=50); S.tag("+800 KM/H", lambda t: (0, 0.42, -0.95), t1 - 0.25, side=0, big=True, dy=0.13)


def c2(S, T, P, w):
    L.e0(S, T, P, con(w, tsunami=0.35))


def c3(S, T, P, w):
    L.e4(S, T, P, con(w, cientos=99.0))


def c4(S, T, P, w):
    L.e5(S, T, P, w)


def c5(S, T, P, w):
    L.e6(S, T, P, w)


def c6(S, T, P, w):
    L.e7(S, T, P, con(w, amontona=w("ola") - 0.2))


def c7(S, T, P, w):
    L.e8(S, T, P, con(w, extremos=w("peores")))


def c8(S, T, P, w):
    L.e10(S, T, P, con(w, retira=w("retira") - 0.7, vista=T - 0.35))


def c9(S, T, P, w):
    L.e11(S, T, P, con(w, no=99.0, sube=0.45))


def bucle(S, T, P, w):
    toma(S, -T, T)
