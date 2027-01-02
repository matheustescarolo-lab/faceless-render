"""qp09: una noche sin dormir (corto). El cerebro se duerme por pedazos (UCLA 2017); 17 h = 0.05 y 24 h = 0.10 de alcohol (CDC/NIOSH); amigdala +60 % tras 35 h
(Berkeley 2007); microsueños con los ojos abiertos (CDC); 4 s a 100 km/h = 111 m; beta-amiloide (NIH). La ultima escena es la del inicio en tiempo negativo."""
from nf28 import estrellas, noche  # noqa: F401
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import random

OFF = "#2a3152"


class Luz:
    """material propio que se prende y se apaga: pon(k) mezcla del color apagado al encendido y su brillo."""

    def __init__(self, on, off=OFF, e=0.7, rough=0.45, coat=0.3, surco=False):
        m = self.m = bpy.data.materials.new("luz"); m.use_nodes = True; nt = m.node_tree; self.b = nt.nodes["Principled BSDF"]; self.x = None
        if surco:      # el fondo de los surcos (atributo "s") sale mas oscuro
            a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "s"; x = nt.nodes.new("ShaderNodeMixRGB"); x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(a.outputs["Color"], x.inputs[2]); nt.links.new(x.outputs[0], self.b.inputs["Base Color"]); nt.links.new(x.outputs[0], self.b.inputs["Emission Color"]); self.x = x.inputs[1]
        self.on, self.off, self.e = srgb(PAL.get(on, on)), srgb(PAL.get(off, off)), e
        self.b.inputs["Roughness"].default_value, self.b.inputs["Coat Weight"].default_value = rough, coat; self.pon(1)

    def pon(self, k, e=None):
        c = (*[lerp(a, b, cl(k)) for a, b in zip(self.off, self.on)], 1); (setattr(self.x, "default_value", c) if self.x else (setattr(self.b.inputs["Base Color"], "default_value", c), setattr(self.b.inputs["Emission Color"], "default_value", c))); self.b.inputs["Emission Strength"].default_value = (self.e if e is None else e) * max(0.0, k)


def cerebro_zonas(parent, at, s, n=5):
    """el cerebro de parts.brain partido en zonas que se apagan una por una. Devuelve la lista de Luz con su centro (en coordenadas del cerebro)."""
    import numpy as np
    from mathutils import noise
    g = empty("cerebro", parent, at); g.scale = (s,) * 3; Z = []; P = [(-0.48, 0.02), (-0.20, 0.36), (0.18, 0.40), (0.46, 0.12), (-0.05, -0.02)][:n]; C = ("#ff8f78", "#ffb04f", "#f57fa8", "#ff7f5c", "#ffc27a")
    for q in (-1, 1):
        L = [Luz(C[(i + (q > 0) * 2) % 5], e=0.55, surco=True) for i in range(n)]; h = ball(1.0, (0, 0, 0), None, g, low=True, n=7); K = []; [h.data.materials.append(l.m) for l in L]
        for v in h.data.vertices:
            p = v.co.copy(); m = noise.noise_vector(p * 1.7 + Vector((7 * q, 3, 1))); d = math.sin(11.0 * noise.noise(p * 1.25 + m * 0.55 + Vector((q * 5, 0, 0)))); e = math.exp(-(d / 0.30) ** 2); w = 1.03 - 0.11 * e; x, y, z = p.x * 0.62, p.y * 0.27, p.z * 0.46; z = -0.10 + (z + 0.10) * 0.62 if z < -0.10 else z; y = y * 0.35 if y * q < 0 else y; v.co = (x * w, y * w + q * 0.215, z * w + 0.05); k = 1 - 0.72 * e; K += [k, k * 0.92, k, 1.0]
        h.data.color_attributes.new("s", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(K, np.float32)); h.data.polygons.foreach_set("use_smooth", [True] * len(h.data.polygons))
        for f in h.data.polygons:
            c = f.center; f.material_index = min(range(n), key=lambda i: (c.x - P[i][0]) ** 2 + (c.z - P[i][1]) ** 2)
        Z += [(l, Vector((x, q * 0.40, z + 0.10))) for l, (x, z) in zip(L, P)]
    return g, Z


def parpado(r, m, parent):
    """medio cascaron; gira sobre x: -0.3 = ojo abierto, 1 = cerrado (ver pon_p)."""
    V, F = [], []; a, b = 32, 10
    for j in range(b + 1):
        for i in range(a):
            p, q = math.pi / 2 * j / b, TAU * i / a; V.append((r * math.cos(p) * math.cos(q), r * math.cos(p) * math.sin(q), r * math.sin(p)))
    F = [(j * a + i, j * a + (i + 1) % a, (j + 1) * a + (i + 1) % a, (j + 1) * a + i) for j in range(b) for i in range(a)]; o = mesh("parpado", V, F, m, parent, sm=True); o.modifiers.new("g", "SOLIDIFY").thickness = r * 0.06; return o


class Ojo:
    """ojo modelado: globo, iris, pupila, brillo y dos parpados. abre(k): 1 abierto, 0 cerrado. mira(x, z)."""

    def __init__(self, parent, at, r, piel, iris="#3f8f6b"):
        g = self.g = empty("ojo", parent, at); b = self.b = empty("globo", g); ball(r, (0, 0, 0), mat("#fbf7f2", 0.22, coat=0.9), b); ball(r * 0.52, (0, r * 0.66, 0), mat(iris, 0.25, coat=0.8), b, (1, 0.72, 1)); ball(r * 0.30, (0, r * 0.83, 0), mat("#0b0d14", 0.15, coat=1.0), b, (1, 0.74, 1)); ball(r * 0.085, (r * 0.13, r * 1.055, r * 0.15), mat("#ffffff", 0.3, emit=2.0), b, (1, 0.5, 1), low=True, n=3)
        self.a, self.c = parpado(r * 1.07, piel, g), parpado(r * 1.065, piel, g); self.abre(1)

    def abre(self, k):
        self.a.rotation_euler = (lerp(-0.45, 0.85, k), 0, 0); self.c.rotation_euler = (math.pi + lerp(-0.42, -0.72, k), 0, 0)

    def mira(self, x, z):
        self.b.rotation_euler = (z, 0, -x)


