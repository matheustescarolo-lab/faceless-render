"""cr12: llanta plana y llanta redonda. Apoyo exacto al inclinar (clase Llanta); el vaso y la llanta inclinada son conos que ruedan SIN resbalar
alrededor de su punta: giro propio = -giro del circulo / seno(angulo). Datos: Cycle World, RideApart, SAE 2015 (25-50 grados), MotoGP (65)."""
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import world as W
import moto as M

NAR = "#ff9a3d"


def plato(z, r=1.0):
    return cyl(r, 0.08, (0, 0, z - 0.04), mat("#20242d", 0.35, 0.3), None, "z", 90, 0.012)


def flecha(p, q, m, r=0.012, dos=True, parent=None):
    p, q = Vector(p), Vector(q); d = (q - p).normalized(); g = empty("flecha", parent); L = r * 6; tube([tuple(p + d * (L * 0.8 if dos else 0)), tuple(q - d * L * 0.8)], r, m, g, smooth_path=False)
    for a, s in ((p, 1), (q, -1))[0 if dos else 1:]:
        o = cyl(r * 3.0, L, a + d * s * L / 2, m, g, "z", 24, r2=0.001); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (-d * s).to_track_quat("Z", "Y")
    return g


def anillo(r0, r1, z, m, parent=None, a0=0.0, a1=TAU, n=96, at=(0, 0, 0)):
    V = [(r * math.cos(a0 + (a1 - a0) * k / n), r * math.sin(a0 + (a1 - a0) * k / n), z) for k in range(n + 1) for r in (r0, r1)]; return mesh("anillo", V, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)], m, parent, at=at)


def e0(S, T, P, w):   # plana y redonda, frente a frente
    stage(S, "azul", 1.5); z0 = -0.62; S.floor_ob.location.z = z0 - 0.08; plato(z0, 1.05); a = Llanta("plana", None, 0.98, at=(0.46, 0, z0)); b = Llanta("redonda", None, 0.98, at=(-0.46, 0, z0)); L = []
    for o, c in ((a, "azul"), (b, NAR)):
        L.append(W.ribbon([(-y, 0.0, r + 0.013) for r, y in o.P], 0.013, mat("#5ec2ff" if c == "azul" else NAR, 0.4, emit=2.4), o.g))
    ta, tb = w("plana") - 0.2, w("redonda") - 0.2; S.on(lambda t: (a.pose(0, 0.22 * t), b.pose(0, 0.22 * t), L[0](smooth((t - ta) / 0.5)), L[1](smooth((t - tb) / 0.5))))
    S.camera((0, 0, -0.02), 5.5, (14, -10), (9, 9), lens=50); S.tag("COCHE: PLANA", lambda t: (0.46, 0, z0 + 1.0), ta, side=0, big=True, color="azul"); S.tag("MOTO: REDONDA", lambda t: (-0.46, 0.45, z0), tb, side=0, big=True, dy=0.13)


def e1(S, T, P, w):   # el coche da la curva casi derecho
    stage(S, "verde", 1.7); z0 = -0.62; S.floor_ob.location.z = z0 - 0.12; cyl(1.13, 0.12, (0, 0, z0 - 0.06), mat("#6f9a5b", 0.9), None, "z", 96, 0.015); anillo(0.50, 1.04, z0 + 0.003, mat("asfalto", 0.9)); [anillo(r, r + 0.012, z0 + 0.006, mat("blanco", 0.6)) for r in (0.525, 1.005)]; [anillo(0.766, 0.782, z0 + 0.006, mat("amarillo", 0.6), None, TAU * k / 20, TAU * (k + 0.5) / 20, 6) for k in range(20)]; [palm(None, (x, y, z0), h, sd) for x, y, h, sd in ((0.10, -0.10, 0.55, 2), (-0.16, 0.08, 0.42, 5))]
    g, q, ru = coche(None, (0, 0, 0), 0.40, "rojo"); f4 = [ball(0.10, (x, y, 0.015), mat(NAR, 0.4, emit=3.0, alpha=0.9), g, (1.35, 1.2, 0.15), n=3) for x in (-0.62, 0.62) for y in (-0.41, 0.41)]; r = 0.80; t4 = w("4") - 0.1

    @S.on
    def f(t):
        a = math.radians(-55 + 62 * t); g.location = (r * math.cos(a), r * math.sin(a), z0 + 0.006); g.rotation_euler = (0, 0, a - math.pi / 2); q.rotation_euler = (math.radians(-2.0), 0, 0); ru(r * a / 0.40)
        for o in f4:
            k = max(0.001, pop(t, t4, 0.35)); o.scale = (1.35 * k, 1.2 * k, 0.15 * k)
    S.camera((0, 0, -0.42), 5.7, (10, -8), (32, 30), lens=50); S.tag("4 RUEDAS", lambda t: Vector(g.location) + Vector((0, 0, 0.34)), t4, side=0, big=True, dy=-0.02)


