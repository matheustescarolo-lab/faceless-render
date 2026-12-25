"""nf28: doblar una hoja 42 veces. Grosor = 0.1 mm x 2^n, exacto; en cada escena la pila y lo que tiene al lado van a la misma escala
(14 = 1.638 m, 23 = 838.9 m, 30 = 107.4 km, 41 = 219,902 km, 42 = 439,805 km; Luna a 384,400 km). Tierra y Luna se dibujan mas grandes que su escala para que se vean."""
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import world as W
import random

NAR = "#ff9a3d"
mm = lambda n: 0.1 * 2 ** n


def dobla(t, ts, d=0.42):
    """cuantos dobleces van en t: parte entera + avance suave del que esta en curso. ts = segundo en que TERMINA cada doblez."""
    return sum(smooth((t - (a - d)) / d) for a in ts)


def estrellas(n=90, seed=1, y=-2.6, w=3.2, h=5.0, z=0.0, parent=None):
    r = random.Random(seed); m = mat("#ffffff", 0.5, emit=2.2); a = ball(0.010, (0, 0, 0), m, None, low=True, n=1); a.hide_render = True
    for _ in range(n):
        o = a.copy(); link(o, parent); o.hide_render = False; o.location = (r.uniform(-w, w) / 2 * 1.6, y + r.uniform(-0.3, 0.3), z + r.uniform(-h, h) / 2); o.scale = (r.uniform(0.6, 1.9),) * 3


def noche(S, back="#0c1530", u=2.2, z=-3.2):
    stage(S, back, u); S.floor_ob.location.z = z


class Hoja:
    """hoja que se dobla de verdad: cada doblez levanta una mitad y la acuesta encima (el volumen se conserva)."""

    def __init__(self, L, A, h, z0=0.0, parent=None, m=None, orden="xyxyxyx"):
        self.L, self.A, self.h0, self.ord = L, A, h, orden; self.g = empty("hoja", parent, (0, 0, z0)); self.m = m or rayado(step=max(h, 0.006)); self.a = box((1, 1, 1), (0, 0, 0), self.m, self.g, bevel=0); self.pv = empty("bisagra", self.g); self.b = box((1, 1, 1), (0, 0, 0), self.m, self.pv, bevel=0); self.c = {k: cyl(1.0, 1.0, (0, 0, 0), self.m, self.g, k, 28, 0.0001) for k in "xy"}

    def set(self, v):
        n = min(len(self.ord), int(v + 1e-6)); u = v - n; L, A, h = self.L, self.A, self.h0
        for k in self.ord[:n]:
            L, A, h = (L / 2, A, h * 2) if k == "x" else (L, A / 2, h * 2)
        for c in self.c.values():
            c.hide_render = True
        self.dim = (L, A, h); self.b.hide_render = u <= 1e-4
        if u <= 1e-4:
            self.a.scale = (L, A, h); self.a.location = (0, 0, h / 2); self.pv.rotation_euler = (0, 0, 0); return
        x = self.ord[n] == "x"; q = (L if x else A) / 4; s = (L / 2, A, h) if x else (L, A / 2, h); c = q * u; ax = (lambda v: (v, 0)) if x else (lambda v: (0, v))
        self.a.scale = s; self.a.location = (*ax(-q + c), h / 2); self.pv.location = (*ax(c), h); self.b.scale = s; self.b.location = (*ax(q), -h / 2); self.pv.rotation_euler = (0, -math.pi * u, 0) if x else (math.pi * u, 0, 0)
        o = self.c["y" if x else "x"]; o.hide_render = u < 0.3; r = h * smooth((u - 0.3) / 0.7); o.location = (*ax(c), h); o.scale = (max(1e-4, r * 0.35), max(1e-4, r), A if x else L)


def e0(S, T, P, w):   # la torre de papel sale de la Tierra y rebasa la Luna
    noche(S); estrellas(100, 3); E = W.Earth(lon0=-95, relief=0.02, n=(300, 160)); E.g.scale = (1.15,) * 3; E.g.location = (0.10, 0, -2.05); E.g.rotation_euler = (0.75, 0, 0); l = moon(None, 0.50, (-0.42, -0.35, 0.66)); p = Pila(0.27, 0.20, (0.28, 0.05, -0.98), rayado(step=0.030)); t0, t1 = 0.25, w("lejos") + 0.35; H = 2.32

    @S.on
    def f(t):
        k = cl((t - t0) / (t1 - t0)); p.h(H * (0.02 + 0.98 * k ** 2.2) + 0.03 * max(0, t - t1)); l.rotation_euler = (0, 0, 0.10 * t); E.g.rotation_euler = (0.75, 0, 0.05 * t)
    S.camera((0, 0, 0.0), 6.1, (12, -8), (3, 3), lens=50); S.tag("42 DOBLECES", lambda t: (0.28, 0.16, -0.72), w("42"), side=0, big=True, dy=0.13)


