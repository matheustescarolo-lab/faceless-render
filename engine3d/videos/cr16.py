"""cr16: Salar de Uyuni. A escala: alturas del corte de los Andes, tamaño del salar dentro de Bolivia (area igual), 1 metro junto a una persona."""
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import world as W

SAL = "#f4f6f8"


def salar(S, back="azul", z=-0.62, u=1.6, n=13, r=0.17, w=5.2, d=5.2):
    stage(S, back, u); S.floor_ob.location.z = z - 0.35; g = hexes(None, n, n + 3, r, z); return g


def baliza(p, q, r, c="#39ff9a", e=4.0):
    p, q = Vector(p), Vector(q); d = q - p; o = cyl(r, 1.0, (0, 0, 0), mat(c, 0.3, emit=e), None, "z", 16); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.location = (p + q) / 2; o.scale = (1, 1, d.length); return o


def e0(S, T, P, w):   # satelite sobre el desierto de sal
    salar(S); s = satellite(None, 0.80, (0, 0, 0.95)); t0 = w("nasa") - 0.2; c = cyl(0.42, 1.24, (0, 0, 0.06), mat("#39ff9a", 0.4, emit=0.7, alpha=0.22), None, "z", 48, r2=0.03); R = [lathe([(1.0, -0.004), (1.0, 0.004), (0.93, 0.004), (0.93, -0.004)], mat("#39ff9a", 0.3, emit=2.5), empty("aro", None, (0, 0, -0.60)), 64, rot=(math.pi / 2, 0, 0)) for _ in range(3)]

    @S.on
    def f(t):
        x = 0.55 - 1.1 * t / T; s.location = (x, 0, 0.95); s.rotation_euler = (0.0, 0.0, 0.35); k = ramp(t, t0, t0 + 0.4); c.location = (x, 0, 0.06); c.scale = (max(0.001, k), max(0.001, k), 1); c.hide_render = k <= 0
        for i, o in enumerate(R):
            u = ((t - t0) * 0.7 + i / 3) % 1; o.parent.location.x = x; grow(o, 0.42 * u * k)
    S.camera((0, 0, 0.12), 6.0, (18, -8), (13, 11), lens=50); S.tag("SALAR DE UYUNI", lambda t: (0.1, 1.1, -0.60), w("desierto"), t1=w("calibrar") - 0.1, side=0, big=True, dy=0.16); S.tag("CALIBRAR SATÉLITES", lambda t: (0.1, 1.1, -0.60), w("calibrar"), side=0, big=True, color="verde", dy=0.16)


