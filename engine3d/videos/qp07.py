"""qp07: romper un billete a la mitad (corto). En Mexico un pedazo solo vale si es mas de la mitad: con dos mitades exactas ninguna vale; pedazos de billetes distintos = alterado;
con cinta transparente el banco lo cambia, con cinta de color pierde su valor. Billetes INVENTADOS (dicen MUESTRA). La ultima escena es la toma del inicio en tiempo negativo."""
from qp01 import burbujas
from qp04 import parado
from qp06 import Hoja, palomita
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import numpy as np
import random

T0 = 110 / 24


def rasgo(c=0.5, a=0.016, seed=1):
    """linea de rotura alrededor de la fraccion c, con promedio exacto en c."""
    g = np.random.default_rng(seed); v = np.linspace(0, 1, 27); r = g.uniform(-1, 1, 27) * 0.55 + np.sin(5.0 * v + seed) * 0.8; r -= r.mean(); return lambda q: c + a * np.interp(q, v, r)


class Trozo(Hoja):
    """pedazo de billete entre las fracciones ua(v) y ub(v), con fibra blanca en la orilla rota. anc(z) = ancho de la fibra (para romperlo poco a poco)."""

    def __init__(self, w, num, ua, ub, parent=None, roto="b", nu=46, nv=26, **k):
        super().__init__(w, num, None, parent, 0.0, nu=nu, nv=nv, ea=k.pop("ea", 0.08), **k); self.S0 = self.U.copy(); self.li = np.zeros(len(self.o.data.loops), np.int32); self.o.data.loops.foreach_get("vertex_index", self.li); self.roto, self.anc = roto, None; self.vr = np.linspace(0, 1, nv + 1)
        self.r = mesh("fibra", [(0, 0, 0)] * (2 * (nv + 1)), [(i, i + 1, nv + 2 + i, nv + 1 + i) for i in range(nv)], mat("#fbfaf4", 0.9, emit=0.25), parent); self.corta(ua, ub)

    def corta(self, ua, ub):
        e = lambda q, v: q(v) if callable(q) else np.full_like(v, q); self.ua, self.ub = ua, ub; A, B = e(ua, self.V), e(ub, self.V); self.U = A + (B - A) * self.S0; uv = np.stack([self.U, self.V], -1)[self.li]; self.o.data.uv_layers[0].data.foreach_set("uv", uv.ravel().astype(np.float32)); self.ve = e(ub if self.roto == "b" else ua, self.vr)

    def forma(self, fn):
        super().forma(fn); d = 0.013 if self.roto == "b" else -0.013; an = np.ones_like(self.vr) if self.anc is None else self.anc(self.vr); U, V = np.concatenate([self.ve - 0.1 * d, self.ve + d * an]), np.tile(self.vr, 2); X, Y, Z = fn(U, V); P = np.stack([np.broadcast_to(q, U.shape) for q in (X, Y, Z)], -1); P[:, 1] += 0.0025; self.r.data.vertices.foreach_set("co", P.ravel().astype(np.float32)); self.r.data.update()

    def pon(self, x, y, z, a=0.0, onda=0.012, t=0.0, s=1.0, uc=None):
        """plano, con el centro del billete completo en (x, y, z); a = giro en pantalla alrededor de la fraccion uc."""
        uc = 0.5 if uc is None else uc; c, n = math.cos(a), math.sin(a)

        def f(U, V):
            p, q = (uc - U) * self.w * s, (V - 0.5) * self.h * s; return x + (0.5 - uc) * self.w * s + p * c - q * n, y + onda * np.sin(5 * U + 3 * t), z + p * n + q * c
        self.forma(f)

    def ver(self, v):
        self.o.hide_render = self.r.hide_render = not v


def cruz(parent=None, s=1.0, c="rojo", at=(0, 0, 0)):
    g = empty("cruz", parent, at); g.scale = (s,) * 3; [box((0.62, 0.075, 0.125), (0, 0, 0), mat(c, 0.35, emit=0.7, coat=0.5), g, rot=(0, k * math.pi / 4, 0), bevel=0.03) for k in (1, -1)]; return g


def pop2(o, t, t0, s=1.0, d=0.32):
    p = pop(t, t0, d); grow(o, s * p); hid(o, p <= 0.001)


