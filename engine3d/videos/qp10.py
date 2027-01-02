"""qp10: caer en un hoyo negro (corto). Te estira (NASA); uno de 8 soles rompe a unos 400 km y su orilla esta a 24 km (UC Riverside), dibujado a escala;
Sagitario A* = 4.3 millones de soles y 12.8 s de la orilla al final (NASA); desde lejos se ve lento, rojo y se apaga. La ultima escena es la del inicio en tiempo negativo."""
from nf28 import estrellas, noche
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
from world import ribbon
from qp09 import Luz, circle3
import numpy as np
import random


def negro():
    m = bpy.data.materials.get("vacio") or bpy.data.materials.new("vacio"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0; return m


def anillo(r0, r1, parent=None, plano="xy", seed=1, fuerza=3.0, na=220, nr=16, borde=0.25, vetas=1.0):
    """corona de gas brillante con vetas: blanca adentro, naranja y roja afuera, se desvanece en la orilla."""
    from mathutils import noise
    V, F, C = [], [], []
    for j in range(nr + 1):
        u = j / nr; r = lerp(r0, r1, u)
        for i in range(na):
            a = TAU * i / na; V.append((r * math.cos(a), r * math.sin(a), 0) if plano == "xy" else (r * math.cos(a), 0, r * math.sin(a))); q = 0.5 + 0.5 * noise.noise(Vector((2.2 * math.cos(a + 2.2 * u), 2.2 * math.sin(a + 2.2 * u), 9 * u + seed))) * 1.9; q = lerp(1.0, cl(q, 0.08, 1.0), vetas)
            c = [lerp(x, y, cl(u / 0.45)) for x, y in zip((1.0, 0.86, 0.60), (1.0, 0.42, 0.08))] if u < 0.45 else [lerp(x, y, cl((u - 0.45) / 0.55)) for x, y in zip((1.0, 0.42, 0.08), (0.55, 0.07, 0.03))]; C += [*c, cl(q * cl(u / 0.06 + 0.3) * cl((1 - u) / (1 - borde)) ** 0.8)]
    F = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nr) for i in range(na)]
    m = bpy.data.materials.new("gas"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeVertexColor"); t.layer_name = "c"; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Emission Strength"].default_value = fuerza
    o = mesh("gas", V, F, m, parent, sm=True); o.data.color_attributes.new("c", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(C, np.float32)); return o


class Hoyo:
    """hoyo negro: esfera sin luz, anillo de luz doblada y disco de gas inclinado que gira. gira(t)."""

    def __init__(self, at, R=0.7, parent=None, disco=2.6, tilt=-0.24, roll=0.10, f=3.0):
        g = self.g = empty("hoyo", parent, at); ball(R, (0, 0, 0), negro(), g); self.h = anillo(R * 1.02, R * 1.55, g, "xz", 3, f * 0.9, borde=0.1, vetas=0.6); self.h.location.y = -0.02; an = tube(circle3(R * 1.045, 64), R * 0.022, mat("#fff0cf", 0.5, emit=5.0), g, closed=True); an.location.y = 0.01; e = empty("plano", g, (0, 0, 0), (tilt, roll, 0)); self.d = anillo(R * 1.28, R * disco, e, "xy", 5, f)

    def gira(self, t, v=0.9):
        self.d.rotation_euler = (0, 0, v * t); self.h.rotation_euler = (0, -0.5 * v * t, 0)


def astro(at=(0, 0, 0), s=0.62, c=None):
    B = Cuerpo(None, at, s, traje=True); [hid(e, True) for e, _ in B.pelo]; B.s = s; return B


def estira(B, k, a=0.0):
    """k: 0 normal, 1 = largo como fideo y los pies mucho mas que la cabeza. a: 0..1 aprieta los lados."""
    x, z = (1 - 0.22 * k) * (1 - 0.80 * a), 1 + 0.55 * k + 0.9 * a; B.g.scale = (B.s * x, B.s * x, B.s * z); q = (1 - 0.3 * a); B.J["cuello"].scale = (q / x * (1 - 0.55 * a), q / x * (1 - 0.55 * a), q / z * (1 + 0.5 * a)); B.casco.scale = B.J["cuello"].scale; l = 1 - 0.30 * k
    for p in "di":
        B.J["cadera" + p].scale = (l, l, 1 + 1.25 * k); B.J["hombro" + p].scale = (1 / x ** 0.5, 1 / x ** 0.5, 1)