def e1(S, T, P, w):   # corte de los Andes: 0, 3656 m; alturas a escala
    stage(S, "petroleo", 1.7); S.floor_ob.location.z = -0.95; z0 = -0.75; k = 1.30 / 6000; X = [(1.20, -300), (0.95, -120), (0.86, 0), (0.70, 350), (0.55, 1500), (0.40, 3300), (0.30, 4700), (0.24, 5500), (0.17, 4600), (0.08, 3900), (0.0, 3656), (-0.62, 3656), (-0.70, 3950), (-0.78, 4900), (-0.84, 5200), (-0.92, 4200), (-1.05, 2600), (-1.20, 1300)]; q = lambda h: z0 + 0.20 + k * h
    top = [(x, q(h)) for x, h in X]; W.slab(top + [(-1.20, z0), (1.20, z0)], 0.62, mat("#9a6a4a", 0.85)); box((0.35, 0.60, 0.18), (1.035, 0, q(0) - 0.09), mat("#3f9be8", 0.15, alpha=0.9, coat=1.0), None, bevel=0); box((0.61, 0.60, 0.022), (-0.31, 0, q(3656) + 0.011), mat(SAL, 0.7), None, bevel=0.004); [W.slab([(a, q(h1)), (b, q(h2)), (c, q(h3))], 0.632, mat("#ffffff", 0.8)) for a, h1, b, h2, c, h3 in ((0.30, 4700, 0.24, 5510, 0.17, 4600), (-0.755, 4600, -0.84, 5210, -0.886, 4600))]
    ru = empty("regla", None, (-0.31, 0.40, 0)); t0 = w("3,656") - 0.2; b = cyl(0.014, 1.0, (0, 0, 0), mat("naranja", 0.4, emit=0.8), ru, "z", 16); [box((0.16, 0.02, 0.014), (0, 0, 0), mat("naranja", 0.4, emit=0.8), empty("t", ru, (0, 0, q(h))), bevel=0) for h in (0, 3656)]
    for x in range(12):
        box((0.10, 0.010, 0.010), (0.80 - 0.10 * 1.6 * x * 0.62, 0.33, q(0)), mat("blanco", 0.5), None, bevel=0)

    @S.on
    def f(t):
        u = smooth((t - t0) / 1.0); H = max(0.001, (q(3656) - q(0)) * u); b.scale = (1, 1, H); b.location = (0, 0, q(0) + H / 2); ru.location.y = 0.40
    S.camera((0, 0, -0.02), 6.4, (12, -8), (10, 8), lens=50); S.tag("LOS ANDES", lambda t: (0.24, 0, q(5500)), w("andes"), side=0, color="blanco"); S.tag("3,656 METROS", lambda t: (-0.31, 0.42, q(1700)), t0 + 0.6, side=0, big=True, dy=0.10); S.tag("NIVEL DEL MAR", lambda t: (0.80, 0.33, q(0)), 0.3, side=0, color="azul", dy=0.17)


def e2(S, T, P, w):   # el lago se seca y queda la costra
    stage(S, "tierra", 1.6); S.floor_ob.location.z = -0.85; m = mat("#8a5f42", 0.9); lathe([(1.02, 0.02), (1.10, 0.34), (1.28, 0.38), (1.36, 0.0), (0.0, 0.0), (0.0, 0.02)], m, None, 72, at=(0, 0, -0.75), rot=(math.pi / 2, 0, 0)); import random
    r = random.Random(5); g = hexes(None, 5, 6, 0.14, 0, at=(0, 0, -0.72)); 
    for o in g.children:                      # recorta la costra al fondo redondo
        V = o.data.vertices
        for v in V:
            d = math.hypot(v.co.x, v.co.y); v.co.x, v.co.y = (v.co.x * 1.02 / d, v.co.y * 1.02 / d) if d > 1.02 else (v.co.x, v.co.y)
    for k in range(16):
        a = TAU * k / 16 + r.uniform(-0.1, 0.1); h = r.uniform(0.14, 0.30); e = r.uniform(0.7, 1.15); mesh("cerro", [(0.25 * e * math.cos(b) * r.uniform(0.85, 1.1), 0.21 * math.sin(b), 0) for b in [TAU * j / 7 for j in range(7)]] + [(0.13 * e * math.cos(b) + 0.03, 0.10 * math.sin(b), h * 0.62) for b in [TAU * j / 7 + 0.3 for j in range(7)]] + [(0.03, 0, h)], [(j, (j + 1) % 7, 7 + (j + 1) % 7, 7 + j) for j in range(7)] + [(7 + j, 7 + (j + 1) % 7, 14) for j in range(7)], mat(r.choice(["#8f5f42", "#7d5238", "#a06d4c"]), 0.9), empty("c", None, (1.22 * math.cos(a), 1.22 * math.sin(a), -0.42)))
    ag = cyl(1.085, 0.012, (0, 0, 0), mat("#3fa9d8", 0.06, alpha=0.88, coat=1.0), None, "z", 80); t0, t1 = w("secarse") - 0.5, w("costra")

    @S.on
    def f(t):
        u = smooth((t - t0) / (t1 - t0)); ag.location = (0, 0, lerp(-0.44, -0.745, u) + 0.004 * math.sin(t * 3)); s = lerp(1.0, 0.94, u); ag.scale = (s, s, 1)
    S.camera((0, 0, -0.38), 7.0, (18, -10), (32, 28), lens=50); S.tag("LAGO SALADO", lambda t: (0, 0.2, -0.40), w("lago") - 0.1, t1=t0 + 0.4, side=0, big=True, color="azul", dy=-0.06); S.tag("COSTRA DE SAL", lambda t: (0, 0.1, -0.70), w("costra") - 0.1, side=0, big=True, color="blanco", dy=-0.06)


