"""qp08: como flota un barco de acero (corto). Va lleno de aire; acero 7.8 veces mas denso que el agua: bola maciza se hunde, el mismo acero en casco hueco flota (calado calculado);
el agua apartada pesa lo mismo que el barco; Titanic (52,310 t, un metro cuadrado de huecos en seis rajadas); marca Plimsoll. La ultima escena es la toma del inicio en tiempo negativo."""
from qp01 import burbujas
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import numpy as np
import random

T0 = 110 / 24
_K = [0]


def agua_mat(a="#58b4ee", b="#0e3f74", z0=0.0, z1=-1.6, alpha=1.0, rough=0.75):
    """agua en corte: clara arriba y oscura al fondo (por la altura en el mundo)."""
    _K[0] += 1; m = mat(a, rough, 0.0, 0.0, alpha, 0.0001 * _K[0]); nt = m.node_tree; L = nt.links.new; bs = nt.nodes["Principled BSDF"]; ge = nt.nodes.new("ShaderNodeNewGeometry"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeMapRange"); x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = z0, z1; x.inputs["A"].default_value, x.inputs["B"].default_value = (*srgb(a), 1), (*srgb(b), 1); L(ge.outputs["Position"], s.inputs[0]); L(s.outputs[2], r.inputs["Value"]); L(r.outputs[0], x.inputs["Factor"]); L(x.outputs["Result"], bs.inputs["Base Color"]); L(x.outputs["Result"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 0.22; return m


def malla(nx, ny, m, parent=None):
    o = mesh("malla", [(0, 0, 0)] * ((nx + 1) * (ny + 1)), [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)], m, parent); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o


def mueve(o, X, Y, Z):
    o.data.vertices.foreach_set("co", np.stack([np.broadcast_to(q, X.shape) for q in (X, Y, Z)], -1).ravel().astype(np.float32)); o.data.update()


class Mar:
    """mar en corte por el plano y=0: la cara del frente y la superficie dejan libre el hueco del casco (zk = fondo del casco, yin = medio ancho en la linea de agua, en funcion de x). frente > 0 agrega agua clara delante."""

    def __init__(self, w=3.4, d=2.2, nx=220, parent=None, zb=-3.2, frente=0.0, z1=-1.7, z0=0.0, top="#62bdf2"):
        self.x = np.linspace(w / 2, -w / 2, nx + 1); self.d, self.zb, self.fr = d, zb, frente; self.ny = 10; self.T = malla(nx, self.ny, mat(top, 0.10, coat=1.0), parent); self.F = malla(nx, 3, agua_mat(z0=z0, z1=z1), parent)
        if frente:
            self.T2 = malla(nx, 3, mat(top, 0.10, alpha=0.45, coat=1.0), parent); self.F2 = malla(nx, 1, agua_mat(z0=z0, z1=z1, alpha=0.26), parent)

    def set(self, sup, zk=None, yin=None, xc=None):
        x = self.x; yi = np.zeros_like(x) if yin is None else yin(x); s = np.linspace(0, 1, self.ny + 1); X, S_ = np.meshgrid(x, s, indexing="ij"); Y = -self.d + (self.d - yi[:, None]) * S_; mueve(self.T, X, Y, sup(X, Y)); z0 = sup(x, np.zeros_like(x)); zt = z0 if zk is None else np.minimum(z0, zk(x)); k = np.linspace(0, 1, 4); X, K = np.meshgrid(x, k, indexing="ij"); mueve(self.F, X, 0 * X, self.zb + (zt[:, None] - self.zb) * K)
        if self.fr:   # agua delantera, se recoge junto con el casco (x >= xc)
            h = bool(xc is not None and xc > x[0]); self.T2.hide_render = self.F2.hide_render = h; q = x if xc is None else np.maximum(x, xc); yi = np.zeros_like(q) if yin is None else yin(q); X, S_ = np.meshgrid(q, np.linspace(0, 1, 4), indexing="ij"); Y = yi[:, None] + (self.fr - yi[:, None]) * S_; mueve(self.T2, X, Y, sup(X, Y)); X, K = np.meshgrid(q, [0.0, 1.0], indexing="ij"); z = sup(q, np.full_like(q, self.fr)); mueve(self.F2, X, np.full_like(X, self.fr), self.zb + (z[:, None] - self.zb) * K)