def cuelga(B, top, x=0.0, y=0.0):
    """deja la punta del casco en la altura top: asi se estira solo hacia abajo y no tapa los subtitulos."""
    B.g.location = (x, y, top - 0.545 * B.g.scale[2] - 0.25 * B.g.scale[2] * B.casco.scale[2])


def cae(B, t, f=1.0):
    """cae de pie: piernas abajo que patalean un poco y brazos arriba."""
    s = math.sin
    for q, x in (("d", -1), ("i", 1)):
        p = 1.1 * x; B.J["hombro" + q].rotation_euler = (0.3 * s(3.1 * t + p) * f, -x * (2.05 + 0.30 * s(3.7 * t + p) * f), 0); B.J["codo" + q].rotation_euler = (0.45 + 0.35 * s(4.1 * t + 2 * p) * f, 0, 0); B.J["cadera" + q].rotation_euler = (0.20 * s(3.3 * t + 1.6 * p) * f, -x * 0.07, 0); B.J["rodilla" + q].rotation_euler = (-0.18 - 0.16 * s(3.5 * t + 2 * p) * f, 0, 0)
    B.J["cuello"].rotation_euler = (-0.12 + 0.10 * s(1.7 * t), 0.14 * s(1.3 * t), 0)


T0 = 4.6


def toma(S, off, T, w=None):   # cae de pie hacia el hoyo; cuando se dice, se estira
    noche(S, "#0b1030"); S.floor_ob.location.z = -6; estrellas(170, 7, y=-6.5, w=6.0, h=10.0); H = Hoyo((0.0, -0.75, -1.30), 0.66); B = astro((0, 0.15, 0.50), 0.58); t1 = (w("estira") if w else 99) - 0.05; r = random.Random(3); P = [(ball(0.016, (0, 0, 0), mat("#ffd9a0", 0.5, emit=3.0), None, low=True, n=2), r.uniform(0, 1), r.uniform(0, TAU), r.uniform(0.7, 1.5)) for _ in range(26)]

    @S.on
    def f(t):
        g = t + off; k = smooth((g - t1) / 0.75); H.gira(g); cae(B, g, 1 - 0.55 * k); estira(B, 1.12 * k + 0.025 * k * math.sin(9 * g)); cuelga(B, 0.80 - 0.035 * g, 0.02 * math.sin(1.7 * g), 0.15); B.g.rotation_euler = (0.05 * math.sin(1.2 * g), 0.10 * math.sin(1.5 * g) * (1 - k), 0.30 * math.sin(0.8 * g) * (1 - 0.6 * k)); B.boca.scale = (1.0, 0.5, 1.1 + 0.4 * math.sin(5 * g))
        for o, u, a, q in P:
            v = (u + 0.45 * g) % 1; d = 1.45 * q * (1 - v) + 0.30; b = a + 2.6 * v * v; o.location = (d * math.cos(b), -0.70 + 0.5 * math.sin(b) * d, -1.30 + 0.35 * d * math.sin(b) + 0.15); grow(o, min(1, 6 * v, 5 * (1 - v)))
    az = lambda g: 9 - 15 * g / T0
    S.camera((0, 0, -0.34), 5.7, (az(off), az(off + T)), (4, 4), lens=50); S.tag("HOYO NEGRO", (0.0, -0.1, -1.66), -9, t1=t1 - 0.1, side=0, big=True, dy=0.155); S.tag("TE ESTIRA", (0.0, -0.1, -1.66), t1, side=0, big=True, color="rojo", dy=0.155)


def e0(S, T, P, w):
    toma(S, 0.0, T, w)