def toma(S, off, T):   # jala el billete con las dos manos, se rasga de arriba a abajo y ninguna mitad vale
    stage(S, "vino", 2.3); K = 1.42; S.floor_ob.location.z = -1.15 * K; B = Cuerpo(None, (0, 0, 0), K, c="amarillo", pant="#2b3f66", largo=True); W_ = 1.34; cor = rasgo(0.5, 0.016, 3); A, C = Trozo(W_, "500", 0.0, cor, None, "b"), Trozo(W_, "500", cor, 1.0, None, "a"); hb = A.h; S.light((0.2, 2.8, 0.6), (0, 0, -0.3), 45, 1.1); X = [cruz(None) for _ in range(2)]; Fi = burbujas(22, mat("#fbfaf4", 0.9, emit=0.2), None, 6, 0.011); y0, z0 = 0.50, -0.20; tn = 2.55

    @S.on
    def f(t):
        g = t + off; kt = cl((g + 0.60) / 1.20); zt = z0 + hb * (0.5 - 1.06 * kt); sh = 0.34 * smooth((g + 0.60) / 1.2); sp = 0.17 * smooth((g - 0.52) / 0.35) + 0.018 * math.sin(14 * (g - 0.6)) * math.exp(-4 * max(0, g - 0.6)) * (g > 0.6); ten = 1 - smooth((g - 0.5) / 0.3); tr = 0.007 * math.sin(31 * g) * ten; ba = 0.10 * smooth((g - tn) / 0.5); zz = z0 - ba + 0.014 * math.sin(2.2 * g) * (1 - ten)

        def fn(s):
            def q(U, V):
                z = zz + (V - 0.5) * hb; ab = np.maximum(0, z + ba - zt) * sh; d = np.abs(U - 0.5) * W_; return (0.5 - U) * W_ + s * (ab + sp) + tr, y0 + 0.02 * np.sin(6 * U + 2 * g) + 0.5 * ab * np.exp(-d / 0.16) + 0.25 * sp * np.exp(-d / 0.2) * np.sin(2.0 * g + s), z + s * 0.0 + 0.03 * sp * d
            return q
        anc = (lambda v: np.clip((z0 + (v - 0.5) * hb - zt) / 0.06, 0, 1)) if kt < 1 else None; M = []
        for H, s, u, n in ((A, 1, 0.055, "i"), (C, -1, 0.945, "d")):
            H.anc = anc; H.forma(fn(s)); p = fn(s)(np.array([u]), np.array([0.42])); M.append((n, (float(p[0][0]) + s * 0.03, float(p[1][0]) - 0.055, float(p[2][0]))))
        B.g.location = (0.012 * math.sin(9 * g) * ten, 0, 0.010 * math.sin(2.5 * g)); B.g.rotation_euler = (0.04, 0, 0.03 * math.sin(4.5 * g) * ten); parado(B, g); [agarra(B, n, p) for n, p in M]
        tri = smooth((g - tn) / 0.35); ab = smooth((g + 0.5) / 0.3) * (1 - tri); B.J["cuello"].rotation_euler = (-0.16 - 0.06 * math.sin(2 * g), 0.0, 0.34 * math.sin(3.6 * (g - tn)) * tri + 0.06 * math.sin(3 * g)); B.ojos(1.0 + 0.22 * ab - 0.18 * tri); B.boca.scale = (lerp(1.35, 0.9, ab) + 0.2 * tri, 0.5, lerp(0.35, 1.15, ab) - 0.1 * tri)
        for i, o in enumerate(X):
            s = 1 if i == 0 else -1; o.location = (s * (0.25 * W_ + sp + 0.03), y0 + 0.16, zz); o.rotation_euler = (0, 0.05 * math.sin(3 * g + i), 0); pop2(o, g, tn + 0.14 * i, 0.72)
        for i, (o, uu, a, s, b) in enumerate(Fi):   # pelusa de papel que suelta la rotura
            c = (g + 0.6 - 1.1 * uu) / 0.9; o.hide_render = not 0 < c < 1; z1 = z0 + hb * (0.5 - uu); o.location = (0.30 * a * c, y0 + 0.05 + 0.25 * abs(b) * c, z1 + 0.20 * c - 0.75 * c * c); grow(o, s * (1 - c))
    az = lambda g: 9 - 13 * g / T0
    S.camera((0, 0, -0.07), 6.05, (az(off), az(off + T)), (5, 5), lens=50); L = lambda t: (0, y0, z0 - 0.5 * hb - 0.20); S.tag("JUSTO A LA MITAD", L, -0.9 - off, t1=tn - 0.05 - off, side=0, big=True, dy=0.135); S.tag("NINGUNA VALE", L, tn + 0.03 - off, side=0, big=True, color="rojo", dy=0.135)


