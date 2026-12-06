"""Plantillas de escena. Cada plantilla: fn(T, P) donde T = cuadros y P = dict de parametros.
Registro en TEMPLATES (nombre -> (funcion, descripcion, parametros)). Para agregar una nueva ver docs/TEMPLATES.md.
"""
import math
import random

import bpy
from mathutils import Vector

from kit import (SKINS, anim_alive, area, beacon, box, camera, character, cone, cyl, dashed_line, empty, ico, key, look_up, mat,
                 ocean, point, point_up, pulse_ring, put, sit, slab, sphere, stars, studio, surprised, torus, turn, wave, world)
import hashlib

import props as PR
from props import C, PAL, lib_index, play, prop

NIGHT = (0.015, 0.02, 0.04)
GOLD, CYAN, RED = (1.0, 0.72, 0.2), (0.3, 0.85, 1.0), (0.95, 0.25, 0.2)
TEMPLATES = {}


def template(name, desc, params):
    def deco(fn):
        TEMPLATES[name] = (fn, desc, params)
        return fn
    return deco


# ---------------- utilidades comunes ----------------
FOCUS = {}      # lo llena orbit_cam: la direccion de camara (apply_director) lo usa para planear las tomas
EVENTS = []     # (cuadro, tipo) para efectos de sonido y temblor de camara: impact, thunder, zap, boom, pop, whoosh


def event(frame, kind):
    EVENTS.append((int(frame), kind))


def orbit_cam(T, center, r0, r1, z0, z1, a0, a1, lens=32, look_z=0.0):
    FOCUS.clear()
    FOCUS.update(center=tuple(center), r=(r0 + r1) / 2, z=(z0 + z1) / 2, a=(a0 + a1) / 2, lens=lens, look_z=look_z)
    cam, tgt = camera((0, -r0, z0), (center[0], center[1], center[2] + look_z), lens)
    FOCUS.update(cam=cam, tgt=tgt)
    for f in (0, T):
        p = f / max(1, T)
        r, z, a = r0 + (r1 - r0) * p, z0 + (z1 - z0) * p, math.radians(a0 + (a1 - a0) * p)
        key(cam, f, location=(center[0] + r * math.sin(a), center[1] - r * math.cos(a), z))
    return cam, tgt


def night(seed=1, n=220):
    world(NIGHT, 1.0); stars(n, 45, seed=seed); studio(240)


def day(sky=(0.35, 0.55, 0.85)):
    from kit import world_hdri
    world_hdri(None, 0.9, sky, category="skies", seed=STYLE_SEED); studio(220, (1.0, 0.95, 0.85))


def ground(kind="land", size=8, seed=1):
    if kind == "ocean":
        return ocean(size, (0, 0, 0), seed=seed)
    if kind == "space":
        return None
    col = {"land": (0.28, 0.42, 0.22), "sand": (0.82, 0.72, 0.48), "road": (0.2, 0.2, 0.22), "floor": (0.35, 0.33, 0.36),
           "snow": (0.92, 0.94, 0.97), "pedestal": (0.1, 0.13, 0.25)}.get(kind, (0.28, 0.42, 0.22))
    slab((size, size, 0.6), (0, 0, -0.3), color=(0.14, 0.11, 0.09))
    return box((size, size, 0.02), (0, 0, 0.01), mat("gnd", col, 0.85))


STYLE_SEED = "x"   # lo fija render_job con el id del video
PEOPLE_GROUPS = ("person", "chef", "doctor", "knight", "wizard", "astronaut", "robot", "skeleton", "zombie", "alien")


def people_style(P=None):
    """'toon' (muñecos propios con cara animada) o 'lib' (personajes animados de la biblioteca). Fijo por video."""
    st = (P or {}).get("people_style")
    if st in ("toon", "lib"):
        return st
    return "toon"


# personajes humanos con animaciones que combinan con el estilo (un paquete por video para no mezclar estilos)
PEOPLE_PACKS = {"kenney-mini-characters": None,
                "kenney-blocky-characters": {"character_g", "character_h", "character_l", "character_o"}}


def lib_person(loc, i=0, group="person", scale=1.0, parent=None, height=1.55):
    idx = lib_index()
    packs = [p for p in PEOPLE_PACKS if any(k.startswith(p + "/") for k in idx["models"])]
    keys = []
    if group == "person" and packs:
        pk = packs[int(hashlib.md5(STYLE_SEED.encode()).hexdigest(), 16) % len(packs)]
        bad = PEOPLE_PACKS[pk] or set()
        keys = [k for k in idx["groups"].get("person", []) if k.startswith(pk + "/") and k.split("/")[1] not in bad
                and idx["models"][k].get("anims")]
    if not keys:
        keys = [k for k in idx["groups"].get(group, []) if idx["models"][k].get("anims")]
    if not keys:
        return None
    h = int(hashlib.md5(f"{STYLE_SEED}|{group}".encode()).hexdigest(), 16)
    key = keys[(h + i * 7) % len(keys)] if len(keys) % 7 else keys[(h + i) % len(keys)]
    o = prop(key, loc, 1.0)
    bpy.context.view_layer.update()
    pts = [m.matrix_world @ Vector(c) for m in o.children_recursive if m.type == "MESH" for c in m.bound_box]
    d = [max(p[j] for p in pts) - min(p[j] for p in pts) for j in range(3)] if pts else [1, 1, 1]
    k = height / (d[2] or 1)
    o.scale = tuple(x * k * scale for x in o.scale)
    if parent:
        o.parent = parent
    return {"root": o, "lib": True, "key": key}


def person(loc, i=0, shirt=None, scale=1.0, parent=None, suit=None, helmet=False, P=None, group="person"):
    if people_style(P) == "lib" and not suit and not helmet:
        c = lib_person(loc, i, group, scale, parent)
        if c:
            return c
    random.seed(100 + i)
    shirts = ["orange", "teal", "red", "blue", "purple", "yellow", "green", "pink"]
    hairs = [(0.12, 0.07, 0.04), (0.05, 0.04, 0.03), (0.55, 0.35, 0.15), (0.85, 0.7, 0.35)]
    c = character(loc, shirt=C(shirt or shirts[i % len(shirts)]), hair=random.choice(hairs), skin=SKINS[i % len(SKINS)],
                  suit=suit, helmet=helmet)
    c["root"].scale = (scale,) * 3
    if parent:
        c["root"].parent = parent
    return c


def act(c, action, T, seed=0):
    if c.get("lib"):
        a = action or "idle"
        play(c["root"], {"look_up": "idle", "point_up": "wave", "think": "idle"}.get(a, a))
        if a == "walk":
            r = c["root"]; x0 = r.location.x
            r.rotation_euler = (0, 0, math.radians(90))
            key(r, 0, location=(x0 - 1.25, r.location.y, r.location.z)); key(r, T, location=(x0 + 1.25, r.location.y, r.location.z))
        elif a == "turn":
            key(c["root"], int(T * 0.3), rotation_euler=(0, 0, 0)); key(c["root"], int(T * 0.5), rotation_euler=(0, 0, math.radians(60)))
        return
    anim_alive(c, T, seed, talk=(action == "talk"))
    a = action or "idle"
    if a == "look_up": look_up(c, int(T * 0.2), int(T * 0.45), 40)
    elif a == "wave": wave(c, int(T * 0.15), T)
    elif a == "point_up": point_up(c, int(T * 0.3))
    elif a == "surprised": surprised(c, int(T * 0.35))
    elif a == "sit": sit(c)
    elif a == "turn": turn(c, int(T * 0.3), int(T * 0.5), 60)
    elif a == "walk": walk(c, T)
    elif a == "think":
        key(c["head"], int(T * 0.2), rotation_euler=(0, math.radians(12), math.radians(20)))
        key(c["arms"]["R"], int(T * 0.25), rotation_euler=(math.radians(-120), 0, math.radians(-20)))