def e2(S, T, P, w):   # la huella ocupa todo el ancho
    stage(S, "petroleo", 1.6); z0 = -0.72; S.floor_ob.location.z = z0; s = 1.45; a = Llanta("plana", None, s, at=(0, 0, z0)); h = box((0.336 * s, 1.0, 0.006), (0, 0, z0 + 0.003), mat(NAR, 0.5, emit=0.9), None, bevel=0); D = [box((0.336 * s, 0.014, 0.004), (0, 0, z0 + 0.007), mat("#a8541a", 0.7), None, bevel=0) for _ in range(20)]; y0, y1 = 0.85, -0.75; t1 = w("ancho"); m = mat("blanco", 0.4, emit=1.2); fl = flecha((0.168 * s, 1.36, z0 + 0.02), (-0.168 * s, 1.36, z0 + 0.02), m, 0.012)

    @S.on
    def f(t):
        y = lerp(y0, y1, smooth(t / (t1 + 0.2))) ; a.base.location.y = y; a.pose(0, y); L = 1.25 - y; h.scale = (1, L, 1); h.location.y = y + L / 2
        for k, o in enumerate(D):
            v = 1.18 - 0.105 * k; o.location.y = v; o.hide_render = v < y + 0.02
        hid(fl, t < t1 - 0.25)
    S.camera((0, 0.1, -0.12), 5.8, (24, 8), (17, 15), lens=50); S.tag("TODO SU ANCHO", lambda t: (0, 1.38, z0), t1 - 0.2, side=0, big=True, dy=0.13)


def perfil_moto():
    P = []
    for R, w_ in ((M.RW, 0.17), (M.RF, 0.12)):
        ri = R - w_ * 0.62; P += [(-(w_ / 2) * math.cos(math.pi * k / 40), R - (ri + (R - ri) * math.sin(math.pi * k / 40) ** 0.62)) for k in range(1, 40)]
    return P


PM = perfil_moto()


def acuesta(g, deg, z=0.0):
    """inclina la moto (que mira a -X) hacia +Y local... con la goma siempre tocando el piso."""
    a = math.radians(deg); g.rotation_euler = (-a, 0, 0); g.location.z = z - min(v * math.cos(a) - y * math.sin(a) for y, v in PM)


def pista(S, rc, z0, ancho=1.5, cx=1):
    """curva con centro en x = cx*rc: asfalto, rayas y bordillo. Devuelve el grupo que gira."""
    g = empty("pista", None, (cx * rc, 0, z0)); anillo(rc - ancho * 0.62, rc + ancho * 0.62, 0.002, mat("asfalto", 0.9), g, n=160); r = rc - ancho * 0.62; n = int(TAU * r / 0.30) // 2 * 2; A, B = mat("rojo", 0.6), mat("blanco", 0.6); [anillo(r - 0.17, r, 0.012, A if k % 2 else B, g, TAU * k / n, TAU * (k + 1) / n, 3) for k in range(n)]; q = int(TAU * (rc + 0.42) / 0.8); [anillo(rc + 0.40, rc + 0.46, 0.006, B, g, TAU * k / q, TAU * (k + 0.5) / q, 5) for k in range(q)]; return g