def e0(S, T, P, w):
    toma(S, 0.0, T)


def e1(S, T, P, w):   # el pedazo crece sobre la plantilla: solo pasa cuando cruza la raya de la mitad
    stage(S, "petroleo", 2.0); S.floor_ob.location.z = -1.7; W_ = 1.92; H = W_ * 620 / 1400; z0 = -0.20; box((W_ + 0.22, 0.05, H + 0.22), (0, -0.10, z0), mat("#22384a", 0.5, 0.2), None, bevel=0.03); [box((0.008, 0.01, H), (W_ * (0.5 - k / 10), -0.07, z0), mat("#4d6e86", 0.6), None, bevel=0) for k in range(11)]; [box((W_, 0.01, 0.008), (0, -0.07, z0 + H * (k / 4 - 0.5)), mat("#4d6e86", 0.6), None, bevel=0) for k in range(5)]
    B = Trozo(W_, "500", 0.0, rasgo(0.4), None, "b"); tm = w("mas") + 0.05; mr, mv = mat("rojo", 0.4, emit=1.6), mat("verde", 0.4, emit=1.6); ra = [box((0.030, 0.05, H + 0.46), (0, 0.07, z0), m, None, bevel=0.008) for m in (mr, mv)]; tx = [text3d("50 %", 0.17, m, None, (0, 0.10, z0 + H / 2 + 0.34), 0.02) for m in (mr, mv)]; fo = [[box((0.10, 0.06, 0.10), (W_ / 2 + 0.05 - 0.10 - 0.0 * k, 0.0, z0 - H / 2 - 0.20), m, None, bevel=0.03)] for k, m in enumerate((mr, mv))]; [hid(o, True) for q in fo for o in q]; ok = palomita(None, 0.9, mv)

    @S.on
    def f(t):
        k = smooth((t - tm + 0.30) / 0.60); c = 0.30 + 0.17 * smooth(t / max(0.4, tm - 0.35)) + 0.20 * k + 0.006 * math.sin(3 * t); B.corta(0.0, rasgo(c, 0.014, 5)); B.pon(0, 0.0, z0, 0.0, 0.010, t); v = c > 0.5
        for q in (ra, tx):
            q[0].hide_render, q[1].hide_render = v, not v
        ok.location = (-0.62, 0.16, z0 - 0.02); pop2(ok, t, tm + 0.16, 1.0)
    S.camera((0, 0, -0.30), 5.7, (-9, 8), (5, 5), lens=50); L = lambda t: (0, 0.1, z0 - H / 2 - 0.30); S.tag("MENOS: NO VALE", L, 0.05, t1=tm - 0.06, side=0, big=True, color="rojo", dy=0.13); S.tag("MÁS DE LA MITAD: SÍ", L, tm + 0.02, side=0, big=True, color="verde", dy=0.13)


def banco(parent=None, at=(0, 0, 0), s=1.0):
    """fachada de banco inventado con ventanilla al centro (hueco oscuro en el origen)."""
    g = empty("banco", parent, at); g.scale = (s,) * 3; cr, os_, na = mat("#d8cfb8", 0.7), mat("#1a2230", 0.5), mat("laton", 0.3, 0.7); box((2.00, 0.50, 1.10), (0, -0.40, 0.05), mat("#b9ae94", 0.8), g, bevel=0.02)
    for i, (a, z) in enumerate(((2.16, -0.55), (2.30, -0.66), (2.44, -0.77))):
        box((a, 0.60 + 0.18 * i, 0.11), (0, -0.20 + 0.04 * i, z), cr, g, bevel=0.012)
    for x in (-0.86, -0.52, 0.52, 0.86):
        cyl(0.085, 0.94, (x, -0.02, 0.0), cr, g, "z", 28); [box((0.23, 0.23, 0.06), (x, -0.02, z), cr, g, bevel=0.01) for z in (-0.47, 0.49)]
    box((2.16, 0.56, 0.20), (0, -0.20, 0.62), cr, g, bevel=0.015); plate([[(-1.12, 0.72), (1.12, 0.72), (0, 1.12)]], 0.50, cr, g, 0.01, at=(0, -0.20, 0)); text3d("BANCO", 0.17, na, g, (0, 0.09, 0.615), 0.03); cyl(0.11, 0.05, (0, 0.07, 0.86), na, g, "y", 40, 0.01); text3d("$", 0.14, mat("#3a2c12", 0.5), g, (0, 0.10, 0.86), 0.01)
    box((0.66, 0.06, 0.70), (0, -0.14, -0.02), na, g, bevel=0.02); box((0.56, 0.06, 0.60), (0, -0.115, -0.02), os_, g, bevel=0); box((0.74, 0.22, 0.06), (0, -0.06, -0.38), na, g, bevel=0.015); return g