def e3(S, T, P, w):   # tamaño real dentro de Bolivia
    stage(S, "verde", 1.7); S.floor_ob.location.z = -1.25; K = 11.0; g = W.region({"BOL"}, K, None, 0.14, mat("naranja", 0.45)); R = [r for c in W.DATA if c["iso"] == "BOL" for r in c["r"]]; lo0, la0 = (math.radians(W.np.mean([p[i] for r in R for p in r])) for i in (0, 1))

    def pr(lo, la):
        lo, la = math.radians(lo), math.radians(la); q = math.sqrt(2 / (1 + math.sin(la0) * math.sin(la) + math.cos(la0) * math.cos(la) * math.cos(lo - lo0))); return -q * math.cos(la) * math.sin(lo - lo0) * K, q * (math.cos(la0) * math.sin(la) - math.sin(la0) * math.cos(la) * math.cos(lo - lo0)) * K
    a, b = 70 / 6371 * K, 10582 / math.pi / 70 / 6371 * K; x, z = pr(-67.5, -20.2); s = empty("s", None, (x, 0.08, z)); plate([[(a * math.cos(TAU * k / 40), b * math.sin(TAU * k / 40)) for k in range(40)]], 0.05, mat("#ffffff", 0.5, emit=0.5), s, 0.008); t0 = w("salar") - 0.1
    S.on(lambda t: (grow(s, pop(t, t0, 0.5)), setattr(g, "rotation_euler", (0, 0, 0)))); S.camera((0, 0, -0.02), 6.3, (14, -10), (4, 6), lens=50); S.tag("BOLIVIA", lambda t: (0, 0.08, 0.95), 0.15, t1=99, side=0, color="blanco"); S.tag("10,582 KM²", lambda t: (x, 0.12, z), w("10,582"), side=0, big=True, dy=0.17); S.tag("a escala", lambda t: (-0.55, 0.1, -0.75), w("kilometros"), side=0, color="blanco", dy=0.15)


def e4(S, T, P, w):   # nivel de burbuja
    salar(S, "azul", -0.50, 1.4); g = empty("nivel", None, (0, 0.15, -0.30)); m = mat("amarillo", 0.35, 0.1, coat=0.6); box((1.75, 0.24, 0.34), (0, 0, 0), m, g, bevel=0.03); box((1.77, 0.12, 0.345), (0, 0, 0), mat("negro", 0.5), g, bevel=0.01); box((0.62, 0.26, 0.20), (0, 0, 0.02), mat("negro", 0.5), g, bevel=0.02); cyl(0.075, 0.50, (0, 0.115, 0.03), mat("#b8f53a", 0.05, alpha=0.75, coat=1.0, emit=0.25), g, "x", 32, 0.02); b = ball(0.055, (0, 0.17, 0.062), mat("#ffffff", 0.05, alpha=0.9, emit=0.4), g, (1.7, 0.6, 0.75)); [cyl(0.078, 0.008, (x, 0.115, 0.03), mat("negro", 0.5), g, "x", 32) for x in (-0.115, 0.115)]
    for q in (-1, 1):
        cyl(0.10, 0.25, (q * 0.62, 0, 0), mat("negro", 0.5), g, "y", 40, 0.01); cyl(0.07, 0.262, (q * 0.62, 0, 0), mat("#b8f53a", 0.05, coat=1.0, emit=0.25), g, "y", 32)
    S.on(lambda t: (setattr(b.location, "x", 0.17 * math.cos(5.0 * t) * math.exp(-1.15 * t)), setattr(g, "location", (0, 0.15, -0.31 + 0.5 * (1 - ramp(t, 0.0, 0.35))))))
    S.camera((0, 0, -0.10), 4.9, (16, -10), (14, 11), lens=50); S.tag("CASI PERFECTO", lambda t: (0, 0.16, -0.12), w("nivelacion"), side=0, big=True, color="verde")