def walk(c, T, dist=2.5):
    r = c["root"]; x0 = r.location.x
    key(r, 0, location=(x0 - dist / 2, r.location.y, r.location.z)); key(r, T, location=(x0 + dist / 2, r.location.y, r.location.z))
    r.rotation_euler = (0, 0, math.radians(90))
    for f in range(0, T + 1, 6):
        s = 1 if (f // 6) % 2 == 0 else -1
        key(c["legs"]["L"], f, rotation_euler=(math.radians(25 * s), 0, 0)); key(c["legs"]["R"], f, rotation_euler=(math.radians(-25 * s), 0, 0))
        key(c["arms"]["L"], f, rotation_euler=(math.radians(-20 * s), 0, 0)); key(c["arms"]["R"], f, rotation_euler=(math.radians(20 * s), 0, 0))


def bob(o, T, amp=0.05, rot=4):
    z0 = o.location.z
    for f in range(0, T + 1, 12):
        key(o, f, location=(o.location.x, o.location.y, z0 + amp * math.sin(f / 18 * math.pi)),
            rotation_euler=(math.radians(rot * math.sin(f / 18)), math.radians(rot * 0.6 * math.cos(f / 15)), o.rotation_euler.z))


def spin(o, T, turns=0.25):
    key(o, 0, rotation_euler=(0, 0, 0)); key(o, T, rotation_euler=(0, 0, 2 * math.pi * turns))


def fire_trail(parent, length=2.0):
    m = mat("fire", (1, 0.3, 0.05), emit=(1, 0.32, 0.04), strength=4)
    cone(0.25, 0.0, length, (0, 0, length / 2 + 0.2), m, parent, verts=12)
    point((0, 0, 0.3), 60, (1, 0.5, 0.2)).parent = parent


def text3d(txt, loc, size=0.5, color=GOLD, parent=None):
    bpy.ops.object.text_add(location=loc)
    t = bpy.context.object; t.data.body = str(txt); t.data.size = size; t.data.extrude = 0.03
    t.data.align_x = "CENTER"; t.rotation_euler = (math.radians(80), 0, 0)
    put(t, mat("txt", color, 0.4, emit=color, strength=2.5), parent, smooth=False)
    return t


SETS = {}


def room_set(kind):
    """Escenarios para personajes."""
    wall = {"room": (0.8, 0.72, 0.62), "office": (0.75, 0.78, 0.82), "lab": (0.85, 0.9, 0.92), "classroom": (0.82, 0.8, 0.7),
            "kitchen": (0.9, 0.85, 0.75), "bank": (0.86, 0.84, 0.78)}.get(kind, (0.8, 0.72, 0.62))
    world((0.05, 0.05, 0.08), 0.5); studio(300)
    box((6, 6, 0.1), (0, 0, -0.05), mat("floor", (0.45, 0.35, 0.28) if kind in ("room", "classroom") else (0.55, 0.56, 0.6), 0.7))
    box((6, 0.1, 3.2), (0, 1.6, 1.55), mat("wall", wall, 0.8))
    box((0.1, 6, 3.2), (-2.6, 0, 1.55), mat("wall2", tuple(x * 0.9 for x in wall), 0.8))
    if kind == "room":
        box((1.6, 1.0, 0.45), (1.4, 0.9, 0.22), mat("bed", (0.25, 0.35, 0.6), 0.8), bevel=0.06, smooth=True)
        box((0.6, 0.4, 0.15), (1.0, 1.15, 0.5), mat("pillow", (0.95, 0.95, 0.95)), bevel=0.06, smooth=True)
        box((0.9, 0.05, 0.7), (-0.6, 1.53, 1.8), mat("win", (0.4, 0.6, 0.9), emit=(0.4, 0.6, 1), strength=1.5))
    elif kind in ("office", "classroom", "bank"):
        box((1.6, 0.8, 0.08), (0.9, 0.6, 0.75), mat("desk", (0.5, 0.35, 0.22), 0.6), bevel=0.02)
        for x in (0.2, 1.6):
            box((0.06, 0.6, 0.75), (x, 0.6, 0.37), mat("leg", (0.3, 0.2, 0.12)))
        prop("phone" if kind == "office" else ("coins" if kind == "bank" else "book"), (1.2, 0.6, 0.8), 0.35)
        if kind == "classroom":
            box((2.2, 0.05, 1.1), (-0.3, 1.53, 1.7), mat("board", (0.1, 0.25, 0.18), 0.9))
    elif kind == "lab":
        box((2.0, 0.8, 0.08), (0.8, 0.8, 0.85), mat("bench", (0.9, 0.9, 0.92), 0.4))
        box((2.0, 0.8, 0.8), (0.8, 0.8, 0.43), mat("benchb", (0.3, 0.4, 0.5), 0.6))
        for k, col in enumerate(("green", "blue", "pink")):
            prop("flask", (0.2 + k * 0.5, 0.8, 0.9), 0.45, color=col)
    elif kind == "kitchen":
        box((2.4, 0.8, 0.9), (0.6, 1.1, 0.45), mat("counter", (0.85, 0.85, 0.88), 0.4))
    area((0, -2, 2.8), (math.radians(45), 0, 0), 220, 4, (1, 0.92, 0.8))


# ---------------- plantillas ----------------
@template("ocean_boat", "Personaje en un barquito en medio del oceano, de noche.", {"action": "idle|look_up|wave|point_up|surprised", "shirt": "color"})
def t_ocean_boat(T, P):
    night(3); ocean(8, (0, 0, 0), seed=3)
    b = prop("boat", (0, 0, 0), lib=False); bob(b, T)
    c = person((-0.2, -0.05, -0.02), 0, P.get("shirt", "orange"), 0.55, b, P={"people_style": "toon"}); sit(c); act(c, P.get("action", "idle"), T, 1)
    orbit_cam(T, (0, 0, 0.6), 4.5, 3.4, 1.5, 1.2, -25, 10, lens=35)


@template("character_scene", "1-3 personajes en un escenario haciendo una accion.",
          {"setting": "room|office|lab|classroom|kitchen|bank|street|park", "people": "1-3", "action": "idle|talk|wave|look_up|point_up|surprised|think|walk",
           "props": "lista de objetos opcional"})
def t_character_scene(T, P):
    s = P.get("setting", "room")
    if s in ("street", "park"):
        day((0.45, 0.65, 0.9)) if P.get("time", "day") == "day" else night(5)
        ground("road" if s == "street" else "land", 9)
        if s == "street":
            for k in range(5):
                prop("building", (-3.5 + k * 1.8, 3.2, 0), 1.0, color=random.choice(["gray", "navy", "brown", "white"]))
        else:
            for k in range(4):
                prop("tree", (-3 + k * 2, 2.8, 0), 1.2)
    else:
        room_set(s)
    n = max(1, min(3, int(P.get("people", 1))))
    walking = P.get("action") == "walk"
    for i in range(n):
        x = (i - (n - 1) / 2) * 1.1 if not walking else 0.0
        grp = P.get("group") or {"kitchen": "chef", "lab": "doctor"}.get(s, "person") if i == 0 else (P.get("group") or "person")
        sh = P.get("shirts") or ([P["shirt"]] if P.get("shirt") else [])
        c = person((x, 0, 0), i, sh[i] if i < len(sh) else None, P=P, group=grp)
        if walking:
            c["root"].location.y = (i - (n - 1) / 2) * 0.75
            c["root"].location.x = -0.35 * i
        act(c, P.get("action", "idle") if i == 0 or walking else ("talk" if P.get("action") == "talk" else "idle"), T, i)
    for k, pr in enumerate(P.get("props", [])[:2]):
        indoor = s not in ("street", "park")
        prop(pr, (1.15 - k * 0.5, 0.55, 0.8) if indoor else (1.1 - k * 0.6, -0.4, 0), 0.45 if indoor else 0.6)
    orbit_cam(T, (0, 0, 1.0), 4.6, 3.9, 1.6, 1.4, -18, 8, lens=30)


REGIONS = {"pacific_south": (200, -48), "pacific_north": (190, 30), "atlantic": (330, 10), "europe": (15, 50), "asia": (100, 35),
           "africa": (20, 5), "north_america": (260, 45), "south_america": (300, -15), "antarctica": (0, -80),
           "australia": (135, -25), "india": (78, 22), "mexico": (258, 23), "arctic": (0, 85), "middle_east": (45, 28)}


@template("globe_marker", "Globo terraqueo girando con un marcador brillante en una region.", {"region": "|".join(REGIONS), "color": "gold|cyan|red"})
def t_globe_marker(T, P):
    night(11); r = 2.2
    g = empty("globe")
    ico(r, (0, 0, 0), mat("oceanG", (0.04, 0.2, 0.45), 0.35), g, sub=3)
    land = mat("land", (0.25, 0.45, 0.2), 0.8)
    for lon, lat, s in ((260, 45, 1.0), (300, -15, 0.8), (15, 50, 0.6), (20, 5, 0.9), (100, 40, 1.2), (135, -25, 0.6), (0, -80, 0.8)):
        th, ph = math.radians(lon), math.radians(90 - lat)
        p = Vector((r * math.sin(ph) * math.cos(th), r * math.sin(ph) * math.sin(th), r * math.cos(ph)))
        o = ico(s, p, land, g, scale=(1, 1, 0.3), sub=1)
        o.rotation_euler = Vector((0, 0, 1)).rotation_difference(p.normalized()).to_euler()
    lon, lat = REGIONS.get(P.get("region", "pacific_south"), (200, -48))
    th, ph = math.radians(lon), math.radians(90 - lat)
    p = Vector((r * math.sin(ph) * math.cos(th), r * math.sin(ph) * math.sin(th), r * math.cos(ph)))
    col = {"gold": GOLD, "cyan": CYAN, "red": RED}.get(P.get("color", "gold"), GOLD)
    m = mat("mk", col, emit=col, strength=8)
    s = sphere(0.12, p * 1.02, m, g, seg=10)
    pin = cyl(0.025, 0.6, p * 1.15, m, g, verts=6)
    pin.rotation_euler = Vector((0, 0, 1)).rotation_difference(p.normalized()).to_euler()
    # el globo gira para dejar el marcador de frente a la camara al final
    face = math.atan2(p.y, p.x)
    key(g, 0, rotation_euler=(0, 0, -math.pi / 2 - face - 0.6)); key(g, T, rotation_euler=(0, 0, -math.pi / 2 - face))
    orbit_cam(T, (0, 0, 0), 11.5, 10, p.z * 2.2, p.z * 1.8, 0, 0, lens=38)


@template("map_disc", "Disco-mapa (oceano o tierra) con marcador central, anillos y puntos unidos por lineas.",
          {"terrain": "ocean|land|sand|snow", "points": "0-5", "lines": "true|false", "point_prop": "island|house|building|tree|rock"})
def t_map_disc(T, P):
    night(12)
    terr = P.get("terrain", "ocean")
    col = {"ocean": (0.04, 0.22, 0.45), "land": (0.25, 0.42, 0.22), "sand": (0.82, 0.72, 0.48), "snow": (0.92, 0.94, 0.97)}[terr]
    cyl(3.6, 0.5, (0, 0, -0.25), mat("slab", (0.12, 0.1, 0.09), 0.9), verts=48)
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=3.6, fill_type="NGON", location=(0, 0, 0.01))
    put(bpy.context.object, mat("top", col, 0.3), smooth=False)
    beacon((0, 0, 0), GOLD, 0.8); pulse_ring((0, 0, 0.03), GOLD, 0, 40, n=T // 10 + 2, rmax=2.6)
    n = int(P.get("points", 0))
    lm = mat("line", CYAN, emit=CYAN, strength=6)
    for k in range(n):
        a = math.radians(90 + k * 360 / max(1, n))
        q = (3.0 * math.cos(a), 3.0 * math.sin(a), 0.05)
        prop(P.get("point_prop", "island"), q, 0.45)
        if str(P.get("lines", "true")).lower() == "true":
            dashed_line((0, 0, 0.08), (q[0] * 0.85, q[1] * 0.85, 0.08), lm, 12, grow=(8 + k * 6, int(T * 0.6) + k * 5))
    orbit_cam(T, (0, 0, 0), 9.5, 8.5, 7.0, 6.2, 10, 35, lens=28)
    FOCUS["pool"] = ["wide", "top", "push", "pull"]


@template("object_showcase", "Uno o varios objetos sobre un pedestal o suelo, girando con luz de estudio.",
          {"prop": "nombre de objeto", "count": "1-5", "ground": "pedestal|land|ocean|space|sand|snow|floor", "color": "color", "glow": "true|false"})
def t_object_showcase(T, P):
    gk = P.get("ground", "pedestal")
    night(13) if gk in ("space", "pedestal") else day()
    if gk == "pedestal":
        prop("pedestal", (0, 0, 0), 1.6)
    elif gk != "space":
        ground(gk, 8)
    n = max(1, min(5, int(P.get("count", 1))))
    z0 = 0.48 if gk == "pedestal" else 0.0
    for i in range(n):
        x = (i - (n - 1) / 2) * 1.4
        o = prop(P.get("prop", "question"), (x, 0, z0), (1.3 if gk == "pedestal" else 1.8) if n == 1 else 0.9, color=P.get("color"))
        spin(o, T, 0.15)
    if str(P.get("glow", "false")).lower() == "true":
        pulse_ring((0, 0, z0 + 0.02), GOLD, 0, 40, n=T // 10 + 2, rmax=2.2)
    orbit_cam(T, (0, 0, 0.9), 5.2, 4.3, 2.0, 1.6, -20, 15, lens=32)


@template("compare_bars", "Barras 3D comparando 2-5 valores a escala, con etiqueta y valor en texto 3D.",
          {"values": "lista de numeros", "colors": "lista gold|cyan|red|green", "labels": "textos bajo cada barra (opcional)",
           "texts": "texto del valor sobre cada barra (opcional, ej. '2,688 km')", "props": "objeto encima de cada barra (opcional)"})
def t_compare_bars(T, P):
    night(14)
    vals = [abs(float(v)) for v in P.get("values", [1, 2])][:5]
    cols = P.get("colors") or ["cyan", "gold", "red", "green", "purple"]
    cmap = {"gold": GOLD, "cyan": CYAN, "red": RED, "green": (0.3, 0.9, 0.4), "purple": (0.7, 0.45, 1.0), "white": (0.9, 0.9, 0.95)}
    mx = max(vals) or 1
    n = len(vals)
    gap = 1.25 if n <= 3 else 1.0
    box((n * gap + 0.6, 2.0, 0.3), (0, 0, -0.15), mat("base", (0.12, 0.1, 0.09), 0.9), bevel=0.04)
    labels, texts = P.get("labels") or [], P.get("texts") or []
    for i, v in enumerate(vals):
        x = (i - (n - 1) / 2) * gap
        h = max(0.04, 3.0 * v / mx)
        c = cmap.get(cols[i % len(cols)], GOLD) if isinstance(cols[i % len(cols)], str) else GOLD
        b = box((0.7, 0.7, 1), (x, 0, 0), mat(f"bar{i}", c, 0.35, emit=c, strength=0.45), bevel=0.04)
        f0 = int(T * 0.08 * i)
        f1 = f0 + int(T * 0.4)
        key(b, f0, scale=(0.7, 0.7, 0.01), location=(x, 0, 0.01)); key(b, f1, scale=(0.7, 0.7, h), location=(x, 0, h / 2))
        if i < len(labels) and labels[i]:
            text3d(str(labels[i])[:14], (x, -0.95, 0.02), 0.2 if n > 3 else 0.24, (0.92, 0.92, 0.96))
        if i < len(texts) and texts[i]:
            t = text3d(str(texts[i])[:12], (x, -0.1, h + 0.25), 0.22 if n > 3 else 0.28, c)
            key(t, f1 - 1, scale=(0, 0, 0)); key(t, f1 + 4, scale=(1, 1, 1))
        if P.get("props") and i < len(P["props"]):
            o = prop(P["props"][i], (x, 0, 0.0), 0.45)
            key(o, f0, location=(x, 0, 0.02)); key(o, f1, location=(x, 0, h + 0.02))
    orbit_cam(T, (0, 0, 1.6), 7.6, 6.8, 2.4, 2.2, -12, 8, lens=30)
    FOCUS["pool"] = ["wide", "side", "pull"]   # graficas: que no se corten las barras


@template("growth_chart", "Grafica 3D: barras, pilas de monedas o 1-2 lineas que se dibujan (finanzas). Los valores deben salir de los datos.",
          {"values": "lista de numeros (una serie)", "series": "o lista de {values, color, name}", "kind": "bars|coins|line",
           "color": "gold|green|red|cyan", "reveal": "0-1 fraccion final dibujada (opcional)", "labels": "[texto_inicio, texto_fin] bajo el eje"})
def t_growth_chart(T, P):
    night(15)
    cmap = {"gold": GOLD, "cyan": CYAN, "red": RED, "green": (0.3, 0.9, 0.4), "purple": (0.7, 0.45, 1.0)}
    series = P.get("series") or [{"values": P.get("values", [1, 2, 3, 4]), "color": P.get("color", "gold")}]
    series = [s for s in series if s.get("values")][:2]
    kind = P.get("kind", "bars" if len(series) == 1 and len(series[0]["values"]) <= 8 else "line")
    allv = [float(v) for s in series for v in s["values"]]
    mx, mn = max(allv), min(min(allv), 0)
    rng = (mx - mn) or 1
    if kind in ("bars", "coins"):
        vals = [float(v) for v in series[0]["values"]][:10]
        col = cmap.get(series[0].get("color", "gold"), GOLD)
        n = len(vals)
        gap = min(0.9, 5.0 / max(1, n))
        box((n * gap + 0.6, 1.4, 0.25), (0, 0, -0.125), mat("base", (0.12, 0.1, 0.09), 0.9), bevel=0.04)
        for i, v in enumerate(vals):
            x = (i - (n - 1) / 2) * gap
            h = max(0.05, 3.0 * (v - mn) / rng)
            f0 = int(T * 0.6 * i / n)
            if kind == "coins":
                stack = empty(f"st{i}", (x, 0, 0))
                for k in range(max(1, min(40, int(h / 0.09)))):
                    cyl(gap * 0.36, 0.08, (0, 0, 0.04 + k * 0.09), mat("coin", PAL["gold"], 0.25, metal=0.9), stack, verts=20)
                key(stack, f0, scale=(1, 1, 0.01)); key(stack, f0 + 10, scale=(1, 1, 1))
            else:
                b = box((gap * 0.7, 0.6, 1), (x, 0, 0), mat(f"gb{i}", col, 0.35, emit=col, strength=0.45), bevel=0.03)
                key(b, f0, scale=(gap * 0.7, 0.6, 0.01), location=(x, 0, 0)); key(b, f0 + 12, scale=(gap * 0.7, 0.6, h), location=(x, 0, h / 2))
        width = n * gap
    else:
        width = 3.6
        box((width + 0.6, 1.2, 0.2), (0, 0.3, -0.1), mat("base", (0.12, 0.1, 0.09), 0.9), bevel=0.04)
        box((width, 0.04, 0.04), (0, -0.2, 0.05), mat("axis", (0.7, 0.7, 0.75)))
        reveal = float(P.get("reveal", 1.0))
        for si, s in enumerate(series):
            vals = [float(v) for v in s["values"]]
            if len(vals) > 24:  # muestreo para no cargar la escena
                step = len(vals) / 24
                vals = [vals[int(k * step)] for k in range(24)] + [vals[-1]]
            n = max(2, int(round(len(vals) * reveal)))
            vals = vals[:n]
            col = cmap.get(s.get("color", "gold" if si == 0 else "cyan"), GOLD)
            m = mat(f"ln{si}", col, emit=col, strength=2.0)
            pts = [Vector((-width / 2 + width * k / (len(vals) - 1), -0.2 - 0.15 * si, 0.1 + 3.0 * (v - mn) / rng)) for k, v in enumerate(vals)]
            for k in range(len(pts) - 1):
                a, b = pts[k], pts[k + 1]
                o = cyl(0.045, max(0.001, (b - a).length), (a + b) / 2, m, verts=8)
                o.rotation_euler = Vector((0, 0, 1)).rotation_difference((b - a).normalized()).to_euler()
                f = int(T * 0.75 * k / len(pts))
                key(o, max(0, f - 1), scale=(0, 0, 0)); key(o, f, scale=(1, 1, 1))
            dot = sphere(0.12, pts[-1], m, seg=12)
            key(dot, int(T * 0.75) - 1, scale=(0, 0, 0)); key(dot, int(T * 0.75) + 3, scale=(1, 1, 1))
    labs = P.get("labels") or []
    if len(labs) >= 2:
        text3d(str(labs[0])[:10], (-width / 2, -0.7, 0.02), 0.24, (0.85, 0.85, 0.9))
        text3d(str(labs[-1])[:10], (width / 2, -0.7, 0.02), 0.24, (0.85, 0.85, 0.9))
    orbit_cam(T, (0, 0, 1.5), 7.6, 6.8, 2.4, 2.1, -15, 8, lens=30)
    FOCUS["pool"] = ["wide", "side", "pull"]


@template("falling_objects", "Objetos cayendo (con o sin fuego) hacia oceano, tierra o una pila.", {"prop": "nombre de objeto", "count": "1-8", "fire": "true|false", "into": "ocean|land|none"})
def t_falling_objects(T, P):
    into = P.get("into", "land")
    nm = str(P.get("prop", "coin")).lower()
    flat = nm in ("coin", "coins", "gold_bar", "moneybag", "book", "phone")
    fire = str(P.get("fire", "false")).lower() == "true" and not flat
    night(16)
    if into != "none":
        ground(into, 10, 8)
    random.seed(8)
    n = max(1, min(8, int(P.get("count", 5))))
    for k in range(n):
        x, y = random.uniform(-1.1, 1.1), random.uniform(-0.6, 0.8)
        o = prop(nm, (x, y, 6), 0.85 if n > 3 else 1.1)
        if fire:
            fire_trail(o, 1.6)
        f0 = int(k * T * 0.55 / n)
        f1 = f0 + int(T * 0.35)
        z_end = (0.12 + 0.18 * (k // 3)) if flat else 0.35
        key(o, f0, location=(x * 0.6, y, 5.2)); key(o, f1, location=(x, y, z_end))
        if flat:   # monedas: giran al caer y aterrizan planas
            key(o, f0, rotation_euler=(math.radians(70), 0, random.uniform(0, 3)))
            key(o, f1, rotation_euler=(0, 0, random.uniform(0, 3)))
        else:
            key(o, f0, rotation_euler=(random.uniform(0, 1), random.uniform(0, 1), 0)); key(o, f1, rotation_euler=(0.2, 0.1, 0.4))
        event(f1, "pop" if flat else "impact")
    orbit_cam(T, (0, 0, 1.4), 6.2, 5.6, 1.6, 1.4, -10, 8, lens=30, look_z=0.4)
    FOCUS["pool"] = ["wide", "low", "push", "pull"]


@template("cross_section", "Corte transversal (agua/tierra/hielo) con objetos enterrados o hundidos.", {"layers": "water|earth|ice|rock (lista, de arriba a abajo)", "buried_prop": "nombre", "count": "1-6"})
def t_cross_section(T, P):
    night(19)
    cols = {"water": ((0.03, 0.18, 0.4), 0.55), "earth": ((0.4, 0.28, 0.18), 1), "ice": ((0.75, 0.88, 0.95), 0.7), "rock": ((0.35, 0.33, 0.32), 1),
            "lava": ((1, 0.3, 0.05), 1)}
    z = 0.0
    for L in P.get("layers", ["water", "earth"])[:4]:
        c, a = cols.get(L, cols["earth"])
        hgt = 1.6
        m = mat(f"lay{L}", c, 0.4, alpha=a, emit=c if L == "lava" else None, strength=4)
        box((4.2, 3, hgt), (0, 0, z - hgt / 2), m)
        z -= hgt
    random.seed(9)
    for k in range(max(1, min(6, int(P.get("count", 4))))):
        prop(P.get("buried_prop", "satellite"), (random.uniform(-1.7, 1.7), -1.55, random.uniform(z + 0.2, z + 1.2)), 0.5,
             rot=(random.uniform(0, 1), random.uniform(0, 1), random.uniform(0, 3)))
    area((0, -3, 2), (math.radians(30), 0, 0), 300, 5, (0.6, 0.8, 1.0))
    orbit_cam(T, (0, 0, z / 2), 9.0, 8.0, 1.5, 0.5, -20, 5, lens=30)


@template("space_scene", "Espacio: objeto en orbita sobre la Tierra (opcional astronauta saludando).", {"prop": "iss|satellite|rocket|planet|moon", "earth_below": "true|false", "astronaut": "true|false"})
def t_space_scene(T, P):
    world(NIGHT, 1.0); stars(320, 45, seed=21); studio(280)
    if str(P.get("earth_below", "true")).lower() == "true":
        ico(9, (0, 0, -11), mat("earth", (0.05, 0.25, 0.55), 0.4), sub=3)
        for k in range(6):
            ico(2.0, (random.uniform(-5, 5), random.uniform(-3, 4), -2.6), mat("cont", (0.25, 0.45, 0.2), 0.8), scale=(1.4, 1, 0.25))
    o = prop(P.get("prop", "iss"), (0, 0, 1.0), 1.0)
    key(o, 0, location=(-1.0, 0, 1.0)); key(o, T, location=(1.0, 0, 1.2))
    if str(P.get("astronaut", "false")).lower() == "true":
        a = person((0.6, -0.9, -0.6), 1, suit=(0.95, 0.95, 0.95), helmet=True, scale=0.45, parent=o)
        act(a, "wave", T, 6)
    orbit_cam(T, (0, 0, 1.0), 7.5, 6.8, 1.8, 2.0, -12, 12, lens=30)
    FOCUS["pool"] = ["wide", "push", "pull", "low"]


@template("city_scene", "Ciudad low poly con coches moviendose (dia o noche).", {"time": "day|night", "cars": "true|false", "highlight": "building|bank|none"})
def t_city_scene(T, P):
    (night(7) if P.get("time", "night") == "night" else day())
    ground("road", 10)
    random.seed(7)
    for gx in range(-2, 3):
        for gy in (-2, 2):
            prop("building", (gx * 1.8, gy * 1.5 + 1.0, 0), 1.0, color=random.choice(["gray", "navy", "brown", "white", "teal"]))
    if P.get("highlight", "none") != "none":
        prop(P["highlight"], (0, -0.2, 0), 1.3)
    if str(P.get("cars", "true")).lower() == "true":
        for k, col in enumerate(("red", "yellow", "blue")):
            c = prop("car", (0, 0, 0), 0.45, color=col, align="x")
            key(c, 0, location=(-5 + k * 1.5, -1.8 + k * 0.1, 0)); key(c, T, location=(-1 + k * 1.5, -1.8 + k * 0.1, 0))
    orbit_cam(T, (0, 0, 0.8), 9.5, 8.5, 5.0, 4.2, -25, 0, lens=30)
    FOCUS["pool"] = ["wide", "top", "push", "low"]


@template("vehicle_move", "Vehiculo en movimiento (carretera, cielo, agua o espacio).", {"prop": "car|f1car|jet|rocket|boat|train", "ground": "road|sky|ocean|space", "color": "color"})
def t_vehicle_move(T, P):
    g = P.get("ground", "road")
    if g == "sky":
        world((0.35, 0.25, 0.45), 0.5)
        for k in range(14):
            prop("cloud", (random.uniform(-12, 12), random.uniform(3, 14), random.uniform(-4, 1)), random.uniform(1, 2.5))
        studio(300)
    elif g == "space":
        world(NIGHT, 1.0); stars(300, 45, seed=22); studio(260)
    else:
        night(23) if P.get("time") == "night" else day()
        ground("road" if g == "road" else "ocean", 12)
    o = prop(P.get("prop", "car"), (0, 0, 0.0 if g in ("road", "ocean") else 0.5), 1.6, color=P.get("color"), align="x",
             action="run" if P.get("prop") in ("horse", "dog", "cow", "deer", "wolf", "fox") else None)
    if P.get("prop") == "rocket":
        fire_trail(o, 1.5); o.rotation_euler = (math.radians(180), 0, 0)
        key(o, 0, location=(0, 0, -2)); key(o, T, location=(0, 0, 4))
    else:
        key(o, 0, location=(-4, 0, o.location.z)); key(o, T, location=(4, 0, o.location.z))
    cam, tgt = camera((-2, -5, 1.6), (0, 0, 0.5), 30)
    key(cam, 0, location=(-3.2, -5.2, 1.5)); key(cam, T, location=(3.2, -4.8, 1.9))
    key(tgt, 0, location=(-3.5, 0, 0.4)); key(tgt, T, location=(3.5, 0, 0.6))


@template("nature_scene", "Naturaleza: bosque, desierto, montana, volcan o isla, con animales opcionales.", {"kind": "forest|desert|mountain|volcano|island|snow", "animal": "dog|cat|cow|bird|fish|none", "count": "0-5"})
def t_nature_scene(T, P):
    k = P.get("kind", "forest")
    day((0.45, 0.65, 0.9)) if k != "volcano" else night(9)
    ground({"desert": "sand", "snow": "snow", "island": "ocean"}.get(k, "land"), 10)
    random.seed(10)
    if k == "forest":
        for i in range(14):
            prop("tree", (random.uniform(-4, 4), random.uniform(-1, 4), 0), random.uniform(0.9, 1.5))
    elif k == "desert":
        for i in range(5):
            prop("rock", (random.uniform(-4, 4), random.uniform(0, 4), 0), random.uniform(0.6, 1.2), color="brown")
    elif k in ("mountain", "snow"):
        for i in range(4):
            prop("mountain", (-3 + i * 2, 3 + (i % 2), 0), random.uniform(1.5, 2.5))
    elif k == "volcano":
        prop("volcano", (0, 2, 0), 2.5)
    elif k == "island":
        prop("island", (0, 0, 0), 1.6)
    an = P.get("animal", "none")
    for i in range(int(P.get("count", 2)) if an != "none" else 0):
        a = prop(an, (random.uniform(-2, 2), random.uniform(-1.5, 0.5), 0.0 if an != "bird" else 2.0), 0.7)
        if an in ("bird", "fish"):
            key(a, 0, location=(a.location.x - 2, a.location.y, a.location.z)); key(a, T, location=(a.location.x + 2, a.location.y, a.location.z))
        else:
            bob(a, T, 0.02, 2)
    orbit_cam(T, (0, 0.5, 0.8), 8.5, 7.5, 2.5, 2.0, -20, 10, lens=30)


@template("crowd", "Grupo de personas (3-12); una puede destacar con luz.", {"count": "3-12", "highlight": "true|false", "action": "idle|wave|look_up|talk|surprised"})
def t_crowd(T, P):
    night(24); ground("floor", 9)
    n = max(3, min(12, int(P.get("count", 7))))
    for i in range(n):
        row, col = divmod(i, 4)
        c = person(((col - 1.5) * 1.0 + (row % 2) * 0.4, row * 0.9, 0), i, scale=0.8, P=P, group=P.get("group", "person"))
        act(c, P.get("action", "idle") if i == 0 or P.get("action") in ("wave", "look_up", "surprised") else "idle", T, i)
    if str(P.get("highlight", "false")).lower() == "true":
        bpy.ops.object.light_add(type="SPOT", location=(-1.5, -0.5, 4)); s = bpy.context.object
        s.data.energy = 900; s.data.spot_size = math.radians(25)
    orbit_cam(T, (0, 0.8, 0.9), 7.5, 6.5, 2.6, 2.2, -15, 10, lens=30)


@template("abstract_concept", "Simbolo grande al centro con pulsos de luz (idea, alerta, tiempo, salud...).", {"prop": "brain|heart|clock|lightning|question|warning|moneybag|safe|coin|sun", "color": "color"})
def t_abstract_concept(T, P):
    night(25)
    prop("pedestal", (0, 0, 0), 1.3)
    o = prop(P.get("prop", "question"), (0, 0, 0.4), 1.6, color=P.get("color"))
    key(o, 0, location=(0, 0, 0.4)); key(o, T // 2, location=(0, 0, 0.55)); key(o, T, location=(0, 0, 0.4))
    spin(o, T, 0.12)
    pulse_ring((0, 0, 0.42), GOLD, 0, 36, n=T // 10 + 2, rmax=2.4)
    orbit_cam(T, (0, 0, 1.2), 5.5, 4.6, 1.8, 1.6, -15, 15, lens=32)


@template("versus", "Dos objetos frente a frente en pedestales (comparacion A vs B).", {"left": "objeto", "right": "objeto", "left_color": "color", "right_color": "color"})
def t_versus(T, P):
    night(26)
    for x, side in ((-0.9, "left"), (0.9, "right")):
        prop("pedestal", (x, 0, 0), 0.8, color="navy")
        o = prop(P.get(side, "question"), (x, 0, 0.24), 1.05, color=P.get(f"{side}_color"))
        key(o, 0, location=(x, 0, 0.24)); key(o, T // 2, location=(x, 0, 0.32)); key(o, T, location=(x, 0, 0.24))
        spin(o, T, 0.08 if side == "left" else -0.08)
    vs = text3d("VS", (0, -0.4, 1.75), 0.45, RED)
    key(vs, 0, scale=(0, 0, 0)); key(vs, 8, scale=(1.3, 1.3, 1.3)); key(vs, 12, scale=(1, 1, 1)); event(6, "impact")
    orbit_cam(T, (0, 0, 0.8), 5.2, 4.8, 1.3, 1.2, -6, 6, lens=28)
    FOCUS["pool"] = ["wide", "pull", "low"]


@template("timeline", "Linea de tiempo 3D con marcadores (anios/fechas que salgan de facts).", {"labels": "lista corta de textos (ej. anios)", "prop": "objeto en cada marcador (opcional)"})
def t_timeline(T, P):
    night(27)
    labels = [str(x) for x in P.get("labels", ["A", "B", "C"])][:4]
    n = len(labels)
    gap = 1.5
    L = gap * (n - 1)
    box((L + 1.6, 0.1, 0.1), (0, 0, 0.3), mat("tl", (0.8, 0.8, 0.85), 0.4))
    for i, lab in enumerate(labels):
        x = -L / 2 + i * gap
        f0 = int(T * 0.6 * i / max(1, n))
        s = sphere(0.16, (x, 0, 0.3), mat(f"tm{i}", GOLD, emit=GOLD, strength=5), seg=12)
        key(s, max(0, f0 - 1), scale=(0, 0, 0)); key(s, f0 + 6, scale=(1, 1, 1))
        t = text3d(lab, (x, -0.1, 1.55 if P.get("prop") else 0.62), 0.36 if n > 2 else 0.5, CYAN)
        key(t, max(0, f0 - 1), scale=(0, 0, 0)); key(t, f0 + 6, scale=(1, 1, 1)); event(f0 + 2, "pop")
        if P.get("prop"):
            o = prop(P["prop"], (x, 0.5, 0.0), 0.75 if n > 2 else 1.1)
            s0 = tuple(o.scale); key(o, max(0, f0 - 1), scale=(0, 0, 0)); key(o, f0 + 8, scale=s0)
    cam, tgt = camera((-L / 2, -4.8, 1.6), (-L / 2, 0, 0.6), 28)
    key(cam, 0, location=(-L / 2 - 0.3, -4.8 - 0.4 * n, 1.6)); key(cam, T, location=(L / 2 + 0.3, -4.6 - 0.4 * n, 1.8))
    key(tgt, 0, location=(-L / 2, 0, 0.6)); key(tgt, T, location=(L / 2, 0, 0.6))




# ---------------- plantillas que aprovechan la biblioteca (Kenney / Quaternius / KayKit) ----------------
def _spread(n, w=3.2, d=2.0, seed=0):
    random.seed(seed)
    pts = []
    for k in range(n):
        for _ in range(30):
            q = (random.uniform(-w / 2, w / 2), random.uniform(-d / 2, d / 2))
            if all((q[0] - a) ** 2 + (q[1] - b) ** 2 > 0.6 for a, b in pts):
                break
        pts.append(q)
    return pts


@template("animal_scene", "Grupo de animales animados (caminan, comen, corren) en su terreno.",
          {"animal": "dog|cat|horse|cow|pig|sheep|chicken|deer|fox|wolf|bear|elephant|giraffe|lion|penguin|dinosaur|...",
           "count": "1-6", "action": "idle|walk|run|eat", "terrain": "land|sand|snow|forest|farm"})
def t_animal_scene(T, P):
    terr = P.get("terrain", "land")
    day((0.45, 0.65, 0.9))
    ground({"sand": "sand", "snow": "snow"}.get(terr, "land"), 10)
    random.seed(31)
    if terr in ("forest", "land"):
        for k in range(6):
            prop("tree", (random.uniform(-4, 4), random.uniform(2, 4.5), 0), random.uniform(1.2, 1.8))
    if terr == "farm":
        prop("barn", (-2.5, 3.2, 0), 2.6); prop("fence", (1.5, 2.2, 0), 1.2)
    n = max(1, min(6, int(P.get("count", 3))))
    a = P.get("action", "idle")
    for k, (x, y) in enumerate(_spread(n, 3.4, 1.6, 7)):
        o = prop(P.get("animal", "dog"), (x, y, 0), 0.9 if n > 2 else 1.2, action=a, align="x")
        if a in ("walk", "run"):
            dx = 1.2 if a == "walk" else 2.5
            key(o, 0, location=(x - dx, y, 0)); key(o, T, location=(x + dx, y, 0))
    orbit_cam(T, (0, 0, 0.5), 6.5, 5.6, 1.8, 1.5, -18, 10, lens=30)


@template("traffic", "Calle con trafico (autos, taxis, buses, camiones) entre edificios.",
          {"vehicles": "lista de grupos (car, taxi, bus, truck, police_car, ambulance, firetruck)", "time": "day|night"})
def t_traffic(T, P):
    """Calle vista a lo largo (formato vertical): los vehiculos vienen hacia la camara y se alejan."""
    night(33) if P.get("time") == "night" else day()
    ground("road", 14)
    box((0.12, 14, 0.02), (0, 0, 0.03), mat("lane", (0.9, 0.85, 0.3), emit=(0.9, 0.8, 0.2), strength=0.5))
    for sx in (-1, 1):
        box((1.4, 14, 0.12), (sx * 2.6, 0, 0.06), mat("walk", (0.6, 0.6, 0.62), 0.8))
        for k in range(6):
            prop("building", (sx * 4.0, -5 + k * 2.4, 0.12), 2.2)
    veh = (P.get("vehicles") or ["car", "taxi", "bus", "truck"])[:5]
    for k, v in enumerate(veh):
        lane = -0.85 if k % 2 == 0 else 0.85
        o = prop(v if v != "bus" or lib_index()["groups"].get("bus") else "truck", (lane, 0, 0), 1.3, align="x")
        o.rotation_euler = (0, 0, math.radians(90 if lane > 0 else -90))
        y0 = -6 + k * 2.6 if lane < 0 else 6 - k * 2.6
        d = 5.0 if lane < 0 else -5.0
        key(o, 0, location=(lane, y0, 0)); key(o, T, location=(lane, y0 + d, 0))
    cam, tgt = camera((0.4, -8.5, 2.4), (0, 2, 0.6), 30)
    key(cam, 0, location=(0.6, -8.5, 2.6)); key(cam, T, location=(-0.3, -7.0, 2.2))
    FOCUS.update(center=(0, 1.5, 0.6), r=9.0, z=2.4, a=0, lens=30, look_z=0, cam=cam, tgt=tgt)
    FOCUS["pool"] = ["wide", "push", "pull"]


@template("table_spread", "Mesa con varios objetos o alimentos encima (comida, productos, herramientas).",
          {"items": "lista de objetos o grupos (apple, pizza, coffee, burger, coin, phone...)", "setting": "kitchen|room|office"})
def t_table_spread(T, P):
    room_set(P.get("setting", "kitchen"))
    box((2.2, 1.2, 0.08), (0, 0, 0.78), mat("tbl", (0.55, 0.38, 0.24), 0.6), bevel=0.02)
    for x in (-1.0, 1.0):
        for y in (-0.5, 0.5):
            box((0.08, 0.08, 0.76), (x, y, 0.38), mat("tleg", (0.35, 0.24, 0.15)))
    items = (P.get("items") or ["apple", "bread", "cheese"])[:5]
    n = len(items)
    sc = 0.75 if n <= 2 else 0.6 if n <= 3 else 0.48
    for k, it in enumerate(items):
        x = (k - (n - 1) / 2) * min(0.65, 1.7 / max(1, n))
        o = prop(it, (x, -0.05 + 0.2 * (k % 2), 0.82), sc)
        s0 = tuple(o.scale)
        key(o, max(0, int(T * 0.1 * k) - 1), scale=(0, 0, 0)); key(o, int(T * 0.1 * k) + 6, scale=s0)
        event(int(T * 0.1 * k) + 2, "pop")
    orbit_cam(T, (0, 0, 1.0), 2.9, 2.5, 2.1, 1.9, -12, 10, lens=32)
    FOCUS["pool"] = ["wide", "push", "close", "top"]


@template("interior", "Sala/oficina amueblada con muebles reales de la biblioteca y 0-2 personas.",
          {"kind": "living|office|bedroom", "people": "0-2", "action": "idle|talk|sit|wave"})
def t_interior(T, P):
    k = P.get("kind", "living")
    room_set({"living": "room", "office": "office", "bedroom": "room"}.get(k, "room"))
    lay = {"living": [("sofa", (0.6, 1.0, 0), 1.6), ("table", (0.6, 0.2, 0), 0.9), ("lamp", (-1.6, 1.2, 0), 1.4), ("plant", (2.0, 1.2, 0), 0.9),
                      ("tv", (-1.2, 1.4, 0), 1.0)],
           "office": [("table", (0.8, 0.8, 0), 1.3), ("chair", (0.8, 0.2, 0), 0.9), ("computer", (0.8, 0.9, 0.8), 0.5), ("bookcase", (-1.8, 1.3, 0), 1.8),
                      ("plant", (2.0, 1.2, 0), 0.9)],
           "bedroom": [("bed", (1.0, 0.9, 0), 2.0), ("lamp", (2.2, 1.3, 0), 1.0), ("bookcase", (-1.8, 1.3, 0), 1.6), ("plant", (-0.6, 1.3, 0), 0.8)]}
    for name, loc, sc in lay.get(k, lay["living"]):
        prop(name, loc, sc, align="x" if name in ("sofa", "bed", "table") else None)
    for i in range(max(0, min(2, int(P.get("people", 1))))):
        c = person((-0.4 + i * 0.9, -0.3, 0), i, (P.get("shirts") or [P.get("shirt")])[0] if i == 0 else None, P=P)
        act(c, P.get("action", "talk"), T, i)
    orbit_cam(T, (0, 0.3, 1.0), 4.8, 4.0, 1.7, 1.5, -18, 8, lens=28)


@template("underwater", "Fondo marino: peces, tiburones, ballenas o pulpos nadando.",
          {"animal": "fish|shark|whale|dolphin|octopus", "count": "1-8"})
def t_underwater(T, P):
    world((0.02, 0.12, 0.22), 1.0); studio(200, (0.6, 0.85, 1.0))
    slab((10, 10, 0.4), (0, 0, -0.2), color=(0.75, 0.68, 0.5))
    random.seed(12)
    for k in range(7):
        prop("rock", (random.uniform(-4, 4), random.uniform(0, 4), 0), random.uniform(0.5, 1.2), lib=True)
    n = max(1, min(8, int(P.get("count", 5))))
    big = P.get("animal", "fish") in ("whale", "shark")
    for k, (x, y) in enumerate(_spread(n, 4, 2.5, 3)):
        z = random.uniform(0.8, 2.2)
        o = prop(P.get("animal", "fish"), (x, y, z), 1.8 if big else 0.7, action="swim", align="x")
        key(o, 0, location=(x - 1.5, y, z)); key(o, T, location=(x + 1.5, y, z + 0.2))
    orbit_cam(T, (0, 0.5, 1.3), 7.0, 6.0, 1.4, 1.6, -15, 10, lens=30)


@template("space_fleet", "Naves, satelites o asteroides flotando en el espacio con un planeta.",
          {"prop": "spaceship|satellite|asteroid|rocket|rover", "count": "1-5"})
def t_space_fleet(T, P):
    world(NIGHT, 1.0); stars(320, 45, seed=41); studio(260)
    prop("planet", (3.5, 6, 1.5), 4.0)
    n = max(1, min(5, int(P.get("count", 3))))
    for k, (x, y) in enumerate(_spread(n, 1.6, 1.5, 4)):
        o = prop(P.get("prop", "spaceship"), (x, y, 1.0 + 0.4 * k), 1.6 if n < 3 else 1.1, align="x")
        key(o, 0, location=(x - 1.0, y, 1.0 + 0.4 * k)); key(o, T, location=(x + 1.0, y, 1.1 + 0.4 * k))
    orbit_cam(T, (0, 0, 1.4), 6.0, 5.3, 1.8, 2.1, -12, 12, lens=30)
    FOCUS["pool"] = ["wide", "push", "pull"]


# ---------------- escenas de accion: el rayo ----------------
def _storm_world(flash_frames=()):
    w = bpy.data.worlds.new("storm"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.03, 0.04, 0.07, 1); bg.inputs[1].default_value = 1.0
    for f in flash_frames:  # el cielo se ilumina con cada rayo
        for df, v in ((-1, 1.0), (0, 14.0), (2, 3.0), (3, 9.0), (6, 1.0)):
            bg.inputs[1].default_value = v; bg.inputs[1].keyframe_insert("default_value", frame=max(0, f + df))
    bg.inputs[1].default_value = 1.0
    stars(60, 40, seed=3)
    studio(180, (0.55, 0.65, 1.0))
    for k in range(9):  # nubarrones
        random.seed(50 + k)
        prop("cloud", (random.uniform(-7, 7), random.uniform(2, 9), random.uniform(6.5, 8.5)), random.uniform(2.5, 4.5), color="gray", lib=False)


def _rain(T, n=160, area=8.0):
    random.seed(9)
    m = mat("rain", (0.7, 0.8, 1.0), 0.1, emit=(0.6, 0.75, 1.0), strength=0.6, alpha=0.5)
    root = empty("rain")
    for _ in range(n):
        x, y, z = random.uniform(-area / 2, area / 2), random.uniform(-area / 3, area / 2), random.uniform(0, 6)
        o = cyl(0.006, 0.35, (x, y, z), m, root, verts=4)
        o.rotation_euler = (math.radians(8), 0, 0)
    for f in range(0, T + 12, 10):  # la lluvia cae y se reinicia
        key(root, f, location=(0, 0, 0)); key(root, f + 9, location=(0, -0.3, -2.0))
    return root


def bolt(start, end, f_on, f_off=None, seed=1, width=0.07, parent=None, light=1.0, glow=60):
    """Rayo en zigzag con ramas; aparece en f_on y parpadea hasta f_off."""
    random.seed(seed)
    m = mat(f"bolt{seed}", (0.85, 0.92, 1.0), emit=(0.75, 0.85, 1.0), strength=glow)
    root = empty("bolt", (0, 0, 0), parent)
    a, b = Vector(start), Vector(end)
    pts = [a]
    n = 9
    for k in range(1, n):
        p = a.lerp(b, k / n)
        p += Vector((random.uniform(-0.6, 0.6), random.uniform(-0.25, 0.25), 0)) * (1 - k / n * 0.6)
        pts.append(p)
    pts.append(b)
    for k in range(len(pts) - 1):
        p0, p1 = pts[k], pts[k + 1]
        o = cyl(width * (1 - k / (len(pts) * 1.6)), (p1 - p0).length, (p0 + p1) / 2, m, root, verts=6)
        o.rotation_euler = Vector((0, 0, 1)).rotation_difference((p1 - p0).normalized()).to_euler()
        if 1 < k < len(pts) - 3 and random.random() < 0.55:  # rama
            q = p1 + Vector((random.uniform(-1.2, 1.2), random.uniform(-0.4, 0.4), -random.uniform(0.6, 1.4)))
            br = cyl(width * 0.35, (q - p1).length, (p1 + q) / 2, m, root, verts=5)
            br.rotation_euler = Vector((0, 0, 1)).rotation_difference((q - p1).normalized()).to_euler()
    L = point(tuple(b + Vector((0, 0, 1.0))), 0, (0.7, 0.8, 1.0))
    L.parent = root
    f_off = f_off or f_on + 7
    for f, sc, en in ((f_on - 1, 0, 0), (f_on, 1, 9000), (f_on + 2, 0, 0), (f_on + 3, 1, 7000), (f_off, 1, 3000), (f_off + 1, 0, 0)):
        key(root, max(0, f), scale=(sc, sc, sc) if sc else (0.0001, 0.0001, 0.0001))
        L.data.energy = en * light; L.data.keyframe_insert("energy", frame=max(0, f))
    return root


def skeleton(parent, glow=(0.4, 0.95, 1.0)):
    """Esqueleto brillante (rayos X) del tamano del muneco toon."""
    m = mat("bone", glow, 0.2, emit=glow, strength=2.2)
    r = empty("skeleton", (0, 0, 0), parent)
    sphere(0.17, (0, 0, 1.30), m, r, scale=(1, 0.95, 1.05))                       # craneo
    box((0.16, 0.08, 0.06), (0, -0.05, 1.17), m, r, bevel=0.02)                      # mandibula
    cyl(0.03, 0.55, (0, 0.02, 0.83), m, r, verts=6)                                  # columna
    for k in range(5):                                                               # costillas
        torus(0.15 - k * 0.012, 0.012, (0, 0.0, 1.0 - k * 0.07), m, r)
    box((0.3, 0.1, 0.08), (0, 0, 0.55), m, r, bevel=0.03)                            # pelvis
    for x in (-0.28, 0.28):
        cyl(0.025, 0.42, (x, 0, 0.8), m, r, verts=6)                                 # brazos
        cyl(0.03, 0.46, (x * 0.42, 0, 0.3), m, r, verts=6)                           # piernas
    return r


def _hero(T, P, loc=(0, 0, 0), scale=1.0):
    c = person(loc, 0, P.get("shirt", "orange"), scale, P={"people_style": "toon"})
    return c


def _body_meshes(c):
    return [o for o in c["root"].children_recursive if o.type == "MESH"]


def _xray(c, f0, f1, flicker=True):
    meshes = _body_meshes(c)                      # cuerpo (antes de crear el esqueleto)
    sk = skeleton(c["root"])
    bones = [o for o in sk.children_recursive if o.type == "MESH"]

    def show(f, body_visible):
        for o in meshes:
            o.hide_render = not body_visible; o.keyframe_insert("hide_render", frame=max(0, f))
        for o in bones:
            o.hide_render = body_visible; o.keyframe_insert("hide_render", frame=max(0, f))
    if f0 > 0:
        show(0, True)
    xr = True
    for f in (range(f0, f1 + 1, 2) if flicker else [f0]):
        show(f, not xr)
        xr = (not xr) if flicker and f < f1 - 3 else True
    show(f1 + 1, True)
    for o in meshes + bones:
        set_interp(o, "CONSTANT")
    return sk


def _scorch(c, f):
    """Ennegrece al muneco (tiznado) a partir del cuadro f."""
    seen = set()
    for o in _body_meshes(c):
        for slot in o.material_slots:
            mt = slot.material
            if not mt or mt.name in seen or not mt.use_nodes:
                continue
            seen.add(mt.name)
            bs = mt.node_tree.nodes.get("Principled BSDF")
            if not bs:
                continue
            col = tuple(bs.inputs["Base Color"].default_value)
            bs.inputs["Base Color"].keyframe_insert("default_value", frame=max(0, f - 1))
            bs.inputs["Base Color"].default_value = (col[0] * 0.18, col[1] * 0.16, col[2] * 0.15, 1)
            bs.inputs["Base Color"].keyframe_insert("default_value", frame=f)


def _smoke(loc, f0, T, n=10):
    random.seed(77)
    m = mat("smoke", (0.35, 0.35, 0.38), 0.9, alpha=0.55)
    for k in range(n):
        s0 = f0 + k * 3
        if s0 >= T:
            break
        o = sphere(0.12, loc, m, seg=10)
        x, y = random.uniform(-0.25, 0.25), random.uniform(-0.2, 0.2)
        key(o, max(0, s0 - 1), scale=(0.001, 0.001, 0.001), location=loc)
        key(o, s0, scale=(0.6, 0.6, 0.6), location=loc)
        key(o, min(T, s0 + 30), scale=(2.2, 2.2, 2.2), location=(loc[0] + x, loc[1] + y, loc[2] + 1.6))


@template("lightning", "Tormenta y rayo que le cae a un personaje: pre (antes, para cerrar en bucle), strike (impacto), xray (esqueleto), shock (onda de aire), aftermath (tiznado y humo), storm (vista general).",
          {"phase": "pre|strike|xray|shock|aftermath|storm", "shirt": "color", "camera": "single (opcional: una sola toma)"})
def t_lightning(T, P):
    ph = P.get("phase", "strike")
    hit = max(14, int(T * 0.22)) if ph == "strike" else 4
    flashes = [hit] if ph in ("strike", "xray") else ([int(T * 0.15), int(T * 0.55), int(T * 0.85)] if ph == "storm" else [])
    _storm_world(flashes)
    ground("land", 14)
    sphere(2.2, (0, 0.5, -1.7), mat("hill", (0.2, 0.33, 0.18), 0.9), scale=(1.6, 1.3, 1))
    _rain(T)
    top = (0.4, 1.5, 8.5)
    if ph == "storm":
        for k, f in enumerate(flashes):
            x = (-4, 3.5, -1)[k]
            bolt((x + 0.5, 4.5, 8.5), (x, 4.0, 0.0), f, seed=11 + k, width=0.12)
            event(f, "thunder")
        for k in range(3):
            prop("tree", (-5 + k * 4.5, 3.5, 0), 1.6)
        c = _hero(T, P, (0, 0, 0.45), 0.8)
        act(c, "look_up", T, 1)
        orbit_cam(T, (0, 1.5, 2.0), 11, 10, 2.2, 2.4, -10, 8, lens=26)
        FOCUS["seq"] = ["wide", "low", "pull"]
        return
    c = _hero(T, P, (0, 0, 0.47))
    head = (0, 0, 0.47 + 1.45)
    if ph == "pre":  # antes del rayo (sirve para cerrar en bucle con la escena inicial)
        act(c, "look_up", T, 1)
    elif ph == "strike":
        act(c, "look_up", T, 1)
        bolt(top, head, hit, hit + 8, seed=3)
        event(hit, "thunder"); event(hit, "impact")
        _xray(c, hit, hit + 7)
        _scorch(c, hit + 8)
        surprised(c, hit + 1)
        _smoke(head, hit + 8, T, 6)
    elif ph == "xray":
        bolt(top, head, 2, T, seed=4, light=0.05, glow=12)
        event(2, "zap")
        _xray(c, 0, T, flicker=False)
        for k in range(4):  # arcos alrededor
            random.seed(30 + k)
            a = random.uniform(0, 6.28)
            bolt((0.5 * math.cos(a), 0.5 * math.sin(a), 1.9), (0.7 * math.cos(a + 1), 0.7 * math.sin(a + 1), 0.6), 3 + k * 5,
                 3 + k * 5 + 4, seed=40 + k, width=0.02, light=0.02)
    elif ph == "shock":
        bolt(top, head, 0, T, seed=5, light=0.05, glow=12)
        m = mat("shock", (0.7, 0.85, 1.0), 0.05, emit=(0.6, 0.85, 1.0), strength=3, alpha=0.6)
        for k in range(3):
            s0 = k * int(T / 3)
            ring = torus(0.4, 0.025, (0, 0, 1.6), m)
            key(ring, max(0, s0 - 1), scale=(0.01, 0.01, 0.01)); key(ring, s0, scale=(0.3, 0.3, 0.3))
            key(ring, min(T, s0 + int(T / 2)), scale=(4, 4, 4))
            event(s0, "boom")
        _xray(c, 0, T, flicker=False)
    elif ph == "aftermath":
        _scorch(c, 0)
        _smoke(head, 0, T, 12)
        act(c, "surprised", T, 2)
        for side in "LR":  # pelos de punta
            pass
    orbit_cam(T, (0, 0, 1.3), 5.2, 4.2, 1.6, 1.5, -18, 12, lens=32)
    FOCUS["seq"] = {"pre": ["close", "low"], "strike": ["low", "close", "detail"], "xray": ["push", "low", "side"], "shock": ["wide", "top", "low"],
                    "aftermath": ["close", "side", "detail"]}.get(ph)


def iter_fcurves(idblock):
    ad = getattr(idblock, "animation_data", None)
    act = ad.action if ad else None
    if not act:
        return
    if hasattr(act, "fcurves"):
        yield from act.fcurves
        return
    for layer in act.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                yield from cb.fcurves


def set_interp(idblock, mode="LINEAR"):
    for fc in iter_fcurves(idblock):
        for kp in fc.keyframe_points:
            kp.interpolation = mode


def apply_director(T, plan, shake=True):
    """Reemplaza la orbita unica por varias tomas con cortes (plan = direction.shot_plan)."""
    if not FOCUS.get("cam") or len(plan) < 2 and plan[0]["kind"] == "wide":
        return False
    cam, tgt = FOCUS["cam"], FOCUS["tgt"]
    c = Vector(FOCUS["center"]); R = FOCUS["r"]; Z = FOCUS["z"] - c.z; A = FOCUS["a"]; L = FOCUS["lens"]
    look0 = c + Vector((0, 0, FOCUS.get("look_z", 0)))
    cam.animation_data_clear(); tgt.animation_data_clear()
    if cam.data.animation_data:
        cam.data.animation_data_clear()

    def pos(a, r, z):
        p = Vector((c.x + r * math.sin(math.radians(a)), c.y - r * math.cos(math.radians(a)), c.z + z))
        p.z = max(p.z, 0.18)
        return p

    path = []
    for k, sh in enumerate(plan):
        kind, f0 = sh["kind"], sh["f0"]
        f1 = sh["f1"] - 1 if k < len(plan) - 1 else sh["f1"]
        f1 = max(f1, f0 + 1)
        look = look0.copy()
        if kind == "wide":
            p0, p1, lens = pos(A - 14, R, Z), pos(A + 10, R * 0.95, Z), L
        elif kind == "close":
            p0, p1, lens = pos(A + 24, R * 0.7, Z * 0.7), pos(A + 32, R * 0.64, Z * 0.66), L * 1.05
        elif kind == "low":
            p0, p1, lens = pos(A - 38, R * 0.7, 0.25 - c.z), pos(A - 30, R * 0.66, 0.3 - c.z), L * 0.9
            look = look0 + Vector((0, 0, R * 0.08))
        elif kind == "push":
            p0, p1, lens = pos(A, R * 1.08, Z), pos(A + 4, R * 0.66, Z * 0.8), L
        elif kind == "pull":
            p0, p1, lens = pos(A + 6, R * 0.64, Z * 0.75), pos(A, R * 1.05, Z * 1.05), L
        elif kind == "side":
            p0, p1, lens = pos(A + 55, R * 0.9, Z * 0.8), pos(A + 45, R * 0.88, Z * 0.82), L
        elif kind == "top":
            p0, p1, lens = pos(A + 8, R * 0.55, R * 0.85), pos(A + 18, R * 0.52, R * 0.8), L * 0.95
        else:  # detail
            p0, p1, lens = pos(A - 22, R * 0.5, Z * 0.55), pos(A - 30, R * 0.46, Z * 0.52), L * 1.15
        for f, p in ((f0, p0), (f1, p1)):
            key(cam, f, location=tuple(p)); key(tgt, f, location=tuple(look))
            cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
        path.append((f0, f1, p0, p1))
    if shake:
        for fi, kind in EVENTS:
            if kind not in ("impact", "thunder", "boom"):
                continue
            seg = next(((a, b, p0, p1) for a, b, p0, p1 in path if a <= fi <= b), None)
            if not seg:
                continue
            a, b, p0, p1 = seg
            random.seed(fi)
            for k in range(0, 10):
                f = fi + k
                if f > b:
                    break
                t = (f - a) / max(1, b - a)
                base = p0.lerp(p1, t)
                amp = 0.12 * (1 - k / 10) * max(1.0, (p0 - c).length / 5)
                key(cam, f, location=tuple(base + Vector((random.uniform(-amp, amp), random.uniform(-amp, amp), random.uniform(-amp, amp)))))
            t = (min(b, fi + 10) - a) / max(1, b - a)
            key(cam, min(b, fi + 10), location=tuple(p0.lerp(p1, t)))
    for ob in (cam, tgt, cam.data):  # lineal: sin curvas raras alrededor de los cortes
        set_interp(ob, "LINEAR")
    return True


def render_scene(name, T, P):
    FOCUS.clear(); EVENTS.clear()
    if name not in TEMPLATES:
        print(f"[templates] plantilla '{name}' no existe; uso object_showcase", flush=True)
        name, P = "object_showcase", {"prop": P.get("prop", "question")}
    TEMPLATES[name][0](T, P)
