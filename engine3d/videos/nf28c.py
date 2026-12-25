"""nf28c: formato corto (30 s) de nf28. La respuesta se ve y se dice antes del segundo 4, y la ultima escena (bucle) es la MISMA toma del inicio
en tiempo negativo: el ultimo cuadro empata con el primero y el Short se repite sin corte. Medidas y modelos: ver nf28.py."""
from nf28 import *  # noqa: F403
import nf28 as L

T0 = 79 / 24          # duracion de c0; bucle termina donde c0 empieza
T1 = 2.60             # segundo en que la torre alcanza la Luna ("llega" se dice en 2.4)


def con(w, **k):
    """los mismos modelos de nf28 con otros segundos: k = palabra -> segundo."""
    k = {a.lstrip("_"): v for a, v in k.items()}
    return lambda q, n=0, default=None: k[str(q)] if str(q) in k else w(q, n, default)


def toma(S, off, T, t1):   # la torre de papel sube desde la Tierra y rebasa la Luna; off = segundo global en que empieza la escena
    noche(S); estrellas(100, 3); E = W.Earth(lon0=-95, relief=0.02, n=(300, 160)); E.g.scale = (1.15,) * 3; E.g.location = (0.10, 0, -2.05); l = moon(None, 0.50, (-0.42, -0.35, 0.66)); p = Pila(0.27, 0.20, (0.28, 0.05, -0.98), rayado(step=0.030)); H, ta = 2.32, -0.80

    @S.on
    def f(t):
        g = t + off; k = cl((g - ta) / (t1 - ta)); p.h(H * k ** 1.45 + 0.03 * max(0, g - t1)); l.rotation_euler = (0, 0, 0.10 * g); E.g.rotation_euler = (0.75, 0, 0.05 * g)
    az = lambda g: 12 - 20 * g / T0
    S.camera((0, 0, 0.0), 6.1, (az(off), az(off + T)), (3, 3), lens=50); S.tag("42 DOBLECES", lambda t: (0.28, 0.16, -0.72), -0.35 - off, side=0, big=True, dy=0.13)


def c0(S, T, P, w):
    toma(S, 0.0, T, T1)


def c1(S, T, P, w):   # tres dobleces: 2, 4, 8 capas; la hoja ya se esta moviendo en el primer cuadro
    stage(S, "azul", 1.5); S.floor_ob.location.z = -0.62; box((2.4, 1.9, 0.10), (0, 0, -0.57), mat("madera", 0.5), None, bevel=0.03); h = Hoja(2.0, 1.5, 0.03, -0.52, None, None, "xyx"); ts = [w("2") + 0.10, w("4") + 0.12, w("8") + 0.12]; d = [1.5, 0.42, 0.45]
    S.on(lambda t: h.set(sum(smooth((t - a + q) / q) for a, q in zip(ts, d)))); n = lambda t: 2 ** sum(t >= a - 0.06 for a in ts)
    S.camera((0, 0, -0.26), 4.8, (20, -4), (28, 24), lens=50, look2=(0, 0, -0.26), dist2=4.1); S.tag(lambda t: f"{n(t)} CAPA{'S' if n(t) > 1 else ''}", lambda t: (0, 0.0, -0.50 + h.dim[2]), -1, side=0, big=True, dy=-0.12)


def c2(S, T, P, w):
    L.e3(S, T, P, con(w, limite=99.0))


def c3(S, T, P, w):
    L.e4(S, T, P, con(w, metros=w("kilometro") + 0.3, rollo=w("con")))


def c4(S, T, P, w):
    L.e5(S, T, P, w)


def c5(S, T, P, w):
    L.e6(S, T, P, con(w, _838=1.05))


def c6(S, T, P, w):
    L.e7(S, T, P, con(w, _107=0.80))


def c7(S, T, P, w):
    L.e8(S, T, P, con(w, _219902=0.70))


def c8(S, T, P, w):
    L.e9(S, T, P, con(w, lleva=-0.35))


def c9(S, T, P, w):
    L.e10(S, T, P, w)


def bucle(S, T, P, w):
    toma(S, -T, T, T1)