def e3(S, T, P, w):   # la moto se acuesta en la curva
    stage(S, "#2f6b52", 1.7, (0, 0, 0)); z0 = -0.82; S.floor_ob.location.z = z0; rc = 3.4; pi = pista(S, rc, z0); h = empty("rumbo", None, (0, 0, 0), (0, 0, -math.pi / 2)); m = M.Moto(h, "azul"); piloto(m.root); t0, t1 = w("para") - 0.1, w("acostar") + 0.25; v = 3.2

    @S.on
    def f(t):
        d = v * t; m.pose(d * m.ch.n2 / (TAU * M.RW)); acuesta(m.root, 4 + 38 * smooth((t - t0) / (t1 - t0)), z0); pi.rotation_euler = (0, 0, d / rc)
    S.camera((0.10, 0, -0.18), 5.6, (30, 10), (9, 9), lens=50); S.tag("SOLO 2 RUEDAS", lambda t: (0, 0.8, z0), w("2") - 0.1, t1=t1 - 0.35, side=0, big=True, dy=0.14, color="blanco"); S.tag("SE ACUESTA", lambda t: (0, 0.8, z0), t1 - 0.2, side=0, big=True, dy=0.14)


def sector(a0, a1, r0, r1, m, at, d=0.03):
    n = 24; A = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]; o = W.slab([(r1 * math.sin(a), r1 * math.cos(a)) for a in A] + [(r0 * math.sin(a), r0 * math.cos(a)) for a in reversed(A)], d, m); o.location = at; return o


def e4(S, T, P, w):   # transportador: 25 a 50, y 65 en MotoGP
    stage(S, "morado", 1.6); z0 = -0.78; S.floor_ob.location.z = z0; x0 = -0.52; s = 1.0; a = Llanta("redonda", None, s, at=(x0, 0, z0)); zb = z0; z0 = z0 + 0.165; C = (x0, -0.42, z0); sector(0, 90, 1.13, 1.46, mat("#e9ecf2", 0.5), C); g1 = sector(25, 50, 1.135, 1.455, mat("verde", 0.45, emit=0.25), (x0, -0.40, z0)); g2 = sector(63.6, 66.4, 1.10, 1.52, mat("rojo", 0.45, emit=0.8), (x0, -0.395, z0)); d = mat("#20242d", 0.6)
    for k in range(19):
        q = math.radians(5 * k); L = 0.12 if k % 2 == 0 else 0.06; box((0.010, 0.01, L), (x0 + (1.455 - L / 2) * math.sin(q), -0.372, z0 + (1.455 - L / 2) * math.cos(q)), d, None, rot=(0, q, 0), bevel=0)
    for k in (0, 30, 60, 90):
        q = math.radians(k); text3d(k, 0.095, d, None, (x0 + 1.23 * math.sin(q) + (0.0 if k else 0.09), -0.375, z0 + 1.23 * math.cos(q) + (0.07 if k == 90 else 0)), 0.008)
    pn = empty("aguja", None, (x0, -0.33, z0)); box((0.022, 0.02, 1.40), (0, 0, 0.70), mat(NAR, 0.4, emit=1.4), pn, bevel=0); t = [w("25"), w("50"), w("65")]; G = lambda q: 25 * smooth((q - t[0] + 1.0) / 1.0) + 25 * smooth((q - t[1] + 0.45) / 0.7) + 15 * smooth((q - t[2] + 0.75) / 0.9)

    @S.on
    def f(q):
        v = G(q); a.pose(v, 0.9 * q, -0.165 * math.radians(v)); pn.rotation_euler = (0, math.radians(v), 0); grow(g1, 1 if q > t[0] - 0.1 else 0.001); hid(g1, q < t[0] - 0.1); hid(g2, q < t[2] - 0.35)
    S.camera((0.12, 0, -0.10), 5.9, (8, -8), (6, 6), lens=50); S.tag(lambda q: f"{round(G(q))}°", lambda q: (x0 + 1.46 * math.sin(math.radians(G(q))), -0.4, z0 + 1.46 * math.cos(math.radians(G(q)))), t[0] - 0.5, side=0, big=True); S.tag("CASI TODAS: 25° A 50°", lambda q: (0.1, 0.4, zb), t[0] + 0.1, t1=w("motogp") - 0.1, side=0, big=True, color="verde", dy=0.14); S.tag("MOTOGP: 65°", lambda q: (0.1, 0.4, zb), w("motogp"), side=0, big=True, color="rojo", dy=0.14)