T0 = 4.6


def toma(S, off, T, w=None):   # cabeza con cupula de cristal: el cerebro prendido se apaga por zonas
    noche(S, "#101a3d"); estrellas(120, 5, y=-5.5, w=5.0, h=8.5); pi = mat("piel", 0.5, coat=0.15); g = empty("todo", None, (0, 0, 0)); H = empty("cabeza", g, (0, 0, -0.95)); D = Vector((0, 0, 0.50))
    lu = empty("luna", None, (0.86, -2.2, 0.98)); ball(0.27, (0, 0, 0), mat("#fff1c4", 0.6, emit=1.3), lu, n=5)
    o = ball(1.0, D, pi, H, n=5)
    for v in o.data.vertices:
        x, y, z = v.co; k = 1 + 0.10 * max(0.0, -z); v.co = (x * 0.70 * k * (1 - 0.18 * max(0, -z) ** 2), y * 0.64, min(0.17, z * 0.80))
    o.data.update(); cyl(0.715, 0.07, D + Vector((0, 0, 0.17)), steel("#c7ced9"), H, "z", 80, 0.02).scale = (1, 0.93, 1); dome = ball(0.70, D + Vector((0, 0, 0.19)), mat("#cfe6ff", 0.05, alpha=0.06, coat=1.0), H, (1, 0.93, 1.02), n=5)
    for v in dome.data.vertices:
        v.co.z = max(0.0, v.co.z)
    b, Z = cerebro_zonas(H, D + Vector((0, -0.02, 0.42)), 0.86); b.rotation_euler = (0, 0, -math.pi / 2 + 0.55); E = []
    for x in (-1, 1):
        e = Ojo(H, D + Vector((x * 0.265, 0.505, -0.13)), 0.165, pi); E.append(e); ball(0.15, D + Vector((x * 0.265, 0.545, -0.255)), mat("#8a6a9a", 0.7), H, (1.1, 0.35, 0.50), low=True, n=3); ball(0.13, D + Vector((x * 0.70, 0, -0.20)), pi, H, (0.5, 0.9, 1.25)); tube([(x * 0.13, 0.66, 0.53), (x * 0.27, 0.655, 0.575), (x * 0.41, 0.58, 0.545)], 0.026, mat("#3a2618", 0.8), H, n=3)
    ball(0.085, D + Vector((0, 0.66, -0.30)), pi, H, (0.9, 0.9, 1.0)); bo = ball(0.085, D + Vector((0, 0.575, -0.52)), mat("#7a2430", 0.5), H, (1.6, 0.5, 0.4)); cyl(0.24, 0.45, (0, -0.03, -1.32), pi, g, "z", 40); loft([(-2.9, -0.05, 0.42, 0.95, 2.8), (-1.75, -0.05, 0.42, 0.98, 2.8), (-1.48, -0.05, 0.34, 0.72, 2.5), (-1.36, -0.05, 0.24, 0.30, 2.2)], mat("#3f63b8", 0.8), g, 28, rot=(0, -math.pi / 2, 0)); [ball(0.035, (0, 0.43, z), mat("blanco", 0.5), g, (1, 0.5, 1), low=True, n=3) for z in (-1.75, -2.05, -2.35)]
    k0, hr = clock(None, 0.30, (-0.70, 0.40, -1.24)); O = [text3d("Z", 0.20, mat("#bcd2ff", 0.4, emit=0.9), None, (0, 0, 0), 0.03) for _ in range(4)]; t1 = (w("duerme", 1) if w else 99) + 0.05; orden = [7, 1, 3, 9, 5]; rr = random.Random(4); fase = [rr.uniform(0, 6) for _ in Z]

    @S.on
    def f(t):
        g_ = t + off; ca = math.sin(1.9 * g_); H.rotation_euler = (-0.05 + 0.10 * ca, 0.05 * math.sin(1.3 * g_), 0.12 * math.sin(0.9 * g_)); H.location = (0, 0.02 * ca, -0.95 - 0.02 * ca); hr(23 + 1.5 * g_); bo.scale = (1.65 - 0.30 * ca, 0.5, 0.52 + 0.32 * ca)
        for i, e in enumerate(E):
            e.abre(0.52 + 0.30 * math.sin(1.9 * g_ + 2.6)); e.mira(0.10 * math.sin(1.1 * g_), -0.06)
        ap = {z: smooth((g_ - t1 - 0.26 * n) / 0.16) for n, z in enumerate(orden)}
        for i, (l, c) in enumerate(Z):
            l.pon(1 - ap.get(i, 0), 0.42 + 0.26 * math.sin(6.0 * g_ + fase[i]))
        bpy.context.view_layer.update()
        for i, o_ in enumerate(O):
            u = (g_ - t1 - 0.30 * i); u = (u * 0.75) % 1 if u > 0 else 0; o_.location = (0.42 - 0.24 * i + 0.10 * math.sin(5 * u), 0.45, 0.10 + 0.75 * u); grow(o_, math.sin(math.pi * u) * 1.1)
    az = lambda g_: 9 - 15 * g_ / T0
    S.camera((0, 0, -0.22), 5.6, (az(off), az(off + T)), (3, 3), lens=50); S.tag("SIN DORMIR", (0, 0.5, -1.80), -9, t1=t1 - 0.15, side=0, big=True, dy=0.10); S.tag("SE DUERME POR PEDAZOS", (0, 0.5, -1.80), t1 - 0.05, side=0, big=True, color="azul", dy=0.10)