def e1(S, T, P, w):   # diez hojas contra una regla: 1 milimetro (1 mm = 1.0 de alto)
    stage(S, "verde", 1.5); S.floor_ob.location.z = -0.72; box((2.1, 1.1, 0.10), (0, 0, -0.67), mat("madera", 0.5), None, bevel=0.02); z0 = -0.62; Q = []; r = random.Random(5); t0, t1 = 0.15, w("juntar") + 0.35; t2 = w("10") - 0.1; cs = [mat(c, 0.8) for c in ("#fdfbf4", "#e9e2d0")]
    for k in range(10):
        Q.append((box((1.22, 0.80, 0.098), (0, 0, 0), cs[k % 2], None, bevel=0.012, rot=(0, 0, r.uniform(-0.03, 0.03))), z0 + 0.05 + 0.1 * k, t0 if k == 0 else t2 + (t1 - t2) * (k - 1) / 8, r.uniform(-0.02, 0.02)))
    g = empty("regla", None, (-0.80, 0.22, z0)); box((0.26, 0.05, 1.42), (0, 0, 0.71), mat("amarillo", 0.4, coat=0.3), g, bevel=0.012); d = mat("#20242d", 0.6)
    for k in range(14):
        L = 0.17 if k in (0, 10) else 0.07; box((L, 0.01, 0.014 if k in (0, 10) else 0.009), (0.13 - L / 2, 0.028, 0.1 * k + 0.004), d, g, bevel=0)
    text3d("1", 0.15, d, g, (-0.055, 0.03, 1.10), 0.008); text3d("mm", 0.085, d, g, (-0.03, 0.03, 0.92), 0.008); text3d("0", 0.12, d, g, (-0.065, 0.03, 0.09), 0.008)

    @S.on
    def f(t):
        for o, z, a, x in Q:
            u = cl((t - a + 0.28) / 0.28); o.location = (0.10 + x, 0, z + 1.7 * (1 - u * u)); o.hide_render = u <= 0
    S.camera((-0.05, 0, -0.08), 5.3, (16, -8), (9, 9), lens=50); S.tag("1 HOJA: 0.1 MM", lambda t: (0.2, 0.42, z0 + 0.05), w("decima") - 0.2, t1=t2, side=0, color="blanco", dy=-0.02); S.tag("10 HOJAS = 1 MM", lambda t: (0.10, 0.45, -0.66), w("juntar"), side=0, big=True, dy=0.13)


def e2(S, T, P, w):   # la hoja se dobla cinco veces, exacto
    stage(S, "azul", 1.5); S.floor_ob.location.z = -0.62; box((2.4, 1.9, 0.10), (0, 0, -0.57), mat("madera", 0.5), None, bevel=0.03); h = Hoja(2.0, 1.5, 0.014, -0.52, None, None, "xyxyx"); ts = [w(str(2 ** k)) + 0.12 for k in range(1, 6)]
    for i in range(1, 5):
        ts[i] = max(ts[i], ts[i - 1] + 0.30)
    d = [min(0.42, (ts[i] - (ts[i - 1] if i else ts[0] - 0.8)) * 0.92) for i in range(5)]
    S.on(lambda t: h.set(sum(smooth((t - a + q) / q) for a, q in zip(ts, d)))); n = lambda t: 2 ** sum(t >= a - 0.06 for a in ts)
    S.camera((0, 0, -0.30), 5.0, (20, -8), (30, 24), lens=50, look2=(0, 0, -0.28), dist2=3.9); S.tag(lambda t: f"{n(t)} CAPA{'S' if n(t) > 1 else ''}", lambda t: (0, 0.0, -0.50 + h.dim[2]), 0.3, side=0, big=True, dy=-0.10)


