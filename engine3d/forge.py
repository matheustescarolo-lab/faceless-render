"""Forja 3D: herramientas de modelado por codigo (Blender/bpy) para los Shorts con voz.

Todo se mueve con funciones del tiempo (pose(t)), sin keyframes: la escena entera es una funcion exacta de t, asi que cada cuadro se
puede renderizar en una maquina distinta y la camara nunca salta."""
from __future__ import annotations

import math

import bpy  # primero bpy: registra bmesh y mathutils
import bmesh
from mathutils import Matrix, Vector

FPS = 24
TAU = math.tau


# ---------------------------------------------------------------- tiempo
def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = cl(x)
    return x * x * (3 - 2 * x)


def ramp(t, a, b):
    return smooth((t - a) / max(1e-6, b - a))


def lerp(a, b, k):
    return a + (b - a) * k


def pop(t, t0, d=0.45):
    """aparece con un rebote chico."""
    k = cl((t - t0) / d)
    return 0.0 if k <= 0 else 1 + 1.9 * (k - 1) ** 3 + 0.9 * (k - 1) ** 2 if k < 1 else 1.0


# ---------------------------------------------------------------- materiales
def srgb(h):
    if isinstance(h, str):
        h = h.lstrip("#")
        h = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in h)


PAL = {"naranja": "#ff7a1a", "acero": "#aeb6c2", "hierro": "#59616e", "negro": "#1b1e25", "goma": "#17181c", "blanco": "#f3f1ea", "rojo": "#e5383b", "azul": "#2f7de1",
       "amarillo": "#ffc233", "verde": "#3fb56b", "laton": "#d9a441", "cobre": "#c8703c", "madera": "#a8713f", "piedra": "#8b8f98", "asfalto": "#33363f", "pasto": "#5f9e52",
       "agua": "#3f9be8", "hielo": "#cfeeff", "piel": "#e8b48c", "rosa": "#f08aa0", "morado": "#7d5ad6", "crema": "#f3dfb8", "tierra": "#7a5238"}
_M: dict = {}


def mat(color, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0):
    k = (color, rough, metal, emit, alpha, coat)
    if k in _M:
        return _M[k]
    m = bpy.data.materials.new(str(color))
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = (*srgb(PAL.get(color, color)), 1)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = c, emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    _M[k] = m
    return m


def steel(c="acero"):
    return mat(c, 0.32, 0.75)


# ---------------------------------------------------------------- piezas
def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def empty(name="grupo", parent=None, at=(0, 0, 0), rot=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, None), parent)
    o.location, o.rotation_euler = at, rot
    return o


def mesh(name, verts, faces, m=None, parent=None, sm=False, bevel=0.0, sub=0, at=(0, 0, 0), rot=(0, 0, 0), seg=2):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if m:
        me.materials.append(m)
    o = link(bpy.data.objects.new(name, me), parent)
    o.location, o.rotation_euler = at, rot
    return finish(o, sm, bevel, sub, seg)


def finish(o, sm=False, bevel=0.0, sub=0, seg=2):
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.limit_method, b.angle_limit = bevel, seg, "ANGLE", 0.6
    if sub:
        s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = sub
    if sm or sub:
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    if bevel:   # cantos suaves, caras planas
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        w = o.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True
    return o


def box(size, at=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), bevel=0.01):
    x, y, z = (s / 2 for s in size)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    return mesh("caja", v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, parent, bevel=bevel, at=at, rot=rot)


def _bm(name, fn, m, parent, at, rot, sm, bevel=0.0, seg=2):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); fn(bm); bm.to_mesh(me); bm.free()
    if m:
        me.materials.append(m)
    o = link(bpy.data.objects.new(name, me), parent); o.location, o.rotation_euler = at, rot
    return finish(o, sm, bevel, 0, seg)


