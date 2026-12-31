"""qp06: como sabe la maquina que un billete es falso (corto). Luz ultravioleta (el papel de billete no brilla), infrarroja (casi todo el dibujo desaparece), grosor entre rodillos,
tinta magnetica y comparacion con el patron, en unos 2 segundos. Billetes INVENTADOS (dicen MUESTRA). La ultima escena es la toma del inicio en tiempo negativo."""
from pathlib import Path
from qp01 import burbujas
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
import random

T0 = 109 / 24
TW, TH = 1400, 620
COL = {"500": ("#d7e6f2", "#2a5d95", "#8a3f6a"), "100": ("#dcefd9", "#2f7d4a", "#b06a28"), "200": ("#f3ead0", "#a8762a", "#4c7a3a"), "50": ("#f6dfe4", "#b0476a", "#5a4aa0"), "20": ("#dfe6f6", "#3d58b0", "#2f8a86")}


def _f(s):
    b = Path(__file__).resolve().parents[2]; return ImageFont.truetype(str(next(f for f in (b / "engine2d" / "fonts" / "Inter-ExtraBold.otf", b / "engine" / "fonts" / "LiberationSans-Bold.ttf") if f.exists())), s)


def _mix(a, b, k):
    a, b = [[int(q.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)] for q in (a, b)]; return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def dibujo(num, modo="vis", eur=False):
    """textura de un billete inventado. modo: vis | uv (autentico con luz UV) | uvfalso | ir (solo queda el numero) | papel."""
    p = Path(f"/tmp/bil_{num}_{modo}_{int(eur)}.png")
    bg, c1, c2 = COL[num]; k = 1.0; F = lambda c, q: _mix(bg, c, q * k)
    if modo == "uv":
        bg, c1, c2 = "#150c40", "#9cf23a", "#ffb02e"; F = lambda c, q: _mix(bg, c, min(1, q * (0.35 if c == c1 else 0.8)))
    elif modo == "uvfalso":
        b0 = "#d5e6ff"; F = lambda c, q: _mix(b0, "#7f96cf", q * 0.45); bg = b0
    elif modo == "ir":
        b0 = "#e2c3bb"; F = lambda c, q: _mix(b0, "#a88078", q * 0.10); bg = b0
    im = Image.new("RGB", (TW, TH), _mix(bg, bg, 0)); d = ImageDraw.Draw(im); X = np.linspace(0, TW, 240)
    for i in range(26):       # lineas finas de seguridad
        y = 20 + i * 24; d.line([(float(x), float(y + 15 * math.sin(x / 95 + i * 0.45) + 8 * math.sin(x / 37 - i * 0.3))) for x in X], fill=F(c1 if i % 2 else c2, 0.30), width=3)
    cx, cy = 330, 330         # roseta
    for j in range(5):
        r0 = 185 - 32 * j; d.line([(cx + (r0 + 20 * math.sin(12 * a + j)) * math.cos(a), cy + (r0 + 20 * math.sin(12 * a + j)) * math.sin(a)) for a in [TAU * q / 300 for q in range(301)]], fill=F(c2 if j % 2 else c1, 0.85), width=6)
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=F(c2, 0.9))
    if eur:                    # puente inventado
        d.rectangle([590, 300, 1180, 330], fill=F(c1, 0.85))
        for a in range(4):
            x = 600 + a * 146; d.rectangle([x - 6, 330, x + 22, 480], fill=F(c1, 0.85)); d.arc([x + 20, 340, x + 140, 560], 180, 360, fill=F(c1, 0.85), width=16)
        d.rectangle([590, 470, 1180, 484], fill=F(c2, 0.6))
    else:                      # sierra, sol y agave inventados
        d.ellipse([930, 120, 1070, 260], fill=F(c2, 0.55)); d.polygon([(580, 480), (740, 230), (850, 380), (960, 250), (1190, 480)], fill=F(c1, 0.70)); d.polygon([(740, 230), (700, 293), (738, 280), (775, 300), (782, 288)], fill=F(c1, 0.15)); d.rectangle([580, 476, 1190, 490], fill=F(c2, 0.7))
        for a in range(-4, 5):
            d.polygon([(690 + a * 9 - 8, 478), (690 + a * 9 + 8, 478), (690 + a * 26, 478 - 92 + abs(a) * 11)], fill=F(c2, 0.85))
    d.rectangle([14, 14, TW - 14, TH - 14], outline=F(c1, 0.8), width=9)
    fu = _mix("#000000", "#4a2f2a", 1) if modo == "ir" else F(c1, 1.0) if modo != "uv" else _mix("#ffb02e", "#ffb02e", 0)
    d.text((TW - 50, 40), num, font=_f(150), fill=fu, anchor="ra"); d.text((52, TH - 34), num, font=_f(105), fill=F(c2, 1.0), anchor="lb"); d.text((885, 575), "MUESTRA", font=_f(58), fill=F(c1, 0.75), anchor="mm"); d.text((TW - 50, TH - 40), "A 0000", font=_f(46), fill=F(c2, 0.95), anchor="rb"); d.text((560, 88), "BILLETE", font=_f(60), fill=F(c1, 0.8), anchor="lm")
    if modo in ("uv", "vis"):
        r = random.Random(7)
        for _ in range(120 if modo == "uv" else 0):
            x, y, a, L = r.uniform(20, TW - 20), r.uniform(20, TH - 20), r.uniform(0, TAU), r.uniform(16, 34); d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a)), (x + 1.8 * L * math.cos(a + 0.5), y + 1.8 * L * math.sin(a + 0.5))], fill=r.choice(["#ff4b5c", "#48a6ff", "#54ff8a"]), width=6)
    im.save(p); im2 = bpy.data.images.load(str(p)); return im2