def prensa(at, s=1.0):
    g = empty("prensa", None, at); g.scale = (s,) * 3; a, b = mat("#2f5f8f", 0.4, 0.3, coat=0.4), steel(); box((1.55, 0.85, 0.22), (0, 0, 0.11), a, g, bevel=0.03); box((0.70, 0.60, 0.07), (0, 0, 0.255), b, g, bevel=0.01); box((1.55, 0.62, 0.30), (0, 0, 2.05), a, g, bevel=0.04)
    for x in (-0.64, 0.64):
        cyl(0.075, 1.75, (x, 0, 1.08), b, g, "z", 32, 0.006); cyl(0.11, 0.08, (x, 0, 0.26), mat("negro", 0.4, 0.3), g, "z", 6, 0.01); cyl(0.11, 0.08, (x, 0, 1.87), mat("negro", 0.4, 0.3), g, "z", 6, 0.01)
    q = empty("piston", g); cyl(0.12, 1.2, (0, 0, 0.72), b, q, "z", 40, 0.01); cyl(0.17, 0.10, (0, 0, 0.14), b, q, "z", 40, 0.01); box((0.62, 0.52, 0.09), (0, 0, 0.045), mat("rojo", 0.35, 0.2, coat=0.4), q, bevel=0.012); cyl(0.20, 0.30, (0, 0, 2.30), a, g, "z", 40, 0.02); return g, q


def e3(S, T, P, w):   # 128 capas: ni la prensa puede (A4 real tras 7 dobleces: 18.6 x 26.3 x 12.8 mm)
    stage(S, "vino", 1.6); S.floor_ob.location.z = -1.18; g, q = prensa((0, 0, -1.18), 0.98); k = 0.024; H = 12.8 * k; b = box((26.3 * k, 18.6 * k, H), (0, 0, 0.29 + H / 2), rayado(step=H / 32), g, bevel=0.006); t0 = w("128") + 0.15; ch = [ball(0.016, (0, 0, 0), mat("amarillo", 0.4, emit=5), g, low=True, n=1) for _ in range(12)]

    @S.on
    def f(t):
        u = cl((t - 0.2) / (t0 - 0.2)); v = max(0.0, t - t0); z = 0.29 + H + 0.62 * (1 - u ** 1.6); tr = 0.006 * math.sin(41 * v) * (v > 0); q.location = (tr, 0, z - 0.012 * (v > 0)); b.scale = (1 + 0.02 * (v > 0), 1 + 0.02 * (v > 0), 1 - 0.035 * smooth(v / 0.2)); b.location.x = -tr * 0.5; b.location.z = 0.29 + H / 2 * b.scale[2]
        for i, o in enumerate(ch):
            c = (v * 1.3 + i * 0.37) % 1; a = TAU * i / 12; s = 1 if math.cos(a) > 0 else -1; o.location = (s * (0.33 + 0.40 * c), 0.28 * math.sin(a), 0.29 + H * 0.95 + 0.25 * c - 0.7 * c * c); grow(o, (1 - c) * (v > 0.0) + 0.001)
    S.camera((0, 0, -0.10), 6.0, (18, -10), (9, 9), lens=50); S.tag("128 CAPAS", lambda t: (0, 0.30, -1.18 + 0.98 * (0.29 + H * 0.5)), w("128"), t1=w("limite") - 0.25, side=0, big=True, dy=0.20); S.tag("¿EL LÍMITE?", lambda t: (0, 0.30, -1.18 + 0.98 * (0.29 + H * 0.5)), w("limite") - 0.2, side=0, big=True, color="rojo", dy=0.20)


