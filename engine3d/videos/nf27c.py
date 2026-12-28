"""nf27c: formato corto de nf27 (Gillette). Pregunta y respuesta en la primera toma; bucle es la MISMA toma en tiempo negativo.
Datos de R. Picker, "The Razors-and-Blades Myth(s)" (2011): ver nf27.py. Objetos sin marca."""
from nf27 import *  # noqa: F403
import nf27 as L

T0 = 5.2              # duracion aproximada de c0: solo fija la velocidad de la camara


def toma(S, off, T, t1=99.0, t2=99.0):   # la rasuradora gira sobre su caja de regalo, con navajas en orbita; off = segundo global en que empieza la escena
    stage(S, "vino", 1.6); S.floor_ob.location.z = -0.98; g, tp = gift(None, (0, 0, -0.98), 0.80, "#2f7de1", "amarillo"); tp.location = (0.86, 0.30, 0.10); tp.rotation_euler = (0, 1.05, 0.3); r = razor(None, (0, 0, -0.62), 1.22); O = [blade(None, (0, 0, 0), 0.30, c) for c in ("#dfe5ec", "#ffcf5c", "#dfe5ec", "#ff8a70", "#dfe5ec", "#86c8ff")]
    e = empty("cuelga", None, (0, 0.72, -0.02)); a, _ = tag(e, "", "crema", (0, 0, 0), 1.25); A = text3d("GRATIS", 0.185, mat("#1f8f5f", 0.5), a, (-0.07, 0.020, 0), 0.010); D = empty("dorso", a); text3d("$5", 0.33, mat("rojo", 0.5), D, (-0.07, 0.020, 0), 0.012)

    @S.on
    def f(t):
        q = t + off; r.location.z = -0.52 + 0.03 * math.sin(2.0 * q); r.rotation_euler = (0.10, 0.10 * math.sin(1.1 * q), 1.5 * q)
        for k, o in enumerate(O):
            b = TAU * k / 6 + 1.15 * q; o.location = (0.80 * math.cos(b), 0.62 * math.sin(b), 0.30 + 0.10 * math.sin(2 * b + 0.6)); o.rotation_euler = (0.3 * math.sin(q + k), 0.35 * math.sin(1.3 * q + 2 * k), b * 0.0 + 0.9 * math.sin(1.7 * q + k))
        k = smooth((t - t1) / 0.40); c = math.cos(math.pi * k); a.scale = (1.25, 1.25, max(0.03, abs(c)) * 1.25); hid(A, k > 0.5); hid(D, k <= 0.5); e.location = (0.02 * math.sin(1.6 * q), 0.72, -0.60 + 0.02 * math.sin(2.3 * q)); e.rotation_euler = (0, 0.10 * math.sin(2.6 * q), 0)
    az = lambda q: 14 - 20 * q / T0; q = lambda t: (0, 0.75, -0.92)
    S.camera((0, 0, -0.08), 5.9, (az(off), az(off + T)), (12, 12), lens=50); S.tag("¿GRATIS?", q, -0.35 - off, t1=t1, side=0, big=True, color="amarillo", dy=0.14); S.tag("COSTABA $5", q, t1 + 0.12, side=0, big=True, color="rojo", dy=0.14)


def c0(S, T, P, w):
    toma(S, 0.0, T, w("no"))


def c1(S, T, P, w):
    L.e5(S, T, P, w)


def c2(S, T, P, w):
    # $5 contra $1; las monedas caen de cerca para no cruzar los subtitulos
    stage(S, "verde", 1.6); S.floor_ob.location.z = -0.95; [box((0.92, 0.80, 0.34), (x, 0, -0.78), mat("#f1ead9", 0.55), None, bevel=0.03) for x in (0.52, -0.52)]
    z = -0.61; r1 = razor(None, (0.74, -0.05, z), 1.05); r2 = razor(None, (-0.30, -0.05, z), 0.86, "#aab2bd", "#3a6ea5", rival=True); M_ = [(q, -0.25 + 0.10 * k) for k, q in enumerate(pile(5, None, (0.28, 0.12, z), 0.155, 0.075))] + [(q, w("1") - 0.15) for q in pile(1, None, (-0.72, 0.12, z), 0.155, 0.075)]; q0 = w("rival") - 0.05

    @S.on
    def f(t):
        for (o, p, k), ta in M_:
            u = cl((t - ta) / 0.26); o.location = (p.x, p.y, p.z + 0.42 * (1 - u * u)); o.scale = (max(0.001, smooth(u * 1.8)),) * 3; hid(o, u <= 0)
        r2.scale = (max(0.001, 0.86 * pop(t, q0, 0.4)),) * 3; hid(r2, t < q0); r1.rotation_euler = (0, 0, 0.35 + 0.35 * math.sin(1.6 * t)); r2.rotation_euler = (0, 0, -0.30 - 0.25 * math.sin(1.6 * t))
    S.camera((0, 0, -0.18), 5.9, (12, -8), (9, 9), lens=50); S.tag("$5", lambda t: (0.52, 0.42, -0.80), 0.25, side=0, big=True, dy=0.14); S.tag("RIVAL: $1", lambda t: (-0.52, 0.42, -0.80), w("1"), side=0, big=True, color="azul", dy=0.14)


def c3(S, T, P, w):
    L.e3(S, T, P, w); S.tags[0]["text"] = "17 AÑOS DE PATENTE"


def c4(S, T, P, w):
    L.e7(S, T, P, w)


def c5(S, T, P, w):
    L.e8(S, T, P, w)


