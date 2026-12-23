"""Escenas 3D de los Shorts con voz. Cada una: fn(S, T, P, w) arma el modelo, su fisica y UNA camara continua.
w(palabra, n=0) = segundo en que la voz dice esa palabra dentro de la escena (para que la imagen y la voz vayan juntas)."""
import math

from forge import *  # noqa: F403
import moto as M

REG = {}


def scene(fn):
    REG[fn.__name__] = fn
    return fn


BACKS = {"azul": "#1f4a75", "verde": "#1d5a4c", "vino": "#6a2a3c", "morado": "#3f3275", "petroleo": "#17525f", "tierra": "#6b4427", "grafito": "#343b47"}


def stage(S, back, u, c=(0, 0, 0)):
    S.back = S.floor = BACKS.get(back, back)
    S.sc.world.node_tree.nodes["Background"].inputs[0].default_value = (*srgb(S.back), 1)
    S.cyclorama(u, mat(S.floor, 0.75, emit=0.26)); S.lights(u * 0.85, c)


def kit(S, n1, n2, at=(0, 0, 0), parent=None, hot=("naranja", "laton", "acero"), mark=True, gap=0.30, k=1.0, worn=0.0, hero=None, ang=-58):
    """pinon + cadena + corona sueltos, para verlos de cerca. Pinon a la derecha en pantalla (mira desde +Y => x crece hacia la izquierda)."""
    g = empty("kit", parent, at); g.scale = (k, k, k)
    u = (gap / 2 * math.cos(math.radians(ang)), gap / 2 * math.sin(math.radians(ang)))   # inclinado: llena el cuadro vertical
    c = Chain(n1, n2, (-u[0], -u[1]), u)
    rojo = mat("blanco", 0.4, emit=0.6)
    a = sprocket(n1, mat(hot[0], 0.35, 0.35), g, 0.0085, at=(c.c1[0], 0, c.c1[1]), bore=0.011, mark=rojo if mark else None, worn=worn)
    b = sprocket(n2, steel(hot[2]), g, 0.0068, holes=6, at=(c.c2[0], 0, c.c2[1]), bore=0.050, mark=rojo if mark else None, worn=worn)
    for o, r in ((a, 0.0105), (b, 0.048)):     # ejes que los sostienen
        cyl(r, 0.05, (0, -0.012, 0), mat("negro", 0.4, 0.5), o, "y", 32, 0.002)
    c.build(g, mat(hot[1], 0.32, 0.75), steel("#8d95a1"), steel("#c9ced6"), 0.0, hero=hero)
    g["d"] = c.D
    return g, a, b, c


def drive(c, a, b, s, t0=None):
    """avanza la transmision s eslabones; devuelve vueltas (pinon, corona)."""
    a1, a2 = c.angles(-s); c.pose(-s); spin(a, a1); spin(b, a2)
    return s / c.n1, s / c.n2


@scene
def moto_heroe(S, T, P, w):
    """la moto completa rodando, con la transmision encendida en naranja."""
    stage(S, P.get("back", "azul"), 1.5, (0, 0, 0.5))
    m = M.Moto(focus=True); lines = road(S, 7)

    @S.on
    def f(t):
        d = m.pose(t * 5.2); lines(d)
    S.camera((0.02, 0, 0.50), 4.0, (58, 30), (12, 9), lens=50, look2=(0.06, 0, 0.48))
    for name, tgt, side in (("piñón", m.pin, 1), ("cadena", lambda t: (0.42, 0.13, 0.46), 0), ("corona", m.cor, -1)):
        S.tag(name.upper(), tgt, w(name), side=side, big=True)


def road(S, u, z=0.0, w=0.075):
    """rayas del piso que pasan a la misma velocidad que ruedan las llantas."""
    g = empty("rayas"); n, step = 16, 0.9
    for k in range(n):
        for y in (1.05, -1.35):
            box((0.45, w, 0.004), ((k - n / 2) * step, y, z + 0.002), mat("#dfe6ee", 0.7), g, bevel=0)
    return lambda d: setattr(g, "location", (d % step, 0, 0))     # la moto va hacia -X: el piso corre hacia +X