def borde(z, R=7.0, c="#ff9a3d", al=1.0, y=0.0):
    """la orilla de un hoyo enorme: arco brillante y todo lo de abajo en negro."""
    g = empty("borde", None, (0, y, z - R)); o = cyl(R, 0.02, (0, -0.03, 0), negro(), g, "y", 360) if al >= 1 else ball(R, (0, 0, 0), mat("#000000", 1.0, alpha=al), g, low=True, n=6); P = [(R * math.sin(a), 0, R * math.cos(a)) for a in [(-0.5 + k / 60) * 0.9 for k in range(61)]]; tube(P, 0.022, mat(c, 0.5, emit=4.0), g, n=3); return g, o


def e1(S, T, P, w):   # tres flechas: la de los pies es mucho mas grande que la de la cabeza
    noche(S, "#23164a"); S.floor_ob.location.z = -6; estrellas(110, 9, y=-5.5, w=5.0, h=8.5); borde(-1.38, 4.0, y=-0.6); B = astro((0.10, 0, 0.42), 0.72); M_ = [mat(c, 0.4, emit=0.8) for c in ("#ffd05a", "#ff9a3d", "#ff4d3d")]; A = []; t0 = w("jala") - 0.2; DAT = ((0.62, 0.22, 0.026), (0.06, 0.42, 0.040), (-0.52, 0.80, 0.066))
    for (z, L, r), m in zip(DAT, M_):
        for x in (-0.62, 0.78):
            A.append((flecha((x, 0.1, z), (x, 0.1, z - L), r, m), z, x))

    @S.on
    def f(t):
        k = 0.10 + 0.62 * smooth((t - t0) / (T - t0 - 0.4)); cae(B, t, 0.8); estira(B, k); cuelga(B, 0.80 + 0.02 * math.sin(2 * t), 0.08); B.g.rotation_euler = (0, 0.03 * math.sin(1.6 * t), 0.25 * math.sin(0.9 * t))
        for i, (o, z, x) in enumerate(A):
            q = pop(t, 0.05 + 0.10 * (i // 2), 0.4); o.scale = (q, q, max(0.001, q * (1 + 0.10 * math.sin(8 * t + i // 2)))); o.location.z = z - 0.05 * abs(math.sin(4 * t))
    S.camera((0.0, 0, -0.24), 5.5, (11, -9), (4, 4), lens=50); S.tag("CABEZA: POCO", lambda t: (-0.62, 0.1, 0.62), 0.15, t1=w("mucho") - 0.1, side=0, color="amarillo", dy=0.16); S.tag("PIES: MUCHO MÁS", lambda t: (0.08, 0.3, -1.42), w("pies") - 0.1, side=0, big=True, color="rojo", dy=0.13)


def e2(S, T, P, w):   # flechas de los lados lo aprietan hasta hacerlo un hilo
    noche(S, "#10304a"); S.floor_ob.location.z = -6; estrellas(90, 12, y=-5.5, w=5.0, h=8.5); borde(-1.62, 4.0, y=-0.6); B = astro((0, 0, 0.45), 0.72); m = mat("#5ad1ff", 0.4, emit=0.9); A = [(flecha((x * 0.95, 0.1, z), (x * 0.50, 0.1, z), 0.045, m), x) for z in (0.50, 0.02, -0.46, -0.94) for x in (-1, 1)]; t0, t1 = w("aprieta") - 0.15, w("hilo") + 0.15

    @S.on
    def f(t):
        a = smooth((t - t0) / (t1 - t0)); cae(B, t, 0.7 * (1 - a) + 0.1); estira(B, 0.72 + 0.10 * a, 0.93 * a); cuelga(B, 0.80, 0.008 * math.sin(30 * t) * a * (1 - a) * 4); B.g.rotation_euler = (0, 0, 0.2 * (1 - a) * math.sin(1.2 * t))
        for p, s in (("d", -1), ("i", 1)):
            h = B.J["hombro" + p]; h.rotation_euler = (h.rotation_euler.x * (1 - a), lerp(h.rotation_euler.y, -s * 0.10, a), 0)
        for i, (o, x) in enumerate(A):
            o.location.x = x * (0.98 - 0.36 * a + 0.05 * math.sin(7 * t + i // 2))
    S.camera((0.0, 0, -0.24), 5.5, (9, -8), (4, 4), lens=50); S.tag("TE APRIETA", (0, 0.2, -1.45), w("aprieta") - 0.15, t1=w("hilo") - 0.15, side=0, big=True, color="azul", dy=0.13); S.tag("UN HILO", (0, 0.2, -1.45), w("hilo") - 0.05, side=0, big=True, dy=0.13)


def e3(S, T, P, w):   # a escala: la orilla (24 km) es la bolita; te rompe en el circulo de 400 km
    stage(S, "#1b2a63", 1.8); S.floor_ob.location.z = -3.2; R = 0.98; rs = R * 24 / 400; C = Vector((0, 0, -0.42)); ball(rs, C, negro(), None); tube([C + Vector(p) for p in circle3(rs * 1.18, 40)], 0.010, mat("#ffb054", 0.5, emit=5.0), None, closed=True); D = []
    for k in range(44):
        a = TAU * k / 44; D.append(box((0.085, 0.02, 0.022), C + Vector((R * math.cos(a), 0, R * math.sin(a))), mat("rojo", 0.5, emit=1.4), None, rot=(0, -a + math.pi / 2, 0), bevel=0))
    t1 = w("rompe") + 0.05; B = astro((0, 0, 0), 0.30); rr = random.Random(2); cs = [mat("#eef1f6", 0.5), mat("#3b4a66", 0.6), mat("#ff9a3d", 0.5, emit=0.5), mat("#c3cbd8", 0.5)]; Q = [(ball(rr.uniform(0.022, 0.046), (0, 0, 0), cs[k % 4], None, (1, 1, 1.5), low=True, n=2), k / 46, rr.gauss(0, 1.1)) for k in range(46)]; top = C.z + R + 0.02

    def pt(u):        # caida en curva del circulo a la bolita
        r = R * max(0.0, 1 - u) ** 0.66; a = math.pi / 2 + 1.5 * u ** 1.6; return C + Vector((r * math.cos(a), 0, r * math.sin(a)))

    @S.on
    def f(t):
        k = smooth((t - t1 + 0.45) / 0.5); cae(B, 1.3 * t, 1); estira(B, 1.5 * k, 0.5 * k); B.g.location = (0, 0.02, lerp(top + 0.62, top + 0.24, cl((t + 0.6) / (t1 + 0.6)))); hid(B.g, t > t1 + 0.12); u = t - t1
        for i, d in enumerate(D):
            d.scale = (1, 1, 1 + (0.9 * max(0.0, math.sin(10 * u)) * math.exp(-1.5 * u) if u > 0 else 0))
        for o, q, j in Q:
            v = (u - 0.03 - 0.55 * q) / 0.95; hid(o, u < 0.05 or v > 1); z0 = top + 0.30 * q * 1.6
            if v < 0:
                o.location = (0.07 * j, 0.02, z0)
            else:
                p = pt(cl(v) ** 1.3); o.location = p.lerp(Vector((0.07 * j, 0.02, z0)), (1 - cl(v * 5))) + Vector((0.07 * j * (1 - cl(v)) ** 0.7, 0.02, 0))
    S.camera((0, 0, -0.20), 5.9, (9, -8), (3, 3), lens=50); S.tag("AQUÍ TE ROMPE: 400 KM", C + Vector((-0.30, 0, -R * 0.95)), 0.1, side=0, color="rojo", dy=0.135); S.tag("LA ORILLA: 24 KM", C + Vector((0, 0.05, -rs)), w("llegar"), side=0, color="amarillo", dy=0.155)


def e4(S, T, P, w):   # en uno gigante la cruza entero y saludando
    noche(S, "#3b1746"); S.floor_ob.location.z = -14; estrellas(120, 15, y=-9.5, w=6.5, h=11.0); z = -0.25; g, o = borde(z, 7.0, al=0.62); B = astro((0, 0, 0), 0.74); t1 = w("orilla") + 0.05; G = [tube([(0.02 * 0 + 7.0 * math.sin(a) * math.cos(b), 7.0 * math.sin(a) * math.sin(b), 7.0 * math.cos(a)) for b in np.linspace(0, TAU, 80)], 0.006, mat("#ff9a3d", 0.5, emit=1.0), g, n=2) for a in (0.16, 0.30, 0.44)]

    @S.on
    def f(t):
        zz = z + 0.28 - 0.42 * (t - t1); cae(B, t, 0.5); estira(B, 0.0); B.J["hombrod"].rotation_euler = (0, 2.5 + 0.35 * math.sin(9 * t), 0); B.J["codod"].rotation_euler = (0.3, 0, 0); B.J["hombroi"].rotation_euler = (0.1, -0.35, 0); B.J["codoi"].rotation_euler = (0.3, 0, 0); B.g.location = (0, 0, zz); B.g.rotation_euler = (0, 0.05 * math.sin(1.4 * t), 0.2 * math.sin(0.8 * t)); B.boca.scale = (1.5, 0.5, 0.55)
    S.camera((0, 0, -0.22), 5.8, (10, -9), (5, 5), lens=50); S.tag("LA ORILLA", lambda t: (-0.72, 0, z - 0.04), 0.1, side=0, big=True, dy=-0.005); S.tag("NO SIENTES NADA", (0, 0.3, -1.45), w("ni") - 0.05, side=0, big=True, color="verde", dy=0.13)


def e5(S, T, P, w):   # balanza: el hoyo del centro de la galaxia contra un monton de soles
    stage(S, "#173a5a", 1.8); S.floor_ob.location.z = -1.32; L = mat("laton", 0.28, 0.9); cyl(0.42, 0.10, (0, -0.1, -1.27), L, None, "z", 64, 0.02); cyl(0.045, 1.95, (0, -0.1, -0.30), L, None, "z", 32); ball(0.075, (0, -0.1, 0.70), L); V = empty("viga", None, (0, -0.1, 0.58)); box((1.42, 0.07, 0.07), (0, 0, 0), L, V, bevel=0.02); U = []
    for x in (-0.68, 0.68):
        e = empty("plato", None, (x, -0.1, 0)); lathe([(0.0, -0.10), (0.20, -0.085), (0.34, -0.02), (0.385, 0.03), (0.365, 0.03), (0.32, -0.005), (0.19, -0.06), (0.0, -0.075)], L, e, 64, rot=(math.pi / 2, 0, 0), closed=False); [tube([(0.37 * math.cos(a), 0.37 * math.sin(a), 0.02), (0, 0, 0.92)], 0.007, L, e, smooth_path=False, n=2) for a in (0.5, 0.5 + TAU / 3, 0.5 + 2 * TAU / 3)]; U.append((e, x))
    h = Hoyo((0, 0, 0.17), 0.20, U[1][0], 1.9, -0.12, 0.12, 2.4); r = random.Random(6); su = mat("#ffc83a", 0.5, emit=1.5); pr = ball(0.030, (0, 0, 0), su, None, low=True, n=2); pr.hide_render = True; N = []
    for k in range(520):
        q = (k / 520) ** 0.9; R = 0.33 * math.sqrt(r.random()); zz = -0.03 + 0.25 * q * (1 - (R / 0.36) ** 2) + 0.10 * (R / 0.36) ** 2; a = r.uniform(0, TAU); o = pr.copy(); link(o, U[0][0]); o.location = (R * math.cos(a), R * math.sin(a), zz); o.scale = (r.uniform(0.7, 1.2),) * 3; N.append((o, k / 520))
    t0, t1 = 0.1, w("millones") + 0.15; F = lambda t: cl((t - t0) / (t1 - t0)) ** 1.5

    @S.on
    def f(t):
        v = F(t); b = 0.20 * (1 - smooth(v)) + 0.012 * math.sin(6 * t); V.rotation_euler = (0, b, 0); h.gira(t, 1.4)
        for e, x in U:
            e.location = (x * math.cos(b), -0.1, 0.58 - x * math.sin(b) - 0.92)
        for o, k in N:
            o.hide_render = k > v + 0.001
    S.camera((0, 0, -0.25), 5.5, (12, -10), (11, 11), lens=50); S.tag("CENTRO DE LA GALAXIA", lambda t: U[1][0].matrix_world.translation + Vector((-0.1, 0.35, -0.06)), 0.05, side=0, color="blanco", dy=0.205); S.tag(lambda t: f"{4300000 * F(t):,.0f} SOLES", lambda t: U[0][0].matrix_world.translation + Vector((0, 0.35, -0.06)), 0.05, side=0, big=True, dy=0.115)


def e6(S, T, P, w):   # adentro: los rayos de la linterna se doblan y nunca llegan a la orilla
    noche(S, "#16245a"); S.floor_ob.location.z = -14; estrellas(70, 18, y=-9.5, w=6.5, h=11.0); z = 0.52; borde(z, 4.2, y=-1.6); B = astro((0, -0.55, -0.92), 0.50); li = empty("linterna", None, (0, 0.0, -0.62)); cyl(0.050, 0.24, (0, 0, -0.10), mat("amarillo", 0.4, coat=0.5), li, "z", 32, 0.01); cyl(0.050, 0.09, (0, 0, 0.06), mat("#2c3240", 0.4), li, "z", 32, 0.01, r2=0.085); cyl(0.078, 0.012, (0, 0, 0.108), mat("#fff4b0", 0.3, emit=6.0), li, "z", 32); R = []; lm = mat("#ffe98a", 0.4, emit=3.0)
    for k, a in enumerate((-0.95, -0.55, -0.20, 0.20, 0.55, 0.95)):
        h = 0.84 - 0.42 * abs(a); W_ = 1.05 * a + 0.16 * (1 if a > 0 else -1); Q = [(W_ * u * 1.05, 0.05, -0.50 + 4 * h * u * (1 - u) * (1.0 if u < 0.5 else 1.0) - 0.95 * max(0.0, u - 0.5) ** 1.5 * 2) for u in np.linspace(0, 1, 40)]; R.append((ribbon(Q, 0.017, lm), ball(0.040, (0, 0, 0), mat("#fffbe0", 0.3, emit=6.0), None, low=True, n=3), Q, 0.07 * k))

    @S.on
    def f(t):
        estira(B, 0.15); agarra(B, "d", (-0.02, -0.02, -0.74)); B.J["hombroi"].rotation_euler = (0.2, -0.5, 0); B.J["cuello"].rotation_euler = (0.25, 0, 0); li.rotation_euler = (0, 0.06 * math.sin(3 * t), 0)
        for fn, o, Q, d in R:
            u = cl((t + 0.35 - d) / 1.45); fn(u); i = min(38, int(u * 39)); o.location = Vector(Q[i]).lerp(Vector(Q[i + 1]), u * 39 - i); hid(o, u <= 0 or u >= 1)
    S.camera((0, 0, -0.22), 5.7, (8, -7), (3, 3), lens=50); S.tag("LA ORILLA", (0.45, -1.6, z - 0.02), -1, side=0, color="naranja", dy=-0.0); S.tag("NI LA LUZ SALE", (0, 0.1, -1.35), w("ni") - 0.1, side=0, big=True, color="amarillo", dy=0.13)


def e7(S, T, P, w):   # plato de espagueti con el casco encima; cuenta regresiva de 12.8 s
    stage(S, "vino", 1.6); S.floor_ob.location.z = -1.02; lathe([(0.0, -0.05), (0.36, -0.05), (0.40, 0.0), (0.72, 0.20), (0.92, 0.30), (0.92, 0.335), (0.70, 0.245), (0.38, 0.05), (0.0, 0.03)], mat("#f3f1ea", 0.25, coat=0.8), None, 96, at=(0, 0, -0.96), rot=(math.pi / 2, 0, 0), closed=False); r = random.Random(5); pa = [mat(c, 0.42, coat=0.4) for c in ("#f4d27a", "#f0c765", "#f8dc92", "#eef1f6")]; G = []
    for k in range(64):
        q = k / 64; R = lerp(0.60, 0.13, q ** 0.8) * r.uniform(0.72, 1.0); z = -0.80 + 0.44 * q + r.uniform(-0.02, 0.03); a0 = r.uniform(0, TAU); fx, fz = r.uniform(0.02, 0.09), r.uniform(0.015, 0.05); cx, cy = r.gauss(0, 0.06) * (1 - q), r.gauss(0, 0.06) * (1 - q); n = 22; P_ = [(cx + (R + fx * math.sin(3 * a + k)) * math.cos(a0 + a), cy + (R + fx * math.sin(3 * a + k)) * math.sin(a0 + a), z + fz * math.sin(4 * a + 2 * k)) for a in np.linspace(0, TAU * 0.93, n)]; G.append(tube(P_, 0.022, pa[3] if k % 9 == 4 else pa[k % 3], None, n=3))
    ca = empty("casco", None, (0, 0.05, -0.14)); cyl(0.17, 0.06, (0, 0, -0.22), steel(), ca, "z", 48, 0.012); ball(0.28, (0, 0, 0), mat("#eef1f6", 0.4, coat=0.5), ca); ball(0.262, (0, 0.066, 0.0), mat("#e0912f", 0.06, 0.65, coat=1.0), ca, (0.93, 0.93, 0.80)); te = empty("tenedor", None, (0.33, 0.22, -0.44), (0, 0.50, 0)); ac = steel("#d5dbe4"); cyl(0.026, 1.0, (0, 0, 0.66), ac, te, "z", 24); box((0.17, 0.035, 0.10), (0, 0, 0.13), ac, te, bevel=0.015); [cyl(0.013, 0.30, (x, 0, -0.05), ac, te, "z", 16, r2=0.017) for x in (-0.066, -0.022, 0.022, 0.066)]; [tube([(0.085 * math.cos(a) * s, 0.085 * math.sin(a) * s, -0.14 + 0.016 * a / TAU * 3 + 0.03 * j) for a in np.linspace(0, TAU * 1.6, 26)], 0.021, pa[j % 3], te, n=3) for j, s in enumerate((0.9, 1.15, 1.2, 1.05))]; an = te.rotation_euler.copy(); t1 = w("espagueti") + 0.3

    @S.on
    def f(t):
        ca.location.z = -0.13 + 0.02 * math.sin(3.4 * t); ca.rotation_euler = (0.06 * math.sin(2.3 * t), 0.12 * math.sin(1.9 * t), 0.35 * math.sin(1.3 * t)); te.rotation_euler = (Matrix.Rotation(0.50, 3, "Y") @ Matrix.Rotation(4.5 * t, 3, "Z")).to_euler()
        for i, o in enumerate(G):
            o.rotation_euler = (0, 0, 0.5 * t * (1 if i > 30 else 0.25))
    S.camera((0, 0, -0.30), 5.3, (12, -9), (20, 20), lens=50); S.tag(lambda t: f"{max(0.0, 12.8 * (1 - cl(t / t1))):.1f} S", (0, 0.9, -0.78), -1, side=0, big=True, color="rojo", dy=0.155)


def e8(S, T, P, w):   # el amigo mira desde lejos con telescopio
    noche(S, "#102a4c"); S.floor_ob.location.z = -6; estrellas(130, 21, y=-5.5, w=5.0, h=8.5); H = Hoyo((-0.42, -1.6, 0.34), 0.36, None, 2.3, -0.22, 0.12); B = astro((0.46, 0.25, -0.78), 0.80); B.g.rotation_euler = (0, 0, 2.15); D = astro((-0.30, -1.3, 0.86), 0.17); tl = empty("telescopio", None, (0, 0, 0)); tl.rotation_mode = "QUATERNION"; bl = mat("naranja", 0.35, coat=0.6); cyl(0.060, 0.40, (0, 0, 0.16), bl, tl, "z", 40, 0.01); cyl(0.085, 0.36, (0, 0, 0.50), bl, tl, "z", 40, 0.01); cyl(0.098, 0.05, (0, 0, 0.69), steel(), tl, "z", 40, 0.01); cyl(0.045, 0.08, (0, 0, -0.07), mat("#20242d", 0.5), tl, "z", 32); cyl(0.50, 0.06, (0.46, 0.2, -1.78), steel(), None, "z", 64, 0.01); box((0.5, 0.3, 0.02), (0.46, 0.2, -1.82), steel(), None)

    @S.on
    def f(t):
        H.gira(t); B.J["caderad"].rotation_euler = B.J["caderai"].rotation_euler = (0, 0, 0); cae(D, 1.5 * t, 1); estira(D, 0.5); D.g.location = (-0.32, -1.25, 0.90 - 0.10 * (1 - math.exp(-t))); a = Vector((0.24, 0.12, -0.26)); b = Vector((-0.36, -1.3, 0.72)); d = (b - a).normalized(); tl.location = a + Vector((0, 0, 0.008 * math.sin(3 * t))); tl.rotation_quaternion = d.to_track_quat("Z", "Y"); agarra(B, "d", a + d * 0.22 + Vector((0, 0.03, -0.09))); agarra(B, "i", a + d * 0.30 + Vector((0, 0.0, -0.09))); B.J["cuello"].rotation_euler = (0.35, 0, 0)
    S.camera((0, 0, -0.30), 5.8, (10, -6), (4, 4), lens=50); S.tag("TU AMIGO", (0.46, 0.5, -1.55), -1, side=0, big=True, color="azul", dy=0.10); S.tag("TÚ", lambda t: D.g.matrix_world.translation, 0.15, side=1, color="naranja", dy=0.065)


def e9(S, T, P, w):   # lo que ve el amigo: cada vez mas lento, mas rojo, hasta apagarse
    noche(S, "#1a1440"); S.floor_ob.location.z = -14; estrellas(110, 23, y=-9.0, w=6.5, h=11.0); z = -0.98; borde(z, 5.0, y=-0.5); B = astro((0, 0, 0), 0.86); k0, hr = clock(None, 0.27, (0.78, 0.0, 0.42)); t1, t2 = w("rojo") - 0.25, w("apagas") - 0.15; M_ = {}
    for o in B.g.children_recursive:
        for m in (o.data.materials if o.type == "MESH" or o.type == "CURVE" else []):
            if m and m.name not in M_:
                b = m.node_tree.nodes["Principled BSDF"]; M_[m.name] = (b, tuple(b.inputs["Base Color"].default_value)[:3], b.inputs["Emission Strength"].default_value, b.inputs["Alpha"].default_value)
    u = lambda t: 1 - math.exp(-1.25 * t)     # tiempo que se ve: se congela

    @S.on
    def f(t):
        q = u(t + 0.25); cae(B, 3.2 * q, 1); estira(B, 0.10 + 0.14 * q); B.g.location = (-0.08, 0, 0.62 - 0.50 * q); B.g.rotation_euler = (0, 0.25 * math.sin(2.4 * q), 0.35 * math.sin(2.0 * q)); hr(9 + 3.2 * q); r = smooth((t - t1) / 0.7); d = smooth((t - t2) / (T - t2 + 0.15))
        for b, c, e, a in M_.values():
            l = 0.3 * c[0] + 0.55 * c[1] + 0.15 * c[2]; n_ = cl(d / 0.85); v = [lerp(x, y, r) * (1 - 0.94 * n_) for x, y in zip(c, (0.10 + 0.95 * l, 0.02 + 0.06 * l, 0.02 + 0.05 * l))]; b.inputs["Base Color"].default_value = (*v, 1); b.inputs["Emission Color"].default_value = (*v, 1); b.inputs["Emission Strength"].default_value = max(e * (1 - r), 0.35 * r) * (1 - n_); b.inputs["Coat Weight"].default_value = 0.15 * (1 - n_); b.inputs["Specular IOR Level"].default_value = 0.5 * (1 - n_); b.inputs["Alpha"].default_value = a * (1 - 0.95 * n_) if a < 1 else 1
    S.camera((0, 0, -0.24), 5.5, (10, -8), (4, 4), lens=50); X = (0, 0.2, -1.38); S.tag("MÁS LENTO", X, 0.05, t1=t1, side=0, big=True, color="blanco", dy=0.12); S.tag("MÁS ROJO", X, t1 + 0.1, t1=t2, side=0, big=True, color="rojo", dy=0.12); S.tag("TE APAGAS", X, t2 + 0.1, side=0, big=True, color="morado", dy=0.12)


def bucle(S, T, P, w):
    toma(S, -T, T)