def e0(S, T, P, w):
    toma(S, 0.0, T, w)


def camina(B, a, k=1.0):
    """paso de un Cuerpo; a = fase en radianes."""
    for q, s in (("d", 0), ("i", math.pi)):
        c = math.sin(a + s); B.J["cadera" + q].rotation_euler = (0.48 * c * k, 0, 0); B.J["rodilla" + q].rotation_euler = (-0.75 * max(0.0, math.cos(a + s)) * k - 0.08, 0, 0); B.J["hombro" + q].rotation_euler = (-0.55 * c * k, (0.12 if q == "d" else -0.12), 0); B.J["codo" + q].rotation_euler = (0.55, 0, 0)


def e1(S, T, P, w):   # camina sobre la raya y cada vez se va mas de lado
    stage(S, "petroleo", 1.9); S.floor_ob.location.z = -1.30; B = Cuerpo(None, (0, 0, 0), 1.08, c="#3f63b8", pant="#3f63b8", largo=True); B.ojos(0.5); box((0.10, 9, 0.012), (0, -1.5, -1.296), mat("amarillo", 0.6, emit=0.25), None, bevel=0); R = [box((1.5, 0.05, 0.012), (0, 0, -1.298), mat("#2b7886", 0.8), None, bevel=0) for _ in range(12)]; k, hr = clock(None, 0.27, (0.84, -0.25, 0.66))

    @S.on
    def f(t):
        u = 0.25 + 0.75 * t / T; a = 7.0 * t; s = math.sin(2.1 * t + 0.4) * u; B.g.location = (0.22 * s, 0.1, -0.055 + 0.03 * abs(math.sin(a))); B.g.rotation_euler = (0.04, 0.26 * math.sin(2.1 * t + 1.3) * u, 0.10 * s); camina(B, a); B.J["hombrod"].rotation_euler.y += 1.0 * u; B.J["hombroi"].rotation_euler.y -= 1.0 * u; B.J["cuello"].rotation_euler = (-0.10, -0.25 * s, 0.1 * s); B.ojos(0.55 + 0.25 * math.sin(3 * t)); hr(7 + 17 * smooth(t / max(0.5, w("despierto") + 0.3)))
        for i, r in enumerate(R):
            y = 2.2 - ((i * 0.62 + 0.95 * t) % 7.4); r.location.y = y
    S.camera((0, 0, -0.18), 6.0, (13, -9), (8, 8), lens=50); S.tag("17 HORAS DESPIERTO", (0, 0.4, -1.30), 0.0, t1=w("bebido") - 0.35, side=0, big=True, dy=0.12); S.tag("= 0.05 DE ALCOHOL", (0, 0.4, -1.30), w("bebido") - 0.25, side=0, big=True, color="rojo", dy=0.12)


def e2(S, T, P, w):   # el tubo de alcohol pasa la raya del limite; el volante queda bloqueado
    stage(S, "vino", 1.6); S.floor_ob.location.z = -1.15; z0, H = -0.92, 1.55; q = lambda v: z0 + H * v / 0.12; X = 0.38; lathe([(0.0, 0.0), (0.20, 0.0), (0.27, 0.07), (0.27, H + 0.12), (0.30, H + 0.15)], mat("#dff2ff", 0.15, alpha=0.16, coat=1.0), None, 64, at=(X, 0, z0), rot=(math.pi / 2, 0, 0), closed=False); L = empty("liq", None, (X, 0, z0 + 0.02)); li = Luz("#ff9d2e", "#ff9d2e", 0.25); cyl(0.245, 1.0, (0, 0, 0.5), li.m, L, "z", 64); cyl(0.42, 0.10, (X, 0, z0 - 0.08), steel(), None, "z", 64, 0.02)
    for v, s, c in ((0.05, "0.05", "blanco"), (0.08, "0.08", "amarillo"), (0.10, "0.10", "blanco")):
        box((0.16, 0.03, 0.022), (X + 0.02, 0.28, q(v)), mat(c, 0.4, emit=0.8), None, bevel=0); text3d(s, 0.135, mat(c, 0.4, emit=0.6), None, (X + 0.45, 0.10, q(v)), 0.012)
    V = empty("volante", None, (-0.50, 0.05, -0.12)); tube(circle3(0.40), 0.052, mat("#20242d", 0.5), V, closed=True); cyl(0.13, 0.10, (0, 0, 0), mat("#2c3240", 0.5), V, "y", 40, 0.02); [box((0.34, 0.05, 0.075), (0.22 * math.cos(a), 0, 0.22 * math.sin(a)), mat("#3b4250", 0.5), V, rot=(0, -a, 0), bevel=0.012) for a in (0, math.pi, -math.pi / 2)]; box((0.10, 0.10, 0.72), (-0.50, -0.14, -0.78), mat("#3b4250", 0.5), None, bevel=0.02)
    C = empty("cruz", None, (-0.50, 0.24, -0.12)); [box((1.02, 0.07, 0.13), (0, 0, 0), mat("rojo", 0.4, emit=0.5), C, rot=(0, a, 0), bevel=0.02) for a in (0.78, -0.78)]; t0 = w("alguien") + 0.05; tc = w("no")
    N = lambda t: lerp(0.05, 0.10, smooth(t / t0))

    @S.on
    def f(t):
        v = N(t); L.scale = (1, 1, H * v / 0.12 - 0.02 + 0.006 * math.sin(9 * t)); li.pon(1, 0.25 + 0.35 * (v > 0.08)); k = pop(t, tc, 0.4); grow(C, k); V.rotation_euler = (0, 0.9 * math.sin(2.6 * t) * (1 - smooth((t - tc) / 0.2)), 0)
    S.camera((0, 0, -0.16), 5.6, (12, -8), (6, 6), lens=50); S.tag(lambda t: f"{17 + 7 * smooth(t / t0):.0f} HORAS = {N(t):.2f}", (X, 0.1, z0 - 0.1), -1, side=0, big=True, dy=0.15); S.tag("LÍMITE EN EE. UU.", lambda t: (X + 0.15, 0.3, q(0.08)), t0 * 0.6, side=-1, color="rojo", dy=-0.085)