def e2(S, T, P, w):   # entra el pedazo grande por la ventanilla y sale el billete entero
    stage(S, "azul", 2.3); z0 = -0.15; S.floor_ob.location.z = z0 - 0.84; banco(None, (0, -0.45, z0), 0.95); A = Trozo(1.0, "500", 0.0, rasgo(0.64, 0.016, 5), None, "b"); B = Hoja(1.34, "500", None, None, 0.0, ea=0.10); t1 = max(0.5, w("pagan") - 0.05); ok = palomita(None, 0.8, mat("verde", 0.4, emit=1.2)); Br = burbujas(20, mat("#ffe08a", 0.3, emit=3.0), None, 3, 0.016)

    @S.on
    def f(t):
        k = smooth((t + 0.25) / (t1 + 0.10)); A.ver(k < 0.985); A.pon(lerp(0.75, 0.08, k), lerp(0.55, -0.56, k), lerp(-0.95, z0 - 0.02, k), 0.5 * (1 - k), 0.02, t, lerp(1.0, 0.46, k), 0.32); q = smooth((t - t1) / 0.55); B.o.hide_render = q <= 0.001; B.plana(0.018, t); B.o.scale = (lerp(0.30, 1, q),) * 3; B.o.location = (0, lerp(-0.56, 0.62, q), lerp(z0, -0.42, q)); B.o.rotation_euler = (0, 0.10 * math.sin(5 * (t - t1)) * math.exp(-1.5 * max(0, t - t1)), 0); ok.location = (-0.56, 0.78, -0.22); pop2(ok, t, t1 + 0.55, 1.0)
        for i, (o, uu, a, s, b) in enumerate(Br):
            c = (t - t1 - 0.3) / (0.5 + 0.4 * uu); o.hide_render = not 0 < c < 1; n = TAU * i / 20; o.location = (0.95 * c * math.cos(n), 0.66, -0.42 + 0.55 * c * math.sin(n)); grow(o, s * (1 - c))
    S.camera((0, 0, -0.30), 6.1, (10, -8), (6, 6), lens=50); S.tag("TE LO PAGAN COMPLETO", lambda t: (0, 0.6, -0.80), t1 + 0.10, side=0, big=True, color="verde", dy=0.145)


def e3(S, T, P, w):   # la rotura se mueve: cuando un pedazo pasa de 50, el otro baja de 50
    stage(S, "grafito", 2.1); S.floor_ob.location.z = -1.75; W_ = 1.72; z0 = 0.16; jj = rasgo(0.0, 0.015, 8); A, C = Trozo(W_, "200", 0.0, rasgo(0.5), None, "b"), Trozo(W_, "200", rasgo(0.5), 1.0, None, "a"); h2 = A.h; tn = w("nadie") - 0.1; pa = [Hoja(0.80, "200", None, None, 0.0, nu=24, nv=10, ea=0.10) for _ in range(2)]; X = [cruz(None) for _ in range(2)]; mv, mr = mat("verde", 0.4, emit=1.1), mat("rojo", 0.4, emit=1.1); ba = []
    for s in (1, -1):
        g = empty("base", None, (s * 0.50, 0.0, -0.98)); cyl(0.43, 0.07, (0, 0, -0.06), mat("#2d3648", 0.5, 0.3), g, "z", 48, 0.015); ba.append([cyl(0.44, 0.02, (0, 0, -0.015), m, g, "z", 48) for m in (mv, mr)])
    cc = lambda t: 0.5 + 0.17 * math.sin(2.35 * t) * (1 - smooth((t - tn + 0.95) / 1.0)) + 0.17 * smooth((t - tn + 0.95) / 1.0)

    @S.on
    def f(t):
        c = cc(t); q = lambda v: c + jj(v); A.corta(0.0, q); C.corta(q, 1.0); gp = 0.055; A.pon(gp, 0.0, z0, 0.03 * math.sin(2 * t), 0.012, t, uc=0.25); C.pon(-gp, 0.0, z0, -0.03 * math.sin(2 * t), 0.012, t + 1, uc=0.75)
        for i, s in enumerate((1, -1)):
            m = c if i == 0 else 1 - c; k = smooth((m - 0.5) / 0.035); pa[i].plana(0.012, t + i); pa[i].o.location = (s * 0.50, 0.05, -0.72 + 0.015 * math.sin(3 * t)); pa[i].o.hide_render = k <= 0.01; grow(pa[i].o, k); n = smooth((0.5 - m) / 0.035); X[i].location = (s * 0.50, 0.05, -0.72); grow(X[i], 0.62 * n); hid(X[i], n <= 0.01); ba[i][0].hide_render = m <= 0.5; ba[i][1].hide_render = m > 0.5
    S.camera((0, 0, -0.26), 5.8, (-9, 9), (7, 7), lens=50)
    for i, s in enumerate((1, -1)):
        S.tag(lambda t, i=i: f"{round(100 * (cc(t) if i == 0 else 1 - cc(t)))} %", lambda t, s=s: (s * 0.50, 0.1, z0 + 0.06), 0.0, side=0, big=True, color="amarillo", dy=0.078)
    S.tag("SOLO UNO COBRA", lambda t: (0, 0.3, -1.20), tn + 0.1, side=0, big=True, dy=0.135)