def cyl(r, h, at=(0, 0, 0), m=None, parent=None, axis="z", n=32, bevel=0.0, r2=None):
    rot = {"z": (0, 0, 0), "y": (math.pi / 2, 0, 0), "x": (0, math.pi / 2, 0)}[axis]
    o = _bm("cil", lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h), m, parent, at, rot, False, bevel or min(r, h) * 0.04)
    return o


def ball(r, at=(0, 0, 0), m=None, parent=None, scale=(1, 1, 1), low=False, n=2):
    o = _bm("bola", lambda b: bmesh.ops.create_icosphere(b, subdivisions=n if low else 4, radius=r), m, parent, at, (0, 0, 0), not low)
    o.scale = scale
    return o


def tube(pts, r, m=None, parent=None, closed=False, smooth_path=True, n=6, at=(0, 0, 0)):
    """tubo por puntos (chasis, escape, cables, venas)."""
    cu = bpy.data.curves.new("tubo", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = r, n, 10, True
    if smooth_path and len(pts) > 2:
        s = cu.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
        for p, q in zip(s.bezier_points, pts):
            p.co = q; p.handle_left_type = p.handle_right_type = "AUTO"
    else:
        s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts):
            p.co = (*q, 1)
    s.use_cyclic_u = closed
    if m:
        cu.materials.append(m)
    o = link(bpy.data.objects.new("tubo", cu), parent); o.location = at
    return o