def circle3(r, n=24):
    return [(r * math.cos(TAU * k / n), 0, r * math.sin(TAU * k / n)) for k in range(n)]


class Neurona:
    """neurona de pie: soma arriba con dendritas, axon con vainas, botones abajo. pulso(us, k): bolas de luz en las fracciones us del axon."""

    def __init__(self, at, s=1.0, c="#6fd0ff", seed=1, n=4, largo=1.35):
        g = self.g = empty("neurona", None, at); g.scale = (s,) * 3; r = random.Random(seed); self.l = Luz(c, "#3a4468", 0.5); m = self.l.m; self.L = largo; ball(0.20, (0, 0, 0), m, g, (1, 0.9, 1.05)); ball(0.085, (0, 0.13, 0.02), mat("#1d2b55", 0.4), g, low=True, n=3); self.P = [(0, 0, -0.12), (0.05, 0, -0.12 - largo * 0.33), (-0.05, 0, -0.12 - largo * 0.66), (0, 0, -0.12 - largo)]; tube(self.P, 0.030, m, g)
        for i in range(7):
            a = math.pi * (-0.10 + 1.20 * i / 6); R = r.uniform(0.34, 0.46); p = (R * math.cos(a), r.uniform(-0.1, 0.1), R * math.sin(a)); tube([(0.14 * math.cos(a), 0, 0.14 * math.sin(a)), (p[0] * 0.65, p[1], p[2] * 0.62 + 0.03), p], 0.026, m, g, n=3)
            for d in (-0.38, 0.38):
                tube([(p[0] * 0.72, p[1], p[2] * 0.72), (R * 1.22 * math.cos(a + d * 0.55), p[1], R * 1.22 * math.sin(a + d * 0.55))], 0.014, m, g, n=2)
        for i in range(4):
            u = 0.17 + 0.21 * i; q = self.at(u); ball(0.062, q, mat("#f3dfb8", 0.5, coat=0.3), g, (1, 1, 2.0), low=True, n=3)
        z = -0.12 - largo; self.fin = []
        for x in (-0.22, 0.0, 0.22):
            tube([(0, 0, z + 0.06), (x * 0.7, 0, z - 0.07), (x, 0, z - 0.17)], 0.020, m, g, n=3); self.fin.append(ball(0.055, (x, 0, z - 0.19), m, g, low=True, n=3))
        self.q = [ball(1.0, (0, 0, 0), mat("#fff4b0", 0.3, emit=2.2), g, low=True, n=3) for _ in range(n)]

    def at(self, u):
        z = lerp(-0.12, -0.12 - self.L, u); return Vector((0.055 * math.sin(TAU * u * 1.0) * 1.0, 0, z))

    def pulso(self, us, k=1.0):
        for b, u in zip(self.q, us + [None] * 9):
            b.hide_render = u is None or not 0 <= u <= 1
            if u is not None:
                b.location = self.at(cl(u)) + Vector((0, 0.05, 0)); b.scale = (0.095 * k,) * 3


def e3(S, T, P, w):   # dos neuronas: la descansada dispara rapido y fuerte; la desvelada, lento y debil
    stage(S, "#1c2450", 1.7); S.floor_ob.location.z = -1.75; A = Neurona((0.55, 0, 0.42), 1.0, "#6fd0ff", 1, 4); B = Neurona((-0.55, 0, 0.42), 1.0, "#9a86d8", 3, 2)

    @S.on
    def f(t):
        v = 1.35; us = [(v * t + i / 3) % 1.0 for i in range(3)]; A.pulso(us, 1.0); A.l.pon(1, 0.35 + 0.9 * max(0.0, 1 - 7 * min(us))); ub = [(0.34 * t + 0.25) % 1.25]; B.pulso(ub, 0.55); B.l.pon(0.45, 0.10 + 0.25 * max(0.0, 1 - 5 * ub[0])); A.g.rotation_euler = (0, 0.03 * math.sin(2 * t), 0.2); B.g.rotation_euler = (0, 0.05 * math.sin(1.1 * t), -0.2)
    S.camera((0, 0, -0.24), 5.5, (12, -9), (4, 4), lens=50); S.tag("DESCANSADA", (0.55, 0.1, -1.30), -1, side=0, color="azul", dy=0.15); S.tag("DESVELADA", (-0.55, 0.1, -1.30), 0.1, side=0, color="morado", dy=0.15); S.tag("LENTO", lambda t: (-0.55, 0.15, 0.40), w("lento"), t1=w("debil") - 0.15, side=0, big=True, color="rojo", dy=0.02); S.tag("DÉBIL", lambda t: (-0.55, 0.15, 0.40), w("debil") - 0.05, side=0, big=True, color="rojo", dy=0.02)


