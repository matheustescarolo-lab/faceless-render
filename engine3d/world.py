"""La Tierra en 3D con fronteras reales (Natural Earth): globo con relieve, mapa de Mercator exacto y la transicion entre los dos.
Convencion: se mira desde +Y; el este queda a la derecha de la pantalla (x negativa)."""
import json
import math
from pathlib import Path

from forge import *  # noqa: F403
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

DATA = json.loads((Path(__file__).parent / "data_countries.json").read_text(encoding="utf-8"))
AFRICA = set("DZA AGO BEN BWA BFA BDI CMR CAF TCD COG COD CIV DJI EGY GNQ ERI ETH GAB GMB GHA GIN GNB KEN LSO LBR LBY MDG MWI MLI MRT MAR MOZ NAM NER NGA RWA SEN SLE SOM SOL ZAF SSD SDN SWZ TZA TGO TUN UGA ESH SAH ZMB ZWE SDS".split())
LAND = ["#7fae63", "#93b86c", "#a9c077", "#c2b878", "#8fae79", "#b7c98a", "#d0bf86"]
CITY = {"Los Ángeles": (34.05, -118.24), "París": (48.86, 2.35), "Ciudad de México": (19.43, -99.13), "Madrid": (40.42, -3.70), "Nueva York": (40.71, -74.0), "Tokio": (35.68, 139.69)}


def merc(la):
    return np.log(np.tan(np.pi / 4 + np.clip(la, math.radians(-72), math.radians(81)) / 2))


def texture(w=4096, sea="#2b6cb0", paper=False, hi=()):
    """equirectangular; devuelve (imagen, mascara de tierra)."""
    h = w // 2; im = Image.new("RGB", (w, h), "#e9d8ae" if paper else sea); mk = Image.new("L", (w, h), 0); d, dm = ImageDraw.Draw(im), ImageDraw.Draw(mk)
    P = lambda q: [((x + 180) / 360 * w, (90 - y) / 180 * h) for x, y in q]
    for i, c in enumerate(DATA):
        f = "#f4f8fb" if c["iso"] in ("GRL", "ATA") else LAND[(i * 7 + len(c["en"])) % len(LAND)]
        if paper:
            f = ["#c9a25f", "#bb8f4f", "#d3b071", "#b0854a"][(i * 5) % 4]
        if hi:
            f = "#ff8a2a" if c["iso"] in hi else "#b9c4cf"
        for r in c["r"]:
            p = P(r)
            if len(p) > 2:
                d.polygon(p, fill=f); d.line(p + [p[0]], fill="#5b7a4c" if not paper else "#7a5a2c", width=2); dm.polygon(p, fill=255)
    return im, mk