def sello(parent=None):
    """sello de goma: la cara que imprime mira a -Y."""
    g = empty("sello", parent); ma = mat("madera", 0.5, coat=0.4); box((0.86, 0.05, 0.34), (0, 0.025, 0), mat("#3a1014", 0.7), g, bevel=0.01); box((0.90, 0.12, 0.38), (0, 0.11, 0), ma, g, bevel=0.03); lathe([(0.0, 0.16), (0.10, 0.16), (0.055, 0.28), (0.075, 0.40), (0.13, 0.50), (0.11, 0.60), (0.0, 0.63)], ma, g, 36, closed=False); return g


def e4(S, T, P, w):   # medio billete de 500 + medio de 200: no casan y cae el sello
    stage(S, "vino", 2.1); S.floor_ob.location.z = -1.7; W_ = 1.84; z0 = -0.14; A, C = Trozo(W_, "500", 0.0, rasgo(0.5, 0.016, 2), None, "b"), Trozo(W_, "200", rasgo(0.5, 0.016, 9), 1.0, None, "a"); t1, t2 = w("distintos") - 0.35, w("alterado") - 0.05; ci = box((0.17, 0.012, A.h + 0.06), (0, 0.03, z0), mat("#cfe9ff", 0.1, alpha=0.35, coat=1.0), None, bevel=0); SE = sello(); mr = mat("rojo", 0.5, emit=0.5); im = empty("marca", None, (0, 0.055, z0), (0, -0.16, 0)); [box((1.30, 0.012, 0.035), (0, 0, s * 0.20), mr, im, bevel=0.003) for s in (-1, 1)]; [box((0.035, 0.012, 0.435), (s * 0.65, 0, 0), mr, im, bevel=0.003) for s in (-1, 1)]; text3d("NO VALE", 0.27, mr, im, (0, 0.0, 0), 0.012); SE.scale = (1.5, 1.2, 1.25)

    @S.on
    def f(t):
        k = smooth((t + 0.2) / (t1 + 0.2)); u = t - t2; sq = 0.03 * math.sin(38 * u) * math.exp(-9 * u) if u > 0 else 0; A.pon(lerp(0.30, 0.0, k), 0.02, z0 + lerp(0.26, 0.02, k) + sq, lerp(0.30, 0.0, k), 0.008, t, uc=0.25); C.pon(lerp(-0.30, 0.0, k), 0.0, z0 - lerp(0.26, 0.02, k) + sq, lerp(0.26, 0.0, k), 0.008, t, uc=0.75)
        q = smooth((t - t1 + 0.05) / 0.35); ci.scale = (1, 1, max(0.001, q)); ci.location = (0, 0.045, z0 + 0.5 * (A.h + 0.06) * (1 - q)); ci.hide_render = q <= 0.01; im.location.z = z0 + sq
        p = smooth((u + 0.42) / 0.42) * (1 - smooth((u - 0.12) / 0.45)); SE.location = (lerp(-0.85, 0, p), lerp(0.9, 0.065, p), lerp(-1.55, z0, p)); SE.rotation_euler = (lerp(0.5, 0, p), -0.16, lerp(0.5, 0, p)); hid(SE, u < -0.42 or u > 0.57); hid(im, u < 0.0)
    S.camera((0, 0, -0.26), 5.8, (9, -8), (5, 5), lens=50); L = lambda t: (0, 0.1, z0 - A.h / 2 - 0.25); S.tag("DOS BILLETES DISTINTOS", L, 0.08, t1=t2 - 0.05, side=0, big=True, dy=0.135); S.tag("ALTERADO", L, t2 + 0.04, side=0, big=True, color="rojo", dy=0.135)