@scene
def moto_pinon(S, T, P, w):
    """acercamiento al pinon, pegado al motor."""
    stage(S, P.get("back", "azul"), 0.9, (0.1, 0.1, 0.4))
    m = M.Moto(focus=True); S.on(lambda t: m.pose(t * 4.0))
    S.camera((0.10, 0.10, 0.40), 0.80, (36, 16), (10, 7), lens=50, look2=(0.13, 0.11, 0.40))
    S.tag("PIÑÓN: EL CHICO", m.pin, w("piñón"), side=0, big=True, dy=-0.05)


@scene
def moto_corona(S, T, P, w):
    """acercamiento a la corona en la rueda trasera."""
    stage(S, P.get("back", "azul"), 1.0, (0.6, 0.1, 0.35))
    m = M.Moto(focus=True); S.on(lambda t: m.pose(t * 4.0))
    S.camera((0.62, 0.05, 0.33), 1.12, (4, -20), (4, 8), lens=50, look2=(0.66, 0.08, 0.33))
    S.tag("CORONA: LA GRANDE", m.cor, w("corona"), side=0, big=True, dy=-0.09)


@scene
def kit_cadena(S, T, P, w):
    """la cadena engranando de cerca, con un eslabon pintado que viaja."""
    n1, n2 = int(P.get("n1", 15)), int(P.get("n2", 45))
    stage(S, P.get("back", "petroleo"), 0.5, (0, 0, 0)); S.floor_ob.location.z = -0.30
    g, a, b, c = kit(S, n1, n2, gap=0.26, hero=(4, mat("rojo", 0.3, 0.2, emit=1.2)), mark=False)
    v = float(P.get("speed", 4.2))
    S.on(lambda t: drive(c, a, b, t * v))
    S.camera((0.012, 0, 0.0), 0.97, (28, 2), (10, 6), lens=50)
    for i, x in enumerate(P.get("tags", [])):
        S.tag(x["text"], {"pinon": a, "corona": b, "cadena": lambda t: (0.0, 0, 0.085), "eslabon": c.nodes[4]}[x["on"]], w(x["word"]) if x.get("word") else 0.4, side=x.get("side", 0), color=x.get("color", "naranja"))


@scene
def kit_vueltas(S, T, P, w):
    """cuenta vueltas: exactamente n2/n1 vueltas de pinon por UNA de corona, medidas en el propio mecanismo."""
    n1, n2 = int(P.get("n1", 15)), int(P.get("n2", 45))
    stage(S, P.get("back", "morado"), 0.55); S.floor_ob.location.z = -0.32
    g, a, b, c = kit(S, n1, n2, gap=0.26)
    # la vuelta completa de la corona ocurre mientras la voz lo dice
    t0, t1 = P.get("t0", 0.0), P.get("t1", T - 0.35); s0 = 0.0
    k = lambda t: lerp(0.0, n2, cl((t - t0) / (t1 - t0))) + max(0.0, t - t1) * n2 / (t1 - t0)
    S.on(lambda t: drive(c, a, b, k(t)))
    S.camera((0.0, 0, 0.0), 0.95, (14, -10), (7, 4), lens=50)
    S.tag(lambda t: f"{n1} DIENTES", a, w(str(n1)), t1=w("vueltas") - 0.05, side=0, dy=0.03)
    S.tag(lambda t: f"{n2} DIENTES", b, w(str(n2)), t1=w("vueltas") - 0.05, side=0, dy=-0.055)
    num = lambda v: "1 vuelta" if int(v + 0.02) == 1 else f"{int(v + 0.02)} vueltas"
    S.tag(lambda t: num(k(t) / n1), a, w("vueltas") - 0.05, side=0, dy=0.03, big=True)
    S.tag(lambda t: num(k(t) / n2), b, w("vueltas") - 0.05, side=0, dy=-0.055, big=True, color="blanco")