def e4(S, T, P, w):   # el rollo se desenrolla: 1,219 metros; medalla de 12
    stage(S, "petroleo", 1.7); S.floor_ob.location.z = -0.80; box((9, 1.0, 0.08), (0, 0, -0.76), mat("#8a5a36", 0.45, coat=0.3), None, bevel=0.02); z0 = -0.72; pa = mat("#fdfbf5", 0.9); R0, R1, rc = 0.42, 0.20, 0.10; r = empty("rollo"); lathe([(rc, -0.26), (1.0, -0.26), (1.0, 0.26), (rc, 0.26)], pa, r, 72); core = empty("tubo"); lathe([(0.075, -0.262), (0.10, -0.262), (0.10, 0.262), (0.075, 0.262)], mat("#b98d5c", 0.8), core, 48)
    ra = [tube([(q * math.cos(a), 0.263, q * math.sin(a)) for a in [TAU * j / 40 for j in range(41)]], 0.003, mat("#d8d1c0", 0.9), r, smooth_path=False, n=1) for q in (0.35, 0.50, 0.65, 0.80, 0.92)]; [box((0.62, 0.004, 0.008), (0.42 * math.cos(a) + 0.12 * math.cos(a), 0.264, 0.54 * math.sin(a)), mat("#d8d1c0", 0.9), r, rot=(0, -a, 0), bevel=0) for a in (0.4,)]
    ti = box((1.0, 0.50, 0.010), (0, 0, z0 + 0.005), pa, None, bevel=0); d = drums(None, 4, 0.13, 0.18, 0.20, (0, 0.66, -0.60)); m = empty("medalla", None, (0.42, -0.25, 0.36)); lathe([(0.0, 0.03), (0.30, 0.03), (0.33, 0.045), (0.36, 0.0), (0.33, -0.045), (0.0, -0.03)], mat("#e2ab3a", 0.28, 0.85), m, 72); text3d("12", 0.34, mat("#7a4d10", 0.4, 0.4), m, (0, 0.035, 0), 0.03); W.slab([(-0.10, 0.32), (0.10, 0.32), (0.18, 0.62), (0.00, 0.62)], 0.02, mat("rojo", 0.6), m); W.slab([(-0.10, 0.32), (0.10, 0.32), (0.00, 0.62), (-0.18, 0.62)], 0.022, mat("azul", 0.6), m); t2 = w("12") - 0.05; t0, t1 = 0.1, w("metros") + 0.1

    @S.on
    def f(t):
        k = cl((t - t0) / (t1 - t0)); x = lerp(0.75, -0.62, k); q = math.sqrt(lerp(R0 ** 2, R1 ** 2, k)); r.scale = (q, 1, q); r.location = core.location = (x, 0, z0 + 0.012 + q); a = 1.37 * k / 0.31; r.rotation_euler = core.rotation_euler = (0, -a, 0); ti.location.x = (x + 3.6) / 2; ti.scale = (3.6 - x, 1, 1); d(1219 * k); grow(m, pop(t, t2, 0.45)); m.rotation_euler = (0, 0, 0.30 * math.sin(1.7 * (t - t2)))
    S.camera((0, 0, 0.12), 6.0, (14, -8), (10, 10), lens=50); S.tag("12 DOBLECES", lambda t: (0.42, 0, 0.98), t2 + 0.1, side=0, big=True, dy=0.02); S.tag("METROS DE PAPEL", lambda t: (0, 0.8, -0.80), w("rollo"), side=0, color="blanco", dy=0.13)


def crece(S, p, n1, ts, u, d=0.40):
    """la pila se duplica en cada segundo de ts y termina en n1 dobleces. u = unidades por mm. Devuelve altura(t)."""
    n0 = n1 - len(ts); al = lambda t: mm(n0) * 2 ** sum(smooth((t - a + d) / d) for a in ts) * u; S.on(lambda t: p.h(al(t))); al.n = lambda t: n0 + sum(t >= a - 0.08 for a in ts); return al


def e5(S, T, P, w):   # 14 dobleces: 1.638 m junto a una persona de 1.70
    stage(S, "morado", 1.6); z0 = -0.95; S.floor_ob.location.z = z0; persona(None, (0.46, 0, z0), 1.0, "verde"); p = Pila(0.62, 0.46, (-0.42, 0, z0), rayado(step=0.026)); t1 = w("mide") + 0.35; al = crece(S, p, 14, [t1 - 1.8, t1 - 1.35, t1 - 0.9, t1 - 0.45, t1], 1 / 1000)
    r = empty("vara", None, (0.0, -0.10, z0)); box((0.05, 0.03, 1.9), (0, 0, 0.95), mat("amarillo", 0.4), r, bevel=0.005); [box((0.05 if k % 5 else 0.09, 0.034, 0.008), (0, 0.002, 0.1 * k), mat("#20242d", 0.6), r, bevel=0) for k in range(1, 19)]
    S.camera((0, 0, 0.12), 5.7, (14, -10), (6, 6), lens=50); S.tag(lambda t: f"{al.n(t)} DOBLECES", lambda t: (-0.42, 0, z0 + al(t)), 0.4, side=0, big=True); S.tag("1.6 METROS", lambda t: (-0.42, 0.25, z0), t1, side=0, big=True, color="amarillo", dy=0.13)