class Hoja:
    """hoja de papel que se dobla: forma(fn(U, V) -> X, Y, Z). U = 0..1 de izquierda a derecha del dibujo, V de abajo a arriba. barre(k) cambia de la textura A a la B desde U = 0 (o U = 1 con inv)."""

    def __init__(self, w=1.30, a="500", b=None, parent=None, em=1.2, eur=False, nu=70, nv=30, inv=False, ea=0.0, ma="vis"):
        self.w, self.h = w, w * TH / TW; u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij"); self.U, self.V = u.ravel(), v.ravel(); n = nv + 1; F_ = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(nu) for j in range(nv)]
        me = bpy.data.meshes.new("hoja"); me.from_pydata([(0.5 * w - q * w, 0, (p - 0.5) * self.h) for q, p in zip(self.U, self.V)], [], F_); uv = me.uv_layers.new(name="uv")
        for l in me.loops:
            uv.data[l.index].uv = (self.U[l.vertex_index], self.V[l.vertex_index])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); m = bpy.data.materials.new("billete"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.6; N = nt.nodes.new
        tc = N("ShaderNodeTexCoord"); se = N("ShaderNodeSeparateXYZ"); ta, tb = N("ShaderNodeTexImage"), N("ShaderNodeTexImage"); ta.image = dibujo(a, ma, eur); tb.image = dibujo(a, b or ma, eur); self.k = N("ShaderNodeValue"); self.k.outputs[0].default_value = -0.05; L = nt.links.new; L(tc.outputs["UV"], se.inputs[0])
        s1 = N("ShaderNodeMath"); s1.operation = "SUBTRACT"; s2 = N("ShaderNodeMath"); s2.operation = "MULTIPLY"; s2.inputs[1].default_value = 45; s2.use_clamp = True
        if inv:
            q = N("ShaderNodeMath"); q.operation = "SUBTRACT"; q.inputs[0].default_value = 1.0; L(se.outputs[0], q.inputs[1]); L(q.outputs[0], s1.inputs[1])
        else:
            L(se.outputs[0], s1.inputs[1])
        L(self.k.outputs[0], s1.inputs[0]); L(s1.outputs[0], s2.inputs[0]); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(s2.outputs[0], mx.inputs[0]); L(ta.outputs[0], mx.inputs[6]); L(tb.outputs[0], mx.inputs[7]); L(mx.outputs[2], bs.inputs["Base Color"]); L(mx.outputs[2], bs.inputs["Emission Color"]); em_ = N("ShaderNodeMapRange"); L(s2.outputs[0], em_.inputs[0]); em_.inputs[3].default_value, em_.inputs[4].default_value = ea, em; self.em = em_; L(em_.outputs[0], bs.inputs["Emission Strength"])
        me.materials.append(m); self.o = link(bpy.data.objects.new("hoja", me), parent)

    def barre(self, k):
        self.k.outputs[0].default_value = k * 1.03 - 0.002 if k > 0 else -0.05

    def forma(self, fn):
        X, Y, Z = fn(self.U, self.V); self.o.data.vertices.foreach_set("co", np.stack([np.broadcast_to(q, self.U.shape) for q in (X, Y, Z)], -1).ravel().astype(np.float32)); self.o.data.update()

    def plana(self, onda=0.0, t=0.0):
        self.forma(lambda U, V: ((0.5 - U) * self.w, onda * np.sin(5.0 * U + 3 * t) * (0.6 + 0.4 * V), (V - 0.5) * self.h))


def rodillo(at, L=0.70, r=0.062, parent=None):
    g = empty("rodillo", parent, at); cyl(r * 0.45, L + 0.16, (0, 0, 0), steel(), g, "x", 24)
    for x in (-0.30, 0.0, 0.30):
        cyl(r, L * 0.18, (x * L / 0.70, 0, 0), mat("#23262e", 0.8), g, "x", 36, 0.006); [box((L * 0.181, 0.010, 0.012), (x * L / 0.70, r * math.cos(a), r * math.sin(a)), mat("#e8893a", 0.6), g, rot=(a, 0, 0), bevel=0) for a in (0, TAU / 3, 2 * TAU / 3)]
    return g


class Maquina:
    """validador inventado, abierto al frente: ranura arriba, dos pares de rodillos, lampara ultravioleta e infrarroja, pantalla. El billete baja con el lado largo vertical."""

    def __init__(self, parent=None, at=(0, 0, 0), c="#38567f"):
        g = self.g = empty("maquina", parent, at); m, d, na = mat(c, 0.4, 0.2, coat=0.5), mat("#1a2030", 0.6), mat("naranja", 0.4, 0.1, coat=0.5); self.top = 0.36
        box((1.50, 0.10, 1.90), (0, -0.37, -0.62), m, g, bevel=0.03); [box((0.36, 0.84, 1.50), (x, 0.0, -0.42), m, g, bevel=0.03) for x in (-0.59, 0.59)]; box((1.60, 0.90, 0.64), (0, 0, -1.28), m, g, bevel=0.05); [box((1.60, 0.36, 0.16), (0, y, 0.28), m, g, bevel=0.03) for y in (0.27, -0.27)]; [box((0.62, 0.07, 0.10), (0, y, 0.385), na, g, bevel=0.02) for y in (0.115, -0.115)]; [box((0.07, 0.30, 0.10), (x, 0, 0.385), na, g, bevel=0.02) for x in (-0.335, 0.335)]
        box((0.86, 0.02, 1.20), (0, -0.33, -0.36), d, g, bevel=0); self.R = [(rodillo((0, y, z), 0.70, 0.062, g), 1 if y > 0 else -1) for z in (0.08, -0.84) for y in (0.075, -0.075)]
        self.uv = mat("#8a4dff", 0.3, emit=5.0); self.ir = mat("#ff2b2b", 0.3, emit=4.0)
        for z, q in ((-0.20, self.uv), (-0.52, self.ir)):
            cyl(0.020, 0.80, (0, 0.17, z), q, g, "x", 20); [box((0.05, 0.10, 0.09), (x, 0.17, z), steel(), g, bevel=0.01) for x in (-0.41, 0.41)]
        box((0.86, 0.03, 0.30), (0, 0.450, -1.27), mat("#0c1220", 0.3, coat=0.8), g, bevel=0.02); self.txt = {}
        for k, s, cc in (("lee", "LEYENDO", "#7fd0ff"), ("mal", "FALSO", "#ff5b52"), ("no", "RECHAZADO", "#ff5b52"), ("hola", "BILLETE AQUÍ", "#ffd36b")):
            self.txt[k] = text3d(s, {"mal": 0.19, "lee": 0.14}.get(k, 0.105), mat(cc, 0.4, emit=2.2), g, (0, 0.472, -1.27), 0.006)
        self.led = [(ball(0.030, (x, 0.44, -0.98 + 0.0), mat(c_, 0.3, emit=3.5), g, low=True, n=3), i) for i, (x, c_) in enumerate(((-0.56, "rojo"), (-0.64, "rojo"), (0.56, "rojo"), (0.64, "rojo")))]; [cyl(0.030, 0.02, (x, 0.43, z), steel(), g, "y", 20) for x in (-0.70, 0.70) for z in (0.20, -1.50)]

    def pose(self, t, s, pantalla="lee", alarma=0.0):
        """s = lo que ha bajado el billete (m): los rodillos giran justo eso."""
        for e, k in self.R:
            e.rotation_euler = (k * s / 0.062, 0, 0)
        for k, o in self.txt.items():
            hid(o, k != pantalla)
        on = alarma > 0 and math.sin(16 * t) > -0.2
        for o, i in self.led:
            hid(o, not on)


ZU, ZI = -0.20, -0.52   # lamparas
LB = 0.94               # largo del billete en la maquina


def toma(S, off, T):   # el billete entra, la luz ultravioleta lo delata y la maquina avisa
    stage(S, "vino", 2.2); S.floor_ob.location.z = -1.64; M_ = Maquina(); B = Hoja(LB, "500", "uvfalso", None, 1.35); S.light((0.3, 2.6, 0.9), (0, 0, -0.3), 45, 1.0); ro = S.light((0.0, 1.6, -0.2), (0, 0, -0.4), 0.0, 0.8, (1.0, 0.12, 0.10))

    def zlead(g):   # borde que va por delante
        if g < -1.75:      # lo regresa: sale por arriba
            return lerp(-0.55, 0.30, smooth((g + 3.3) / 1.05))
        if g < -0.55:
            return 0.30 + 0.035 * math.sin(math.pi * (g + 1.75) / 1.2)
        if g < 2.25:       # entra parejo
            return 0.30 - 1.10 * smooth((g + 0.55) / 2.8) ** 1.0
        return -0.80 + 0.012 * math.sin(20 * (g - 2.25)) * math.exp(-4 * (g - 2.25))

    @S.on
    def f(t):
        g = t + off; z = zlead(g); fu = 0.05 * smooth((z + LB - 0.36) / 0.9); B.forma(lambda U, V: ((V - 0.5) * B.h, 0.0 + fu * np.clip((z + U * LB - 0.40) / 0.8, 0, 1) ** 1.5 * (2.2 + 0.8 * math.sin(2.6 * g)) , z + U * LB))
        ya = -1 if g < -1.75 else 1; ma = min(1.0, max(0.0, (ZU - z) / LB)); B.barre(ma if g < -1.75 or g > -0.6 else 0.0); al = 1.0 if g > 1.62 or g < -1.9 else 0.0; M_.pose(g, 0.30 - z, "mal" if g > 1.62 else ("no" if g < -1.6 else ("hola" if g < -0.55 else "lee")), al); pu = 0.75 + 0.25 * math.sin(16 * g); ro.data.energy = 60 * pu * al * (smooth((g - 1.62) / 0.15) if g > 0 else 1 - smooth((g + 2.2) / 0.3))
        M_.uv.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0 + 2.0 * math.sin(11 * g); M_.ir.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0 + 1.5 * math.sin(9 * g + 1)
    az = lambda g: 13 - 15 * g / T0
    S.camera((0, 0, 0.20), 5.9, (az(off), az(off + T)), (7, 7), lens=50); X = lambda t: (0.0, 0.2, ZU); S.tag("LUZ INVISIBLE", lambda t: (0.42, 0.24, ZU), 1.95 - off, t1=3.10 - off, side=0, big=True, color="morado", dy=-0.02); S.tag("2 SEGUNDOS", lambda t: (0.42, 0.24, ZU), 3.22 - off, side=0, big=True, dy=-0.02)


def e0(S, T, P, w):
    toma(S, 0.0, T)


def e1(S, T, P, w):   # de lado: el rodillo de arriba sube lo que mide el papel y una palanca lo marca
    stage(S, "petroleo", 1.9); S.floor_ob.location.z = -1.35; R = 0.42; D = 0.62; z0 = -0.42; go, me = mat("#23262e", 0.8), steel(); RU = []
    for s in (1, -1):
        e = empty("rod", None, (0, 0, z0 + s * R)); lathe([(0.16, D / 2), (R - 0.02, D / 2), (R, D / 2 - 0.02), (R, -D / 2 + 0.02), (R - 0.02, -D / 2), (0.16, -D / 2)], go, e, 72); cyl(0.17, D * 0.96, (0, 0, 0), mat("naranja", 0.4, 0.2, coat=0.4), e, "y", 48, 0.01); cyl(0.055, D + 0.24, (0, 0, 0), me, e, "y", 32, 0.008); [cyl(0.028, 0.03, (0.105 * math.cos(q), D * 0.48, 0.105 * math.sin(q)), me, e, "y", 16) for q in (0, TAU / 3, 2 * TAU / 3)]; [box((0.10, D * 1.004, 0.018), ((R - 0.055) * math.cos(q), 0, (R - 0.055) * math.sin(q)), mat("#59616e", 0.7), e, rot=(0, -q, 0), bevel=0) for q in [TAU * k / 8 for k in range(8)]]; RU.append(e)
    B = Hoja(1.9, "500", None, None, 0.0, nu=90, nv=10); bo = 0.030; bl = box((1.9, D * 1.10, bo), (0, 0, 0), mat("#eef3f7", 0.7), None, bevel=0.002); PI = (0.55, 0.36, z0 + 1.02); pa = empty("palanca", None, PI); box((1.10, 0.05, 0.055), (-0.10, 0, 0), mat("amarillo", 0.4, 0.2), pa, bevel=0.012); cyl(0.05, 0.12, (0, 0, 0), me, pa, "y", 24, 0.006); box((0.045, 0.05, 0.66), (-0.62, 0, 0.0), mat("amarillo", 0.4, 0.2), pa, bevel=0.01)
    hid(bl, True); es = empty("escala", None, (-0.62, 0.30, z0 + 1.02)); t1 = w("miden") - 0.1; DI = plate([circle(0.42, 60)], 0.03, mat("crema", 0.6), None, 0.006, at=(0.0, 0.20, 0.74)); lathe([(0.41, -0.03), (0.45, -0.03), (0.45, 0.04), (0.41, 0.04)], mat("laton", 0.3, 0.7), None, 60, at=(0.0, 0.20, 0.74)); [box((0.018, 0.012, 0.075 if k % 5 == 0 else 0.045), (0.35 * math.cos(q), 0.222, 0.74 + 0.35 * math.sin(q)), mat("negro", 0.5), None, rot=(0, math.pi / 2 - q, 0), bevel=0) for k in range(21) for q in [math.radians(210 - 12 * k)]]; ag = empty("aguja", None, (0.0, 0.235, 0.74)); box((0.026, 0.014, 0.34), (0, 0, 0.13), mat("rojo", 0.4, emit=0.5), ag, bevel=0.004); cyl(0.035, 0.03, (0, 0.0, 0), mat("negro", 0.4), ag, "y", 24)
    hid(pa, True); bi = tube([(0, 0.34, z0 + R), (0, 0.34, z0 + R + 0.40)], 0.020, mat("amarillo", 0.4, 0.2), None, smooth_path=False); bo_ = box((0.12, 0.10, 0.12), (0, 0.34, 0), mat("amarillo", 0.4, 0.2), None, bevel=0.02)

    @S.on
    def f(t):   # avanza v m/s; el borde llega al centro en t1 - 0.15
        v = 0.78; xl = 0.0 - v * (t - (t1 - 0.15)); en = xl < 0.0; dz = 0.050 * smooth((t - (t1 - 0.17)) / 0.06)   # xl: borde de adelante (hacia la derecha de la pantalla: x negativa)
        G = 1.55 * 0.001
        B.forma(lambda U, V: (xl + (1 - U) * B.w, (0.5 - V) * D * 1.12, z0 + dz * 0.5 + 0.004 + 0.05 * np.clip(np.abs(xl + (1 - U) * B.w) - 0.35, 0, 2) ** 1.4 * np.sin(3.0 * (xl + (1 - U) * B.w) + 2 * t)))
        th = v * t / R; RU[0].rotation_euler = (0, -th, 0); RU[1].rotation_euler = (0, th, 0); RU[0].location.z = z0 + R + dz; bi.location.z = dz; bo_.location = (0, 0.34, z0 + R + dz); q = dz / 0.050; ag.rotation_euler = (0, math.radians(120 - 150 * q + (5 * math.sin(26 * t) * math.exp(-4 * max(0, t - t1)) if q > 0 else 0)), 0)
    S.camera((0, 0, 0.22), 5.4, (12, -6), (15, 15), lens=50); S.tag("MIDEN EL GROSOR", lambda t: (0.0, 0.34, z0 - 0.55), 0.12, side=0, big=True, dy=0.155)


def e2(S, T, P, w):   # luz ultravioleta: papel comun brilla, el billete no
    stage(S, "#1a1238", 2.0); S.floor_ob.location.z = -1.55; S.sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.35; A, B = Hoja(1.62, "500", "uvfalso", None, 1.5), Hoja(1.62, "500", "uv", None, 1.15); LA = []; ta, tb = w("comun") - 0.45, w("billete") - 0.55
    for z in (0.44, -0.62):
        g = empty("lampara", None, (0, 0.20, z)); cyl(0.030, 0.92, (0, 0, 0), mat("#8a4dff", 0.3, emit=7.0), g, "z", 24); [cyl(0.055, 0.10, (0, 0, s * 0.50), steel(), g, "z", 24, 0.008) for s in (-1, 1)]; lz = S.light((0, 0.55, z), (0, 0, z), 14, 0.5, (0.45, 0.25, 1.0)); LA.append((g, lz))

    @S.on
    def f(t):
        for i, (H, z, t0) in enumerate(((A, 0.44, ta), (B, -0.62, tb))):
            H.plana(0.020, t + i); H.o.location = (0, 0, z); H.o.rotation_euler = (0, 0.03 * math.sin(1.6 * t + 2 * i), 0); k = cl((t - t0) / 0.75); H.barre(k); g, lz = LA[i]; x = lerp(0.98, -0.98, k) if t > t0 else 0.98 + 0.02 * math.sin(6 * t); g.location.x = x; lz.location.x = x
        A.em.inputs[4].default_value = 1.5 + 0.35 * math.sin(9 * t) * smooth((t - ta - 0.7) / 0.2)
    S.camera((0, 0, -0.08), 5.4, (9, -8), (4, 4), lens=50); S.tag("PAPEL COMÚN: BRILLA", lambda t: (0.0, 0.1, 0.10), ta + 0.35, side=0, big=True, color="azul", dy=0.105); S.tag("BILLETE: NO BRILLA", lambda t: (0.0, 0.1, -0.96), tb + 0.35, side=0, big=True, color="verde", dy=0.115)


def e3(S, T, P, w):   # luz infrarroja: del billete de euro solo queda el numero
    stage(S, "#2b1420", 2.0); S.floor_ob.location.z = -1.60; B = Hoja(1.90, "100", "ir", None, 0.55, eur=True, ea=0.12); g = empty("barra", None, (0, 0.16, -0.05)); cyl(0.032, 1.20, (0, 0, 0), mat("#ff2b2b", 0.3, emit=6.0), g, "z", 24); [box((0.13, 0.12, 0.13), (0, 0, s * 0.63), steel(), g, bevel=0.015) for s in (-1, 1)]; [cyl(0.018, 2.5, (0, 0.0, z), steel(), None, "x", 20).location.__setitem__(1, 0.16) for z in (-0.05 + 0.63, -0.05 - 0.63)]; lz = S.light((0, 0.7, -0.05), (0, 0, -0.05), 22, 0.6, (1.0, 0.15, 0.12)); a, b = w("casi") - 0.1, w("desaparece") + 0.15

    @S.on
    def f(t):
        B.plana(0.018, t); B.o.location = (0, 0, -0.05); k = smooth((t - a) / (b - a)); k = 0.6 * k + 0.4 * cl((t - a) / (b - a)); x = lerp(1.02, -1.02, k); g.location.x = x + (0.015 * math.sin(7 * t) if t < a else 0); lz.location.x = x; B.barre(k)
    S.camera((0, 0, -0.10), 5.7, (-9, 8), (4, 4), lens=50); X = lambda t: (0, 0.2, -0.68); S.tag("LUZ NORMAL", X, 0.08, t1=a, side=0, big=True, dy=0.150); S.tag("LUZ INFRARROJA", X, a + 0.08, t1=w("desaparece") - 0.02, side=0, big=True, color="rojo", dy=0.150); S.tag("SOLO SE LEE EL 100", X, w("desaparece") + 0.05, side=0, big=True, color="verde", dy=0.150)


def e4(S, T, P, w):   # la cabeza magnetica lee la tinta como una grabadora lee la cinta
    stage(S, "tierra", 2.0); S.floor_ob.location.z = -1.55; K = empty("grabadora", None, (0, 0, -0.62)); box((1.86, 0.26, 1.06), (0, -0.16, 0), mat("#39414f", 0.5, 0.2, coat=0.3), K, bevel=0.05); box((1.62, 0.04, 0.74), (0, -0.03, 0.04), mat("crema", 0.6), K, bevel=0.03); box((1.16, 0.03, 0.40), (0, 0.0, 0.02), mat("#1c212c", 0.5), K, bevel=0.04); [box((0.18, 0.10, 0.08), (x, 0.0, -0.44), mat(c, 0.5), K, bevel=0.012) for x, c in ((-0.60, "rojo"), (-0.36, "blanco"), (-0.12, "blanco"), (0.12, "blanco"), (0.36, "blanco"))]; RE = []
    for x in (0.38, -0.38):
        e = empty("carrete", K, (x, 0.03, 0.02)); lathe([(0.075, 0.03), (0.125, 0.03), (0.125, -0.02), (0.075, -0.02)], mat("#f3f1ea", 0.5), e, 40); [box((0.035, 0.05, 0.04), (0.066 * math.cos(q), 0.005, 0.066 * math.sin(q)), mat("#f3f1ea", 0.5), e, rot=(0, -q, 0), bevel=0.004) for q in [TAU * k / 6 for k in range(6)]]; lathe([(0.128, 0.0), (0.18 if x > 0 else 0.155, 0.0), (0.18 if x > 0 else 0.155, -0.02), (0.128, -0.02)], mat("#6b4a30", 0.6), e, 48); RE.append(e)
    B = Hoja(1.60, "500", None, None, 0.0, ea=0.06); H = empty("cabeza", None, (0, 0.16, 0.0)); box((0.34, 0.20, 0.24), (0, 0.02, -0.02), steel(), H, bevel=0.03); box((0.012, 0.21, 0.20), (0, 0.025, -0.02), mat("negro", 0.4), H, bevel=0); box((0.50, 0.12, 0.08), (0, 0.0, -0.17), mat("#8a5a2b", 0.4, 0.5), H, bevel=0.01); im = np.asarray(Image.open("/tmp/bil_500_vis_0.png").convert("L"), np.float32) / 255; tin = 1 - im[300:420].mean(0); tin = (tin - tin.min()) / (tin.max() - tin.min()); nb = 33; ba = [box((0.036, 0.05, 1.0), (0.80 - 0.05 * i, 0.02, 0), mat("naranja", 0.4, emit=1.2) if i != nb // 2 else mat("amarillo", 0.4, emit=2.5), None, bevel=0) for i in range(nb)]; Pp = burbujas(26, mat("#22262f", 0.4, 0.6), None, 4, 0.014); ZB = 0.20

    @S.on
    def f(t):   # el billete pasa hacia la derecha; las barras son la tinta que ya paso por la cabeza
        v = 0.62; x0 = 0.62 - v * t; B.o.location = (x0, 0.02, ZB); B.plana(0.012, t); H.location = (0, 0.16, ZB - 0.18 + 0.006 * math.sin(40 * t)); [setattr(e, "rotation_euler", (0, 3.4 * t * (1.0 if i else 1.15), 0)) for i, e in enumerate(RE)]
        for i, o in enumerate(ba):
            tt = t - max(0.0, (nb // 2 - i) * -1) * 0.055; u = 0.5 + (x0 + v * (t - tt)) / B.w; q = float(tin[int(cl(u, 0, 0.999) * TW)]) if 0 < u < 1 else 0.0; h = 0.03 + 0.30 * q * (1 if i >= nb // 2 else 0.0); o.scale = (1, 1, h); o.location.z = 0.80; o.hide_render = i < nb // 2 and False
        for i, (o, uu, a, s, b) in enumerate(Pp):
            c = (1.7 * t + uu) % 1; o.location = (0.20 * a * (1 - c), 0.05 + 0.03 * b, ZB - 0.05 + 0.24 * abs(b) * (1 - c)); grow(o, s * math.sin(math.pi * c))
    S.camera((0, 0, -0.08), 5.5, (-8, 8), (6, 6), lens=50); X = lambda t: (0, 0.2, -1.12); S.tag("TINTA MAGNÉTICA", X, w("tinta") - 0.25, side=0, big=True, dy=0.125)


def palomita(parent, s, m):
    g = empty("ok", parent); g.scale = (s,) * 3; tube([(0.24, 0, 0.02), (0.06, 0, -0.17), (-0.28, 0, 0.26)], 0.055, m, g, smooth_path=False); [ball(0.055, q, m, g, low=True, n=3) for q in ((0.24, 0, 0.02), (0.06, 0, -0.17), (-0.28, 0, 0.26))]; return g


def e5(S, T, P, w):   # el billete baja frente a los patrones guardados hasta que coincide con el suyo
    stage(S, "azul", 2.0); S.floor_ob.location.z = -1.75; ma = empty("archivo", None, (0, -0.10, 0)); box((1.62, 0.10, 2.36), (0, -0.16, -0.38), mat("#2a3242", 0.5, 0.2), ma, bevel=0.03); ns = ["20", "50", "100", "200", "500"]; zs = [0.60 - 0.49 * i for i in range(5)]; ho = []
    for n, z in zip(ns, zs):
        box((1.34, 0.03, 0.44), (0, -0.09, z), mat("#4b5a75", 0.5, 0.2), ma, bevel=0.012); h = Hoja(0.90, n, None, ma, 0.0, nu=8, nv=4, ea=0.10); h.o.location = (0, -0.062, z); ho.append(h); [box((0.05, 0.05, 0.05), (x, -0.06, z), mat("#7fd0ff", 0.3, emit=1.4), ma, bevel=0.01) for x in (-0.59, 0.59)]
    B = Hoja(0.90, "500", None, None, 0.0, ea=0.15); t2 = w("cada") + 0.05; mv = mat("verde", 0.4, emit=1.2); mc = [box((1.06, 0.03, 0.035), (0, 0, s * 0.235), mv, None, bevel=0.008) for s in (-1, 1)] + [box((0.035, 0.03, 0.50), (s * 0.53, 0, 0), mv, None, bevel=0.008) for s in (-1, 1)]; mg = empty("marco"); [setattr(o, "parent", mg) for o in mc]; ok = palomita(None, 0.55, mv)

    @S.on
    def f(t):
        k = cl((t - 0.05) / (t2 - 0.05)) * 4; i = min(3, int(k)); q = smooth((k - i) / 0.55) if k < 4 else 1; z = lerp(zs[i], zs[i + 1], q); u = max(0, t - t2); B.o.location = (0.10 * (1 - smooth(u / 0.2)) * (1 if t < t2 else 1), 0.26 - 0.10 * smooth(u / 0.2), z); B.o.rotation_euler = (0, 0.05 * math.sin(5 * t) * (1 - smooth(u / 0.2)), 0); B.plana(0.010, t); p = pop(t, t2 + 0.08, 0.3); mg.location = (0, 0.18, zs[4]); grow(mg, p); hid(mg, p <= 0.001); ok.location = (-0.46, 0.34, zs[4] + 0.16); grow(ok, 0.62 * p); hid(ok, p <= 0.001)
    S.camera((0, 0, -0.30), 5.8, (9, -8), (4, 4), lens=50); S.tag("PATRONES GUARDADOS", lambda t: (0, 0.1, -1.66), 0.10, side=0, big=True, dy=0.128)


def e6(S, T, P, w):   # algo no cuadra: lo escupe
    stage(S, "grafito", 2.2); S.floor_ob.location.z = -1.64; M_ = Maquina(c="#7a3344"); B = Hoja(LB, "500", "uvfalso", None, 0.6); ro = S.light((0.0, 1.8, 0.2), (0, 0, -0.4), 60, 0.8, (1.0, 0.12, 0.10)); t1 = w("escupen") - 0.22; Ch = burbujas(26, mat("#ffb545", 0.4, emit=3.0), None, 3, 0.014); S.light((0.3, 2.6, 0.9), (0, 0, -0.3), 45, 1.0)

    @S.on
    def f(t):   # tiembla adentro; luego sale volando con tiro parabolico
        u = max(0.0, t - t1); z = -0.72 + 0.03 * math.sin(30 * t) * (1 - smooth((t - t1) / 0.05)); sal = u / 0.16
        if sal < 1:
            z += 1.12 * sal; B.o.location, B.o.rotation_euler = (0, 0, 0), (0, 0, 0); B.forma(lambda U, V: ((V - 0.5) * B.h, 0, z + U * LB))
        else:
            q = u - 0.16; B.forma(lambda U, V: ((V - 0.5) * B.h, 0.10 * np.sin(4 * U + 9 * q), (U - 0.5) * LB)); B.o.location = (0.22 * q, 1.25 * q, 0.91 + 0.70 * q - 1.55 * q * q); B.o.rotation_euler = (-1.9 * q, 1.0 * q, 0.5 * q)
        B.barre(1.0 if t < t1 + 0.05 else 1.0 - smooth((u - 0.05) / 0.2)); M_.pose(t, 0.3 - z if sal < 1 else -1.1, "no", 1.0); ro.data.energy = 45 + 35 * math.sin(16 * t); M_.g.location = (0.006 * math.sin(44 * t) * (1 - smooth(u / 0.3)), 0, 0.02 * math.exp(-6 * u) * math.sin(20 * u) * (u > 0))
        for i, (o, uu, a, s, b) in enumerate(Ch):
            c = u / (0.35 + 0.3 * uu); o.hide_render = not 0 < c < 1; n = math.pi * (i + 0.5) / 26; o.location = (0.55 * c * math.cos(n), 0.1 + 0.2 * a * c, 0.42 + 0.45 * c * math.sin(n) - 0.2 * c * c); grow(o, s * (1 - c))
    S.camera((0, 0, 0.20), 5.9, (-9, 6), (8, 8), lens=50); S.tag("NO CUADRA", lambda t: (0, 0.3, -0.62), 0.10, side=0, big=True, color="rojo", dy=0.085)


def e7(S, T, P, w):   # 292 fajos: cada uno son mil billetes falsos (291,650)
    stage(S, "vino", 2.1); S.floor_ob.location.z = -1.42; G = empty("monton", None, (0, -0.05, -1.42)); G.rotation_euler = (0, 0, 0.35); lx, ly, lz = 0.30, 0.135, 0.062; me = {}; cs = ["#b9cfe2", "#a9c3da", "#c6d8e8"]
    for i, c in enumerate(cs):
        o = box((lx * 0.965, ly * 0.95, lz * 0.95), (0, 0, 0), mat(c, 0.8), None, bevel=0.004); me[i] = o.data; md = o; hid(o, True)
    ba = box((lx * 0.20, ly * 0.965, lz * 0.985), (0, 0, 0), mat("rojo", 0.6), None, bevel=0.0); hid(ba, True); N = 292; F_ = []; r = random.Random(2); nx, ny = 5, 6; k = 0; la = 0
    while k < N:
        for j in range(ny):
            for i in range(nx):
                if k < N:
                    e = empty("fajo", G, ((i - (nx - 1) / 2) * lx + r.uniform(-0.006, 0.006), (j - (ny - 1) / 2) * ly + r.uniform(-0.004, 0.004), lz * (la + 0.5)), (0, 0, r.uniform(-0.03, 0.03))); a = link(bpy.data.objects.new("f", me[r.randrange(3)]), e); b = link(bpy.data.objects.new("b", ba.data), e); F_.append((e, a, b, k, e.location.z)); k += 1
        la += 1
    F_[-1][0].scale = (1, 1, 0.65); t0, t1 = 0.0, w("mil") + 0.55; B = [(Hoja(0.62, "500", "uvfalso", None, 0.5), i) for i in range(5)]

    @S.on
    def f(t):
        q = cl((t + 0.55) / (t1 + 0.55)); n = N * (0.35 * q + 0.65 * q * q)
        for e, a, b, k, z in F_:
            c = (n - k) / 14.0; h = c <= 0; a.hide_render = b.hide_render = h
            if not h:
                p = smooth(min(1, c)); e.location.z = z + 0.30 * (1 - p); e.scale = (p, p, p * (0.65 if k == N - 1 else 1))
        for H, i in B:   # billetes que caen alrededor
            c = (0.42 * t + 0.21 * i) % 1; sd = 1 if i % 2 else -1; H.plana(0.05, 1.6 * t + i); H.o.location = (sd * (0.86 + 0.10 * math.sin(3 * t + i)), -0.55 + 0.1 * i, 0.72 - 2.0 * c); H.o.rotation_euler = (0.7 * math.sin(2.1 * t + i), 0.6 * math.sin(1.7 * t + 2 * i), 0.5 * i); grow(H.o, smooth(c / 0.12) * smooth((1 - c) / 0.08) * 0.9)
    num = lambda t: f"{int(round(291650 * cl((0.35 * (cl((t + 0.55) / (t1 + 0.55))) + 0.65 * cl((t + 0.55) / (t1 + 0.55)) ** 2)))):,}"
    S.camera((0, 0, -0.42), 5.6, (10, -9), (13, 13), lens=50); S.tag(num, lambda t: (0, 0.5, -1.25), 0.0, side=0, big=True, color="rojo", dy=0.165); S.tag("1 FAJO = 1,000", lambda t: (0.45, 0.45, -0.95), w("mexico") - 0.2, t1=99, side=0, color="crema", dy=-0.02)


def e8(S, T, P, w):   # pilas a escala: 148,641 de 500; 73,869 de 100; 56,149 de 200
    stage(S, "verde", 2.0); z0 = -1.30; S.floor_ob.location.z = z0; V = [("500", 148641, 0.0), ("100", 73869, 0.70), ("200", 56149, -0.70)]; Q = []; t1 = w("500") - 0.25
    for n, v, x in V:
        h = 1.32 * v / 148641; nh = int(round(v / 5000)); g = empty("pila", None, (x, 0, z0)); c = COL[n]; L = [box((0.56, 0.34, h / nh * 0.90), (0.006 * math.sin(7 * i), 0.004 * math.cos(5 * i), h / nh * (i + 0.5)), mat(c[1] if n == "500" else _hx(_mix(c[0], c[1], 0.55)), 0.7), g, bevel=0.004) for i in range(nh)]; [box((0.12, 0.345, h / nh * 0.93), (0.006 * math.sin(7 * i), 0.004 * math.cos(5 * i), h / nh * (i + 0.5)), mat("#f3f1ea", 0.7), g, bevel=0) for i in range(nh)]; H = Hoja(0.66 if n != "500" else 0.92, n, None, None, 0.0, ea=0.10); Q.append((g, h, H, x, n))

    @S.on
    def f(t):
        for i, (g, h, H, x, n) in enumerate(Q):
            k = 0.45 + 0.55 * smooth((t + 0.1) / 0.75); g.scale = (1, 1, k); b = 1 + (0.10 * math.sin(9 * (t - t1)) * math.exp(-3 * (t - t1)) if n == "500" and t > t1 else 0); p = 1.0 + (0.18 * smooth((t - t1) / 0.25) if n == "500" else 0); H.plana(0.014, t + i); H.o.location = (x, 0.05, z0 + h * k + 0.5 * H.h * p + 0.05 + 0.02 * math.sin(3 * t + i)); H.o.scale = (p * b,) * 3; H.o.rotation_euler = (0, 0.03 * math.sin(2.4 * t + i), 0)
    S.camera((0, 0, -0.20), 5.7, (-8, 8), (6, 6), lens=50); S.tag("148 MIL", lambda t: (0, 0.2, z0 + 0.36), 0.15, side=0, big=True, dy=0.155); S.tag("73 MIL", lambda t: (0.70, 0.2, z0 + 0.20), 0.15, side=0, dy=0.185, color="crema"); S.tag("56 MIL", lambda t: (-0.70, 0.2, z0 + 0.20), 0.15, side=0, dy=0.185, color="crema")


def _hx(c):
    return "#%02x%02x%02x" % tuple(c)


def arruga(seed, U, V, W_, H_):
    g = np.random.default_rng(seed); y = np.zeros_like(U)
    for k in range(9):       # pliegues rectos en varias direcciones
        a = g.uniform(0, math.pi); d = (U - g.uniform(0.1, 0.9)) * W_ * math.cos(a) + (V - g.uniform(0.1, 0.9)) * H_ * math.sin(a); y += g.uniform(0.35, 1.0) * np.abs(((d / 0.17 + g.uniform()) % 1.0) * 2 - 1) * (1 if k % 2 else -1)
    return y / 3.2


def e9(S, T, P, w):   # un billete bueno, hecho bolita y estirado: no pasa
    stage(S, "petroleo", 2.2); S.floor_ob.location.z = -1.64; M_ = Maquina(c="#3f6b52"); B = Hoja(LB, "500", None, None, 0.0, ea=0.05, nu=96, nv=44); ar = arruga(5, B.U, B.V, LB, B.h); S.light((-1.6, 2.0, 1.4), (0, 0, 0.6), 60, 0.4); S.light((0.3, 2.6, 0.9), (0, 0, -0.3), 40, 1.0); t1 = w("arrugados") - 0.10; ro = S.light((0.0, 1.8, 0.2), (0, 0, -0.4), 0, 0.8, (1.0, 0.12, 0.10))

    @S.on
    def f(t):   # baja, topa y lo regresan, dos veces
        P_ = 1.45; c = (t + 0.25) % P_; z = 0.36 + (0.20 - 0.62 * smooth(c / 0.62) if c < 0.72 else -0.42 + 0.62 * smooth((c - 0.72) / 0.30) - 0.0); no = 0.72 < c < 1.35
        fu = lambda Z: np.clip((Z - 0.40) / 0.12, 0, 1); B.forma(lambda U, V: ((V - 0.5) * B.h * (0.94 + 0.03 * np.sin(17 * U)), (ar * 0.085 + 0.02 * np.sin(6 * U + 3 * t)) * (0.10 + 0.90 * fu(z + U * LB)), z + U * LB * 0.94)); M_.pose(t, -z, "no" if no else "lee", 1.0 if no else 0.0); ro.data.energy = 50 if no and math.sin(16 * t) > -0.2 else 0
    S.camera((0, 0, 0.20), 5.9, (10, -8), (8, 8), lens=50); S.tag("BILLETE BUENO", lambda t: (0.18, 0.12, 0.62), w("billetes") - 0.1, t1=t1 - 0.05, side=0, big=True, color="verde", dy=0.275); S.tag("PERO ARRUGADO", lambda t: (0.18, 0.12, 0.62), t1, side=0, big=True, color="rojo", dy=0.275)


def bucle(S, T, P, w):
    toma(S, -T, T)