@scene
def kit_fuerza(S, T, P, w):
    """malacate: el pinon gira rapido y sin esfuerzo; el tambor de la corona gira lento y levanta un peso grande."""
    stage(S, P.get("back", "vino"), 0.75, (0.05, 0, 0)); S.floor_ob.location.z = -0.36
    g, a, b, c = kit(S, 15, 45, gap=0.22, at=(-0.01, 0, 0.09), ang=38)
    R = 0.040; cx, cz = c.c2[0] - 0.01, c.c2[1] + 0.09; mw = mat("madera", 0.6); dk = mat("negro", 0.45, 0.4)
    cyl(R, 0.07, (0, 0.045, 0), mw, b, "y", 40, 0.002); cyl(R * 1.35, 0.006, (0, 0.083, 0), dk, b, "y", 40, 0.001)
    for px, pz in ((cx, cz), (c.c1[0] - 0.01, c.c1[1] + 0.09)):     # poste de cada eje, hasta el piso
        box((0.035, 0.03, pz + 0.36), (px, -0.05, (pz - 0.36) / 2), dk, bevel=0.005)
    v = 6.0; rope = cyl(0.004, 1.0, (cx + R, 0.05, 0), mat("crema", 0.8), None, "z", 12)
    W_ = empty("peso"); box((0.15, 0.13, 0.13), (0, 0, -0.10), mat("hierro", 0.5, 0.5), W_, bevel=0.012); tube([(-0.03, 0, -0.035), (-0.02, 0, 0), (0.02, 0, 0), (0.03, 0, -0.035)], 0.006, dk, W_)
    z0 = -0.17

    @S.on
    def f(t):
        _, turns = drive(c, a, b, t * v)          # la corona gira hacia la cuerda y la enrolla
        z = z0 + abs(turns) * TAU * R; top = cz
        W_.location = (cx + R, 0.05, z); rope.location.z = (z + top) / 2; rope.scale.z = top - z
    S.camera((0.03, 0, -0.01), 1.16, (24, 4), (6, 9), lens=50)
    S.tag("RÁPIDO", a, w("lento") - 0.9, side=1, dy=-0.05, color="blanco"); S.tag("LENTO", b, w("lento"), side=0, dy=-0.06, big=True)
    S.tag("MÁS FUERZA", lambda t: W_.location + Vector((0, 0, -0.17)), w("fuerza"), side=0, dy=0.05, big=True)


def dash(m, S, lane):
    m.root.location.y = lane


@scene
def carrera(S, T, P, w):
    """dos motos iguales con distinta corona: la naranja arranca mas fuerte, la azul la rebasa al final (v = vmax(1-e^(-a t/vmax)))."""
    stage(S, P.get("back", "petroleo"), 3.4, (0, 0, 0.5))
    A, B = M.Moto(paint="naranja", n2=int(P.get("n2", 52))), M.Moto(paint="azul", n2=45)
    lines = road(S, 7); A.root.location.y, B.root.location.y = 0.62, -0.62
    a1, v1, a2, v2 = 5.4, 2.5, 1.9, 3.9      # escala visual: A acelera mas, B llega a mas
    X = lambda t, a, v: v * (t - v / a * (1 - math.exp(-a * t / v)))
    top = bpy.data.objects

    @S.on
    def f(t):
        q = float(P.get("q0", 0)) + max(0.0, t - 0.25) * float(P.get("rate", 0.98)); xa, xb = X(q, a1, v1), X(q, a2, v2); c = (xa + xb) / 2
        for m, x in ((A, xa), (B, xb)):
            m.pose(x / M.RW * m.ch.n2 / TAU); m.root.location.x = -(x - c)
            m.root.rotation_euler.y = 0.0
        lines(c)
    S.camera((0, 0, 0.45), 7.4, (62, 44), (19, 15), lens=50)
    la, lb = P.get("labels", ["CORONA GRANDE", "CORONA NORMAL"])
    S.tag(la, lambda t: A.root.location + Vector((0, 0, 1.12)), 0.3, side=0)
    S.tag(lb, lambda t: B.root.location + Vector((0, 0, 1.12)), 0.3, side=0, color="azul")


@scene
def kit_compara(S, T, P, w):
    """dos transmisiones a la misma velocidad de motor: se ve cual mueve mas lento (y con mas fuerza) la rueda."""
    ks = P.get("kits", [[15, 45], [13, 45]]); stage(S, P.get("back", "verde"), 0.75); S.floor_ob.location.z = -0.37
    hs = []
    for i, (n1, n2) in enumerate(ks):
        g, a, b, c = kit(S, n1, n2, gap=0.21, ang=-8, k=0.86, at=(0, 0, 0.135 - 0.27 * i), hot=(("azul", "acero", "acero"), ("naranja", "laton", "acero"))[i])
        hs.append((a, b, c, n1, n2))
        S.tag(f"{n1} / {n2}", lambda t, z=0.135 - 0.27 * i, x=c.c1[0]: (x * 0.86, 0.02, z), 0.25, side=0, color=("azul", "naranja")[i], dy=-0.01)
        if P.get("result"):
            S.tag(P["result"][i], lambda t, z=0.135 - 0.27 * i, x=c.c2[0]: (x * 0.86, 0.03, z), w(P.get("word", "")) if P.get("word") else T * 0.45, side=0, color=("blanco", "naranja")[i])
    rev = float(P.get("rev", 0.38))         # vueltas del motor por segundo, IGUAL en los dos
    S.on(lambda t: [drive(c, a, b, t * rev * n1) for a, b, c, n1, n2 in hs])
    S.camera((0, 0, 0.0), 1.10, (14, -9), (6, 3), lens=50)