def e5(S, T, P, w):   # un metro junto a una persona de 1.70
    salar(S, "petroleo", -0.75, 1.5); h = 0.72; z0 = -0.75; p = worker(None, (0.36, 0.0, z0), 1.70 * h / 0.425, "naranja", "azul"); r = empty("metro", None, (-0.30, 0.05, z0)); t0 = w("menos") - 0.3; box((0.16, 0.05, h), (0, 0, h / 2), mat("amarillo", 0.4, coat=0.4), r, bevel=0.008)
    for k in range(1, 20):
        box((0.10 if k % 10 == 0 else 0.07 if k % 2 == 0 else 0.045, 0.006, 0.006), (0.08 - (0.05 if k % 10 == 0 else 0.035 if k % 2 == 0 else 0.0225), 0.027, h * k / 20), mat("negro", 0.5), r, bevel=0)
    text3d("1 m", 0.075, mat("negro", 0.5), r, (-0.035, 0.028, h * 0.90), 0.004); S.on(lambda t: setattr(r, "scale", (1, 1, max(0.001, pop(t, t0, 0.5))))); [box((3.6, 0.008, 0.008), (0, -0.30, z0 + h), mat("rojo", 0.4, emit=1.2), None, bevel=0)]
    S.camera((0, 0, -0.08), 5.2, (14, -10), (8, 7), lens=50); S.tag("MENOS DE 1 METRO", lambda t: (-0.30, 0.10, z0 + 0.03), w("menos") - 0.1, side=0, big=True, color="amarillo", dy=0.17); S.tag("EN TODO EL SALAR", lambda t: (0, 0.9, z0), w("extension"), t1=w("menos") - 0.15, side=0, color="blanco", dy=0.14)