def rollo(parent=None, m=None, r=0.17, a=0.16):
    g = empty("rollo", parent); e = empty("eje", g); R = (0, 0, math.pi / 2); lathe([(r * 0.62, a / 2), (r, a / 2), (r, -a / 2), (r * 0.62, -a / 2)], m, e, 48, rot=R); lathe([(r * 0.50, a * 0.53), (r * 0.63, a * 0.53), (r * 0.63, -a * 0.53), (r * 0.50, -a * 0.53)], mat("naranja", 0.5), e, 40, rot=R); [box((a * 1.07, 0.02, r * 0.10), (0, r * 0.565 * math.cos(q), r * 0.565 * math.sin(q)), mat("#8a3d08", 0.5), e, rot=(q, 0, 0), bevel=0) for q in (0, TAU / 3, 2 * TAU / 3)]; return g, e


def e5(S, T, P, w):   # se juntan las dos partes, la cinta transparente baja por la union y el banco da uno nuevo
    stage(S, "verde", 2.1); S.floor_ob.location.z = -1.7; W_ = 1.84; z0 = -0.14; co = rasgo(0.5, 0.016, 3); A, C = Trozo(W_, "500", 0.0, co, None, "b"), Trozo(W_, "500", co, 1.0, None, "a"); hh = A.h + 0.08; a1 = w("partes") + 0.05; c0, c1 = max(a1 + 0.05, w("unelas") - 0.05), w("transparente") + 0.35; t2 = w("banco") - 0.10; G, E_ = rollo(None, mat("#bfe3ff", 0.08, alpha=0.75, coat=1.0)); ci = box((0.20, 0.010, hh), (0, 0, 0), mat("#dff2ff", 0.05, alpha=0.32, coat=1.0), None, bevel=0); N_ = Hoja(W_, "500", None, None, 0.0, ea=0.12); ok = palomita(None, 1.1, mat("verde", 0.4, emit=1.3)); Br = burbujas(22, mat("#ffe08a", 0.3, emit=3.0), None, 3, 0.016)

    @S.on
    def f(t):
        k = smooth((t + 0.15) / (a1 + 0.15)); v = t - t2; sal = smooth(v / 0.40); dx = 2.6 * sal
        A.anc = C.anc = (lambda vv: np.full_like(vv, 1 - 0.85 * smooth((k - 0.9) / 0.1))); A.pon(lerp(0.26, 0.0, k) + dx, 0.0, z0 + 0.10 * (1 - k), lerp(0.26, 0, k), 0.006, 0, uc=0.25); C.pon(lerp(-0.26, 0.0, k) + dx, 0.0, z0 - 0.10 * (1 - k), lerp(-0.22, 0, k), 0.006, 0, uc=0.75)
        q = cl((t - c0) / (c1 - c0)); q = 0.5 * q + 0.5 * smooth(q); zt = z0 + hh / 2; L = hh * q; ci.scale = (1, 1, max(0.001, q)); ci.location = (dx, 0.022, zt - L / 2); ci.hide_render = q <= 0.005; out = smooth((t - c1) / 0.3); en = smooth((t - 0.1) / 0.5); G.location = (-0.5 * out - 1.3 * (1 - en), 0.03 + 0.17 + 0.5 * out + 0.2 * (1 - en), zt - L - 0.9 * out + 0.05 * (1 - q)); E_.rotation_euler = (L / 0.17, 0, 0); hid(G, out > 0.97 or en < 0.02)
        N_.plana(0.014, t); N_.o.location = (-2.6 * (1 - sal), 0.02, z0); N_.o.hide_render = v <= 0; N_.o.rotation_euler = (0, 0.05 * math.sin(9 * v) * math.exp(-3 * max(0, v)), 0); ok.location = (0, 0.20, z0); pop2(ok, t, t2 + 0.50, 1.15)
        for i, (o, uu, a, s, b) in enumerate(Br):
            c = (v - 0.45) / (0.5 + 0.4 * uu); o.hide_render = not 0 < c < 1; n = TAU * i / 22; o.location = (1.1 * c * math.cos(n), 0.25, z0 + 0.75 * c * math.sin(n)); grow(o, s * (1 - c))
    S.camera((0, 0, -0.26), 5.8, (-9, 8), (5, 5), lens=50); L_ = lambda t: (0, 0.1, z0 - A.h / 2 - 0.25); S.tag("LAS DOS PARTES", L_, 0.08, t1=c0 + 0.12, side=0, big=True, dy=0.135); S.tag("CINTA TRANSPARENTE", L_, c0 + 0.2, t1=t2 - 0.02, side=0, big=True, color="azul", dy=0.135); S.tag("EL BANCO LO CAMBIA", L_, t2 + 0.08, side=0, big=True, color="verde", dy=0.135)