def e5(S, T, P, w):   # plana y acostada: solo la orilla
    stage(S, "vino", 1.6); z0 = -0.66; S.floor_ob.location.z = z0; s = 1.35; a = Llanta("plana", None, s, at=(-0.18, 0, z0)); t0, t1 = w("acostarse") - 0.25, w("apoyada"); W0 = 0.30 * s; ok, no = mat("verde", 0.5, emit=1.0), mat("rojo", 0.5, emit=1.6); A = box((1, 0.62, 0.008), (0, 0.10, z0 + 0.004), ok, None, bevel=0); B = box((0.045 * s, 0.62, 0.008), (0, 0.10, z0 + 0.004), no, None, bevel=0)

    @S.on
    def f(t):
        g = 45 * smooth((t - t0) / (t1 - t0)); a.pose(g, 0.5 * t, W0 / 2 if g > 0.01 else 0); hid(A, g > 0.5); hid(B, g <= 0.5); A.scale = (W0 * 1.1, 1, 1); A.location.x = -0.18; B.location.x = -0.18 + W0 / 2
        if g <= 0.01:
            a.pose(0, 0.5 * t, 0)
    S.camera((0.05, 0, -0.06), 5.5, (14, -10), (12, 11), lens=50); S.tag("SOLO LA ORILLA", lambda t: (-0.18 + W0 / 2, 0.42, z0), w("solo"), side=0, big=True, color="rojo", dy=0.14)


def e6(S, T, P, w):   # redonda: derecha o acostada, siempre hay goma en el piso
    stage(S, "azul", 1.6); z0 = -0.66; S.floor_ob.location.z = z0; s = 1.15; a = Llanta("redonda", None, s, at=(0, 0, z0)); p = ball(1.0, (0, 0.12, z0 + 0.004), mat("verde", 0.5, emit=1.2), None, (0.10, 0.36, 0.006), n=4); t0 = w("acostada") - 0.2; L = lambda t: 48 * smooth((t - t0) / 0.7) - 96 * smooth((t - t0 - 0.95) / 1.1)

    @S.on
    def f(t):
        x = a.pose(L(t), 0.8 * t); p.location.x = x
    S.camera((0, 0, -0.06), 5.6, (12, -10), (12, 11), lens=50); S.tag("SIEMPRE APOYA", lambda t: (p.location.x, 0.48, z0), w("siempre") - 0.1, side=0, big=True, color="verde", dy=0.14)


class Cono:
    """rueda sin resbalar alrededor de su punta (origen). al = angulo entre el eje y la mesa."""

    def __init__(self, al, z0):
        self.al, self.z0, self.g = al, z0, empty("cono")

    def pose(self, fi, tilt=0.0, piv=0.0):
        m = Matrix.Rotation(-self.al, 4, "Y") @ Matrix.Rotation(-fi / math.sin(self.al), 4, "X")
        if tilt:
            m = Matrix.Translation((piv, 0, 0)) @ Matrix.Rotation(-tilt, 4, "Y") @ Matrix.Translation((-piv, 0, 0)) @ m
        self.g.matrix_local = Matrix.Translation((0, 0, self.z0)) @ Matrix.Rotation(fi, 4, "Z") @ m