def espejo(S, z=-0.50):
    """capa de agua: espejo de verdad (refleja el cielo, las nubes y la camioneta)."""
    stage(S, "#5aa7de", 1.8); S.floor_ob.hide_render = True; S.sc.cycles.glossy_bounces = 3; W0 = S.sc.world.node_tree; bg = W0.nodes["Background"]; tc = W0.nodes.new("ShaderNodeTexCoord"); sp = W0.nodes.new("ShaderNodeSeparateXYZ"); rp = W0.nodes.new("ShaderNodeValToRGB"); W0.links.new(tc.outputs["Generated"], sp.inputs[0]); W0.links.new(sp.outputs["Z"], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position, e[0].color = 0.0, (*srgb("#ffd9b0"), 1); e[1].position, e[1].color = 0.75, (*srgb("#2f7fc4"), 1); q = e.new(0.16); q.color = (*srgb("#9fd0ee"), 1); W0.links.new(rp.outputs["Color"], bg.inputs[0]); bg.inputs[1].default_value = 1.0
    box((60, 60, 0.02), (0, -10, z - 0.01), mat("#e8f3fa", 0.012, 1.0), None, bevel=0); C = []; [setattr(o, "visible_glossy", False) for o in S.sc.objects if o.type == "LIGHT"]
    for x, y, h, k in ((1.6, -6.0, 1.5, 0.75), (-1.9, -7.0, 2.4, 0.95), (0.3, -8.0, 3.3, 0.8), (2.8, -8.0, 3.9, 0.9), (-2.6, -9.0, 4.6, 1.0)):
        C.append((W.cloud((x, y, h + z), k, None, mat("#ffffff", 0.95, emit=0.35), int(10 * h)), x))
    for k in range(9):
        a = 5.5 - 1.35 * k; H = 0.35 + 0.30 * abs(math.sin(k * 2.1)); mesh("cerro", [(a + 1.15, -14, z), (a - 1.15, -14, z), (a, -14.6, z), (a + 0.1, -14.2, z + H)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], mat("#6d6f93", 0.9), None)
    return C


def e6(S, T, P, w):   # el espejo
    espejo(S); g, ru = jeep(None, (0, 0, -0.50), 0.95, "rojo")

    @S.on
    def f(t):
        x = 1.0 - 1.5 * t / T; g.location.x = x; ru(-x if False else x)
    S.camera((0, 0, -0.16), 6.3, (10, -6), (6, 6), lens=50); S.tag("ESPEJO NATURAL", lambda t: (0, 0.9, -0.50), w("espejo"), side=0, big=True, color="azul", dy=0.26)


def e7(S, T, P, w):   # la orbita pasa sobre Bolivia
    stage(S, "morado", 1.8); S.floor_ob.location.z = -1.9; E = W.Earth(lon0=-66, relief=0.02, hi={"BOL"}, sea="#2a6f9e"); s = satellite(None, 0.34); t0 = w("satelites") - 0.2; n = 72; o = tube([(0.30 * math.cos(a), 1.50 * math.cos(a), 1.50 * math.sin(a)) for a in [TAU * k / n for k in range(n)]], 0.006, mat("blanco", 0.5, emit=0.6), None, closed=True, smooth_path=False); P0, N0 = E.pt(math.radians(-67.5), math.radians(-20.2), 0.02); P0 = Vector(P0); y = cyl(0.13, 1.0, (0, 0, 0), mat("#39ff9a", 0.4, emit=1.0, alpha=0.30), None, "z", 32, r2=0.01); y.rotation_mode = "QUATERNION"

    @S.on
    def f(t):
        a = math.radians(62 - 100 * t / T); p = Vector((0.30 * math.cos(a), 1.50 * math.cos(a), 1.50 * math.sin(a))); s.location = p; s.rotation_mode = "QUATERNION"; s.rotation_quaternion = p.normalized().to_track_quat("Z", "X"); d = p - P0; k = ramp(t, t0, t0 + 0.3); y.location = (p + P0) / 2; y.rotation_quaternion = d.to_track_quat("Z", "Y"); y.scale = (max(k, 0.001), max(k, 0.001), d.length - 0.10); y.hide_render = k <= 0
    S.camera((0, 0, 0.0), 7.2, (26, 14), (4, 8), lens=50); S.tag("BLANCO PERFECTO", lambda t: P0, w("blanco"), side=0, big=True, dy=0.20)


def e8(S, T, P, w):   # pulsos laser: bajan, rebotan y vuelven
    salar(S, "grafito", -0.80, 1.6); s = satellite(None, 0.95, (0, 0, 0.95)); B = [cyl(0.026, 0.17, (0, 0, 0), mat("#39ff9a", 0.3, emit=6.0), None, "z", 16, 0.008) for _ in range(4)]; U = [cyl(0.026, 0.17, (0, 0, 0), mat("amarillo", 0.3, emit=5.0), None, "z", 16, 0.008) for _ in range(4)]; R = [lathe([(1.0, -0.004), (1.0, 0.004), (0.92, 0.004), (0.92, -0.004)], mat("#39ff9a", 0.3, emit=2.5), empty("aro", None, (0, 0, -0.775)), 64, rot=(math.pi / 2, 0, 0)) for _ in range(4)]; t0 = w("pulsos") - 0.5; z1, z0 = 0.62, -0.78; v = 1.7; D = (z1 - z0) / v; dt = 2 * D / 4

    @S.on
    def f(t):
        for k in range(4):
            u = (t - t0 - k * dt); c = u % (4 * dt) if u > 0 else -1; b, a, r = B[k], U[k], R[k]; b.hide_render = not 0 <= c < D; a.hide_render = not D <= c < 2 * D
            b.location = (0, 0, z1 - v * c); a.location = (0.0, 0, z0 + v * (c - D)); q = (c - D) / 0.7; grow(r, 0.34 * q if 0 < q < 1 else 0.001)
        s.rotation_euler = (0, 0, 0.35 + 0.02 * math.sin(t))
    S.camera((0, 0, 0.30), 6.5, (14, -10), (9, 8), lens=50); S.tag("ICESat", lambda t: (0, 0, 1.42), w("icesat"), side=0, big=True); S.tag("IDA", lambda t: (0.05, 0, 0.15), t0 + 0.4, side=-1, color="verde", dy=0.14); S.tag("VUELTA", lambda t: (-0.05, 0, -0.25), t0 + 1.0, side=1, color="amarillo", dy=0.18)


def e9(S, T, P, w):   # con esa regla miden el mar y el hielo
    stage(S, "azul", 1.7); S.floor_ob.location.z = -1.05; z = -0.95; box((2.15, 0.95, 0.42), (0, 0, z + 0.21), mat("#2f86c9", 0.10, alpha=0.92, coat=1.0), None, bevel=0.01); I = [(-0.05, 0), (-0.02, 0.62), (-0.18, 0.78), (-0.40, 0.72), (-0.55, 0.92), (-0.82, 0.86), (-1.075, 0.98), (-1.075, 0)]; W.slab([(x, z + h) for x, h in I], 0.96, mat("hielo", 0.25, coat=0.6)); s = satellite(None, 0.72, (0, 0, 1.05)); t1, t2 = w("oceanos"), w("glaciares"); y = cyl(0.14, 1.0, (0, 0, 0), mat("#39ff9a", 0.4, emit=1.0, alpha=0.30), None, "z", 32, r2=0.012); ics = [mesh("t", [(0.09, 0, 0), (-0.06, 0.08, 0), (-0.06, -0.08, 0), (0, 0, 0.10)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], mat("#ffffff", 0.4), empty("i", None, (x, yy, z + 0.42))) for x, yy in ((0.35, 0.25), (0.75, -0.15), (0.55, -0.32))]

    @S.on
    def f(t):
        k = smooth((t - t1 - 0.05) / (t2 - t1 + 0.25)); x = lerp(0.55, -0.60, k); s.location = (x, 0, 1.05); s.rotation_euler = (0, 0, 0.35); zt = z + 0.42 if x > -0.03 else z + 0.72 + 0.20 * cl((-x - 0.2) / 0.4); top = 0.78; y.location = (x, 0, (top + zt) / 2); y.scale = (1, 1, top - zt)
        for i, o in enumerate(ics):
            o.parent.location.z = z + 0.405 + 0.015 * math.sin(2 * t + i)
    S.camera((0, 0, -0.02), 6.2, (16, -8), (11, 9), lens=50); S.tag("OCÉANOS", lambda t: (0.55, 0.48, z + 0.10), w("oceanos"), side=0, big=True, color="azul", dy=0.17); S.tag("GLACIARES", lambda t: (-0.58, 0.48, z + 0.10), w("glaciares"), side=0, big=True, color="blanco", dy=0.17)


def e10(S, T, P, w):   # la isla de cactus
    salar(S, "#2f6fae", -0.70, 1.7); import random
    r = random.Random(8); W.slab([(0.95 * math.cos(math.pi * k / 24) * (1 + 0.06 * math.sin(5 * k)), -0.72 + 0.42 * math.sin(math.pi * k / 24) * (1 + 0.10 * math.sin(3 * k))) for k in range(25)], 0.9, mat("#8f6a4e", 0.95))
    for k in range(26):
        a = r.uniform(0.05, 0.95) * math.pi; x = 0.98 * math.cos(a); ball(r.uniform(0.06, 0.16), (x, r.uniform(0.25, 0.55), -0.72 + 0.34 * math.sin(a) * r.uniform(0.0, 0.7)), mat(r.choice(["#7d5a42", "#9b765a", "#6b4d39"]), 0.95), None, (1, 0.8, 0.8), low=True, n=1)
    for x, y, h, sd in ((0.02, 0.05, 0.95, 1), (0.48, 0.15, 0.66, 2), (-0.46, 0.10, 0.74, 3), (0.76, 0.28, 0.40, 4), (-0.78, 0.30, 0.44, 5)):
        z = -0.72 + 0.40 * math.sqrt(max(0, 1 - (x / 0.95) ** 2)) - 0.03; cactus(None, (x, y, z), h, sd)
    [W.cloud((x, -5.5, z), 0.55, None, mat("#ffffff", 0.95, emit=0.3), sd) for x, z, sd in ((1.7, 1.3, 1), (-1.6, 1.9, 2))]
    S.camera((0, 0, -0.05), 5.9, (16, -12), (8, 9), lens=50); S.tag("PARECE OTRO PLANETA", lambda t: (0, 1.0, -0.70), w("parece"), side=0, big=True, dy=0.16)


def e11(S, T, P, w):   # la regla la hizo la naturaleza
    salar(S, "verde", -0.55, 1.5); g, X = ruler(None, (0, 0.20, -0.40), 1.75); g.rotation_euler = (-0.35, 0, 0); cactus(None, (0.62, -0.75, -0.55), 0.85, 2); cactus(None, (-0.70, -0.95, -0.55), 0.62, 6); s = satellite(None, 0.55); S.on(lambda t: (setattr(s, "location", (0.75 - 1.5 * t / T, -0.35, 0.95 + 0.05 * math.sin(t))), setattr(s, "rotation_euler", (0, 0, 0.4)), setattr(g, "location", (0, 0.20, -0.42 + 1.4 * (1 - ramp(t, 0.1, 0.55))))))
    S.camera((0, 0, 0.0), 5.6, (14, -10), (14, 12), lens=50); S.tag("LA MEJOR REGLA", lambda t: (0, 0.35, -0.50), w("regla"), side=0, big=True, dy=0.17)


def fin(S, T, P, w):   # mitad seca, mitad espejo
    stage(S, "azul", 1.6); S.floor_ob.location.z = -0.75; p = empty("p"); cyl(1.05, 0.12, (0, 0, -0.66), mat("#8a5f42", 0.85), p, "z", 90, 0.02); g = hexes(p, 5, 6, 0.13, 0, at=(0, 0, -0.592), ridge=0.012)
    for o in g.children:
        for v in o.data.vertices:
            d = math.hypot(v.co.x, v.co.y); k = 1.02 / d if d > 1.02 else 1; v.co.x, v.co.y = max(0.0, v.co.x * k), v.co.y * k
    n = 48; V = [(-1.02 * math.sin(math.pi * k / n), 1.02 * math.cos(math.pi * k / n), -0.588) for k in range(n + 1)]; mesh("agua", V, [tuple(range(n + 1))], mat("#a9dcf5", 0.03, 0.9, coat=1.0), p); jeep(p, (-0.42, 0.15, -0.588), 0.50, "rojo"); cactus(p, (0.45, -0.15, -0.595), 0.72, 2); cactus(p, (0.70, 0.25, -0.595), 0.38, 4)
    S.on(lambda t: setattr(p, "rotation_euler", (0, 0, math.radians(-16 + 32 * t / T)))); S.camera((0, 0, -0.32), 5.8, (0, 0), (20, 20), lens=50); S.tag("SECO", lambda t: p.matrix_world @ Vector((0.62, 0.72, -0.60)), w("seco"), side=0, big=True, color="blanco", dy=0.17); S.tag("CON LLUVIA", lambda t: p.matrix_world @ Vector((-0.55, 0.72, -0.60)), w("lluvia") - 0.1, side=0, big=True, color="azul", dy=0.17)