def e6(S, T, P, w):   # tres tiras de cinta cafe y el valor cae a cero
    stage(S, "tierra", 2.1); S.floor_ob.location.z = -1.7; W_ = 1.84; z0 = -0.14; co = rasgo(0.5, 0.016, 3); A, C = Trozo(W_, "500", 0.0, co, None, "b"), Trozo(W_, "500", co, 1.0, None, "a"); hh = A.h; t2 = w("pierde") - 0.05; ms = [mat(c, 0.35, coat=0.6) for c in ("#a8642a", "#c43d3d", "#a8642a")]; CI = [(box((L, 0.014, 0.19), (0, 0, 0), m, None, bevel=0.002), x, z, a, 0.03 + 0.26 * i, 0.030 + 0.012 * i) for i, (L, m, x, z, a) in enumerate(((0.90, ms[0], 0.02, 0.02, 1.50), (1.10, ms[1], 0.06, 0.05, 0.52), (1.10, ms[2], -0.05, -0.10, -0.42)))]; X = cruz(None); V = (500, 0)

    @S.on
    def f(t):
        sq = 0.0
        for o, x, z, a, t0, y in CI:
            k = smooth((t - t0 + 0.12) / 0.16); o.hide_render = k <= 0.001; o.location = (x, y + 0.9 * (1 - k), z0 + z - 0.5 * (1 - k)); o.rotation_euler = (0.6 * (1 - k), a, 0); sq += 0.02 * math.sin(36 * (t - t0)) * math.exp(-10 * (t - t0)) if t > t0 else 0
        A.pon(0, 0, z0 + sq, 0, 0.005, 0); C.pon(0, 0, z0 + sq, 0, 0.005, 0); X.location = (0, 0.18, z0); pop2(X, t, t2 + 0.25, 1.25)
    S.camera((0, 0, -0.26), 5.8, (8, -8), (5, 5), lens=50); L_ = lambda t: (0, 0.1, z0 - hh / 2 - 0.25); S.tag(lambda t: f"VALE ${int(round(500 * (1 - smooth((t - t2) / 0.45))))}", L_, 0.08, side=0, big=True, color="rojo", dy=0.135)


def sobre(parent=None, at=(0, 0, 0), rz=0.0, me=None):
    """sobre acostado con orilla de correo aereo."""
    g = empty("sobre", parent, at, (0, 0, rz)); box((0.66, 0.44, 0.050), (0, 0, 0), mat("#efe4c8", 0.8), g, bevel=0.008)
    for i in range(9):
        box((0.040, 0.446, 0.052), (-0.293 + 0.0733 * i, 0, 0), mat(("#c8403f", "#2f5fa8")[i % 2], 0.7), g, rot=(0, 0, 0), bevel=0)
    box((0.60, 0.40, 0.054), (0, 0, 0), mat("#efe4c8", 0.8), g, bevel=0); return g