@scene
def fila_pinones(S, T, P, w):
    """pinones de 14 a 17 dientes, uno por uno: un diente es una parte grande de una rueda chica."""
    ns = P.get("ns", [14, 15, 16, 17]); stage(S, P.get("back", "tierra"), 0.26, (0, 0, 0.0)); S.floor_ob.location.z = -0.125
    cols = ["azul", "verde", "amarillo", "naranja"]; gs = []
    pos = [(0.052, 0.052), (-0.052, 0.052), (0.052, -0.052), (-0.052, -0.052)]
    for i, n in enumerate(ns):
        g = empty("p", None, (pos[i][0], 0, pos[i][1] + 0.018)); q = sprocket(n, mat(cols[i], 0.32, 0.4), g, 0.0085, bore=0.012); gs.append((g, q))
        S.tag(str(n), g, 0.15 + i * 0.32, side=0, color=cols[i], big=True, dy=0.0)

    @S.on
    def f(t):
        for i, (g, q) in enumerate(gs):
            k = max(0.001, pop(t, 0.05 + i * 0.32)); g.scale = (k, k, k); spin(q, -t * 1.1 + (1 - min(1, k)) * 2)
    S.camera((0, 0, 0.012), 0.56, (18, -14), (6, 3), lens=50)


@scene
def desgaste(S, T, P, w):
    """nuevo contra gastado: los dientes gastados se afilan como aleta de tiburon; al final entra el juego nuevo completo."""
    stage(S, P.get("back", "vino"), 0.36); S.floor_ob.location.z = -0.17
    a = empty("n", None, (0.058, 0, 0.0)); A = sprocket(15, mat("verde", 0.32, 0.4), a, 0.0085, bore=0.012)
    b = empty("g", None, (-0.058, 0, 0.0)); B = sprocket(15, mat("cobre", 0.75, 0.35), b, 0.0085, bore=0.012, worn=1.0)
    g, p, q, c = kit(S, 15, 45, gap=0.23, at=(0, 0, 0.0)); t1 = w("juntos") - 0.55

    @S.on
    def f(t):
        out = ramp(t, t1, t1 + 0.45)
        a.location.x, b.location.x = 0.058 + 0.35 * out, -0.058 - 0.35 * out
        spin(A, -t * 0.9); spin(B, -t * 0.9)
        k = max(0.001, pop(t, t1 + 0.2, 0.5)) * 0.70; g.scale = (k, k, k); drive(c, p, q, t * 4.0)
    S.camera((0, 0, 0.0), 0.62, (14, -12), (6, 3), lens=50)
    S.tag("NUEVO", a, 0.2, t1=t1, side=0, color="verde", dy=-0.085, big=True); S.tag("GASTADO", b, 0.5, t1=t1, side=0, color="rojo", dy=-0.085, big=True)
    S.tag("SE CAMBIAN JUNTOS", lambda t: (0, 0, 0.08), t1 + 0.4, side=0, big=True)


@scene
def moto_giro(S, T, P, w):
    """la moto en plataforma giratoria, para la pregunta final."""
    stage(S, P.get("back", "azul"), 1.5, (0, 0, 0.5))
    m = M.Moto(paint=P.get("paint", "rojo")); base = cyl(1.05, 0.05, (0, 0, -0.026), mat("#20242d", 0.35, 0.3), None, "z", 72, 0.01); m.root.parent = base; m.root.location.z = 0.026
    S.on(lambda t: (m.pose(0.0), setattr(base, "rotation_euler", (0, 0, math.radians(-18 + 34 * t / T)))))
    S.camera((0, 0, 0.42), 4.6, (30, 30), (12, 9), lens=50)