def vaso(parent, r1, r2, L, x0, c="#38b6c9", bocacol=NAR, basecol="#5a7bff"):
    """vaso conico con el eje en X: fondo (r1) en x0, boca (r2) en x0+L."""
    e = empty("vaso", parent, (x0, 0, 0), (0, 0, -math.pi / 2)); f = 0.018; m = mat(c, 0.25, coat=0.7); lathe([(0.0, 0.0), (r1, 0.0), (r2, L), (r2 - f, L), (r1 - f, f * 1.5), (0.0, f * 1.5)], m, e, 72, closed=False); lathe([(r2 - f * 1.1, L + 0.003), (r2 + 0.0015, L + 0.003), (r2 + 0.0015 - (r2 - r1) * 0.07, L * 0.93), (r2 - f * 1.2, L * 0.93)], mat(bocacol, 0.35, emit=0.5), e, 72); lathe([(0.0, -0.002), (r1 + 0.001, -0.002), (r1 + 0.001 + (r2 - r1) * 0.07, L * 0.07), (0.0, L * 0.05)], mat(basecol, 0.35, emit=0.4), e, 72)
    for k in range(6):
        a = TAU * k / 6; q = [(lerp(r1, r2, u) * 1.002, L * u) for u in (0.16, 0.84)]; tube([(r * math.cos(a), y, r * math.sin(a)) for r, y in q], 0.013, mat("blanco", 0.4), e, smooth_path=False, n=2)
    return e


def e7(S, T, P, w):   # el vaso acostado gira en circulo
    stage(S, "tierra", 1.7); z0 = -0.50; S.floor_ob.location.z = z0 - 0.62; cyl(1.14, 0.10, (0, 0, z0 - 0.05), mat("madera", 0.45, coat=0.3), None, "z", 96, 0.02); cyl(0.14, 0.5, (0, 0, z0 - 0.35), mat("madera", 0.5), None, "z", 32, 0.02); r1, r2, L = 0.15, 0.29, 0.44; al = math.atan((r2 - r1) / L); x0 = r1 / math.tan(al); D1, D2 = x0 / math.cos(al), (x0 + L) / math.cos(al); c = Cono(al, z0); vaso(c.g, r1, r2, L, x0); f0 = math.radians(150); t0, t1, t2 = w("acuesta") + 0.1, w("empujalo") + 0.15, T - 0.1; tot = TAU * 0.98; n = 120
    # D1 es la orilla del fondo que toca la mesa: sobre ella se acuesta
    AR = [W.ribbon([(r * math.cos(f0 + tot * k / n), r * math.sin(f0 + tot * k / n), z0 + 0.006) for k in range(n + 1)], 0.011, mat(q, 0.4, emit=1.3)) for r, q in ((D2, NAR), (D1, "#5a7bff"))]

    @S.on
    def f(t):
        k = cl((t - t0) / 0.5); ti = (math.pi / 2 - al) * (1 - k * k); u = cl((t - t1) / (t2 - t1)); u = u * u * 0.35 / 0.35 if False else (u ** 1.35); c.pose(f0 + tot * u, ti, D1); [r(u) for r in AR]
    S.camera((0, 0, -0.42), 6.3, (10, -8), (36, 33), lens=50); S.tag("ACUESTA UN VASO", lambda t: (0, 1.0, z0 - 0.04), w("acuesta"), t1=w("gira") - 0.15, side=0, big=True, color="blanco", dy=0.14); S.tag("GIRA EN CÍRCULO", lambda t: (0, 1.0, z0 - 0.04), w("gira") - 0.05, side=0, big=True, dy=0.14)