def e4(S, T, P, w):   # el cerebro como edificio de oficinas: unos cuartos se duermen y los demas siguen trabajando
    stage(S, "#18213f", 1.9); S.floor_ob.location.z = -1.52; W_, H_, D_ = 0.92, 0.60, 0.62; M_ = mat("#59627a", 0.7); g = empty("edificio", None, (0, 0, -1.46)); C = []; cs = ("naranja", "azul", "verde", "rosa", "amarillo", "morado", "rojo", "#3fa7a0"); ord_ = {0: 0.0, 3: 0.35, 5: 0.7, 6: 1.05}; t0 = max(0.25, w("dormian") - 0.5)
    for i in range(5):
        box((2 * W_ + 0.14, D_, 0.05), (0, 0, i * H_), M_, g, bevel=0.008)
    for x in (-1, 0, 1):
        box((0.05, D_ - 0.03, 4 * H_), (x * W_, 0, 2 * H_), M_, g, bevel=0.008)
    for i in range(8):
        x, z = W_ * (0.5 if i % 2 == 0 else -0.5), (i // 2) * H_ + 0.025; p = Luz("#ffe2b0", "#33479a", 0.45, 0.8, 0); box((W_ - 0.05, 0.03, H_ - 0.05), (x, -D_ / 2 + 0.02, z + H_ / 2 - 0.025), p.m, g, bevel=0); la = Luz("#fff6d8", "#30384f", 3.5); box((0.34, 0.10, 0.025), (x, 0.05, z + H_ - 0.065), la.m, g, bevel=0.005); e = empty("quien", g, (x + 0.12, -0.09, z)); pe = Cuerpo(e, (0, 0, 0.245), 0.30, c=cs[i], largo=True); [setattr(pe.J["cadera" + q], "rotation_euler", (1.5, 0, 0)) for q in "di"]; [setattr(pe.J["rodilla" + q], "rotation_euler", (-1.5, 0, 0)) for q in "di"]
        box((0.13, 0.12, 0.10), (x + 0.12, -0.10, z + 0.06), mat("#3b4250", 0.7), g, bevel=0.01); box((0.46, 0.20, 0.022), (x - 0.02, 0.15, z + 0.215), mat("#a8713f", 0.5), g, bevel=0.005); [box((0.02, 0.18, 0.20), (x - 0.02 + k * 0.21, 0.15, z + 0.10), mat("#7d5232", 0.5), g, bevel=0) for k in (-1, 1)]; sc = Luz("#6fd0ff", "#141a2c", 2.0); r = empty("pc", g, (x - 0.17, 0.12, z + 0.30), (0, 0, 0.9)); box((0.17, 0.02, 0.12), (0, 0, 0), mat("#20242d", 0.5), r, bevel=0.004); box((0.15, 0.006, 0.10), (0, 0.014, 0), sc.m, r, bevel=0); zz = [text3d("Z", 0.15, mat("#e6eeff", 0.4, emit=1.6), g, (0, 0, 0), 0.015) for _ in range(2)]; C.append((i, p, la, sc, pe, zz, x, z))

    @S.on
    def f(t):
        for i, p, la, sc, pe, zz, x, z in C:
            k = smooth((t - t0 - ord_.get(i, 99)) / 0.35); p.pon(1 - k); p.b.inputs["Emission Strength"].default_value = 0.45; la.pon(1 - k); sc.pon(1 - k, 1.6 + 0.6 * math.sin(9 * t + i * 2)); b = (1 - k) * 0.03 * math.sin(7 * t + i); pe.g.rotation_euler = (-0.05 - 0.42 * k + b, 0, 0.25); pe.J["cuello"].rotation_euler = (-0.1 - 0.75 * k + 2 * b, 0.35 * k, 0); pe.ojos(1 - k)
            for j, q in enumerate("di"):
                a = (1 - k) * 0.22 * math.sin(15 * t + i + math.pi * j); pe.J["hombro" + q].rotation_euler = (0.95 + 0.25 * k + a, 0, 0); pe.J["codo" + q].rotation_euler = (0.75 - 0.3 * k + a, 0, 0)
            for j, o in enumerate(zz):
                u = (0.6 * t + 0.5 * j + 0.13 * i) % 1; o.location = (x + 0.05 - 0.16 * u, 0.25, z + 0.33 + 0.20 * u); grow(o, k * math.sin(math.pi * u))
    S.camera((0, 0, -0.16), 6.1, (13, -9), (5, 5), lens=50); S.tag("ZONAS DORMIDAS", (W_ * 0.5, 0.35, -1.46), t0 + 0.2, t1=w("mientras") + 0.1, side=0, big=True, color="azul", dy=0.155); S.tag("LAS DEMÁS, TRABAJANDO", (-W_ * 0.5, 0.35, -1.46), w("mientras") + 0.2, side=0, big=True, dy=0.155)


def sirena(at, s=1.0):
    g = empty("sirena", None, at); g.scale = (s,) * 3; cyl(0.30, 0.10, (0, 0, 0.05), mat("#2c3240", 0.5), g, "z", 64, 0.02); l = Luz("#ff3b3b", "#7a2430", 2.0); lathe([(0.24, 0.0), (0.24, 0.20), (0.20, 0.31), (0.10, 0.375), (0.0, 0.385)], mat("#ff5a5a", 0.1, alpha=0.38, coat=1.0), g, 48, at=(0, 0, 0.10), rot=(math.pi / 2, 0, 0), closed=False); r = empty("rotor", g, (0, 0, 0.24)); box((0.24, 0.03, 0.17), (0, -0.03, 0), steel("#dfe5ee"), r, bevel=0.005); ball(0.075, (0, 0.04, 0), l.m, r, low=True, n=3)
    h = []
    for k in range(7):
        a = math.radians(-12 + 34 * k); e = empty("rayo", g, (0, 0, 0.26), (0, -a, 0)); box((0.15, 0.03, 0.035), (0.46, 0, 0), mat("#ff6a5a", 0.5, emit=2.2), e, bevel=0.012); h.append(e)
    return g, r, l, h


def e5(S, T, P, w):   # dos alarmas sobre columnas a escala: 100 contra 160
    stage(S, "#3a1730", 1.7); S.floor_ob.location.z = -1.25; h = 0.80; Q = []; t0, t1 = 0.15, w("60") + 0.15
    for x, c in ((0.56, "#8fa3c8"), (-0.56, "rojo")):
        cyl(0.46, 0.08, (x, 0, -1.21), mat("#20242d", 0.4, 0.3), None, "z", 64, 0.02); e = empty("col", None, (x, 0, -1.17)); cyl(0.34, 1.0, (0, 0, 0.5), mat(c, 0.4, coat=0.5), e, "z", 64); Q.append((e, *sirena((x, 0, 0), 1.0)))
    K = lambda t: 1 + 0.60 * smooth((t - t0) / (t1 - t0))

    @S.on
    def f(t):
        for i, (e, g, r, l, hz) in enumerate(Q):
            k = K(t) if i else 1.0; e.scale = (1, 1, h * k); g.location = ((-0.56 if i else 0.56) + (0.012 * math.sin(50 * t) * (k - 1) / 0.6 if i else 0), 0, -1.17 + h * k); r.rotation_euler = (0, 0, (9.5 if i else 2.4) * t); l.pon(1, 6.0 if i else 1.2); [(hid(e_, i == 0), setattr(e_, "scale", (0.86 + 0.16 * math.sin(16 * t + 1.7 * n),) * 3)) for n, e_ in enumerate(hz)]
    S.camera((0, 0, -0.22), 5.7, (12, -9), (6, 6), lens=50); S.tag("DORMIDO", (0.56, 0.34, -1.17), -1, side=0, color="blanco", dy=0.15); S.tag("35 H SIN DORMIR", (-0.50, 0.34, -1.17), 0.1, side=0, color="rojo", dy=0.15); S.tag(lambda t: f"+{100 * (K(t) - 1):.0f}%", lambda t: (-0.56, 0.36, -1.17 + h * K(t) * 0.5), 0.25, side=0, big=True, dy=0.065)


def e6(S, T, P, w):   # el capitan (la parte que razona) se duerme y el timon gira solo
    stage(S, "azul", 1.7); S.floor_ob.location.z = -1.35; B = Cuerpo(None, (0, -0.34, -0.10), 1.10, c="#f3f1ea", pant="#22304f", largo=True); h = B.H; [hid(e, True) for e, _ in B.pelo]; cyl(0.175, 0.07, (0, -0.005, 0.125), mat("#f3f1ea", 0.6), h, "z", 40, 0.01); cyl(0.215, 0.05, (0, -0.01, 0.175), mat("#f3f1ea", 0.6), h, "z", 40, 0.02); cyl(0.178, 0.03, (0, -0.005, 0.10), mat("#1b2a4a", 0.5), h, "z", 40, 0.005); box((0.22, 0.12, 0.015), (0, 0.18, 0.095), mat("#1b1e25", 0.3, coat=0.8), h, rot=(-0.3, 0, 0), bevel=0.005)
    ti = empty("timon", None, (0, 0.24, -0.38)); ma = mat("#a8713f", 0.45, coat=0.5); tube(circle3(0.40, 32), 0.042, ma, ti, closed=True); tube(circle3(0.30, 32), 0.016, mat("laton", 0.3, 0.9), ti, closed=True); cyl(0.10, 0.12, (0, 0, 0), mat("laton", 0.3, 0.9), ti, "y", 40, 0.02)
    for k in range(8):
        a = TAU * k / 8; cyl(0.020, 0.56, (0.31 * math.cos(a), 0, 0.31 * math.sin(a)), ma, ti, "x", 16).rotation_euler = (0, math.pi / 2 - a, 0); ball(0.034, (0.60 * math.cos(a), 0, 0.60 * math.sin(a)), ma if k else mat("rojo", 0.4, emit=0.4), ti, (1, 1, 1), low=True, n=3)
    box((0.20, 0.20, 0.72), (0, 0.10, -1.02), mat("#7d5232", 0.5), None, bevel=0.03); t1 = max(0.8, w("pierde") - 0.15); O = [text3d("Z", 0.17, mat("#bcd2ff", 0.4, emit=0.9), None, (0, 0, 0), 0.03) for _ in range(3)]

    @S.on
    def f(t):
        k = smooth((t - t1) / 0.55); a = 0.30 * math.sin(2.4 * min(t, t1)); u = max(0.0, t - t1); ti.rotation_euler = (0, -(a + 3.2 * u * u / (0.5 + u) * 1.3), 0); B.g.rotation_euler = (-0.04 - 0.10 * k, 0.05 * math.sin(2.4 * t), 0); B.J["cuello"].rotation_euler = (-0.05 - 0.34 * k, 0.34 * k, 0); B.ojos(cl(0.7 + 0.25 * math.sin(5 * t) - 1.0 * smooth((t - t1 + 0.35) / 0.35)))
        for q, s in (("d", -1), ("i", 1)):
            b = a + (math.pi if s < 0 else 0) + 0.25 * s; agarra(B, q, (0.40 * math.cos(b), 0.25, -0.38 + 0.40 * math.sin(b))); H, C = B.J["hombro" + q], B.J["codo" + q]; e0_, c0 = H.rotation_euler.to_quaternion(), C.rotation_euler.x
            if k > 0:
                from mathutils import Euler
                H.rotation_euler = e0_.slerp(Euler((0.10, -0.14 * s + 0, 0)).to_quaternion(), k).to_euler(); C.rotation_euler = (lerp(c0, 0.25, k), 0, 0)
        for i, o in enumerate(O):
            v = t - t1 - 0.3 * i; v = (0.8 * v) % 1 if v > 0 else 0; o.location = (-0.25 - 0.35 * v, 0.1, 0.62 + 0.45 * v); grow(o, math.sin(math.pi * v))
    S.camera((0, 0, -0.18), 5.7, (12, -9), (6, 6), lens=50); S.tag("LA PARTE QUE RAZONA", (0, 0.35, -1.12), 0.0, t1=t1, side=0, big=True, dy=0.145); S.tag("SIN MANDO", (0, 0.35, -1.12), t1 + 0.1, side=0, big=True, color="rojo", dy=0.145)


def e7(S, T, P, w):   # un ojo enorme abierto: adentro se va la luz y el reloj corre
    stage(S, "#4a2c3e", 1.9); S.floor_ob.location.z = -2.4; pi = mat("piel", 0.5, coat=0.15); g = empty("g", None, (0, 0, -0.12)); r = 0.78; E = Ojo(g, (0, 0, 0), r, pi, "#2f8f9e"); ba = Luz("#fbf7f2", "#8f93a8", 0.10, 0.22, 0.9); ir = Luz("#27b3c4", "#1f3b4a", 0.35, 0.3, 0.8); ce = Luz("#ffe08a", "#05070d", 3.0, 0.5, 0.0); E.b.children[0].data.materials[0] = ba.m; E.b.children[1].data.materials[0] = ir.m
    for k in range(40):
        a = TAU * k / 40; q = r * 0.40; o = box((r * 0.20, 0.006, 0.014), (q * math.cos(a), r * 0.955, q * math.sin(a)), mat("#bff3f0" if k % 2 else "#15616e", 0.4), E.b, rot=(0, -a, 0), bevel=0)
    tube([(r * 0.515 * math.cos(TAU * k / 32), r * 0.875, r * 0.515 * math.sin(TAU * k / 32)) for k in range(32)], 0.016, mat("#123642", 0.4), E.b, closed=True); cyl(r * 0.285, 0.02, (0, r * 1.045, 0), ce.m, E.b, "y", 64, 0.004); fo = ball(0.07, (0, r * 1.075, 0.03), mat("#fff8d0", 0.3, emit=3.0), E.b, (1, 0.35, 1), low=True, n=3); fb = box((0.055, 0.03, 0.06), (0, r * 1.075, -0.055), steel(), E.b, bevel=0.006); E.b.children[2].hide_render = True
    for k in range(13):      # pestañas
        a = math.radians(28 + 124 * k / 12); p = (r * 1.10 * math.cos(a) * 1.0, r * 0.42, r * 1.02 * math.sin(a) * 0.98); tube([p, (p[0] * 1.16, r * 0.72, p[2] * 1.10 + 0.05), (p[0] * 1.30, r * 0.86, p[2] * 1.16 + 0.17)], 0.016, mat("#2a1a14", 0.7), g, n=2)
    tube([(-0.72, 0.30, 1.03), (0, 0.42, 1.19), (0.72, 0.30, 1.00)], 0.085, mat("#3a2618", 0.85), g, n=5); O = [text3d("Z", 0.34, mat("#dfe8ff", 0.4, emit=1.3), g, (0, 0, 0), 0.03) for _ in range(3)]; t0, t1 = max(0.35, w("duermes") - 0.05), T + 1

    @S.on
    def f(t):
        pa = 0.0 if t < t0 else 1.0; k = smooth((t - t0) / 0.14); E.abre(1 - 0.10 * k - 0.04 * math.sin(3 * t)); E.mira(0.10 * math.sin(2.3 * t) * (1 - k), 0.05 * math.sin(1.7 * t) * (1 - k)); ba.pon(1 - 0.75 * k); ir.pon(1 - k); ce.pon(1 - k); hid(fo, k > 0.5); hid(fb, k > 0.5)
        for i, o in enumerate(O):
            v = t - t0 - 0.25 - 0.45 * i; v = (0.55 * v) % 1 if v > 0 else 0; o.location = (-0.05 - 0.42 * v, r * 1.25, 0.02 + 0.62 * v); grow(o, math.sin(math.pi * v) * (0.5 + 0.8 * v))
    S.camera((0, 0, 0.14), 5.7, (11, -8), (3, 3), lens=50); S.tag("ABIERTO", (0, 0.6, -0.95), -1, t1=t0, side=0, big=True, dy=0.165); S.tag(lambda t: f"DORMIDO: {max(0.0, t - t0):.1f} S", (0, 0.6, -0.95), t0 + 0.05, side=0, big=True, color="azul", dy=0.165)


def e8(S, T, P, w):   # 4 s a 100 km/h = 111 m: la carretera esta a escala (1 unidad = 30 m), el coche va agrandado
    stage(S, "#0f1730", 2.4); S.floor_ob.location.z = -0.9; U = 1 / 30.0; L = 111 * U; y0 = 1.75; z = -0.9; box((0.95, 12, 0.02), (0, -1.0, z), mat("#33363f", 0.9), None, bevel=0); [box((0.03, 12, 0.006), (x, -1.0, z + 0.013), mat("blanco", 0.6, emit=0.3), None, bevel=0) for x in (-0.43, 0.43)]; [box((0.03, 0.16, 0.006), (0, 3.0 - 0.34 * k, z + 0.013), mat("blanco", 0.6, emit=0.3), None, bevel=0) for k in range(24)]; rr = random.Random(3)
    for k in range(16):
        x = (1 if k % 2 else -1) * rr.uniform(0.85, 1.7); y = 1.9 - 0.42 * k; lathe([(0.0, 0.62), (0.10, 0.34), (0.16, 0.10), (0.0, 0.08)], mat("#1f5a46", 0.9), None, 14, at=(x, y, z), rot=(math.pi / 2, 0, 0), closed=False); cyl(0.025, 0.12, (x, y, z + 0.05), mat("#5b3c22", 0.9), None, "z", 10)
    for m in (0, 50, 100):
        y = y0 - m * U; box((0.02, 0.02, 0.34), (-0.60, y, z + 0.17), steel(), None, bevel=0); box((0.36, 0.03, 0.17), (-0.66, y, z + 0.40), mat("#1f7a4d", 0.5, emit=0.15), None, bevel=0.01); text3d(f"{m} m", 0.10, mat("blanco", 0.5, emit=0.8), None, (-0.66, y + 0.02, z + 0.40), 0.006)
    g, q, ru = coche(None, (0, 0, z + 0.012), 0.27, "naranja"); g.rotation_euler = (0, 0, math.pi / 2); ro = empty("rastro", None, (0.215, y0, z + 0.016)); box((0.34, 1.0, 0.006), (0, -0.5, 0), mat("rojo", 0.6, emit=0.9), ro, bevel=0); t0, t1 = 0.05, max(w("ciegas") + 0.15, 2.2); D = lambda t: 111 * cl((t - t0) / (t1 - t0)); O = [text3d("Z", 0.20, mat("#bcd2ff", 0.4, emit=1.2), None, (0, 0, 0), 0.03) for _ in range(3)]

    @S.on
    def f(t):
        d = D(t) * U + 0.10 * min(t, 0) ; y = y0 - d; g.location = (0.215 + 0.05 * math.sin(1.9 * t), y - 0.10, z + 0.012); g.rotation_euler = (0, 0, math.pi / 2 + 0.06 * math.cos(1.9 * t)); ru(d / 0.27); ro.scale = (1, max(0.001, d), 1)
        for i, o in enumerate(O):
            v = (0.8 * t + i / 3) % 1; o.location = (0.215 - 0.22 * v, y, z + 0.28 + 0.50 * v); grow(o, math.sin(math.pi * v))
    S.camera((0.0, 0.25, -0.62), 5.9, (8, -7), (40, 40), lens=50); S.tag(lambda t: f"{D(t):.0f} METROS", lambda t: (0.215, y0 - D(t) * U * 0.5, z), -1, side=0, big=True, color="rojo", dy=0.02); S.tag("4 S A 100 KM/H", (0, 1.9, z), 0.1, side=0, color="blanco", dy=0.12)


def e9(S, T, P, w):   # entre dos neuronas se va juntando desecho pegajoso
    stage(S, "#173f4f", 1.7); S.floor_ob.location.z = -2.2; A = Neurona((0.62, -0.05, 0.42), 1.0, "#6fd0ff", 1, 2); B = Neurona((-0.62, -0.05, 0.42), 1.0, "#6fd0ff", 5, 2); r = random.Random(11); G = []; Y = ("#f0a63a", "#d9812f", "#f4c04a")
    for k in range(42):
        z = 0.34 - 1.55 * ((k * 0.618) % 1); x = max(-0.30, min(0.30, r.gauss(0, 0.19))); e = empty("bola", None, (x, 0.05 + r.uniform(-0.08, 0.16), z), (r.uniform(0, 6), r.uniform(0, 6), 0)); c = mat(Y[k % 3], 0.35, coat=0.7); [ball(r.uniform(0.035, 0.065), (r.uniform(-0.06, 0.06), r.uniform(-0.05, 0.05), r.uniform(-0.06, 0.06)), c, e, low=True, n=3) for _ in range(4)]; G.append((e, -0.5 + 0.072 * k * max(0.6, (T - 0.4) / 2.9), e.location.copy(), r.uniform(0, 6)))

    @S.on
    def f(t):
        for i, N in enumerate((A, B)):
            u = [(0.8 * t + 0.5 * j + 0.3 * i) % 1 for j in range(2)]; N.pulso(u, 0.75); N.l.pon(0.85, 0.30)
        for e, a, p, s in G:
            k = pop(t, a, 0.45); grow(e, 1.05 * k); e.location = p + Vector((0.55 * (1 - smooth((t - a) / 0.8)) * (1 if s > 3 else -1) * 0.25 + 0.01 * math.sin(2 * t + s), 0, 0.02 * math.sin(1.6 * t + s)))
    S.camera((0, 0, -0.20), 5.9, (13, -9), (4, 4), lens=50); S.tag("DESECHO", (0, 0.25, -0.55), max(0.1, w("desecho") - 0.1), side=0, big=True, color="amarillo", dy=0.27); S.tag("1 NOCHE", (0, 0.25, -0.55), -1, t1=max(0.1, w("desecho") - 0.2), side=0, big=True, color="azul", dy=0.27)


def bucle(S, T, P, w):
    toma(S, -T, T)