class Casco:
    """casco de barco partido por la mitad: atras fijo, adelante se abre con abre(uc) (0 = completo, 1 = abierto). Proa hacia -X; z = 0 es la linea de flotacion. pone(x, z, a) lo coloca y perfil(x) da su fondo en el mundo."""

    def __init__(self, parent=None, L=2.0, F=0.34, D=0.40, B=0.34, c="#2b4a72", fondo="#c23b34", rake=0.30, popa=0.10, sheer=0.12, mamp=(0.22, 0.42, 0.62, 0.82), piso=None, dentro="#a9bccf", cub="#8a5a3c"):
        self.L, self.F, self.D, self.B, self.rake, self.popa, self.sheer = L, F, D, B, rake, popa, sheer; g = self.g = empty("casco", parent); n, k = 64, 20; self.u = np.linspace(0, 1, n + 1); self.v = np.linspace(0, 1, k + 1); me, mb, mi = mat(c, 0.62, 0.05, coat=0.06), mat(fondo, 0.6, 0.05, coat=0.06), mat(dentro, 0.55, 0.2); self.A, self.De, self.I = malla(n, k, me, g), malla(n, k, me, g), malla(n, k, mi, g)
        for o in (self.A, self.De):
            o.data.materials.append(mb); [setattr(p, "material_index", 1 if p.index % k >= k // 2 else 0) for p in o.data.polygons]
        U, V = np.meshgrid(self.u, self.v, indexing="ij"); self.U, self.V = U, V; mueve(self.A, *self.P(U, V, -1)); X, Y, Z = self.P(U, V, -1); mueve(self.I, X, Y * 0.955, Z + 0.004); self.abre(0.0)
        q = [self.P(0.0, v, 1) for v in np.linspace(0, 1, 12)] + [self.P(u, 1.0, 1) for u in np.linspace(0.03, 0.97, 20)] + [self.P(1.0, v, 1) for v in np.linspace(1, 0, 8)]; self.bo = tube([(float(a[0]), 0.0, float(a[2])) for a in q], 0.016, mat("#ffb04a", 0.4, 0.3, emit=0.25), g, smooth_path=False); cu = malla(n, 1, mat(cub, 0.7), g); a, b = self.P(self.u, 0 * self.u, -1), self.P(self.u, 0 * self.u, 1); mueve(cu, np.stack([a[0], b[0]], 1), np.stack([a[1], b[1]], 1), np.stack([a[2], b[2]], 1) - 0.004)
        for u in mamp:
            p = [self.P(u, v, -1) for v in np.linspace(0, 1, 14)]; mesh("mamparo", [(float(a[0]), float(a[1]) * 0.95, float(a[2])) for a in p] + [(float(a[0]), -0.004, float(a[2])) for a in p], [(i, i + 1, 15 + i, 14 + i) for i in range(13)], mat("#7f95ab", 0.5, 0.3), g); a, b = p[0], p[-1]; tube([(float(a[0]), 0, float(a[2])), (float(b[0]), 0, float(b[2]))], 0.010, mat("#ffb04a", 0.4, 0.3, emit=0.25), g, smooth_path=False)
        for z in (piso or ()):
            uu = np.linspace(0.05, 0.99, 30); pz = [self.Pz(u, z) for u in uu]; mesh("piso", [(float(a[0]), float(a[1]) * 0.95, z) for a in pz] + [(float(a[0]), -0.004, z) for a in pz], [(i, i + 1, 31 + i, 30 + i) for i in range(29)], mat("#90a5ba", 0.5, 0.3), g); tube([(float(pz[0][0]), 0, z), (float(pz[-1][0]), 0, z)], 0.007, mat("#ffb04a", 0.4, 0.3, emit=0.25), g, smooth_path=False)
        self.x, self.z, self.a = 0.0, 0.0, 0.0

    def P(self, u, v, s):
        u, v = np.asarray(u, float), np.asarray(v, float); zt = self.F + self.sheer * np.clip(1 - u / 0.35, 0, 1) ** 2; z = np.where(v < 0.5, zt * (1 - 2 * v), -self.D * (2 * v - 1)); q = (zt - z) / (zt + self.D); x = (-self.L / 2 + self.rake * q) * (1 - u) + (self.L / 2 - self.popa * q) * u; tp = np.sqrt(np.clip(1 - np.clip(1 - u / 0.36, 0, 1) ** 2, 0, 1)) * (1 - 0.14 * np.clip((u - 0.8) / 0.2, 0, 1) ** 2); return x, s * self.B * tp * np.clip(1 - q ** 6, 0, 1) ** 0.5, z + 0 * u

    def Pz(self, u, z):
        zt = self.F + self.sheer * max(0, 1 - u / 0.35) ** 2; return self.P(u, 0.5 * (1 - z / zt) if z > 0 else 0.5 - 0.5 * z / self.D, -1)

    def abre(self, uc):
        mueve(self.De, *self.P(np.maximum(self.U, uc), self.V, 1)); self.De.hide_render = bool(uc >= 0.999)
        return float(self.P(uc, 0.5, 1)[0])

    def pone(self, x, z, a):
        self.x, self.z, self.a = x, z, a; self.g.location = (x, 0, z); self.g.rotation_euler = (0, -a, 0); q = np.concatenate([np.stack(self.P(0 * self.v, self.v, 1), -1), np.stack(self.P(self.u[1:-1], 1 + 0 * self.u[1:-1], 1), -1), np.stack(self.P(1 + 0 * self.v, self.v[::-1], 1), -1)]); c, n = math.cos(a), math.sin(a); self.px, self.pz = x + q[:, 0] * c - q[:, 2] * n, z + q[:, 0] * n + q[:, 2] * c; i = np.argsort(self.px); self.px, self.pz = self.px[i], self.pz[i]

    def perfil(self, X):
        return np.interp(X, self.px, self.pz, left=9.0, right=9.0)

    def medio(self, X):
        u = self.u; x, y, _ = self.P(u, 0.5 + 0 * u, 1); return np.interp(X - self.x, x, y, left=0.0, right=0.0)


def carga(C, n=6, seed=2):
    """contenedores, puente con chimenea y mastil sobre la cubierta de un Casco (L = 2)."""
    g, F = C.g, C.F; K = ["#e07a3f", "#3f8fd0", "#e8c547", "#5aa866", "#c9504f", "#8a93a5"]; r = random.Random(seed)
    for i in range(n):
        for j in (-1, 1):
            for k in range(1 + (i * 2 + (j > 0)) % 3 + (1 if i in (2, 3) else 0)):
                x = -0.50 + 0.185 * i; box((0.172, 0.20, 0.098), (x, j * 0.108, F + 0.055 + 0.102 * k), mat(r.choice(K), 0.55), g, bevel=0.005); [box((0.008, 0.006, 0.082), (x - 0.066 + 0.033 * q, 0.211, F + 0.055 + 0.102 * k), mat("#22303f", 0.7, alpha=0.35), g, bevel=0) for q in range(5) if j > 0]
    w, v = mat("#f4f5f7", 0.45), mat("#12233a", 0.1, 0.3, coat=1.0); x = 0.72; box((0.26, 0.50, 0.44), (x, 0, F + 0.22), w, g, bevel=0.012); box((0.30, 0.60, 0.10), (x - 0.01, 0, F + 0.49), w, g, bevel=0.012); box((0.305, 0.56, 0.045), (x - 0.01, 0, F + 0.50), v, g, bevel=0); box((0.24, 0.605, 0.045), (x - 0.01, 0, F + 0.50), v, g, bevel=0); [box((0.045, 0.505, 0.045), (x - 0.08 + 0.08 * i, 0, F + 0.10 + 0.11 * j), v, g, bevel=0) for i in range(3) for j in range(3)]; cyl(0.060, 0.26, (x + 0.16, 0, F + 0.50), mat("naranja", 0.4, coat=0.5), g, "z", 32); cyl(0.061, 0.05, (x + 0.16, 0, F + 0.60), mat("negro", 0.5), g, "z", 32); cyl(0.008, 0.22, (x - 0.06, 0, F + 0.64), steel(), g, "z", 10); return Vector((x + 0.16, 0, F + 0.66))


def motor(C):
    e = empty("motor", C.g, (0.72, -0.13, -C.D + 0.15)); box((0.20, 0.20, 0.17), (0, 0, 0), mat("#5b6b3f", 0.5, 0.3), e, bevel=0.015); [cyl(0.026, 0.07, (-0.06 + 0.06 * i, 0, 0.11), steel(), e, "z", 20) for i in range(3)]


def toma(S, off, T):   # navega entre olas; el costado se abre y por dentro es puro aire
    stage(S, "azul", 2.6); S.floor_ob.location.z = -3.4; C = Casco(piso=(0.0,)); CH = carga(C); motor(C); M_ = Mar(3.6, 2.6, 240, None, -3.3, 0.52, -1.9); S.light((0.2, 2.8, 0.2), (0, 0, -0.1), 55, 1.2); S.light((0.0, 1.5, -1.6), (0, 0, -1.4), 30, 1.6, (0.6, 0.85, 1.0)); HU = Smoke(lambda t: (0, 0, 0), None, 9, 0.06) if False else burbujas(12, mat("#e6ebf2", 0.9, alpha=0.8), None, 4, 0.065); AI = burbujas(46, mat("#dff3ff", 0.2, emit=1.3, alpha=0.75), C.g, 9, 0.024); SP = burbujas(34, mat("#eef8ff", 0.4, emit=0.5), None, 3, 0.024); PE = [(fish(None, (0, 0, 0), 0.20 + 0.03 * i, c), i) for i, c in enumerate(("naranja", "amarillo", "rosa"))]; BU = burbujas(16, mat("#d8efff", 0.2, alpha=0.6), None, 8, 0.022); ta = 2.25

    def ola(X, Y, g):
        return 0.060 * np.sin(3.3 * X + 3.2 * g + 0.3 * Y) + 0.022 * np.sin(7.1 * X + 5.0 * g + 1.0 + 1.3 * Y) + 0.016 * np.sin(4.0 * Y - 2.6 * g)

    @S.on
    def f(t):
        g = t + off; a = 0.062 * math.sin(3.2 * g + 1.9) ; z = -0.02 + 0.050 * math.sin(3.2 * g + 0.5); C.pone(0.0, z, a); uc = smooth((g - ta) / 0.60); xc = C.abre(uc) if uc > 0 else (C.abre(0.0), None)[1]; M_.set(lambda X, Y: ola(X, Y, g), C.perfil, C.medio, None if uc <= 0 else (xc if uc < 0.999 else 9.0)); bpy.context.view_layer.update(); src = C.g.matrix_world @ CH; k = smooth((g - ta - 0.25) / 0.5)
        for i, (o, u, p, s, b) in enumerate(HU):
            c = (0.42 * g + i / 12) % 1; o.location = (src.x + 0.62 * c + 0.03 * p, src.y + 0.05 * b, src.z + 0.03 + 0.08 * c ** 0.8); grow(o, (0.5 + 1.5 * c) * s * math.sin(math.pi * min(1, c * 1.02)) ** 0.5 if c < 0.97 else 0.001)
        for i, (o, u, p, s, b) in enumerate(AI):   # aire que se mueve dentro
            x = -0.58 + 1.30 * u; zz = 0.13 * b + 0.02 * math.sin(3 * g + 5 * u); zz += -0.20 if i % 2 else 0.13; o.location = (x + 0.03 * math.sin(2.3 * g + i), -0.05 - 0.10 * abs(p), zz * 0.95); q = k * (0.75 + 0.25 * math.sin(5 * g + i)); grow(o, s * q); o.hide_render = q <= 0.01
        for i, (o, u, p, s, b) in enumerate(SP):   # espuma en la proa
            c = (1.35 * g + u) % 1; o.location = (-0.84 - 0.34 * c * (0.4 + 0.6 * u), 0.10 + 0.35 * p * c if uc < 0.1 else -0.10 - 0.30 * abs(p) * c, 0.02 + (0.62 * c - 0.72 * c * c) * (0.6 + 0.5 * abs(b))); grow(o, s * (1 - c) * (0.9 + 0.5 * math.sin(3.2 * g)))
        for o, i in PE:
            o.location = (-1.45 + ((0.30 + 0.06 * i) * g + 0.9 * i + 9) % 2.9, 0.30 if False else 0.62, -0.85 - 0.30 * i + 0.04 * math.sin(3 * g + i)); o.rotation_euler = (0, 0, math.pi + 0.18 * math.sin(9 * g + i))
        for o, u, p, s, b in BU:
            c = (0.30 * g + u) % 1; o.location = (1.0 * p, 0.60, -2.0 + 1.55 * c); grow(o, s * math.sin(math.pi * c))
    az = lambda g: 10 - 15 * g / T0
    S.camera((0, 0, 0.03), 6.1, (az(off), az(off + T)), (8, 8), lens=50); L = lambda t: (0, 0.4, -0.62); S.tag("BARCO DE ACERO", L, -2.2 - off, t1=ta - 0.02 - off, side=0, big=True, dy=0.165); S.tag("LLENO DE AIRE", L, ta + 0.10 - off, side=0, big=True, color="azul", dy=0.165)


def e0(S, T, P, w):
    toma(S, 0.0, T)


def e1(S, T, P, w):   # balanza: un cubo de acero pesa como 7.8 cubos de agua del mismo tamaño
    stage(S, "petroleo", 2.0); S.floor_ob.location.z = -1.50; st, na = steel(), mat("laton", 0.3, 0.7); lathe([(0.0, -0.06), (0.46, -0.06), (0.46, 0.0), (0.20, 0.06), (0.0, 0.08)], na, None, 56, at=(0, -0.1, -1.44), rot=(math.pi / 2, 0, 0), closed=False); cyl(0.045, 1.95, (0, -0.1, -0.45), na, None, "z", 28); H = 0.55; V = empty("viga", None, (0, -0.1, H)); box((1.50, 0.07, 0.09), (0, 0, 0), na, V, bevel=0.02); cyl(0.09, 0.16, (0, 0, 0), st, V, "y", 36, 0.01); PL = []; a = 0.27
    for x in (0.66, -0.66):
        g = empty("plato"); lathe([(0.0, 0.0), (0.37, 0.0), (0.41, 0.05), (0.39, 0.05), (0.35, 0.02), (0.0, 0.02)], st, g, 48, rot=(math.pi / 2, 0, 0), closed=False); [tube([(0.38 * math.cos(q), 0.38 * math.sin(q), 0.04), (0, 0, 1.18)], 0.008, na, g, smooth_path=False) for q in (0.5, 2.6, 4.7)]; PL.append((g, x))
    box((a, a, a), (0, 0, 0.02 + a / 2), mat("#9aa6b4", 0.22, 0.9), PL[0][0], bevel=0.014); ma = mat("#3fa8ee", 0.08, alpha=0.80, coat=1.0); CU = []
    for i in range(8):
        h = a if i < 7 else a * 0.8; x, y, z = ((1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0), (1, 1, 1), (-1, 1, 1), (1, -1, 1), (-1, -1, 1))[i]; CU.append((box((a, a, h), (0, 0, 0), ma, PL[1][0], bevel=0.02), x * (a / 2 + 0.006), y * (a / 2 + 0.006), 0.02 + z * (a + 0.008) + h / 2))
    t1 = w("veces") + 0.12; n = lambda t: 7.8 * cl((t + 0.25) / (t1 + 0.25))

    @S.on
    def f(t):
        q = n(t); al = 0.24 * (1 - q / 7.8) + 0.030 * math.sin(7 * (t - t1)) * math.exp(-2.2 * max(0, t - t1)) * (1 if t > t1 else 0) + 0.006 * math.sin(5 * t); V.rotation_euler = (0, al, 0)
        for g, x in PL:
            g.location = (x * math.cos(al), -0.1, H - x * math.sin(al) - 1.18); g.rotation_euler = (0, 0.05 * math.sin(4 * t + x), 0)
        for i, (o, x, y, z) in enumerate(CU):
            k = smooth((q - i) / 0.7 + (0.15 if i == 7 else 0)); o.location = (x, y, z + 0.25 * (1 - k)); o.hide_render = k <= 0.01; grow(o, max(0.01, k))
    S.camera((0, 0, -0.22), 5.8, (-9, 8), (8, 8), lens=50); S.tag("ACERO: 1", lambda t: PL[0][0], 0.05, side=0, big=True, dy=0.155, color="crema"); S.tag(lambda t: f"AGUA: {n(t):.1f}", lambda t: PL[1][0], 0.05, side=0, big=True, color="azul", dy=0.155)


def tanque(w=1.9, h=2.2, z1=0.35, d=0.9):
    """pecera: marco y vidrio de atras (el frente es el corte)."""
    m = mat("#22303f", 0.4, 0.4); g = empty("tanque"); [box((0.05, d, h), (s * (w / 2 + 0.025), -d / 2 + 0.02, z1 + 0.18 - h / 2), mat("#bfe3ff", 0.05, alpha=0.30, coat=1.0), g, bevel=0.005) for s in (-1, 1)]; box((w + 0.14, d + 0.06, 0.08), (0, -d / 2 + 0.02, z1 + 0.14 - h), m, g, bevel=0.02); [box((0.06, 0.06, h), (s * (w / 2 + 0.03), 0.02, z1 + 0.18 - h / 2), m, g, bevel=0.012) for s in (-1, 1)]; return g


def e2(S, T, P, w):   # bola maciza: entra, salpica y se va al fondo
    stage(S, "grafito", 2.1); S.floor_ob.location.z = -1.75; tanque(1.9, 1.95, 0.25, 1.0); M_ = Mar(1.9, 1.0, 140, None, -1.50, 0, -1.5, 0.25); r0 = 0.30; B = ball(r0, (0, 0, 0), mat("#c9d2dc", 0.28, 0.65, coat=0.4)); te = 0.22; tf = w("hunde") + 0.22; SP = burbujas(40, mat("#e6f5ff", 0.3, emit=0.4), None, 3, 0.030); BU = burbujas(30, mat("#dff2ff", 0.2, alpha=0.7), None, 6, 0.032); S.light((0.3, 2.8, 0.2), (0, 0, -0.4), 50, 1.2)

    @S.on
    def f(t):
        u = t - te; z = 0.25 + r0 * 0.9 - 2.6 * u if u < 0.12 else lerp(0.25 + r0 * 0.9 - 2.6 * 0.12, -1.50 + r0, cl((u - 0.12) / (tf - te - 0.12)) ** 1.15); v = t - tf; z += 0.06 * abs(math.sin(11 * v)) * math.exp(-6 * v) if v > 0 else 0; z = min(z, 0.95); B.location = (0, 0.0, z); B.rotation_euler = (1.2 * t, 0, 0.4 * t); A = math.exp(-1.6 * max(0, u)) * (u > 0)
        M_.set(lambda X, Y: 0.25 + 0.14 * A * np.cos(11 * np.abs(X) - 13 * u) * np.exp(-1.8 * np.abs(X)) + 0.008 * np.sin(6 * X + 4 * t + 3 * Y), None, None)
        for i, (o, uu, a, s, b) in enumerate(SP):
            c = (u - 0.02) / (0.55 + 0.35 * uu); o.hide_render = not 0 < c < 1; n = math.pi * (i + 0.5) / 40; o.location = ((0.24 + 0.55 * c) * math.cos(n), 0.10 + 0.2 * a * c, 0.25 + 1.0 * c * (0.35 + 0.65 * math.sin(n)) * (0.5 + 0.5 * uu) - 1.05 * c * c); grow(o, s * (1 - 0.8 * c))
        for i, (o, uu, a, s, b) in enumerate(BU):
            c = (1.1 * t + uu) % 1; zb = z + 0.15 + 0.9 * c; o.hide_render = u < 0.15 or zb > 0.24; o.location = (0.24 * a * (1 + 0.5 * c) + 0.02 * math.sin(9 * t + i), 0.10 + 0.05 * b, zb); grow(o, s * (0.5 + 0.5 * c))
    S.camera((0, 0, -0.38), 5.9, (8, -7), (8, 8), lens=50); S.tag("MACIZA: SE HUNDE", lambda t: (0, 0.1, -1.42), 0.05, side=0, big=True, color="rojo", dy=0.128)


class Molde:
    """medio solido de revolucion (corte en y=0) que pasa de bola maciza a tazon hueco con el MISMO volumen de acero: k = 0..1."""

    def __init__(self, r=0.235, R=0.66, H=0.56, n=40, ns=30):
        s = np.linspace(0, 1, n); a = np.pi * s; self.vol = 4 / 3 * math.pi * r ** 3; self.b0, self.b1 = (r * np.sin(a), -r * np.cos(a)), (0 * s, -r * np.cos(a)); e = 3.2; q = np.pi / 2 * s; cu = lambda R, H: (R * np.sin(q) ** (2 / e), -H * np.cos(q) ** (2 / e)); g = 0.02; vo = lambda R, H: float(np.trapezoid(np.pi * cu(R, H)[0] ** 2, cu(R, H)[1]))
        lo, hi = 0.002, 0.2
        for _ in range(50):
            g = (lo + hi) / 2; lo, hi = (g, hi) if vo(R, H) - vo(R - g, H - g) < self.vol else (lo, g)
        self.g = g; self.t0, self.t1 = cu(R, H), cu(R - g, H - g); self.H, self.R = H, R; z = self.t0[1]; x = self.t0[0]; V = np.concatenate([[0], np.cumsum(np.pi * ((x[1:] + x[:-1]) / 2) ** 2 * np.diff(z))]); self.cal = float(np.interp(7.8 * self.vol, V, z + H)); self.n, self.ns = n, ns; m = mat("#aab5c2", 0.25, 0.9); self.o, self.i = malla(n - 1, ns, m), malla(n - 1, ns, mat("#8fa0b2", 0.35, 0.8)); self.c = [malla(n - 1, 1, mat("#ffb04a", 0.45, 0.3, emit=0.25)) for _ in (0, 1)]; self.fr = malla(n - 1, ns, mat('#c9d2dc', 0.28, 0.65, coat=0.4)); self.rim = malla(1, ns, mat("#ffb04a", 0.45, 0.3, emit=0.25))

    def set(self, k, x0, z0, a=0.0):   # z0 = altura del borde (k=1) o del centro (k=0)
        L = lambda p, q: (lerp(p[0], q[0], k), lerp(p[1], q[1], k)); O, I = L(self.b0, self.t0), L(self.b1, self.t1); th = np.linspace(0, np.pi, self.ns + 1); c, n = math.cos(a), math.sin(a); rot = lambda X, Y, Z: (x0 + X * c - Z * n, Y, z0 + X * n + Z * c); self.perf = None
        for o, (r, z) in ((self.o, O), (self.i, I)):
            mueve(o, *rot(r[:, None] * np.cos(th)[None], -r[:, None] * np.sin(th)[None], z[:, None] * np.ones_like(th)[None]))
        fy = 1 - smooth(k / 0.45); r, z = O; mueve(self.fr, *rot(r[:, None] * np.cos(th)[None], r[:, None] * np.sin(th)[None] * fy + 0.006, z[:, None] * np.ones_like(th)[None])); self.fr.hide_render = bool(fy < 0.01)
        for o, s in zip(self.c, (1, -1)):
            mueve(o, *rot(np.stack([O[0], I[0]], 1) * s, np.full((self.n, 2), 0.004), np.stack([O[1], I[1]], 1)))
        r, z = np.array([O[0][-1], I[0][-1]]), np.array([O[1][-1], I[1][-1]]); mueve(self.rim, *rot(r[:, None] * np.cos(th)[None], -r[:, None] * np.sin(th)[None], (z[:, None] + 0.001) * np.ones_like(th)[None])); X = np.concatenate([-O[0][::-1], O[0]]); Z = np.concatenate([O[1][::-1], O[1]]); self.px, self.pz = x0 + X * c - Z * n, z0 + X * n + Z * c; self.x0 = x0


def e3(S, T, P, w):   # la misma cantidad de acero, hecha tazon: cae al agua y flota
    stage(S, "verde", 2.1); S.floor_ob.location.z = -1.75; tanque(1.9, 1.95, 0.05, 1.0); Z = 0.05; M_ = Mar(1.9, 1.0, 190, None, -1.73, 0, -1.8, 0.05); O = Molde(); t1, t2 = w("haz") - 0.25, w("hueco") + 0.35; tc = w("flota") - 0.12; zf = Z - O.cal + O.H; SP = burbujas(34, mat("#e6f5ff", 0.3, emit=0.4), None, 3, 0.026); S.light((0.3, 2.8, 0.3), (0, 0, -0.1), 55, 1.2)

    @S.on
    def f(t):
        k = smooth((t - t1) / (t2 - t1)); u = t - tc; za = 0.74; z = za + 0.02 * math.sin(5 * t) - 0.02 * k if t < tc - 0.22 else (lerp(za - 0.02, zf - 0.07, ((t - tc + 0.22) / 0.34) ** 1.6) if u < 0.12 else zf - 0.07 * math.cos(8 * (u - 0.12)) * math.exp(-2.5 * (u - 0.12))); a = 0.05 * math.sin(7 * u) * math.exp(-1.2 * u) if u > 0 else 0.0
        O.set(k, 0.0, z, a + (1 - k) * 0.0); A = 0.07 * math.exp(-1.8 * max(0, u - 0.05)) * (u > 0.05); i = np.argsort(O.px, kind="stable"); en = k > 0.99 and u > -0.1; pz = O.pz[i]; px = O.px[i]; zs = Z
        yi = (lambda X: np.sqrt(np.clip((O.R * 0.985) ** 2 - X ** 2, 0, None)) * (np.interp(X, px, pz, left=9, right=9) < zs)) if en else None
        M_.set(lambda X, Y: Z + A * np.cos(10 * np.abs(X) - 12 * u) * np.exp(-0.8 * np.abs(X)) + 0.008 * np.sin(6 * X + 4 * t + 3 * Y), (lambda X: np.interp(X, px, pz, left=9, right=9)) if en else None, yi)
        for j, (o, uu, a_, s, b) in enumerate(SP):
            c = (u - 0.04) / (0.5 + 0.3 * uu); o.hide_render = not 0 < c < 1; sg = 1 if j % 2 else -1; o.location = (sg * (0.66 + 0.26 * c * uu), 0.05 - 0.3 * abs(a_) * c, Z + 0.75 * c * (0.5 + 0.5 * uu) - 0.85 * c * c); grow(o, s * (1 - 0.8 * c))
    S.camera((0, 0, -0.30), 6.0, (-8, 8), (10, 10), lens=50); L = lambda t: (0, 0.1, -1.42); S.tag("EL MISMO ACERO", L, 0.06, t1=tc - 0.05, side=0, big=True, dy=0.128); S.tag("HUECO: FLOTA", L, tc + 0.05, side=0, big=True, color="verde", dy=0.128)


def e4(S, T, P, w):   # corte de frente: el casco baja, aparta agua a los lados y el agua lo empuja de abajo
    stage(S, "morado", 2.3); S.floor_ob.location.z = -3.2; M_ = Mar(3.4, 1.8, 240, None, -3.1, 0, -1.7); g = empty("seccion"); HB, HH, th = 0.62, 0.95, 0.055; n = 40; e = 5.0; q = np.linspace(0, math.pi, n + 1); sg = lambda v, p: np.sign(v) * np.abs(v) ** p; Ox, Oz = HB * sg(np.cos(q), 2 / e), -HH * np.abs(np.sin(q)) ** (2 / e); Ix, Iz = (HB - th) * sg(np.cos(q), 2 / e), -(HH - th) * np.abs(np.sin(q)) ** (2 / e); D_ = 1.0
    o = malla(n, 1, mat("#b03a35", 0.45, 0.2, coat=0.4), g); mueve(o, np.stack([Ox, Ox], 1), np.stack([0 * Ox - D_, 0 * Ox], 1), np.stack([Oz, Oz], 1)); o = malla(n, 1, mat("#a9bccf", 0.55, 0.2), g); mueve(o, np.stack([Ix, Ix], 1), np.stack([0 * Ox - D_, 0 * Ox], 1), np.stack([Iz, Iz], 1)); o = malla(n, 1, mat("#ffb04a", 0.45, 0.3, emit=0.25), g); mueve(o, np.stack([Ox, Ix], 1), 0 * np.stack([Ox, Ix], 1) + 0.004, np.stack([Oz, Iz], 1)); box((2 * HB - 0.02, 0.03, HH * 0.97), (0, -0.8, -HH * 0.5), mat("#8399af", 0.6, 0.2), g, bevel=0)
    [box((2 * (HB - th), 0.5, 0.022), (0, -0.45, z), mat("#90a5ba", 0.5, 0.3), g, bevel=0) for z in (-0.50,)]; [box((0.26, 0.26, 0.20), (x, -0.20, -HH + th + 0.10 + z), mat(c, 0.6), g, bevel=0.01) for x, z, c in ((-0.28, 0, "#e07a3f"), (0.02, 0, "#3f8fd0"), (0.31, 0, "#e8c547"))]; [box((0.10, D_, 0.05), (s * (HB - 0.02), -D_ / 2, 0.01), mat("#f4f5f7", 0.5), g, bevel=0.01) for s in (-1, 1)]
    ta, tb = w("lados") - 0.75, w("empuja", 1) - 0.25; AL = [flecha((0, 0, 0), (s * 0.37, 0, 0.0), 0.045, mat("#ffffff", 0.4, emit=0.6)) for s in (1, -1)]; AR_ = [(flecha((0, 0, 0), (0, 0, 0.52), 0.055, mat("#7dff9a", 0.4, emit=0.9)), x) for x in (-0.40, 0.0, 0.40)]; BU = burbujas(24, mat("#dff2ff", 0.2, alpha=0.6), None, 6, 0.022); zf = HH * 0.60

    @S.on
    def f(t):
        d = zf * (0.25 + 0.75 * smooth((t + 0.1) / (tb + 0.1))) + 0.035 * math.sin(6.5 * (t - tb)) * math.exp(-0.9 * max(0, t - tb)) * (t > tb) + 0.008 * math.sin(3 * t); z = HH - d; a = 0.025 * math.sin(3.1 * t); g.location = (0, 0, z); g.rotation_euler = (0, -a, 0); c, n_ = math.cos(a), math.sin(a); px, pz = Ox * c - Oz * n_, z + Ox * n_ + Oz * c; i = np.argsort(px, kind="stable"); px, pz = px[i], pz[i]; v = 1 - smooth((t - tb) / 0.6); lv = 0.05 * smooth(t / 1.5)
        M_.set(lambda X, Y: lv + 0.055 * v * np.exp(-((np.abs(X) - 0.72 - 0.25 * (t % 0.9)) / 0.14) ** 2) + 0.016 * np.sin(5 * X + 4 * t + 2 * Y), lambda X: np.interp(X, px, pz, left=9, right=9), lambda X: np.where(np.abs(X) < HB - 0.01, 0.99, 0.0))
        k = smooth((t - 0.1) / 0.3) * (1 - smooth((t - tb - 0.1) / 0.3))
        for o, s in zip(AL, (1, -1)):
            o.location = (s * (0.70 + 0.10 * (1.6 * t % 1)), 0.10, -0.28); grow(o, k); hid(o, k <= 0.01)
        for i, (o, x) in enumerate(AR_):
            p = pop(t, tb + 0.08 * i, 0.3); o.location = (x, 0.10, z - HH - 0.66 + 0.05 * math.sin(7 * t)); grow(o, p); hid(o, p <= 0.01)
        for o, uu, a_, s, b in BU:
            cc = (0.35 * t + uu) % 1; o.location = (1.25 * a_, 0.06, -2.1 + 1.9 * cc); grow(o, s * math.sin(math.pi * cc))
    S.camera((0, 0, -0.38), 6.1, (8, -8), (8, 8), lens=50); L = lambda t: (0, 0.1, -1.30); S.tag("APARTA EL AGUA", L, 0.08, t1=tb - 0.06, side=0, big=True, dy=0.125); S.tag("EL AGUA LO SUBE", L, tb + 0.02, side=0, big=True, color="verde", dy=0.125)


def e5(S, T, P, w):   # recipiente lleno hasta el borde: lo que se derrama pesa lo mismo que el barquito
    stage(S, "petroleo", 2.2); S.floor_ob.location.z = -1.72; G = empty("arriba", None, (0.22, 0, 0.0)); W2 = 1.44; Z = 0.0; M_ = Mar(W2, 0.9, 150, G, -0.72, 0, -0.9); gl = mat("#bfe3ff", 0.05, alpha=0.30, coat=1.0); dk = mat("#22303f", 0.4, 0.4); box((0.05, 0.94, 0.92), (W2 / 2 + 0.025, -0.45, -0.28), gl, G, bevel=0.005); box((0.05, 0.94, 0.73), (-W2 / 2 - 0.025, -0.45, -0.37), gl, G, bevel=0.005); box((W2 + 0.12, 1.0, 0.08), (0, -0.45, -0.76), dk, G, bevel=0.02); [box((0.07, 0.07, 0.90), (x, y, -1.24), dk, G, bevel=0.01) for x in (-0.55, 0.60) for y in (-0.12, -0.8)]; box((0.20, 0.26, 0.025), (-W2 / 2 - 0.11, -0.20, -0.035), dk, G, rot=(0, -0.20, 0), bevel=0.005)
    C = Casco(G, L=0.98, F=0.17, D=0.21, B=0.20, rake=0.15, popa=0.05, sheer=0.06, c="#d9652b", mamp=(0.35, 0.65)); C.abre(1.0); box((0.18, 0.24, 0.16), (0.24, 0, 0.25), mat("#f4f5f7", 0.5), C.g, bevel=0.01); cyl(0.035, 0.14, (0.28, 0, 0.38), mat("rojo", 0.5), C.g, "z", 24); [box((0.13, 0.20, 0.09), (-0.20 + 0.15 * i, 0, 0.215), mat(c, 0.6), C.g, bevel=0.006) for i, c in enumerate(("#3f8fd0", "#e8c547"))]
    xb = -0.68; cu = lathe([(0.20, -0.0), (0.26, 0.46), (0.275, 0.46), (0.215, -0.02), (0.0, -0.02), (0.0, 0.0)], gl, None, 48, at=(xb, 0.05, -1.34), rot=(math.pi / 2, 0, 0)); ag = cyl(0.20, 1.0, (0, 0, 0), mat("#4db2f0", 0.1, coat=1.0), None, "z", 48, 0.002, r2=0.245); box((0.60, 0.56, 0.11), (xb, 0.05, -1.44), mat("#39414f", 0.5, 0.2), None, bevel=0.02); box((0.60, 0.56, 0.06), (xb, 0.05, -1.56), dk, None, bevel=0.02); cho = cyl(0.030, 1.0, (0, 0, 0), mat("#7cc8f5", 0.1, coat=1.0), None, "z", 20); SP = burbujas(14, mat("#e6f5ff", 0.3, emit=0.4), None, 3, 0.018); tb = w("mismo") - 0.1

    @S.on
    def f(t):
        k = smooth((t + 0.35) / (tb + 0.35)); d = lerp(0.03, 0.21, k); z = 0.21 - d + 0.008 * math.sin(6 * (t - tb)) * math.exp(-1.5 * max(0, t - tb)) * (t > tb); C.pone(0.02, z, 0.012 * math.sin(3 * t)); lv = max(0.01, (d / 0.21) ** 1.15); M_.set(lambda X, Y: Z + 0.007 * np.sin(8 * X + 5 * t + 3 * Y), C.perfil, lambda X: C.medio(X) * (d > 0.04)); h = 0.03 + 0.35 * lv; ag.scale = (1 - 0.0 * lv, 1, h); ag.location = (xb, 0.05, -1.34 + h / 2); ra = 1 - smooth((t - tb - 0.05) / 0.35); z0, z1 = -0.06, -1.34 + h; cho.location = (xb, -0.14 + 0.16, (z0 + z1) / 2); cho.scale = (ra, ra, z0 - z1); cho.hide_render = ra <= 0.02
        for i, (o, uu, a, s, b) in enumerate(SP):
            c = (2.0 * t + uu) % 1; n = TAU * i / 14; o.location = (xb + 0.13 * c * math.cos(n), 0.05 + 0.13 * c * math.sin(n), z1 + 0.16 * c - 0.18 * c * c); grow(o, s * (1 - c) * ra); o.hide_render = ra <= 0.02
    kg = lambda t: 5 * cl(max(0.01, (lerp(0.03, 0.21, smooth((t + 0.35) / (tb + 0.35))) / 0.21) ** 1.15))
    S.camera((0, 0, -0.42), 6.0, (-7, 8), (9, 9), lens=50); S.tag("BARCO: 5 KG", lambda t: (0.24, 0.1, -0.30), 0.05, side=0, big=True, color="naranja", dy=0.118); S.tag(lambda t: f"AGUA: {kg(t):.0f} KG", lambda t: (xb, 0.34, -1.48), 0.05, side=0, big=True, color="azul", dy=0.128); S.tag("PESAN LO MISMO", lambda t: (0.30, 0.3, -1.05), tb + 0.05, side=0, color="verde", dy=0.078)


def vapor4(S, C, lados=(-1, 1)):
    """casetas blancas y cuatro chimeneas sobre un casco largo (trasatlantico de 1912, sin nombre ni marca)."""
    g, F = C.g, C.F; w, v, oc, ne = mat("#f0ece0", 0.55), mat("#ffdf9a", 0.3, emit=2.4), mat("#c98a3c", 0.5), mat("negro", 0.5); B = C.B
    for i, (L, x, h) in enumerate(((1.42, 0.06, 0.055), (1.24, 0.06, 0.055), (1.02, 0.06, 0.050))):
        z = F + 0.028 + 0.058 * i; box((L, 2 * B * (0.86 - 0.10 * i), h), (x, 0, z), w, g, bevel=0.005); [box((0.016, 2 * B * (0.86 - 0.10 * i) + 0.006, 0.018), (x - L / 2 + 0.05 + 0.045 * k, 0, z), v, g, bevel=0) for k in range(int((L - 0.06) / 0.045))]
    [box((0.011, 0.004, 0.011), (-0.72 + 0.052 * k, s * B * (1.004 if k > 3 else 0.985), F - 0.07 - 0.045 * j), v, g, bevel=0) for k in range(4, 33) for j in range(2) for s in lados]; ch = []
    for i in range(4):
        x = -0.34 + 0.265 * i; e = empty("chim", g, (x, 0, F + 0.18), (0, 0.13, 0)); cyl(0.046, 0.26, (0, 0, 0.13), oc, e, "z", 32); cyl(0.047, 0.065, (0, 0, 0.262), ne, e, "z", 32); ch.append(Vector((x + 0.04, 0, F + 0.48)))
    for x in (-0.66, 0.84):
        cyl(0.009, 0.52, (x, 0, F + 0.26), mat("#b98a4a", 0.6), g, "z", 12, r2=0.005)
    return ch


def estrellas_(n, seed, w=5.0, z0=0.0, z1=3.2, y=-5.0):
    r = random.Random(seed); m = mat("#ffffff", 0.5, emit=3.0); [ball(r.uniform(0.006, 0.016), (r.uniform(-w, w), y, r.uniform(z0, z1)), m, None, low=True, n=1) for _ in range(n)]


def e6(S, T, P, w):   # el trasatlantico de cuatro chimeneas cruza la noche
    stage(S, "#1b2b50", 3.0); S.floor_ob.location.z = -3.2; estrellas_(150, 4, 6.5, 0.1, 4.6, -7.0); C = Casco(None, L=2.3, F=0.19, D=0.20, B=0.165, c="#15181f", fondo="#9c2f2a", rake=0.16, popa=0.12, sheer=0.07, mamp=()); CH = vapor4(S, C); [setattr(o, "hide_render", True) for o in (C.bo,)]; M_ = Sea(12.0, 10.0, 210, 170, None, "#1f4f8a", "#153a66", 0.97, (0, -0.6, 0)); b_ = M_.o.data.materials[0].node_tree.nodes["Principled BSDF"]; b_.inputs["Roughness"].default_value = 0.50; b_.inputs["Coat Weight"].default_value = 0.0; b_.inputs["Specular IOR Level"].default_value = 0.22; hu = [(burbujas(8, mat("#aab2c0", 0.95, alpha=0.60), None, 5 + i, 0.060), v) for i, v in enumerate(CH)]; S.light((-1.5, 3.0, 1.4), (0, 0, 0.2), 130, 1.6, (1.0, 0.88, 0.70)); S.light((0.5, 2.4, 2.6), (0, 0, 0), 90, 1.8, (0.7, 0.82, 1.0)); ES = burbujas(44, mat("#e9f4ff", 0.5, emit=0.3), None, 7, 0.022); g0 = C.g

    @S.on
    def f(t):
        C.pone(0.18 - 0.07 * t, 0.012 * math.sin(2.2 * t), 0.012 * math.sin(1.8 * t + 1)); bpy.context.view_layer.update(); M_.set(lambda X, Y: 0.018 * np.sin(5 * X + 2.6 * t + 1.5 * Y) + 0.013 * np.sin(6.5 * Y - 2.2 * t + 2 * X) + 0.008 * np.sin(13 * X - 3 * t), -2.6)
        for bu, v in hu:
            p = g0.matrix_world @ v
            for i, (o, u, a, s, b) in enumerate(bu):
                c = (0.38 * t + i / 8 + 0.1 * u) % 1; o.location = (p.x + 0.62 * c, p.y + 0.04 * b, p.z + 0.26 * c ** 0.8); grow(o, max(0.001, (0.4 + 1.5 * c) * s * math.sin(math.pi * c) ** 0.5))
        for i, (o, u, a, s, b) in enumerate(ES):   # estela en la proa y a los lados
            c = (0.9 * t + u) % 1; sd = 1 if i % 2 else -1; o.location = (g0.location.x - 1.05 + 1.5 * c, sd * (0.03 + 0.20 * min(1, 2.6 * c) ** 0.6 + 0.06 * c + 0.02 * a), 0.015); grow(o, s * (1 - c) * 0.9)
    S.camera((0, 0, -0.04), 5.3, (-46, -35), (11, 11), lens=50); S.tag("52,310 TONELADAS", lambda t: (0, 0.2, 0.0), w("50") - 0.15, side=0, big=True, dy=0.19)


def e7(S, T, P, w):   # seis rajadas; entra el agua, sale el aire y la proa se hunde
    stage(S, "#1b2b50", 2.6); S.floor_ob.location.z = -3.3; estrellas_(90, 6, 4.5, 0.9, 3.6, -5.0); us = (0.155, 0.265, 0.375, 0.485, 0.595, 0.705, 0.815); C = Casco(None, L=2.10, F=0.26, D=0.30, B=0.24, c="#15181f", fondo="#9c2f2a", rake=0.18, popa=0.12, sheer=0.08, mamp=us); vapor4(S, C, ()); C.abre(1.0); M_ = Mar(3.4, 2.4, 260, None, -3.2, 0, -1.8, top="#3f86c4"); S.light((-1.2, 2.8, 1.0), (0, 0, 0), 90, 1.4, (1.0, 0.9, 0.78)); S.light((0.0, 1.8, -1.3), (0, 0, -1.2), 26, 1.6, (0.6, 0.85, 1.0)); nd = 150; IN = [malla(24, 1, agua_mat("#4fb2f2", "#1b6fb5", 0.1, -0.5)) for _ in range(6)]; ub = (0.03,) + us[:6]; uf = us[:6]; uc = (0.03,) + us[:5]
    r = random.Random(5); hi = empty("hielo", None, (-1.28, -0.62, 0.0)); mh = mat("#dff1fb", 0.35, coat=0.6); [ball(q, (x, y, z), mh, hi, (1, 0.9, 1.25), low=True, n=1) for q, x, y, z in ((0.42, 0, 0, 0.12), (0.30, 0.22, 0.1, -0.05), (0.26, -0.25, 0, 0.0), (0.20, 0.05, 0, 0.55))]; RA = []
    for k in range(6):
        u0, u1 = uc[k] + 0.025, uf[k] - 0.025; p = [C.Pz(u0 + (u1 - u0) * j / 5, -0.17 + 0.012 * (-1) ** j) for j in range(6)]; RA.append(tube([(float(a[0]), float(a[1]) * 0.90 if k else -0.03, -0.17 + 0.012 * (-1) ** j) for j, a in enumerate(p)], 0.008, mat("#ff4b3a", 0.4, emit=4.0), C.g, smooth_path=False))
    JE = burbujas(54, mat("#a5dcff", 0.2, emit=0.4), None, 3, 0.017); AI = burbujas(48, mat("#eefaff", 0.2, emit=1.2, alpha=0.85), None, 9, 0.021); ta = w("agua") - 0.55; cu = empty("m2", None)

    @S.on
    def f(t):
        k = smooth((t - 0.1) / (T + 0.6)); a = 0.17 * k ** 1.4 ; C.pone(0.12, 0.0 - 0.16 * k ** 1.3 + 0.006 * math.sin(3 * t), a); bpy.context.view_layer.update(); sup = lambda X, Y: 0.018 * np.sin(4.2 * X + 3.0 * t + 1.5 * Y) + 0.009 * np.sin(9 * X - 2.5 * t); M_.set(sup, C.perfil, C.medio); mw = C.g.matrix_world; c, n = math.cos(a), math.sin(a); NI = []
        for j, o in enumerate(IN):
                lv = -0.30 + 0.36 * cl((t + 0.35 - 0.10 * j) / (T - 0.1)) ** 0.9 * (1 - 0.05 * j); u = np.linspace(uc[j] if j else 0.0, uf[j], 25); wo = lambda v: (lambda p: (C.x + p[0] * c - p[2] * n, C.z + p[0] * n + p[2] * c))(C.P(u, v + 0 * u, 1)); (x1, z1), (x0, z0) = wo(1.0), wo(0.0); xm = float(np.mean(x1) - C.x); top = C.z + xm * n + lv + 0.010 * np.sin(14 * x1 + 9 * t + j); q = np.clip((top - z1) / (z0 - z1), 0.002, 1); NI.append((float(x1.mean()), float(top.mean()))); mueve(o, np.stack([x1, x1 + (x0 - x1) * q], 1), np.full((25, 2), -0.002), np.stack([z1 + 0.004, z1 + (z0 - z1) * q], 1))
        for i, (o, uu, a_, s, b) in enumerate(JE):   # chorros por las rajadas
            j = i % 6; q = (2.1 * t + uu) % 1; o.location = (NI[j][0] + 0.09 * a_, 0.03, C.z + (NI[j][0] - C.x) * n - 0.17 + 0.10 * q - 0.16 * q * q); grow(o, s * (1 - q) * max(0.01, smooth((t - 0.7) / 0.4)))
        for i, (o, uu, a_, s, b) in enumerate(AI):   # el aire sale hacia arriba
            j = i % 6; q = (0.75 * t + uu) % 1; k2 = smooth((t - ta) / 0.4); o.location = (NI[j][0] + 0.07 * a_ + 0.02 * math.sin(7 * t + i), 0.27, NI[j][1] + 0.02 + 0.62 * q); v = k2 * math.sin(math.pi * q); grow(o, s * v); o.hide_render = v <= 0.02
        hi.location = (-1.30 - 0.05 * t, -0.75, 0.01 * math.sin(2 * t))
    S.camera((0, 0, -0.30), 6.0, (-9, 8), (7, 7), lens=50); L = lambda t: (-0.25, 0.1, -0.42); S.tag("6 RAJADAS: 1 M² EN TOTAL", L, 0.06, t1=ta + 0.02, side=0, big=True, color="rojo", dy=0.170); S.tag("ENTRA AGUA, SALE AIRE", L, ta + 0.10, side=0, big=True, color="azul", dy=0.170)


def e8(S, T, P, w):   # la marca de carga en el costado: suben cajas, el barco baja y el agua tapa la linea
    stage(S, "azul", 2.3); S.floor_ob.location.z = -3.3; g = empty("costado"); me, mb, bl = mat("#2b4a72", 0.45, 0.15, coat=0.4), mat("#c23b34", 0.5, 0.1, coat=0.3), mat("#ffffff", 0.5, emit=0.35); zl = -0.36
    box((3.4, 0.5, 0.95), (0, -0.35, zl + 0.475 + 0.04), me, g, bevel=0.0); box((3.4, 0.5, 4.2), (0, -0.352, zl - 2.1 + 0.04), mb, g, bevel=0.0); box((3.4, 0.56, 0.06), (0, -0.35, zl + 1.0), mat("#f4f5f7", 0.5), g, bevel=0.01); [cyl(0.012, 0.012, (-1.6 + 0.16 * i, -0.095, z), mat("#223c5e", 0.5, 0.3), g, "y", 12) for i in range(21) for z in (zl + 0.50, zl + 0.88)]; R = 0.30; lathe([(R, 0.012), (R, -0.012), (R - 0.055, -0.012), (R - 0.055, 0.012)], bl, g, 64, at=(0.30, -0.088, zl)); box((0.92, 0.024, 0.058), (0.30, -0.086, zl), bl, g, bevel=0); xs = -0.48; box((0.045, 0.024, 0.66), (xs, -0.088, zl + 0.10), bl, g, bevel=0)
    for z, L_ in ((0.43, -0.30), (0.22, -0.30), (0.0, -0.30), (-0.20, -0.30)):
        box((0.30, 0.024, 0.042), (xs - 0.15, -0.087, zl + z), bl, g, bevel=0)
    K = ["#e07a3f", "#e8c547", "#5aa866", "#c9504f", "#8a93a5", "#3f8fd0"]; CA = []
    for i in range(6):
        e = empty("caja", g); box((0.52, 0.42, 0.24), (0, 0, 0), mat(K[i], 0.55), e, bevel=0.01); [box((0.016, 0.008, 0.19), (-0.20 + 0.08 * q, 0.212, 0), mat("#22303f", 0.7, alpha=0.4), e, bevel=0) for q in range(6)]; CA.append((e, 0.56 - 0.56 * (i % 3), zl + 1.03 + 0.12 + 0.25 * (i // 3), 0.05 + 0.27 * i))
    M_ = Sea(3.6, 1.2, 160, 12, None, "#6cc4f5", "#3f97d8", 0.55, (0, 0.50, 0.0)); tt = w("tapa") - 0.10; AL = mat("rojo", 0.4, emit=1.5); ar = lathe([(R + 0.06, 0.012), (R + 0.06, -0.012), (R + 0.02, -0.012), (R + 0.02, 0.012)], AL, g, 64, at=(0.30, -0.080, zl)); ZW = -0.62; PE = [(fish(None, (0, 0, 0), 0.22, c), i) for i, c in enumerate(("naranja", "amarillo"))]

    @S.on
    def f(t):
        q = smooth((t + 0.2) / (tt + 0.25)); z = 0.15 - 0.55 * q + 0.018 * math.sin(5 * t) * (1 - 0.4 * q); g.location = (0, 0, z); g.rotation_euler = (0, 0.012 * math.sin(2.3 * t), 0); M_.set(lambda X, Y: ZW + 0.20 + 0.020 * np.sin(4.5 * X + 3.6 * t + 1.2 * Y) + 0.010 * np.sin(9 * X - 3 * t), -4.6)
        for e, x, zz, t0 in CA:
            k = smooth((t - t0) / 0.24); e.location = (x, -0.34, zz + 0.04 * (1 - k)); grow(e, max(0.001, k)); hid(e, k <= 0.01)
        ar.hide_render = not (t > tt and math.sin(13 * (t - tt)) > -0.3)
        for o, i in PE:
            o.location = (1.3 - ((0.5 + 0.1 * i) * t + 0.8 + 1.1 * i) % 2.7, 1.15, -1.45 - 0.28 * i); o.rotation_euler = (0, 0, 0.18 * math.sin(9 * t + i))
    S.camera((0, 0, -0.34), 6.2, (9, -8), (5, 5), lens=50); L = lambda t: (0.30, 0.0, zl + g.location.z - 0.30); S.tag("MARCA DE CARGA", L, 0.06, t1=tt - 0.04, side=0, big=True, dy=0.165); S.tag("SOBRECARGADO", L, tt + 0.04, side=0, big=True, color="rojo", dy=0.165)


def bucle(S, T, P, w):
    toma(S, -T, T)