def e7(S, T, P, w):   # 22 sobres (1 sobre = mil solicitudes) caen en dos pilas; el de arriba trae un billete quemado
    stage(S, "azul", 2.3); z0 = -1.30; S.floor_ob.location.z = z0; G = empty("mesa", None, (0, 0, z0)); box((1.95, 1.0, 0.10), (0, 0, 0.05), mat("madera", 0.6, coat=0.3), G, bevel=0.02); r = random.Random(3); SO = []
    for k in range(22):
        s = 1 if k % 2 == 0 else -1; SO.append((sobre(G, (s * 0.44, r.uniform(-0.03, 0.03), 0.13 + 0.054 * (k // 2)), r.uniform(-0.12, 0.12)), 0.13 + 0.054 * (k // 2)))
    t1 = w("solicitudes") - 0.05; fr = lambda t: 22 * cl((t + 0.5) / (t1 + 0.5)); qm = lambda v: 0.60 + 0.07 * np.sin(9 * v) + 0.05 * np.sin(23 * v + 1); B = Trozo(1.16, "100", 0.0, qm, None, "b"); B.r.data.materials[0] = mat("#1c1410", 0.95); qe = Trozo(1.16, "100", lambda v: qm(v) - 0.045, qm, None, "b"); qe.o.data.materials[0] = mat("#4a2f1c", 0.95); hid(qe.r, True); Hu = burbujas(14, mat("#8f949e", 0.9, alpha=0.35), None, 8, 0.045)

    @S.on
    def f(t):
        n = 24.4 * cl((t + 0.5) / (1.11 * (t1 + 0.5)))   # 2.4 de mas: el ultimo sobre tambien aterriza
        for k, (e, z) in enumerate(SO):
            c = (n - k) / 2.2; hid(e, c <= 0); q = smooth(min(1, max(0, c))); e.location.z = z + 0.42 * (1 - q); grow(e, max(0.02, q))
        y, z = 0.10, 0.28 + 0.03 * math.sin(2 * t); B.pon(-0.14, y, z, 0.10 * math.sin(1.7 * t), 0.03, t, uc=0.35); qe.pon(-0.14, y + 0.004, z, 0.10 * math.sin(1.7 * t), 0.03, t, uc=0.35)
        for i, (o, uu, a, s, b) in enumerate(Hu):
            c = (0.5 * t + uu) % 1; v = (b + 1) / 2; o.location = (-0.14 + (0.5 - 0.62) * 1.16 - 0.10 * c + 0.05 * a, y + 0.02, z + (v - 0.5) * 0.45 + 0.30 * c); grow(o, s * math.sin(math.pi * c))
    S.camera((0, 0, -0.34), 5.9, (-9, 8), (12, 12), lens=50); S.tag(lambda t: f"{int(round(fr(t))) * 1000:,} AL AÑO", lambda t: (0, 0.5, z0), 0.0, side=0, big=True, dy=0.155)


def e8(S, T, P, w):   # 35 bloques de un millon: piramide de 25 + 9 + 1
    stage(S, "#173a2c", 2.3); z0 = -1.25; S.floor_ob.location.z = z0; G = empty("pir", None, (0, 0, z0)); a, h = 0.30, 0.235; L = [(x, y, 0) for y in range(-2, 3) for x in range(-2, 3)] + [(x, y, 1) for y in range(-1, 2) for x in range(-1, 2)] + [(0, 0, 2)]; BL = []
    for k, (x, y, z) in enumerate(L):
        e = empty("millon", G, (x * a, y * a, h * (z + 0.5))); [box((a * 0.95, a * 0.95, h * 0.225), (0, 0, h * (-0.375 + 0.25 * i)), mat(("#5fae74", "#7cc48d")[i % 2], 0.7), e, bevel=0.005) for i in range(4)]; box((a * 0.30, a * 0.965, h * 0.94), (0, 0, 0), mat("crema", 0.6), e, bevel=0); BL.append((e, e.location.z))
    t1 = w("millones") - 0.02; n = lambda t: 35 * cl((t + 0.45) / (t1 + 0.45)); mo = [(coin(0.13, 0.03), i) for i in range(6)]

    @S.on
    def f(t):
        G.rotation_euler = (0, 0, 0.45 + 0.22 * t)
        for k, (e, z) in enumerate(BL):
            q = smooth((38.2 * cl((t + 0.45) / (1.09 * (t1 + 0.45))) - k) / 3.0); hid(e, q <= 0.001); e.location.z = z + 0.30 * (1 - q); grow(e, q)
        for o, i in mo:
            c = (0.45 * t + i / 6) % 1; o.location = ((1 if i % 2 else -1) * (0.82 + 0.10 * math.sin(i * 2.1)), 0.1, 0.55 - 1.6 * c); o.rotation_euler = (1.2 + 4 * t + i, 0.6 * i, 2 * t); grow(o, smooth(c / 0.12) * smooth((1 - c) / 0.1))
    S.camera((0, 0, -0.52), 5.9, (9, -8), (15, 15), lens=50); S.tag(lambda t: f"${int(round(n(t)))} MILLONES", lambda t: (0, 0.9, z0), 0.0, side=0, big=True, color="verde", dy=0.15)


def bucle(S, T, P, w):
    toma(S, -T, T)