def plate(loops, depth, m=None, parent=None, bevel=0.0, at=(0, 0, 0), rot=(0, 0, 0)):
    """placa recortada: primer contorno = silueta, los demas = agujeros. En el plano XZ, grosor en Y."""
    cu = bpy.data.curves.new("placa", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = max(0.0, depth / 2 - bevel); cu.bevel_depth, cu.bevel_resolution = bevel, 1
    for lp in loops:
        s = cu.splines.new("POLY"); s.points.add(len(lp) - 1)
        for p, (x, z) in zip(s.points, lp):
            p.co = (x, z, 0, 1)
        s.use_cyclic_u = True
    if m:
        cu.materials.append(m)
    o = bpy.data.objects.new("placa", cu)
    dg = None
    g = empty("placa", parent, at, rot)
    link(o, g); o.rotation_euler = (math.pi / 2, 0, 0)
    return g


def circle(r, n=40, cx=0.0, cz=0.0, a0=0.0):
    return [(cx + r * math.cos(a0 + TAU * k / n), cz + r * math.sin(a0 + TAU * k / n)) for k in range(n)]


def loft(secs, m=None, parent=None, n=16, sub=1, at=(0, 0, 0), rot=(0, 0, 0), sm=True):
    """superficie por secciones a lo largo de X: (x, z_centro, medio_ancho_y, medio_alto_z[, exponente[, y]]). Tanques, asientos, carrocerias, organos."""
    V, F = [], []
    for s in secs:
        x, zc, hw, hh = s[:4]; e = s[4] if len(s) > 4 else 2.4; yc = s[5] if len(s) > 5 else 0.0
        for k in range(n):
            a = TAU * k / n; ca, sa = math.cos(a), math.sin(a)
            V.append((x, yc + hw * math.copysign(abs(ca) ** (2 / e), ca), zc + hh * math.copysign(abs(sa) ** (2 / e), sa)))
    for i in range(len(secs) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            F.append((a, b, b + n, a + n))
    F.append(tuple(range(n - 1, -1, -1))); F.append(tuple(range((len(secs) - 1) * n, len(secs) * n)))
    return mesh("loft", V, F, m, parent, sm=sm, sub=sub, at=at, rot=rot)


def lathe(prof, m=None, parent=None, n=48, at=(0, 0, 0), rot=(0, 0, 0), sm=True, closed=True):
    """torno alrededor del eje Y: perfil [(radio, y)]. Llantas, neumaticos, frascos, columnas."""
    prof = [(max(r, 0.0006), y) for r, y in prof]   # radio 0 exacto = caras sin area: normal invalida y a veces la pieza sale negra
    V, F = [], []; k = len(prof)
    for j in range(n):
        a = TAU * j / n
        V += [(r * math.cos(a), y, r * math.sin(a)) for r, y in prof]
    for j in range(n):
        for i in range(k if closed else k - 1):
            a, b = j * k + i, j * k + (i + 1) % k
            c, d = ((j + 1) % n) * k + (i + 1) % k, ((j + 1) % n) * k + i
            F.append((a, b, c, d))
    o = mesh("torno", V, F, m, parent, at=at, rot=rot)
    if sm:
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=0.7)
    return o


# ---------------------------------------------------------------- engranes y cadena (geometria exacta)
PITCH = 0.0159     # paso real de cadena 520/525/530, en metros


def r_pitch(n, p=PITCH):
    return p / (2 * math.sin(math.pi / n))


def sprocket_profile(n, p=PITCH, worn=0.0, rr=None):
    """silueta de pinon/corona: asientos redondos para los rodillos y dientes entre ellos. worn 0..1 = dientes gastados tipo aleta de tiburon."""
    R, rr = r_pitch(n, p), rr or p * 0.33
    if worn:                 # valle ancho y punta delgada cargada hacia un lado, como se gastan de verdad
        lo, hi = R - rr * 1.35, R + p * 0.24
        return [((lo + (hi - lo) * h) * math.cos(b), (lo + (hi - lo) * h) * math.sin(b)) for k in range(n) for j in range(22)
                for u in (j / 22,) for h in (math.sin(math.pi * u ** (1 + 1.1 * worn)) ** (1.0 + 4.5 * worn),) for b in (TAU * (k + u) / n,)]
    tip = R + p * 0.36
    out = []
    for k in range(n):
        a = TAU * k / n
        cx, cz = R * math.cos(a), R * math.sin(a)
        for j in range(7):   # asiento del rodillo: semicirculo hacia el centro
            b = a + math.pi + math.radians(lerp(78, -78, j / 6))
            out.append((cx + rr * math.cos(b), cz + rr * math.sin(b)))
        for f, rad in ((0.36, R + p * 0.12), (0.45, tip), (0.55, tip), (0.64, R + p * 0.12)):
            b = a + TAU / n * f
            out.append((rad * math.cos(b), rad * math.sin(b)))
    return sorted(out, key=lambda q: math.atan2(q[1], q[0]) % TAU)


def sprocket(n, m, parent=None, thick=0.0075, hub=None, holes=0, at=(0, 0, 0), worn=0.0, bore=None, mark=None):
    R = r_pitch(n); g = empty(f"rueda{n}", parent, at)
    loops = [sprocket_profile(n, worn=worn)]
    bore = bore or (R * 0.62 if n > 25 else R * 0.32)
    loops.append(circle(bore, 40))
    if holes:
        rm = (R - PITCH * 0.55 + bore) / 2; hr = (R - PITCH * 0.55 - bore) * 0.30
        loops += [circle(hr, 20, rm * math.cos(TAU * (k + 0.5) / holes), rm * math.sin(TAU * (k + 0.5) / holes)) for k in range(holes)]
    plate(loops, thick, m, g, bevel=0.0009)
    if mark:   # diente pintado, para contar vueltas a simple vista
        a = TAU / n * 0.5; r0 = R + PITCH * 0.12
        box((PITCH * 0.75, thick * 1.35, PITCH * 0.5), (r0 * math.cos(a), 0, r0 * math.sin(a)), mark, g, rot=(0, -a, 0), bevel=0.001)
    return g


class Chain:
    """Transmision por cadena exacta: los rodillos caen SIEMPRE en los asientos; pinon y corona giran por conteo de eslabones."""

    def __init__(self, n1, n2, c1, c2, p=PITCH):
        """c1/c2: centros (x, z). c2 se corre un poco para que la cadena cierre con numero par de eslabones (asi se tensa una moto real)."""
        self.n1, self.n2, self.p = n1, n2, p
        r1, r2 = r_pitch(n1, p), r_pitch(n2, p)
        self.r1, self.r2 = r1, r2
        ux, uz = c2[0] - c1[0], c2[1] - c1[1]; D = math.hypot(ux, uz); self.phi = math.atan2(uz, ux)

        def links(D):
            g = math.asin((r2 - r1) / D); L = math.sqrt(D * D - (r2 - r1) ** 2)
            return (math.pi - 2 * g) * n1 / TAU + (math.pi + 2 * g) * n2 / TAU + 2 * L / p
        want = 2 * round(links(D) / 2); a, b = D * 0.9, D * 1.1
        for _ in range(60):
            m = (a + b) / 2
            a, b = (m, b) if links(m) < want else (a, m)
        self.D, self.n = (a + b) / 2, want
        self.c1, self.c2 = c1, (c1[0] + self.D * math.cos(self.phi), c1[1] + self.D * math.sin(self.phi))
        self.g = math.asin((r2 - r1) / self.D); self.L = math.sqrt(self.D ** 2 - (r2 - r1) ** 2) / p
        self.w1, self.w2 = (math.pi - 2 * self.g) * n1 / TAU, (math.pi + 2 * self.g) * n2 / TAU   # eslabones abrazados

    def at(self, s):
        """posicion (x, z) del rodillo en la coordenada s (en eslabones). Sentido: tramo superior del pinon... hacia la corona."""
        s %= self.n; f, g = self.phi, self.g
        a_up = f + math.pi / 2 + g            # normal de la tangente superior
        a_dn = f - math.pi / 2 - g
        if s < self.L:                         # tramo de arriba: pinon -> corona
            k = s / self.L
            p1 = (self.c1[0] + self.r1 * math.cos(a_up), self.c1[1] + self.r1 * math.sin(a_up)); p2 = (self.c2[0] + self.r2 * math.cos(a_up), self.c2[1] + self.r2 * math.sin(a_up))
            return lerp(p1[0], p2[0], k), lerp(p1[1], p2[1], k)
        s -= self.L
        if s < self.w2:                        # abraza la corona por fuera (sentido horario visto con x a la derecha)
            a = a_up - s * TAU / self.n2
            return self.c2[0] + self.r2 * math.cos(a), self.c2[1] + self.r2 * math.sin(a)
        s -= self.w2
        if s < self.L:                         # regreso por abajo
            k = s / self.L
            p2 = (self.c2[0] + self.r2 * math.cos(a_dn), self.c2[1] + self.r2 * math.sin(a_dn)); p1 = (self.c1[0] + self.r1 * math.cos(a_dn), self.c1[1] + self.r1 * math.sin(a_dn))
            return lerp(p2[0], p1[0], k), lerp(p2[1], p1[1], k)
        s -= self.L
        a = a_dn - s * TAU / self.n1
        return self.c1[0] + self.r1 * math.cos(a), self.c1[1] + self.r1 * math.sin(a)

    def angles(self, s):
        """angulos (pinon, corona) cuando la cadena avanzo s eslabones, con los asientos justo bajo los rodillos."""
        a_up = self.phi + math.pi / 2 + self.g
        a2 = a_up - (s - self.L) * TAU / self.n2             # el rodillo 0 estaria aqui
        a1 = a_up - s * TAU / self.n1
        return a1, a2

    def build(self, parent=None, m_out=None, m_in=None, m_pin=None, y=0.0, hero=None):
        p = self.p; self.g_ = empty("cadena", parent, (0, y, 0)); self.nodes = []

        def pl(w, th, yy, m, par, hr=0.36, waist=0.7):   # placa de eslabon con cintura
            R = p * hr; pts = []
            for cx, a0 in ((p / 2, -90), (-p / 2, 90)):
                pts += [(cx + R * math.cos(math.radians(a0 + 180 * k / 10)), R * math.sin(math.radians(a0 + 180 * k / 10))) for k in range(11)]
                pts.append((0, math.copysign(R * waist, 1 if a0 < 0 else -1)))
            return plate([pts], th, m, par, bevel=0.0004, at=(0, yy, 0))
        w = 0.0085
        for i in range(self.n):
            g = empty("eslabon", self.g_)
            out = i % 2 == 0
            mm = (hero[1] if hero and i == hero[0] else (m_out if out else m_in))
            off = w / 2 + (0.0034 if out else 0.0016)
            for sg in (-1, 1):
                if i < 2 or (hero and i == hero[0]):
                    q = pl(0, 0.0016, sg * off, mm, g)
                    if i < 2:
                        self.__dict__.setdefault("proto", {})[(i, sg)] = q.children[0].data
                else:                       # malla compartida: rapido y ligero
                    o = link(bpy.data.objects.new("pl", self.proto[(i % 2, sg)]), g); o.location = (0, sg * off, 0); o.rotation_euler = (math.pi / 2, 0, 0)
            cyl(p * 0.32, w * 0.92, (-p / 2, 0, 0), m_pin, g, "y", 14, 0.0003)
            cyl(p * 0.15, w + 0.0098, (-p / 2, 0, 0), m_pin, g, "y", 10, 0.0003)
            self.nodes.append(g)
        return self

    def pose(self, s):
        for i, g in enumerate(self.nodes):
            a, b = self.at(s + i), self.at(s + i + 1)
            g.location = ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)
            g.rotation_euler = (0, -math.atan2(b[1] - a[1], b[0] - a[0]), 0)


