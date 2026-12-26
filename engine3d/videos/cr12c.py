"""cr12c: formato corto de cr12 (llanta redonda de moto). Pregunta y respuesta en la primera toma, antes del segundo 4; bucle es la MISMA toma en tiempo
negativo. Medidas y modelos: ver cr12.py."""
from cr12 import *  # noqa: F403
import cr12 as L

T0 = 4.2              # duracion aproximada de c0: solo fija la velocidad de la camara


def toma(S, off, T, t1=99.0):   # la moto ya va acostada en la curva; off = segundo global en que empieza la escena
    stage(S, "#2b5f86", 1.7); z0 = -0.80; S.floor_ob.location.z = z0; rc = 3.4; pi = pista(S, rc, z0, 1.5, -1); h = empty("rumbo", None, (0.22, 0, 0), (0, 0, -math.pi / 2)); m = M.Moto(h, "rojo"); piloto(m.root, "#20242d", "amarillo"); v = 4.6

    @S.on
    def f(t):
        g = t + off; d = v * (g + 20); m.pose(d * m.ch.n2 / (TAU * M.RW)); acuesta(m.root, -40 - 5 * math.sin(1.5 * g), z0); pi.rotation_euler = (0, 0, -d / rc)
    az = lambda g: -34 + 20 * g / T0
    S.camera((0.12, 0, -0.16), 5.2, (az(off), az(off + T)), (10, 10), lens=50); S.tag("LLANTA REDONDA", lambda t: (0.10, 0.80, z0 + 0.06), -0.35 - off, t1=t1, side=0, big=True, dy=0.17); S.tag("PARA ACOSTARSE", lambda t: (0.10, 0.80, z0 + 0.06), t1 + 0.05, side=0, big=True, color="amarillo", dy=0.17)


def c0(S, T, P, w):
    toma(S, 0.0, T, w("acostarse") - 0.15)


def c1(S, T, P, w):
    L.e1(S, T, P, w)


def c2(S, T, P, w):
    L.e2(S, T, P, w)


def c3(S, T, P, w):
    L.e5(S, T, P, con(w, solo=w("orilla") - 0.1))


def c4(S, T, P, w):
    L.e6(S, T, P, con(w, acostada=0.35))


def c5(S, T, P, w):
    L.e4(S, T, P, w)


def c6(S, T, P, w):
    L.e7(S, T, P, con(w, acuesta=0.10, empujalo=w("vaso") - 0.1))


def c7(S, T, P, w):   # T largo = la llanta rueda al mismo paso que en el video largo
    L.e9(S, 4.8, P, con(w, igual=0.55, lado=99.0))


def c8(S, T, P, w):
    L.e10(S, T, P, con(w, empuje=w("jala")))


def bucle(S, T, P, w):
    toma(S, -T, T)