class Earth:
    """c = 1 globo de radio 1; c = 0 mapa plano de Mercator (ancho 2*pi)."""

    def __init__(self, parent=None, lon0=-55, lon=(-180, 180), lat=(-90, 90), n=(420, 230), relief=0.014, paper=False, sea="#2b6cb0", c=1.0, back=True, at=(0, 0, 0), hi=()):
        self.g = empty("tierra", parent, at); self.lon0, self.relief = math.radians(lon0), relief
        im, mk = texture(paper=paper, sea=sea, hi=hi); W_, H_ = im.size
        m = np.asarray(mk.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
        lo = np.radians(np.linspace(*lon, n[0] + 1)); la = np.radians(np.linspace(*lat, n[1] + 1)); self.LO, self.LA = [a.ravel() for a in np.meshgrid(lo, la)]
        u, v = (self.LO + np.pi) / TAU, (self.LA + np.pi / 2) / np.pi
        self.H = m[np.clip(((1 - v) * (H_ - 1)).astype(int), 0, H_ - 1), np.clip((u * (W_ - 1)).astype(int), 0, W_ - 1)] * relief
        a, b = n[0] + 1, n[1]; q = (np.arange(b)[:, None] * a + np.arange(n[0])[None]).ravel(); F = np.stack([q + 1, q, q + a, q + a + 1], 1)
        me = bpy.data.meshes.new("tierra"); me.vertices.add(len(self.LO)); me.loops.add(F.size); me.polygons.add(len(F))
        me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
        me.update(calc_edges=True); uv = me.uv_layers.new(name="uv"); uv.data.foreach_set("uv", np.stack([u[F.ravel()], v[F.ravel()]], 1).ravel().astype(np.float32))
        me.polygons.foreach_set("use_smooth", [True] * len(F))
        p = Path(f"/tmp/earth_{'p' if paper else 'c'}{len(hi)}_{sea[1:]}.png"); im.save(p); bi = bpy.data.images.load(str(p))
        mt = bpy.data.materials.new("tierra"); mt.use_nodes = True; nt = mt.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bi; bs = nt.nodes["Principled BSDF"]
        nt.links.new(t.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.55; me.materials.append(mt)
        self.o = link(bpy.data.objects.new("tierra", me), self.g); self.me = me; self.shape(c)

    def pt(self, lo, la, h=0.0, c=None):
        """(lon, lat en radianes, altura) -> posicion en la forma actual. Acepta arreglos."""
        c = max(1e-4, self.c if c is None else c); s = c * c * (3 - 2 * c); l = np.asarray(lo) - self.lon0; l = (l + np.pi) % TAU - np.pi if c > 0.999 else l; la = np.asarray(la)
        kr = 1 + (np.cos(la) - 1) * s; off = np.cos(la) * s
        P = np.stack([-np.sin(c * l) / c * kr, (np.cos(c * l) - 1) / c * kr + off, merc(la) * (1 - s) + np.sin(la) * s], -1)
        N = np.stack([-np.sin(c * l) * (1 + (np.cos(la) - 1) * s), np.cos(c * l) * (1 + (np.cos(la) - 1) * s), np.sin(la) * s], -1); N = N / np.linalg.norm(N, axis=-1, keepdims=True)
        return P + N * np.asarray(h)[..., None], N

    def shape(self, c):
        self.c = c; P, _ = self.pt(self.LO, self.LA, self.H); self.me.vertices.foreach_set("co", P.ravel().astype(np.float32)); self.me.update()

    def city(self, name, h=0.0):
        la, lo = CITY[name]; P, N = self.pt(math.radians(lo), math.radians(la), h); return Vector(P), Vector(N)

    def path(self, a, b, kind="gc", n=90, h=0.03, lift=0.0):
        """'gc' = circulo maximo (lo mas corto); 'rumbo' = recta en el mapa de Mercator. Devuelve puntos y normales."""
        (la1, lo1), (la2, lo2) = [tuple(math.radians(v) for v in CITY[k]) for k in (a, b)]; k = np.linspace(0, 1, n)
        if kind == "gc":
            v = lambda la, lo: np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
            A, B = v(la1, lo1), v(la2, lo2); w = math.acos(A @ B); V = (np.sin((1 - k) * w)[:, None] * A + np.sin(k * w)[:, None] * B) / math.sin(w)
            la, lo = np.arcsin(V[:, 2]), np.unwrap(np.arctan2(V[:, 1], V[:, 0]))
        else:
            y = np.asarray([merc(np.array(la1)), merc(np.array(la2))]); ym = y[0] + (y[1] - y[0]) * k; la, lo = 2 * np.arctan(np.exp(ym)) - np.pi / 2, lo1 + (lo2 - lo1) * k
        self.last = (lo, la)
        return self.pt(lo, la, h + lift * np.sin(np.pi * k))

    def pin(self, name, color="rojo", s=1.0):
        P, N = self.city(name, self.relief); g = empty("pin", self.g, P); g.rotation_mode = "QUATERNION"; g.rotation_quaternion = N.to_track_quat("Z", "Y"); g.scale = (s, s, s)
        cyl(0.006, 0.09, (0, 0, 0.045), steel(), g, "z", 12); ball(0.026, (0, 0, 0.10), mat(color, 0.3, coat=0.6), g); return g


def km(a, b, kind="gc"):
    """distancia real en km (radio medio 6371): circulo maximo o loxodromica."""
    (la1, lo1), (la2, lo2) = [tuple(math.radians(v) for v in CITY[k]) for k in (a, b)]
    if kind == "gc":
        return 6371 * math.acos(math.sin(la1) * math.sin(la2) + math.cos(la1) * math.cos(la2) * math.cos(lo2 - lo1))
    dpsi = float(merc(np.array(la2)) - merc(np.array(la1))); q = (la2 - la1) / dpsi if abs(dpsi) > 1e-9 else math.cos(la1)
    return 6371 * math.hypot(la2 - la1, q * (lo2 - lo1))


def ribbon(pts, r, m, parent=None):
    """tubo que se puede ir dibujando: devuelve fn(k) con k de 0 a 1."""
    o = tube([tuple(p) for p in pts], r, m, parent, smooth_path=False, n=3); o.data.bevel_factor_mapping_start = o.data.bevel_factor_mapping_end = "SPLINE"

    def f(k, k0=0.0):
        o.data.bevel_factor_start, o.data.bevel_factor_end = max(0.0, k0), max(0.0005, min(1.0, k)); o.hide_render = k <= 0.001
    f.o = o
    return f


def ride(o, P, N, k, bank=0.0):
    """pone un objeto (nariz hacia -X, arriba +Z) sobre la ruta en la fraccion k, mirando hacia donde va."""
    n = len(P); f = cl(k) * (n - 1); i = min(n - 2, int(f)); q = f - i
    p = Vector(P[i]).lerp(Vector(P[i + 1]), q); up = Vector(N[i]).lerp(Vector(N[i + 1]), q).normalized()
    j0, j1 = max(0, i - 2), min(n - 1, i + 3); d = (Vector(P[j1]) - Vector(P[j0])).normalized(); d = (d - up * d.dot(up)).normalized(); y = up.cross(-d)
    o.matrix_local = Matrix.Translation(p) @ Matrix((-d, y, up)).transposed().to_4x4() @ Matrix.Rotation(bank, 4, "X") @ Matrix.Scale(o.get("esc", 1.0), 4)


def slab(pts, depth, m, parent=None):
    """pieza maciza de cualquier contorno (aunque se toque a si mismo). Plano XZ, grosor en Y."""
    from mathutils.geometry import delaunay_2d_cdt
    V, _, F, *_r = delaunay_2d_cdt([Vector(p) for p in pts], [], [list(range(len(pts)))], 1, 1e-5); n = len(V)
    cnt = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            cnt[(a, b)] = 1
    side = [(a, b, b + n, a + n) for a, b in cnt if (b, a) not in cnt]
    return mesh("pieza", [(v.x, depth / 2, v.y) for v in V] + [(v.x, -depth / 2, v.y) for v in V], [tuple(f) for f in F] + [tuple(i + n for i in f[::-1]) for f in F] + side, m, parent)


def region(isos, k=1.0, proj=None, depth=0.05, m=None, parent=None):
    """pais o continente como pieza maciza con su AREA real (proyeccion equivalente de Lambert centrada en el)."""
    R = [r for c in DATA if c["iso"] in isos for r in c["r"] if len(r) > 5]
    A = lambda r: abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2
    big = max(R, key=A); lo0, la0 = (np.mean([p[i] for r in R for p in r]) for i in (0, 1)); lo0, la0 = math.radians(lo0), math.radians(la0)
    g = empty("region", parent)

    def f(lo, la):
        lo, la = math.radians(lo), math.radians(la)
        if proj == "merc":
            return -(lo - lo0) * k, (float(merc(np.array(la))) - float(merc(np.array(la0)))) * k
        q = math.sqrt(2 / (1 + math.sin(la0) * math.sin(la) + math.cos(la0) * math.cos(la) * math.cos(lo - lo0)))
        return -q * math.cos(la) * math.sin(lo - lo0) * k, q * (math.cos(la0) * math.sin(la) - math.sin(la0) * math.cos(la) * math.cos(lo - lo0)) * k
    for r in R:
        if A(r) < A(big) * 0.0006:
            continue
        slab([f(*p) for p in (r[:-1] if r[0] == r[-1] else r)], depth, m, g)
    return g


def airliner(parent=None, body="#f2f4f7", accent="naranja", tail="naranja", s=1.0, gear=False):
    """avion de pasajeros (largo ~ 2 unidades). Nariz hacia -X, alas en Y."""
    g = empty("avion", parent); g.scale = (s, s, s); g["esc"] = s; B = mat(body, 0.28, 0.05, coat=0.6); A = mat(accent, 0.3, 0.1, coat=0.5); D = mat("#2b313c", 0.35, 0.4); M_ = steel("#c3c9d2"); G = mat("#0f1a2b", 0.08, 0.3, coat=1.0)
    loft([(-1.0, -0.028, 0.012, 0.012), (-0.975, -0.022, 0.045, 0.042), (-0.92, -0.012, 0.078, 0.075), (-0.82, -0.002, 0.104, 0.104), (-0.68, 0, 0.115, 0.117), (0.35, 0, 0.115, 0.117), (0.58, 0.018, 0.097, 0.097), (0.80, 0.045, 0.058, 0.062), (0.97, 0.070, 0.022, 0.026), (1.0, 0.074, 0.010, 0.012)], B, g, 28, 1)
    for y in (-1, 1):       # franja, ventanillas, puertas y cabina
        box((1.18, 0.004, 0.014), (-0.16, y * 0.1135, -0.018), A, g, bevel=0)
        for k in range(26):
            if k not in (6, 17):
                box((0.017, 0.006, 0.026), (-0.70 + k * 0.045, y * 0.1125, 0.022), G, g, bevel=0.004)
        for x in (-0.80, -0.43, 0.065, 0.50):
            box((0.036, 0.005, 0.078), (x, y * (0.1085 if x in (-0.80, 0.50) else 0.1125), 0.005), M_, g, bevel=0.004)
    for y, r, w in ((0.028, 0.18, 0.046), (-0.028, -0.18, 0.046), (0.068, 0.75, 0.036), (-0.068, -0.75, 0.036)):
        box((0.045, w, 0.03), (-0.905 + abs(y) * 0.4, y, 0.047 - abs(y) * 0.12), G, g, rot=(0, -0.72, r), bevel=0.004)

    def wing(root, tip, thick, m, vert=False):
        """root/tip: (x_ataque, x_salida, envergadura, altura)."""
        V = []; n = 10
        for (x0, x1, y, z), th in ((root, thick), (tip, thick * 0.45)):
            for k in range(n):
                a = TAU * k / n; cx = (x0 + x1) / 2 - math.cos(a) * (x1 - x0) / 2; tz = math.sin(a) * th * (0.55 + 0.45 * math.cos(a))
                V.append((cx, tz, z + y) if vert else (cx, y, z + tz))
        F = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        return mesh("ala", V, F, m, g, sm=True, bevel=0.002)
    for y in (-1, 1):
        wing((-0.24, 0.17, y * 0.08, -0.055), (0.20, 0.32, y * 0.92, 0.035), 0.030, B); wing((0.20, 0.315, y * 0.915, 0.033), (0.28, 0.34, y * 0.965, 0.135), 0.013, A)
        wing((0.70, 0.90, y * 0.04, 0.07), (0.89, 0.98, y * 0.345, 0.095), 0.014, B)
        e = empty("motor", g, (-0.10, y * 0.335, -0.108))
        lathe([(0.052, 0.135), (0.060, 0.125), (0.066, 0.06), (0.062, -0.06), (0.046, -0.13), (0.040, -0.13), (0.046, 0.03), (0.047, 0.125)], B, e, 32, rot=(0, 0, math.pi / 2)); lathe([(0.0525, 0.137), (0.0605, 0.127), (0.0615, 0.110), (0.0475, 0.110)], M_, e, 32, rot=(0, 0, math.pi / 2))
        cyl(0.046, 0.01, (-0.055, 0, 0), D, e, "x", 28); fan = empty("fan", e, (-0.068, 0, 0))
        for k in range(14):
            a = TAU * k / 14; box((0.003, 0.012, 0.034), (0, 0.028 * math.sin(a), 0.028 * math.cos(a)), M_, fan, rot=(-a, 0.5, 0), bevel=0)
        ball(0.013, (-0.075, 0, 0), D, e, (1.5, 1, 1)); cyl(0.028, 0.10, (0.13, 0, 0), D, e, "x", 24, r2=0.010); box((0.16, 0.010, 0.055), (0.02, 0, 0.078), B, e, bevel=0.003)
        g[f"f{y}"] = fan.name
    wing((0.62, 0.90, 0.055, 0.0), (0.90, 1.02, 0.40, 0.0), 0.017, mat(tail, 0.3, 0.1, coat=0.5), vert=True)
    if gear:
        for x, y in ((-0.72, 0), (0.06, 0.09), (0.06, -0.09)):
            cyl(0.008, 0.11, (x, y, -0.155), M_, g, "z", 12)
            for q in (-0.016, 0.016):
                cyl(0.030, 0.018, (x, y + q, -0.21), mat("goma", 0.8), g, "y", 24, 0.004)
    return g


def fans(g, t, v=2.3):
    for y in (-1, 1):
        bpy.data.objects[g[f"f{y}"]].rotation_euler = (t * v * TAU / 1.0 % TAU, 0, 0)


def cloud(at, s, parent=None, m=None, seed=1):
    import random
    r = random.Random(seed); g = empty("nube", parent, at); m = m or mat("#ffffff", 0.9)
    for k in range(7):
        x = (k - 3) * 0.30 + r.uniform(-0.08, 0.08); q = (0.42 - abs(k - 3) * 0.075) * r.uniform(0.85, 1.12); ball(q, (x, r.uniform(-0.16, 0.16), q * 0.45), m, g, (1, 0.9, 0.78), n=3)
    g.scale = (s, s, s); return g