def spin(o, a):
    """gira en el plano XZ (eje Y), angulo matematico (antihorario con x derecha, z arriba)."""
    o.rotation_euler = (0, -a, 0)


# ---------------------------------------------------------------- estudio, luz y camara
class Stage:
    """escenario + camara de UN solo movimiento continuo y lento por escena (nunca corta ni se reinicia a media escena)."""

    def __init__(self, back="#16324f", floor=None, key=1.0, samples=16, size=(720, 1280)):
        bpy.ops.wm.read_factory_settings(use_empty=True); _M.clear()
        sc = self.sc = bpy.context.scene
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
        sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
        sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces, sc.cycles.transparent_max_bounces = 4, 2, 2, 6
        sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
        sc.render.use_persistent_data = True
        sc.render.resolution_x, sc.render.resolution_y = size; sc.render.fps = FPS
        sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = (*srgb(back), 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
        self.back, self.floor, self.key, self.poses, self.tags = back, floor or back, key, [], []

    def cyclorama(self, u=1.0, m=None):
        """piso y pared en una sola curva: fondo de estudio sin linea de horizonte. u = tamaño del sujeto en metros."""
        pr = [(-14, 0), (3.0, 0)] + [(3.0 + 3 * math.sin(a), 3 - 3 * math.cos(a)) for a in [math.pi / 2 * k / 12 for k in range(1, 13)]] + [(6, 16)]
        V = [(x * u, -y * u, z * u) for x in (-16, 16) for y, z in pr]; n = len(pr)
        self.floor_ob = mesh("ciclo", V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m or mat(self.floor, 0.75), None, sm=True)
        return self.floor_ob

    def light(self, at, look, watts, size, color=(1, 1, 1)):
        l = bpy.data.lights.new("a", "AREA"); l.energy, l.size, l.color = watts, size, color
        o = link(bpy.data.objects.new("a", l)); o.location = at
        o.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        return o

    def lights(self, u=1.0, c=(0, 0, 0), warm=(1.0, 0.93, 0.84), cool=(0.55, 0.75, 1.0)):
        """principal grande y calida, relleno suave y contraluz frio que recorta la silueta. El sujeto mira a +Y."""
        k = self.key * u * u; c = Vector(c)
        self.light(c + Vector((-1.7, 2.4, 2.6)) * u, c, 210 * k, 1.6 * u, warm)
        self.light(c + Vector((2.6, 1.8, 1.0)) * u, c, 45 * k, 2.4 * u, (0.8, 0.88, 1.0))
        self.light(c + Vector((1.2, -2.2, 2.4)) * u, c, 260 * k, 1.3 * u, cool)
        self.light(c + Vector((-0.3, -2.0, 3.0)) * u, c + Vector((0, -6.0, 1.9)) * u, 900 * k, 1.0 * u, (0.95, 0.97, 1.0))   # halo en la pared, detras del sujeto

    def camera(self, look, dist, az, el, lens=55, look2=None, dist2=None):
        """az=(ini, fin) grados alrededor del sujeto (0 = de frente, desde +Y; positivo = hacia +X); avance lineal: sin arranques ni frenazos."""
        cam = bpy.data.cameras.new("c"); cam.lens, cam.clip_start, cam.clip_end = lens, dist * 0.02, dist * 200; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36
        self.cam = link(bpy.data.objects.new("c", cam)); self.sc.camera = self.cam
        self.cp = (Vector(look), Vector(look2 or look), dist, dist2 or dist, az, el if isinstance(el, tuple) else (el, el))

    def on(self, fn):
        self.poses.append(fn); return fn

    def tag(self, text, target, t0=0.0, t1=99.0, color="naranja", side=0, dy=0.0, big=False):
        """etiqueta pegada a un punto 3D (objeto, vector o funcion de t): sigue a la pieza en pantalla. side -1 izq, 1 der, 0 arriba."""
        self.tags.append(dict(text=text, target=target, t0=t0, t1=t1, color=color, side=side, dy=dy, big=big))

    def pose(self, t, T):
        for f in self.poses:
            f(t)
        a, b, d0, d1, az, el = self.cp; k = t / max(T, 1e-6)
        look, d, z, e = a.lerp(b, k), lerp(d0, d1, k), math.radians(lerp(*az, k)), math.radians(lerp(*el, k))
        self.cam.location = look + Vector((math.sin(z) * math.cos(e), math.cos(z) * math.cos(e), math.sin(e))) * d
        self.cam.rotation_euler = (look - self.cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()

    def project(self, t):
        from bpy_extras.object_utils import world_to_camera_view as w2c
        out = []
        for g in self.tags:
            q = g["target"]; q = q(t) if callable(q) else q
            if isinstance(q, bpy.types.Object):
                q = q.matrix_world.translation
            v = w2c(self.sc, self.cam, Vector(q)); out.append((v.x, 1 - v.y, v.z))
        return out


# ---------------------------------------------------------------- texto en relieve
_F: dict = {}


def text3d(s, size, m, parent=None, at=(0, 0, 0), depth=0.012, rot=(math.pi / 2, 0, math.pi), align="CENTER", flat=False):
    """texto modelado. Por defecto de pie mirando a la camara (+Y); flat=True = acostado sobre una mesa, legible desde +Y."""
    from pathlib import Path
    p = str(next(f for f in (Path(__file__).parent.parent / "engine2d" / "fonts" / "Inter-ExtraBold.otf", Path(__file__).parent.parent / "engine" / "fonts" / "LiberationSans-Bold.ttf") if f.exists()))
    f = next((x for x in bpy.data.fonts if x.filepath == p), None) or bpy.data.fonts.load(p)
    cu = bpy.data.curves.new("txt", "FONT"); cu.body, cu.size, cu.extrude, cu.font, cu.align_x, cu.align_y = str(s), size, depth / 2, f, align, "CENTER"
    if m:
        cu.materials.append(m)
    o = link(bpy.data.objects.new("txt", cu), parent); o.location = at; o.rotation_euler = (0, 0, math.pi) if flat else rot
    return o


def grow(o, k):
    k = max(0.001, k); o.scale = (k, k, k)