def e8(S, T, P, w):   # una vuelta de la boca avanza mas que una vuelta del fondo
    stage(S, "verde", 1.8); z0 = -0.78; S.floor_ob.location.z = z0; r1, r2 = 0.15, 0.30; X = 0.96; Y = (-0.30, 0.42); C = (NAR, "#5a7bff"); D = []; box((2.45, 1.5, 0.05), (0, 0.05, z0 + 0.025), mat("#20242d", 0.45, 0.2), None, bevel=0.012); z = z0 + 0.05; v = empty("v", None, (0, -0.55, 0.62), (0, -math.pi / 2, 0)); vaso(v, r1, r2, 0.52, -0.26); cyl(0.05, 0.55, (0, -0.55, 0.08), steel(), None, "z", 24); cyl(0.20, 0.04, (0, -0.55, z + 0.02), steel(), None, "z", 40)
    cyl(0.05, 1.0, (0, -0.55, -0.22), steel(), None, "z", 24)
    for r, y, c in zip((r2, r1), Y, C):
        e = empty("disco", None, (X, y, z + 0.012 + r)); lathe([(r * 0.78, -0.05), (r, -0.05), (r, 0.05), (r * 0.78, 0.05)], mat(c, 0.35, coat=0.5, emit=0.25), e, 80); cyl(r * 0.80, 0.05, (0, 0, 0), mat("#38b6c9", 0.35, coat=0.5), e, "y", 64, 0.003); box((0.035, 0.112, r * 0.95), (0, 0, -r * 0.5), mat("blanco", 0.4, emit=0.6), e, bevel=0.004); s = box((1, 0.10, 0.010), (0, y, z + 0.005), mat(c, 0.5, emit=0.9), None, bevel=0); D.append((e, s, r))
    t0, t1 = w("avanza") - 1.4, w("vuelta") + 0.35

    @S.on
    def f(t):
        a = TAU * smooth((t - t0) / (t1 - t0)) if t > t0 else 0.0
        for e, s, r in D:
            d = a * r; e.location.x = X - d; e.rotation_euler = (0, -d / r, 0); s.scale = (max(0.001, d), 1, 1); s.location.x = X - d / 2
        v.rotation_euler = (0, -math.pi / 2, 0)
    S.camera((0, 0, -0.12), 6.7, (10, -8), (17, 16), lens=50); S.tag("BOCA", lambda t: D[0][0].location, 0.4, side=0, color="naranja", dy=-0.025); S.tag("FONDO", lambda t: (D[1][0].location.x, 0.60, z), 0.8, t1=w("avanza"), side=0, color="#5a7bff", dy=0.13); S.tag("1 VUELTA: LA BOCA AVANZA MÁS", lambda t: (0, 0.80, z0), w("avanza") + 0.1, side=0, big=False, color="naranja", dy=0.15)


def e9(S, T, P, w):   # la llanta inclinada es un cono: rueda en circulo igual que el vaso
    stage(S, "petroleo", 1.6); z0 = -0.52; S.floor_ob.location.z = z0 - 0.08; plato(z0, 1.10); s = 1.0; R, rh = 0.5 * s, 0.165 * s; th = math.radians(46); zc = (R - rh) * math.cos(th) + rh; ce = zc / math.sin(th); d = zc / math.tan(th) + (R - rh) * math.sin(th); c = Cono(th, z0); l = Llanta("redonda", c.g, s); l.base.location = (ce, 0, 0); l.g.location = (0, 0, 0); xk = d * math.cos(th); tc = w("igual") - 0.35; co = empty("cono", c.g, (0, 0, 0), (0, 0, -math.pi / 2)); lathe([(math.tan(th) * x, x) for x in (0.12, xk - 0.02)] + [(math.tan(th) * xk - 0.05, xk - 0.02), (math.tan(th) * 0.12 - 0.02, 0.135)], mat(NAR, 0.35, emit=0.5, alpha=0.62), co, 72); f0 = math.radians(70); tot = math.radians(400); n = 200
    AR = [W.ribbon([(r * math.cos(f0 + tot * k / n), r * math.sin(f0 + tot * k / n), z0 + 0.008) for k in range(int(n * 0.89))], 0.011, mat(q, 0.4, emit=1.3)) for r, q in ((d + 0.055, NAR), (d - 0.055, "#5a7bff"))]

    @S.on
    def f(t):
        u = t / T; c.pose(f0 + tot * u); [r(min(1, u / 0.89)) for r in AR]; hid(co, t < tc)
    S.camera((0, 0, -0.20), 6.0, (10, -8), (30, 27), lens=50); S.tag("IGUAL QUE EL VASO", lambda t: (0, 1.0, z0 - 0.04), w("igual") - 0.1, t1=w("lado") - 0.1, side=0, big=True, color="blanco", dy=0.14); S.tag("AFUERA RUEDA MÁS", lambda t: (0, 1.0, z0 - 0.04), w("lado"), side=0, big=True, dy=0.14)