def torre(at, u):
    """rascacielos inventado, escalonado, de 828 m exactos con antena."""
    g = empty("torre", None, at); v, m = mat("#7fb2cf", 0.12, 0.5, coat=0.8), steel("#d5dce4"); H = [(0, 150, 62), (150, 290, 52), (290, 420, 42), (420, 520, 32), (520, 600, 22), (600, 660, 12)]
    for a, b, r in H:
        for k in range(3):
            q = TAU * k / 3 + 0.5; cyl(r * 0.60 * u, (b - a - 14 * k) * u, (r * 0.62 * u * math.cos(q), r * 0.62 * u * math.sin(q), (a + (b - a - 14 * k) / 2) * u), v, g, "z", 24, 0.002)
        cyl(r * 0.72 * u, (b - a) * u, (0, 0, (a + b) / 2 * u), v, g, "z", 28, 0.002); [cyl(r * 0.735 * u, 3.0 * u, (0, 0, (a + (b - a) * j / 5) * u), m, g, "z", 28, 0) for j in range(1, 6)]
    cyl(7 * u, 168 * u, (0, 0, 744 * u), m, g, "z", 16, 0, r2=1.2 * u); return g


def e6(S, T, P, w):   # 23 dobleces: 838.9 m contra 828 m
    stage(S, "azul", 1.7); z0 = -1.08; u = 1.92 / 828; S.floor_ob.location.z = z0 - 0.06; cyl(1.15, 0.06, (0, 0, z0 - 0.03), mat("#6f9a5b", 0.9), None, "z", 90, 0.01); torre((0.36, 0, z0), u); r = random.Random(8); p = Pila(0.34, 0.26, (-0.36, 0, z0), rayado(step=0.030))
    for _ in range(46):
        a, q = r.uniform(0, TAU), r.uniform(0.35, 1.05); x, y = q * math.cos(a), q * math.sin(a)
        if min(math.hypot(x - 0.36, y), math.hypot(x + 0.36, y)) < 0.30 or (y > 0.35 and abs(x) < 0.7 and False):
            continue
        h = r.uniform(25, 150 if y < 0 else 70) * u; box((r.uniform(0.06, 0.11), r.uniform(0.06, 0.11), h), (x, y, z0 + h / 2), mat(r.choice(["#d8c9ae", "#c4ccd6", "#a9b7c8", "#e3d8c6"]), 0.6), None, bevel=0.003)
    t1 = w("838") + 0.35; al = crece(S, p, 23, [t1 - 1.6, t1 - 1.2, t1 - 0.8, t1 - 0.4, t1], u / 1000)
    S.camera((0, 0, 0.10), 6.2, (16, -8), (9, 9), lens=50); S.tag(lambda t: f"{al.n(t)} DOBLECES", lambda t: (-0.36, 0.13, z0 + al(t)), 0.3, t1=w("edificio") - 0.25, side=0, big=True); S.tag("838 M", lambda t: (-0.36, 0.13, z0 + al(t)), w("edificio") - 0.2, side=0, big=True); S.tag("828 M", lambda t: (0.36, 0.1, z0 + 828 * u), w("edificio"), side=0, color="blanco", dy=0.01)