def c6(S, T, P, w):
    # 21 cajas contra 42 (1 caja = 100 mil rasuradoras); nacen cerca de su lugar para no cruzar los subtitulos
    stage(S, "azul", 1.7); S.floor_ob.location.z = -0.98; K = []; s = 0.165
    for n, x, tt in ((21, 0.52, -0.45), (42, -0.52, w("doble") - 0.55)):
        box((0.72, 0.62, 0.06), (x, 0, -0.95), mat("#20242d", 0.35, 0.3), None, bevel=0.015)
        for i in range(n):
            q, c = divmod(i, 6); o = carton(None, (x + 0.17 * (1 - c % 3), 0.085 - 0.17 * (c // 3), -0.92 + s * 1.01 * q), s, "#d9a35e" if x > 0 else "#f08a3a", 0.05 * math.sin(i * 7)); K.append((o, o.location.z, tt + 0.024 * i))

    @S.on
    def f(t):
        for o, z, ta in K:
            u = cl((t - ta) / 0.24); o.location.z = z + 0.28 * (1 - u * u); grow(o, max(0.001, smooth(u * 1.6))); hid(o, u <= 0)
    S.camera((0, 0, -0.20), 5.9, (14, -4), (10, 10), lens=50); S.tag("1920: 2.1 M", lambda t: (0.52, 0.35, -0.95), 0.1, side=0, color="blanco", dy=0.13); S.tag("1921: 4.2 M", lambda t: (-0.52, 0.35, -0.95), w("doble") + 0.1, side=0, color="naranja", dy=0.13); S.tag("EL DOBLE", lambda t: (-0.52, 0, 0.36), w("doble") + 0.35, side=0, big=True)


def chicles(parent=None, at=(0, 0, 0), s=1.0, c="#2fae6a"):
    """paquete de chicles generico: 5 tiras envueltas en papel plata que asoman. De pie, frente a +Y. Devuelve (grupo, tiras)."""
    g = empty("chicles", parent, at); g.scale = (s,) * 3; box((0.62, 0.26, 0.80), (0, 0, 0.40), mat(c, 0.4, coat=0.5), g, bevel=0.03); box((0.625, 0.265, 0.20), (0, 0, 0.36), mat("blanco", 0.5), g, bevel=0.03); text3d("CHICLES", 0.125, mat("#1c6b42", 0.5), g, (0, 0.136, 0.36), 0.006); [box((0.625, 0.265, 0.03), (0, 0, z), mat("amarillo", 0.4), g, bevel=0.01) for z in (0.21, 0.51)]; K = []
    for k in range(5):
        q = empty("tira", g, (0.22 - 0.11 * k, 0, 0.30)); box((0.085, 0.20, 0.62), (0, 0, 0.0), steel("#dfe4ea"), q, bevel=0.008); box((0.090, 0.205, 0.40), (0, 0, -0.06), mat("#f48fb1", 0.5), q, bevel=0.008); K.append(q)
    return g, K


def c7(S, T, P, w):   # la rasuradora sale de regalo, amarrada a un paquete de chicles
    stage(S, "morado", 1.6); S.floor_ob.location.z = -0.95; disco(0.92, -0.85, 0.10); q = empty("todo", None, (0, 0, -0.85)); g, K = chicles(q, (0.36, 0, 0), 1.12); r = razor(q, (-0.48, 0.05, 0), 1.18); t1 = w("regalaban") - 0.25; m = mat("rojo", 0.35, coat=0.5); mo = empty("mono", q, (-0.48, 0.12, 0.42))
    for s in (-1, 1):
        tube([(0, 0, 0), (s * 0.13, 0.03, 0.10), (s * 0.24, 0.03, 0.05), (s * 0.17, 0.03, -0.05), (0, 0, 0)], 0.028, m, mo); tube([(0, 0, 0), (s * 0.07, 0.03, -0.14), (s * 0.12, 0.02, -0.26)], 0.022, m, mo)
    ball(0.048, (0, 0.02, 0), m, mo); lathe([(0.062, -0.03), (0.074, -0.03), (0.074, 0.03), (0.062, 0.03)], m, q, 40, at=(-0.48, 0.05, 0.42), rot=(math.pi / 2, 0, 0)) if False else None

    @S.on
    def f(t):
        for k, o in enumerate(K):
            o.location.z = 0.30 + 0.30 * smooth((t - 0.15 - 0.10 * k) / 0.45) * (1 - 0.10 * abs(k - 2))
        u = pop(t, t1, 0.45); r.scale = (max(0.001, 1.18 * u),) * 3; hid(r, u <= 0); r.rotation_euler = (0, 0, 0.35 * math.sin(1.4 * (t - t1))); grow(mo, pop(t, t1 + 0.35, 0.35)); hid(mo, t < t1 + 0.35); q.rotation_euler = (0, 0, 0.12 * math.sin(1.2 * t))
    S.camera((0, 0, -0.15), 5.7, (14, -10), (12, 10), lens=50); S.tag("AÑO 1922", lambda t: (0, 0.95, -0.88), w("1922"), t1=w("chicles") - 0.1, side=0, big=True, color="blanco", dy=0.13); S.tag("AHORA SÍ: GRATIS", lambda t: (0, 0.95, -0.88), w("chicles"), side=0, big=True, color="verde", dy=0.13)


def c8(S, T, P, w):
    L.e10(S, T, P, con(w, movio=w("obligo"), llego=w("obligo")))


def bucle(S, T, P, w):
    toma(S, -T, T)