def e10(S, T, P, w):   # empuje de caida: flechas del apoyo hacia adentro de la curva
    stage(S, "#5a3d7a", 1.7); z0 = -0.80; S.floor_ob.location.z = z0; rc = 3.4; pi = pista(S, rc, z0, 1.5, -1); h = empty("rumbo", None, (0.22, 0, 0), (0, 0, -math.pi / 2)); m = M.Moto(h, "naranja"); piloto(m.root, "azul", "amarillo"); v = 3.2; F = []; t0 = w("empuje") - 0.1; mm = mat("amarillo", 0.4, emit=1.8)
    for y in (0.72, -0.69):
        e = empty("f", None, (0.10, y, z0 + 0.05)); flecha((0, 0, 0), (-0.85, 0, 0), mm, 0.030, False, e); F.append(e)

    @S.on
    def f(t):
        d = v * t; m.pose(d * m.ch.n2 / (TAU * M.RW)); acuesta(m.root, -40 - 1.5 * math.sin(1.6 * t), z0); pi.rotation_euler = (0, 0, -d / rc)
        for i, e in enumerate(F):
            k = pop(t, t0 + 0.15 * i, 0.4) * (1 + 0.07 * math.sin(5 * t)); e.scale = (max(0.001, k),) * 3
    S.camera((-0.05, 0, -0.20), 5.6, (-32, -14), (13, 12), lens=50); S.tag("EMPUJE DE CAÍDA", lambda t: (-0.35, 0.75, z0), t0 + 0.2, side=0, big=True, color="amarillo", dy=0.15)


def e11(S, T, P, w):   # cada una nacio para lo suyo
    stage(S, "azul", 1.8); z0 = -0.72; S.floor_ob.location.z = z0 - 0.10
    for x, c in ((0.66, "#5ec2ff"), (-0.68, NAR)):
        cyl(0.56, 0.10, (x, 0, z0 - 0.05), mat("asfalto", 0.8), None, "z", 80, 0.01); lathe([(0.555, -0.02), (0.575, -0.02), (0.575, 0.02), (0.555, 0.02)], mat(c, 0.4, emit=1.2), None, 80, at=(x, 0, z0 - 0.02), rot=(math.pi / 2, 0, 0))
    a, q, ru = coche(None, (0.66, 0, z0), 0.72, "azul"); a.rotation_euler = (0, 0, -math.pi / 2 + 0.35); h = empty("rumbo", None, (-0.74, 0, 0), (0, 0, -math.pi / 2 - 0.25)); h.scale = (0.80,) * 3; m = M.Moto(h, "naranja"); piloto(m.root, "rojo", "blanco"); t0 = w("acostarse") - 0.45

    @S.on
    def f(t):
        ru(1.6 * t); m.pose(9 * t); acuesta(m.root, 36 * smooth((t - t0) / 0.8), z0 / 0.80); a.location.z = z0 + 0.004 * math.sin(9 * t)
    S.camera((0, 0, -0.10), 6.9, (9, -8), (10, 10), lens=50); S.tag("PLANA", lambda t: (0.66, 0.5, z0 - 0.05), w("plana") - 0.1, side=0, big=True, color="azul", dy=0.14); S.tag("PARA ACOSTARSE", lambda t: (-0.62, 0.5, z0 - 0.05), w("acostarse") - 0.1, side=0, big=True, dy=0.14)


def fin(S, T, P, w):
    stage(S, "morado", 1.6); z0 = -0.70; S.floor_ob.location.z = z0 - 0.10; q = empty("todo"); cyl(1.02, 0.10, (0, 0, z0 - 0.05), mat("#20242d", 0.35, 0.3), q, "z", 90, 0.015); a = Llanta("plana", q, 0.88, "acero", (0.46, -0.05, z0)); b = Llanta("redonda", q, 0.88, "naranja", (-0.46, -0.05, z0)); a.pose(0); b.pose(0); text3d("?", 0.46, mat("naranja", 0.4, emit=0.5), q, (0, 0.0, 0.42), 0.06)
    S.on(lambda t: setattr(q, "rotation_euler", (0, 0, math.radians(-20 + 40 * t / T)))); S.camera((0, 0, -0.10), 5.6, (0, 0), (9, 9), lens=50)