def cielo(z0, z1, zk):
    """telon con el aire que se acaba: azul abajo, negro desde zk."""
    m = bpy.data.materials.new("cielo"); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; ge = nt.nodes.new("ShaderNodeNewGeometry"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); L(ge.outputs["Position"], s.inputs[0]); q = nt.nodes.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value, q.inputs["From Max"].default_value = z0, z1; L(s.outputs["Z"], q.inputs["Value"]); c = nt.nodes.new("ShaderNodeValToRGB"); L(q.outputs[0], c.inputs[0]); e = c.color_ramp.elements; k = (zk - z0) / (z1 - z0)
    e[0].position, e[0].color = 0.0, (*srgb("#8fd0f5"), 1); e[1].position, e[1].color = min(1, k * 1.05), (*srgb("#070b1c"), 1)
    for a, h in ((k * 0.22, "#4a9be0"), (k * 0.55, "#1d4a9a"), (k * 0.85, "#101f52")):
        x = e.new(a); x.color = (*srgb(h), 1)
    b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = 1.0; b.inputs["Specular IOR Level"].default_value = 0; L(c.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.85
    return mesh("telon", [(-4, -1.6, z0 - 1), (4, -1.6, z0 - 1), (4, -1.6, z1 + 2), (-4, -1.6, z1 + 2)], [(0, 1, 2, 3)], m)


def e7(S, T, P, w):   # 30 dobleces: 107.4 km contra los 100 km donde empieza el espacio
    noche(S, "#0c1530", 1.8, -1.6); z0 = -1.02; u = 1.78 / 100; zk = z0 + 1.78; cielo(z0, z0 + 2.6, zk); estrellas(46, 5, -1.45, 3.0, 0.8, zk + 0.62); r = random.Random(3); cyl(7.0, 0.10, (0, 0, z0 - 0.05), mat("#5f9e52", 0.9), None, "z", 100, 0.01)
    for x, y, h, q in ((0.62, -0.35, 8.8, 0.20), (0.86, -0.50, 6.8, 0.18), (0.42, -0.55, 6.2, 0.16)):   # montañas a escala: 8.8 km
        cyl(q, h * u, (x, y, z0 + h * u / 2), mat("#7b7f8a", 0.9), None, "z", 7, 0.002, r2=0.02); cyl(q * 0.42, h * u * 0.36, (x, y, z0 + h * u * 0.83), mat("#ffffff", 0.8), None, "z", 7, 0.001, r2=0.012)
    [W.cloud((x, y, z0 + 0.07), s, None, mat("#ffffff", 0.95, emit=0.25), k) for x, y, s, k in ((0.75, 0.10, 0.13, 1), (-0.85, 0.05, 0.12, 2), (0.10, -0.6, 0.12, 5))]; a = W.airliner(None, s=0.085); p = Pila(0.36, 0.28, (-0.12, 0, z0), rayado(step=0.030)); t1 = w("107") + 0.35; al = crece(S, p, 30, [t1 - 1.6, t1 - 1.2, t1 - 0.8, t1 - 0.4, t1], u / 1e6)
    li = mat(NAR, 0.4, emit=2.5); L = [box((0.13, 0.012, 0.014), (1.35 - 0.225 * k, -0.62, zk), li, None, bevel=0) for k in range(13)]

    @S.on
    def f(t):
        a.location = (0.95 - 0.16 * t, 0.32, z0 + 10.5 * u)
        for k, o in enumerate(L):
            o.hide_render = t < w("30") + 0.04 * k
    S.camera((0, 0, 0.08), 6.1, (10, -8), (4, 4), lens=50); S.tag("ESPACIO: 100 KM", lambda t: (0.62, -0.62, zk), w("30") + 0.4, side=0, color="blanco", dy=0.155); S.tag(lambda t: f"{al.n(t)} DOBLECES" if t < t1 - 0.05 else "30: 107 KM", lambda t: (-0.12, 0.14, z0 + al(t)), 0.2, side=0, big=True, dy=-0.012)


def tierra_luna(S, x=0.0):
    """distancia media a escala: 384,400 km = D entre superficies. Los cuerpos van agrandados."""
    noche(S, "#0c1530", 2.2, -3.4); estrellas(110, 9); D = 1.86; z0 = -0.98; E = W.Earth(lon0=-95, relief=0.02, n=(260, 140)); E.g.scale = (0.40,) * 3; E.g.location = (x, 0, z0 - 0.39); E.g.rotation_euler = (0.55, 0, 0); return E, z0, D / 384400


def e8(S, T, P, w):   # 41 dobleces: 57 % del camino
    E, z0, u = tierra_luna(S); l = moon(None, 0.125, (0.26, 0, z0 + 384400 * u + 0.125)); p = Pila(0.17, 0.13, (0, 0.02, z0), rayado(step=0.026)); t1 = w("219902", default=1.6) + 0.35; al = crece(S, p, 41, [t1 - 1.6, t1 - 1.2, t1 - 0.8, t1 - 0.4, t1], u / 1e6); lm = mat("blanco", 0.4, emit=1.6); r = [box((0.012, 0.012, 0.05), (0.26, 0, z0 + 384400 * u * (k + 0.5) / 22), lm, None, bevel=0) for k in range(22)]; h = box((0.26, 0.02, 0.02), (0.28, 0, z0 + 192200 * u), mat(NAR, 0.4, emit=2.2), None, bevel=0)

    @S.on
    def f(t):
        l.rotation_euler = (0, 0, 0.08 * t); E.g.rotation_euler = (0.55, 0, 0.06 * t); grow(h, pop(t, w("mitad") - 0.2, 0.4))
    S.camera((0, 0, -0.05), 6.1, (12, -8), (3, 3), lens=50); S.tag(lambda t: f"{al.n(t)} DOBLECES" if t < t1 - 0.05 else "41: 219,902 KM", lambda t: (0, 0.1, z0 + al(t)), 0.3, t1=w("mitad") - 0.25, side=0, big=True); S.tag("LA MITAD", lambda t: (0.42, 0, z0 + 192200 * u), w("mitad") - 0.1, side=0, big=True, color="naranja", dy=0.20)


def e9(S, T, P, w):   # el doblez 42: la mitad de al lado sube y rebasa la Luna
    E, z0, u = tierra_luna(S); l = moon(None, 0.125, (0.26, 0, z0 + 384400 * u + 0.125)); H = 219902 * u; p = Pila(0.17, 0.13, (0, 0.02, z0), rayado(step=0.026)); p.h(H); q = Pila(0.17, 0.13, (0, 0.02, 0), rayado("#ffb066", "#d9772a", 0.026, emit=0.14)); q.h(H); q.o.location.x = 0.085; t0, t1 = 0.35, w("lleva") + 1.8

    @S.on
    def f(t):
        k = smooth((t - t0) / (t1 - t0)); a = math.pi * (1 - k); q.g.rotation_euler = (0, -a, 0); q.g.location = (-0.085, 0.02, z0 + H); l.rotation_euler = (0, 0, 0.08 * t); E.g.rotation_euler = (0.55, 0, 0.06 * t); q.o.hide_render = False
    S.camera((0, 0, 0.12), 6.6, (12, -8), (3, 3), lens=50); S.tag("42: 439,805 KM", lambda t: (0, 0.4, z0 - 0.35), t1 - 0.1, side=0, big=True, dy=0.17)


def balanza(at, s=1.0, L=0.72):
    g = empty("balanza", None, at); g.scale = (s,) * 3; m = mat("laton", 0.28, 0.85); cyl(0.42, 0.07, (0, -0.10, 0.035), m, g, "z", 60, 0.015); cyl(0.045, 1.72, (0, -0.10, 0.90), m, g, "z", 32, 0.004); b = empty("brazo", g, (0, 0, 1.72)); box((2 * L + 0.10, 0.06, 0.075), (0, 0, 0), m, b, bevel=0.015); cyl(0.075, 0.24, (0, -0.02, 0), m, b, "y", 40, 0.01); Q = []
    for x in (L, -L):
        q = empty("plato", g); cyl(0.40, 0.035, (0, 0, -1.30), m, q, "z", 64, 0.01); [tube([(0, 0, 0), (0.38 * math.cos(a), 0.38 * math.sin(a), -1.29)], 0.007, m, q, smooth_path=False) for a in (math.pi / 6, math.pi * 5 / 6, math.pi * 1.5)]; Q.append(q)

    def f(a):
        b.rotation_euler = (0, a, 0)
        for q, x in zip(Q, (L, -L)):
            q.location = (x * math.cos(a), 0, 1.72 - x * math.sin(a))
    return g, Q, f


def e10(S, T, P, w):   # el ultimo doblez pesa lo mismo que los 41 anteriores juntos
    stage(S, "tierra", 1.7); z0 = -1.08; S.floor_ob.location.z = z0; g, Q, f0 = balanza((0, 0, z0), 1.0, 0.56); H = 0.92; b = box((0.36, 0.36, H), (0, 0, -1.28 + H / 2), rayado("#ffb066", "#d9772a", 0.028), Q[1], bevel=0.004); K = []; z = -1.28; cs = ("#5aa9e6", "#4fbf8b", "#e6c34a", "#c77dd6", "#e8707a", "#7fd1d8", "#ffffff"); t0, t1 = w("mismo") - 0.35, w("juntos") + 0.1
    for k in range(7):
        h = H / 2 ** (k + 1) if k < 6 else H / 2 ** 6; o = box((0.36, 0.36, h * 0.985), (0, 0, z + h / 2), mat(cs[k], 0.7), Q[0], bevel=0.002); K.append((o, z + h / 2, t0 + (t1 - t0) * k / 6, h)); z += h

    @S.on
    def f(t):
        peso = 0.0
        for o, zz, a, h in K:
            u = cl((t - a + 0.30) / 0.30); o.location.z = zz + 1.5 * (1 - u * u); o.hide_render = u <= 0; peso += h / H * smooth((t - a) / 0.22)
        v = max(0.0, t - t1); f0(-0.30 * (1 - peso) + 0.03 * math.sin(7 * v) * math.exp(-2.5 * v) * (v > 0))
        b.scale = (1, 1, 1)
    f(0.0); S.camera((0, 0, -0.12), 6.0, (12, -8), (6, 6), lens=50); S.tag("DOBLEZ 42", lambda t: Q[1].matrix_world @ Vector((0, 0.2, -1.32)), 0.3, side=0, big=True, dy=0.155); S.tag("LOS 41 ANTERIORES", lambda t: Q[0].matrix_world @ Vector((0, 0.2, -1.32)), w("41") - 0.1, side=0, big=True, color="azul", dy=0.215)


def e11(S, T, P, w):   # un frasco: 1, 2, 4... 256 canicas; a la mera hora ya no cabe
    stage(S, "azul", 1.6); z0 = -0.92; S.floor_ob.location.z = z0; R, H, r = 0.50, 0.98, 0.075; lathe([(0.0, 0.0), (R, 0.0), (R + 0.03, 0.03), (R + 0.03, H), (R + 0.045, H + 0.02), (R, H + 0.02), (R - 0.0, 0.035), (0.0, 0.035)], mat("#dff2ff", 0.03, alpha=0.20, coat=1.0), None, 72, at=(0, 0, z0), rot=(math.pi / 2, 0, 0), closed=False); rn = random.Random(2); cs = [mat(c, 0.25, coat=0.7) for c in ("naranja", "#ffc233", "#e8573f", "#f08aa0")]; me = {}
    P_ = []; z = z0 + 0.04 + r; lay = 0
    while len(P_) < 175:   # capas hexagonales dentro del frasco
        L = []; dx = 2.02 * r; ox, oy = (0, 0) if lay % 2 == 0 else (dx / 2, dx * 0.289)
        for i in range(-6, 7):
            for j in range(-6, 7):
                x, y = ox + dx * (i + 0.5 * (j % 2)), oy + dx * 0.866 * j
                if math.hypot(x, y) <= R - r:
                    L.append((x, y, z))
        L.sort(key=lambda q: math.hypot(q[0], q[1])); P_ += L; z += dx * 0.816; lay += 1
        if z > z0 + H + 0.02:
            break
    n_in = len(P_); O = []; N = 256; Ts = [0.10 + (w("cabe") - 0.35) * (k / 8) for k in range(9)]
    for i in range(N):
        k = 0 if i == 0 else int(math.log2(i)) + 1; m = cs[rn.randrange(4)]
        if m.name not in me:
            me[m.name] = ball(r, (0, 0, 0), m, None, low=True, n=3); me[m.name].hide_render = True; me[m.name].data.polygons.foreach_set("use_smooth", [True] * len(me[m.name].data.polygons))
        o = me[m.name].copy(); link(o); a = Ts[k] + 0.42 * rn.random() * min(1, k / 3)
        if i < n_in:
            O.append((o, Vector(P_[i]), None, a))
        else:       # ya no cabe: rebota en el borde y rueda por fuera
            an = rn.uniform(0, TAU); q = R + 0.10 + 0.55 * rn.random(); O.append((o, Vector((0.36 * math.cos(an), 0.36 * math.sin(an), z0 + H + 0.06)), Vector((q * math.cos(an) * 0.95, q * math.sin(an), z0 + r)), a))

    @S.on
    def f(t):
        for o, p, q, a in O:
            u = cl((t - a) / 0.30); o.hide_render = u <= 0
            if q is None or t < a + 0.30:
                o.location = p + Vector((0, 0, 1.5 * (1 - u * u)))
            else:
                v = min(1.0, (t - a - 0.30) / 0.55); d = p.lerp(q, v); o.location = (d.x, d.y, p.z + (q.z - p.z) * v * v + 0.16 * math.sin(math.pi * min(1, v * 1.4)) * (v < 0.71))
    S.camera((0, 0, -0.26), 5.2, (14, -10), (14, 13), lens=50); S.tag(lambda t: f"{2 ** sum(t >= a for a in Ts[1:])}", lambda t: (0, 0.55, z0), 0.2, t1=Ts[8] + 0.4, side=0, big=True, color="blanco", dy=0.13); S.tag("YA NO CABE", lambda t: (0, 0.55, z0), Ts[8] + 0.45, side=0, big=True, color="rojo", dy=0.13)


def fin(S, T, P, w):
    stage(S, "morado", 1.6); S.floor_ob.location.z = -0.86; q = empty("todo"); cyl(1.0, 0.10, (0, 0, -0.79), mat("#20242d", 0.35, 0.3), q, "z", 90, 0.015); m = rayado(step=0.020); L = [Pila(0.22, 0.26, (0.72 - 0.29 * k, 0.05, -0.74), m, q) for k in range(5)]; [p.h(0.055 * 2 ** k) for k, p in enumerate(L)]; l = moon(q, 0.27, (0.36, -0.10, 0.22)); text3d("?", 0.42, mat("naranja", 0.4, emit=0.5), q, (0.0, 0.30, 0.02), 0.06)
    S.on(lambda t: setattr(q, "rotation_euler", (0, 0, math.radians(-16 + 32 * t / T)))); S.camera((0, 0, -0.16), 5.6, (0, 0), (9, 9), lens=50)
