"""Biblioteca de objetos 3D. prop(name, loc, scale) devuelve un Empty raiz.

Orden de busqueda:
  1) assets/models/<name>.glb (modelos sueltos, ver tools/add_asset.py)
  2) clave exacta de la biblioteca: "kenney-car/sedan", "quaternius-animals/fox"...
  3) grupo de la biblioteca ("car", "dog", "tree"...): elige una variante (fija por video y escena)
  4) version procedural de este archivo (PROPS)
  5) un 'misterio' (caja con signo ?) para que el render nunca falle
Los GLB de assets/lib se bajan bajo demanda (raw.githubusercontent) si no estan en disco.
"""
import hashlib
import os
import re
import urllib.request
import json
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

from kit import box, cone, cyl, empty, ico, mat, put, sphere, torus

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "assets" / "models"
INDEX = ROOT / "assets" / "index.json"
LIB = ROOT / "assets" / "lib"
LIB_URL = os.environ.get("LIB_URL", "https://raw.githubusercontent.com/matheustescarolo-lab/faceless-render/main/assets/lib/")
CACHE = Path(os.environ.get("LIB_CACHE", "/tmp/libcache"))
USE_LIB = os.environ.get("USE_LIB", "1") != "0"
SEED = "x"          # lo fija render_job: "<job_id>:<escena>" -> mismas variantes en todos los trozos
_count = {}
_lib = None
# nombre procedural -> grupo equivalente de la biblioteca (para variedad)
PROC2GROUP = {"jet": "plane", "f1car": "race_car", "gold_bar": "gold", "diamond": "gem", "flask": "potion", "coins": "coin",
              "palm": "palm", "moneybag": "money", "safe": "chest", "book": "book", "phone": "phone", "car": "car", "train": "train",
              "tree": "tree", "rock": "rock", "house": "house", "building": "building", "dog": "dog", "cat": "cat", "cow": "cow",
              "bird": "bird", "fish": "fish", "rocket": "rocket", "mountain": "mountain", "cloud": "cloud", "planet": "planet",
              "motorcycle": "motorcycle", "clock": "clock", "satellite": "satellite"}
NO_LIB = {"pedestal", "question", "warning", "iss", "brain", "heart", "lightning", "coin", "coins", "moneybag", "safe", "clock",
          "shield", "lock", "piggybank", "balance", "compass", "hourglass", "gold_bar", "lightbulb", "chip", "atom", "gear", "eye",
          "globe", "arrow_up", "arrow_down", "diamond", "water_drop", "glass", "dice", "chess", "microscope", "flask", "sun", "moon"}

PAL = {
    "white": (0.92, 0.92, 0.94), "red": (0.85, 0.2, 0.18), "orange": (0.95, 0.55, 0.12), "yellow": (0.98, 0.8, 0.2),
    "green": (0.2, 0.6, 0.3), "blue": (0.15, 0.35, 0.8), "navy": (0.08, 0.12, 0.3), "purple": (0.5, 0.25, 0.7),
    "gray": (0.5, 0.52, 0.56), "black": (0.06, 0.06, 0.07), "brown": (0.45, 0.3, 0.18), "pink": (0.95, 0.5, 0.6),
    "gold": (0.9, 0.68, 0.2), "teal": (0.1, 0.6, 0.6),
}


def C(name, default="gray"):
    return PAL.get(str(name or default).lower(), PAL[default])


def _aliases():
    try:
        return json.loads(INDEX.read_text(encoding="utf-8")).get("aliases", {})
    except Exception:
        return {}


def lib_index():
    global _lib
    if _lib is None:
        try:
            _lib = json.loads((LIB / "index.json").read_text(encoding="utf-8"))
        except Exception:
            _lib = {"models": {}, "groups": {}}
    return _lib


def pick(group, salt=""):
    """Variante deterministica de un grupo (misma en todos los trozos de una escena)."""
    keys = lib_index()["groups"].get(group, [])
    if not keys:
        return None
    n = _count.get(group, 0); _count[group] = n + 1
    h = int(hashlib.md5(f"{SEED}|{group}|{n}|{salt}".encode()).hexdigest(), 16)
    return keys[h % len(keys)]


def _lib_path(key):
    m = lib_index()["models"].get(key)
    if not m:
        return None
    local = LIB / m["file"]
    if local.exists():
        return local
    dst = CACHE / m["file"]
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(3):
            try:
                req = urllib.request.Request(LIB_URL + urllib.request.quote(m["file"]), headers={"User-Agent": "faceless-render"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    dst.write_bytes(r.read())
                break
            except Exception as e:
                print(f"[props] descarga {key}: {e}", flush=True)
    return dst if dst.exists() else None


ACTION_MAP = {"idle": ["idle_neutral", "idle", "standing"], "talk": ["emote_yes", "emote-yes", "idle_neutral", "idle"], "wave": ["wave"],
              "walk": ["walk"], "run": ["run", "gallop", "walk"], "surprised": ["hitreact", "hit_react", "jump", "idle"],
              "look_up": ["idle_2", "idle"], "point_up": ["wave", "interact"], "think": ["idle_neutral", "idle"],
              "sit": ["sitting", "sit", "idle"], "eat": ["eating", "eat", "idle"], "fly": ["fly", "flying", "idle"],
              "swim": ["swim", "swimming", "idle"], "dance": ["dance", "idle"]}


def play(root, action="idle", acts=None):
    """Reproduce en bucle la animacion mas parecida a 'action' en las armaduras importadas bajo root."""
    arms = [o for o in root.children_recursive if o.type == "ARMATURE"]
    names = ACTION_MAP.get(action, [action]) + ["idle"]
    for arm in arms:
        acts = acts if acts is not None else list(bpy.data.actions)
        cand = None
        for w in names:
            cand = next((a for a in acts if a.name.split("|")[-1].lower() == w), None) or \
                next((a for a in acts if w in a.name.split("|")[-1].lower()), None)
            if cand:
                break
        if not cand:
            continue
        ad = arm.animation_data or arm.animation_data_create()
        ad.action = None
        for t in list(ad.nla_tracks):
            ad.nla_tracks.remove(t)
        st = ad.nla_tracks.new().strips.new("loop", 0, cand)
        if hasattr(st, "action_slot") and st.action_slot is None and len(getattr(cand, "slots", [])):
            st.action_slot = cand.slots[0]
        st.repeat = 60
    return bool(arms)


def _import_lib(key, action=None, align=None, real=False):
    path = _lib_path(key)
    if not path:
        return None
    before, abefore = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new_acts = [a for a in bpy.data.actions if a not in abefore]
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o)
    new = [o for o in bpy.data.objects if o not in before]
    if any(o.type == "ARMATURE" for o in new):  # algunos personajes traen una esfera/cubo de trabajo suelta
        for o in [o for o in new if o.type == "MESH" and o.parent is None and
                  re.match(r"^(Icosphere|Cube|Sphere|UVSphere|Plane|Cylinder)(\.\d+)?$", o.name)]:
            new.remove(o); bpy.data.objects.remove(o)
    root = empty(key.split("/")[-1])
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    holder = empty(key.split("/")[-1] + "_n")
    if pts:
        mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
        d = mx - mn
        for o in new:
            if o.parent == root:
                o.location -= Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
        root.scale = (1.0 if real and max(d) < 3 else 1 / (max(d) or 1),) * 3
        if align == "x" and d.y > d.x * 1.2:
            root.rotation_euler = (0, 0, math.radians(90))
    root.parent = holder
    play(root, action or "idle", new_acts)
    return holder
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    root = empty(name)
    for o in new:
        if o.parent is None:
            o.parent = root
    # normalizar: altura ~1 y base en z=0
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    if pts:
        zmin = min(p.z for p in pts); h = max(p.z for p in pts) - zmin or 1
        cx = sum(p.x for p in pts) / len(pts); cy = sum(p.y for p in pts) / len(pts)
        for o in new:
            if o.parent == root:
                o.location -= Vector((cx, cy, zmin))
        root.scale = (1 / h,) * 3
        holder = empty(name + "_n"); root.parent = holder
        return holder
    return root


# ---------------- procedurales ----------------
def p_boat(color="orange"):
    r = empty("boat")
    box((1.6, 0.7, 0.28), (0, 0, 0.1), mat("hull", C(color, "orange") if color != "orange" else (0.75, 0.32, 0.18), 0.6), r, bevel=0.12, smooth=True)
    box((1.4, 0.5, 0.05), (0, 0, 0.25), mat("deck", (0.55, 0.38, 0.22), 0.7), r)
    cyl(0.03, 1.6, (0.35, 0.1, 1.0), mat("mast", (0.4, 0.3, 0.2)), r, verts=8)
    me = bpy.data.meshes.new("sail"); me.from_pydata([(0.35, 0.12, 1.75), (0.35, 0.12, 0.35), (-0.45, 0.12, 0.4)], [], [(0, 1, 2)])
    so = bpy.data.objects.new("sail", me); bpy.context.collection.objects.link(so); put(so, mat("sail", (0.95, 0.93, 0.88), 0.8), r, smooth=False)
    return r


def p_iss(color=None):
    r = empty("iss")
    m, pn = mat("issm", (0.85, 0.85, 0.88), 0.35, metal=0.4), mat("panel", (0.06, 0.12, 0.35), 0.25, emit=(0.05, 0.1, 0.3), strength=0.6)
    box((4.2, 0.12, 0.12), (0, 0, 0), m, r)
    for x in (-1.7, -1.15, 1.15, 1.7):
        for y in (-0.75, 0.75):
            box((0.45, 1.2, 0.02), (x, y, 0), pn, r)
    for x in (-0.5, 0, 0.5):
        cyl(0.17, 0.6, (x, 0, -0.25), m, r, rot=(math.radians(90), 0, 0), verts=14)
    return r


def p_satellite(color="gold"):
    r = empty("sat")
    box((0.35, 0.35, 0.45), (0, 0, 0), mat("satb", C(color, "gold"), 0.3, metal=0.8), r, bevel=0.02)
    for x in (-0.55, 0.55):
        box((0.6, 0.02, 0.3), (x, 0, 0), mat("pan2", (0.08, 0.15, 0.4), 0.3), r)
    cone(0.12, 0.0, 0.2, (0, 0, 0.33), mat("dish", (0.9, 0.9, 0.9)), r)
    return r


def p_island(color=None):
    r = empty("isl")
    ico(0.9, (0, 0, -0.35), mat("sand", (0.85, 0.75, 0.5), 0.9), r, scale=(1.4, 1.1, 0.5))
    ico(0.5, (0.2, 0.1, 0.05), mat("rock", (0.35, 0.3, 0.27), 0.9), r, scale=(1, 0.9, 0.9))
    p_palm_into(r, (-0.35, -0.1, 0.0), 0.8)
    return r


def p_palm_into(r, loc, s=1.0):
    cyl(0.04 * s, 0.8 * s, (loc[0], loc[1], loc[2] + 0.4 * s), mat("trunk", (0.45, 0.3, 0.18)), r, rot=(0, math.radians(10), 0), verts=6)
    for k in range(5):
        cone(0.25 * s, 0.0, 0.6 * s, (loc[0] + 0.07 * s, loc[1], loc[2] + 0.8 * s), mat("leaf", (0.2, 0.55, 0.2), 0.8), r,
             rot=(math.radians(70), 0, math.radians(k * 72)), verts=4)


def p_palm(color=None):
    r = empty("palm"); p_palm_into(r, (0, 0, 0), 1.4); return r


def p_tree(color="green"):
    r = empty("tree")
    cyl(0.08, 0.6, (0, 0, 0.3), mat("trunk", (0.42, 0.28, 0.16)), r, verts=6)
    for k, (z, rr) in enumerate(((0.75, 0.45), (1.05, 0.35), (1.3, 0.24))):
        cone(rr, 0.0, 0.5, (0, 0, z), mat("pine", C(color, "green"), 0.8), r, verts=7)
    return r


def p_rock(color="gray"):
    r = empty("rock"); ico(0.5, (0, 0, 0.3), mat("rk", C(color, "gray"), 0.9), r, scale=(1.2, 1, 0.8)); return r


def p_jet(color="white", square=False):
    r = empty("jet")
    B, St, Wn = mat("jetb", C(color, "white"), 0.35), mat("jets", (0.05, 0.15, 0.45), 0.4), mat("win", (0.05, 0.08, 0.12), 0.1)
    cyl(0.45, 5, (0, 0, 0), B, r, rot=(0, math.pi / 2, 0), verts=24)
    sphere(0.45, (2.5, 0, 0), B, r, scale=(1.6, 1, 1))
    cone(0.45, 0.12, 1.6, (-3.3, 0, 0.12), B, r, rot=(0, -math.pi / 2, 0), verts=24)
    box((1.4, 5.2, 0.08), (0.1, 0, -0.15), B, r, bevel=0.03)
    box((0.9, 0.08, 1.0), (-3.6, 0, 0.6), St, r, bevel=0.03)
    box((0.6, 1.8, 0.06), (-3.6, 0, 0.2), B, r, bevel=0.02)
    box((5.2, 0.92, 0.08), (0, 0, -0.08), St, r)
    for i in range(9):
        x = 1.8 - i * 0.42
        if square:
            box((0.17, 0.05, 0.17), (x, -0.44, 0.17), Wn, r)
        else:
            sphere(0.09, (x, -0.44, 0.17), Wn, r, scale=(0.8, 0.3, 1.1))
    r.scale = (0.35,) * 3
    return r


def p_rocket(color="white"):
    r = empty("rocket")
    cyl(0.3, 2.0, (0, 0, 1.0), mat("rk", C(color, "white"), 0.4), r, verts=20)
    cone(0.3, 0.0, 0.7, (0, 0, 2.35), mat("rkn", PAL["red"], 0.4), r, verts=20)
    for a in range(3):
        box((0.04, 0.5, 0.5), (0.3 * math.cos(a * 2.09), 0.3 * math.sin(a * 2.09), 0.25), mat("fin", PAL["red"]), r,
            rot=(0, 0, a * 2.09))
    sphere(0.12, (0, -0.28, 1.5), mat("rkw", (0.3, 0.6, 1), 0.1), r, seg=12)
    return r


def p_car(color="red"):
    r = empty("car")
    box((1.6, 0.8, 0.35), (0, 0, 0.35), mat("car", C(color, "red"), 0.35), r, bevel=0.1, smooth=True)
    box((0.9, 0.72, 0.3), (-0.1, 0, 0.65), mat("cabin", (0.15, 0.2, 0.3), 0.1), r, bevel=0.08, smooth=True)
    for x in (-0.5, 0.5):
        for y in (-0.42, 0.42):
            cyl(0.18, 0.12, (x, y, 0.18), mat("tire", (0.05, 0.05, 0.05), 0.8), r, rot=(math.radians(90), 0, 0), verts=16)
    return r


def p_f1car(color="red"):
    r = empty("f1")
    m = mat("f1", C(color, "red"), 0.3)
    box((2.2, 0.35, 0.18), (0, 0, 0.22), m, r, bevel=0.05, smooth=True)
    cone(0.18, 0.04, 0.8, (1.4, 0, 0.2), m, r, rot=(0, math.radians(90), 0), verts=12)
    box((0.3, 1.0, 0.04), (1.75, 0, 0.12), m, r)
    box((0.25, 0.9, 0.04), (-1.05, 0, 0.55), m, r)
    for x, rr in ((0.9, 0.17), (-0.8, 0.22)):
        for y in (-0.45, 0.45):
            cyl(rr, 0.22, (x, y, rr), mat("tire", (0.05, 0.05, 0.05), 0.8), r, rot=(math.radians(90), 0, 0), verts=16)
    sphere(0.12, (0.1, 0, 0.42), mat("helm", PAL["yellow"], 0.3), r, seg=12)
    return r


def p_train(color="blue"):
    r = empty("train")
    for k in range(3):
        box((1.5, 0.7, 0.8), (-k * 1.6, 0, 0.55), mat("tr", C(color, "blue"), 0.4), r, bevel=0.08, smooth=True)
        for x in (-0.5, 0.5):
            cyl(0.15, 0.75, (-k * 1.6 + x, 0, 0.15), mat("tw", (0.1, 0.1, 0.1)), r, rot=(math.radians(90), 0, 0), verts=12)
    return r


def p_building(color="gray", h=None):
    r = empty("bld")
    hh = h or random.uniform(1.2, 3.0)
    box((0.9, 0.9, hh), (0, 0, hh / 2), mat("bld", C(color, "gray"), 0.7), r)
    win = mat("bwin", (1, 0.85, 0.5), emit=(1, 0.8, 0.45), strength=2)
    for z in range(int(hh / 0.35)):
        for x in (-0.22, 0.22):
            if random.random() < 0.6:
                box((0.18, 0.02, 0.16), (x, -0.46, 0.25 + z * 0.35), win, r)
    return r


def p_house(color="orange"):
    r = empty("house")
    box((1.2, 1.0, 0.8), (0, 0, 0.4), mat("hw", (0.9, 0.86, 0.78), 0.8), r)
    bpy.ops.mesh.primitive_cone_add(radius1=0.95, depth=0.6, vertices=4, location=(0, 0, 1.1), rotation=(0, 0, math.radians(45)))
    put(bpy.context.object, mat("roof", C(color, "orange"), 0.7), r, smooth=False)
    box((0.25, 0.02, 0.45), (0, -0.51, 0.22), mat("door", PAL["brown"]), r)
    return r


def p_bank(color="white"):
    r = empty("bank")
    box((2.0, 1.2, 0.2), (0, 0, 0.1), mat("bk", C(color, "white"), 0.6), r)
    for x in (-0.7, -0.25, 0.25, 0.7):
        cyl(0.1, 1.0, (x, -0.4, 0.7), mat("col", C(color, "white"), 0.6), r, verts=12)
    box((2.0, 1.2, 0.15), (0, 0, 1.28), mat("bk2", C(color, "white"), 0.6), r)
    bpy.ops.mesh.primitive_cone_add(radius1=1.2, depth=0.45, vertices=3, location=(0, 0, 1.55), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.scale = (1, 0.5, 1); put(o, mat("ped", C(color, "white"), 0.6), r, smooth=False)
    return r


def p_coin(color="gold"):
    r = empty("coin")
    cyl(0.4, 0.08, (0, 0, 0.04), mat("coin", C(color, "gold"), 0.25, metal=0.9), r, verts=24)
    return r


def p_coins(color="gold", n=6):
    r = empty("coins")
    for k in range(n):
        cyl(0.4, 0.08, (random.uniform(-0.03, 0.03), random.uniform(-0.03, 0.03), 0.04 + k * 0.085), mat("coin", C(color, "gold"), 0.25, metal=0.9), r, verts=24)
    return r


def p_moneybag(color="green"):
    """Costal de dinero: bolsa verde amarrada con cuerda dorada y signo $ dorado al frente."""
    import bpy as _b
    r = empty("bag")
    body = C(color, "green")
    sphere(0.5, (0, 0, 0.5), mat("bag", body, 0.75), r, scale=(1, 0.9, 0.95))
    cone(0.22, 0.12, 0.22, (0, 0, 0.98), mat("bag2", body, 0.75), r, verts=12)
    torus(0.17, 0.035, (0, 0, 0.92), mat("rope", (0.95, 0.72, 0.2), 0.4), r)
    for ang in (-0.5, 0.5):
        cone(0.12, 0.02, 0.2, (ang * 0.25, 0, 1.15), mat("bag3", body, 0.75), r, verts=8)
    _b.ops.object.text_add(location=(0, -0.47, 0.32))
    t = _b.context.object; t.data.body = "$"; t.data.size = 0.55; t.data.extrude = 0.04; t.data.align_x = "CENTER"
    t.rotation_euler = (math.radians(90), 0, 0)
    put(t, mat("dollar", (1.0, 0.78, 0.2), 0.3, emit=(1.0, 0.7, 0.15), strength=1.2), r, smooth=False)
    return r


def p_safe(color="gray"):
    r = empty("safe")
    box((1.0, 0.9, 1.1), (0, 0, 0.55), mat("safe", C(color, "gray"), 0.4, metal=0.6), r, bevel=0.06)
    cyl(0.18, 0.05, (0, -0.47, 0.6), mat("dial", PAL["black"]), r, rot=(math.radians(90), 0, 0), verts=20)
    return r


def p_phone(color="black"):
    r = empty("phone")
    box((0.5, 0.06, 1.0), (0, 0, 0.5), mat("ph", C(color, "black"), 0.3), r, bevel=0.06)
    box((0.44, 0.02, 0.9), (0, -0.035, 0.5), mat("scr", (0.2, 0.4, 0.9), emit=(0.2, 0.45, 1), strength=1.5), r)
    return r


def p_book(color="red"):
    r = empty("book")
    box((0.7, 1.0, 0.15), (0, 0, 0.08), mat("bk", C(color, "red"), 0.6), r, bevel=0.02)
    box((0.66, 0.96, 0.12), (0.02, 0, 0.08), mat("pg", (0.95, 0.93, 0.85), 0.8), r)
    return r


def p_flask(color="green"):
    r = empty("flask")
    cone(0.35, 0.1, 0.6, (0, 0, 0.3), mat("glass", (0.8, 0.9, 1.0), 0.05, alpha=0.4), r, verts=16)
    cyl(0.1, 0.3, (0, 0, 0.75), mat("glass2", (0.8, 0.9, 1.0), 0.05, alpha=0.4), r, verts=12)
    cone(0.3, 0.12, 0.35, (0, 0, 0.18), mat("liq", C(color, "green"), 0.2, emit=C(color, "green"), strength=1.5), r, verts=16)
    return r


def p_brain(color="pink"):
    r = empty("brain")
    for x in (-0.22, 0.22):
        sphere(0.38, (x, 0, 0.45), mat("brain", C(color, "pink"), 0.6), r, scale=(0.85, 1.2, 0.85))
    for k in range(10):
        torus(0.12, 0.03, (random.uniform(-0.4, 0.4), random.uniform(-0.35, 0.35), 0.62 + random.uniform(-0.1, 0.12)), mat("fold", C(color, "pink"), 0.6), r,
              rot=(random.uniform(0, 1), random.uniform(0, 1), 0))
    return r


def p_heart(color="red"):
    r = empty("heart")
    for x in (-0.22, 0.22):
        sphere(0.3, (x, 0, 0.65), mat("hrt", C(color, "red"), 0.4), r)
    cone(0.5, 0.0, 0.7, (0, 0, 0.3), mat("hrt", C(color, "red"), 0.4), r, rot=(math.pi, 0, 0), verts=24)
    return r


def p_clock(color="white"):
    r = empty("clock")
    cyl(0.6, 0.15, (0, 0, 0.6), mat("clk", C(color, "white"), 0.5), r, rot=(math.radians(90), 0, 0), verts=32)
    torus(0.6, 0.06, (0, 0, 0.6), mat("rim", PAL["gold"], 0.3, metal=0.7), r, rot=(math.radians(90), 0, 0))
    box((0.04, 0.02, 0.4), (0, -0.09, 0.75), mat("hand", PAL["black"]), r)
    box((0.3, 0.02, 0.04), (0.12, -0.09, 0.6), mat("hand", PAL["black"]), r)
    return r


def p_lightning(color="yellow"):
    r = empty("bolt")
    me = bpy.data.meshes.new("bolt")
    pts = [(0, 0, 1.6), (0.35, 0, 1.6), (0.1, 0, 0.95), (0.4, 0, 0.95), (-0.15, 0, 0), (0.05, 0, 0.75), (-0.2, 0, 0.75)]
    me.from_pydata(pts, [], [(0, 1, 2, 3, 4, 5, 6)])
    o = bpy.data.objects.new("bolt", me); bpy.context.collection.objects.link(o)
    sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.12
    put(o, mat("bolt", C(color, "yellow"), emit=C(color, "yellow"), strength=6), r, smooth=False)
    return r


def p_sun(color="yellow"):
    r = empty("sun")
    ico(0.8, (0, 0, 0.8), mat("sun", (1, 0.7, 0.2), emit=(1, 0.65, 0.15), strength=10), r, sub=2)
    return r


def p_moon(color="gray"):
    r = empty("moon"); ico(0.6, (0, 0, 0.6), mat("moon", (0.75, 0.75, 0.78), 0.9), r, sub=2); return r


def p_planet(color="blue"):
    r = empty("planet")
    ico(0.8, (0, 0, 0.8), mat("pl", C(color, "blue"), 0.6), r, sub=2)
    torus(1.3, 0.05, (0, 0, 0.8), mat("ringp", (0.9, 0.8, 0.6), 0.6), r, rot=(math.radians(70), 0, 0))
    return r


def p_cloud(color="white"):
    r = empty("cloud")
    for (x, z, s) in ((0, 0.4, 0.5), (0.45, 0.35, 0.38), (-0.45, 0.33, 0.36), (0.15, 0.7, 0.35)):
        ico(s, (x, 0, z), mat("cl", C(color, "white"), 0.95), r, sub=1)
    return r


def p_mountain(color="gray"):
    r = empty("mtn")
    cone(1.2, 0.0, 1.8, (0, 0, 0.9), mat("mt", C(color, "gray"), 0.9), r, verts=7)
    cone(0.45, 0.0, 0.6, (0, 0, 1.55), mat("snow", (0.95, 0.95, 0.97), 0.8), r, verts=7)
    return r


def p_volcano(color="brown"):
    r = empty("volc")
    cone(1.4, 0.35, 1.6, (0, 0, 0.8), mat("vc", (0.3, 0.2, 0.15), 0.9), r, verts=9)
    cyl(0.33, 0.05, (0, 0, 1.6), mat("lava", (1, 0.3, 0.05), emit=(1, 0.3, 0.05), strength=8), r, verts=12)
    return r


def _quad(body_col, head_col, scale=1.0, ears=None, tail=True):
    r = empty("animal")
    B = mat("an", body_col, 0.7)
    sphere(0.35, (0, 0, 0.55), B, r, scale=(1.5, 0.8, 0.8))
    sphere(0.22, (0.55, 0, 0.8), mat("anh", head_col, 0.7), r)
    for x in (-0.3, 0.3):
        for y in (-0.15, 0.15):
            cyl(0.06, 0.4, (x, y, 0.2), B, r, verts=8)
    for y in (-0.08, 0.08):
        sphere(0.03, (0.74, y, 0.86), mat("aeye", PAL["black"]), r, seg=8)
    if ears:
        for y in (-0.1, 0.1):
            cone(0.07, 0.0, 0.15, (0.5, y, 1.02), mat("ear", head_col), r, verts=6)
    if tail:
        cyl(0.03, 0.35, (-0.6, 0, 0.7), B, r, rot=(0, math.radians(-40), 0), verts=6)
    r.scale = (scale,) * 3
    return r


def p_dog(color="brown"): return _quad(C(color, "brown"), C(color, "brown"), 1.0, ears=True)
def p_cat(color="orange"): return _quad(C(color, "orange"), C(color, "orange"), 0.8, ears=True)
def p_cow(color="white"): return _quad((0.95, 0.95, 0.95), (0.95, 0.95, 0.95), 1.4, ears=True)


def p_bird(color="white"):
    r = empty("bird")
    sphere(0.15, (0, 0, 0.5), mat("bd", C(color, "white"), 0.6), r, scale=(1.4, 0.8, 0.8))
    for y in (-0.25, 0.25):
        cone(0.18, 0.0, 0.05, (0, y, 0.55), mat("wing", C(color, "white")), r, rot=(0, 0, math.radians(90 if y > 0 else -90)), verts=3)
    cone(0.04, 0.0, 0.1, (0.22, 0, 0.52), mat("beak", PAL["orange"]), r, rot=(0, math.radians(90), 0), verts=6)
    return r


def p_fish(color="orange"):
    r = empty("fish")
    sphere(0.2, (0, 0, 0.3), mat("fsh", C(color, "orange"), 0.4), r, scale=(1.8, 0.6, 0.9))
    cone(0.15, 0.0, 0.2, (-0.42, 0, 0.3), mat("fsh", C(color, "orange"), 0.4), r, rot=(0, math.radians(-90), 0), verts=3)
    return r


def p_warning(color="yellow"):
    r = empty("warn")
    bpy.ops.mesh.primitive_cone_add(radius1=0.8, depth=0.08, vertices=3, location=(0, 0, 0.8), rotation=(math.radians(90), 0, 0))
    put(bpy.context.object, mat("wr", C(color, "yellow"), 0.5), r, smooth=False)
    box((0.08, 0.02, 0.4), (0, -0.06, 0.85), mat("wb", PAL["black"]), r)
    sphere(0.05, (0, -0.06, 0.55), mat("wb", PAL["black"]), r, seg=8)
    return r


def p_question(color="yellow"):
    r = empty("q")
    bpy.ops.object.text_add(location=(0, 0, 0))
    t = bpy.context.object; t.data.body = "?"; t.data.extrude = 0.1; t.data.size = 1.6; t.rotation_euler = (math.radians(90), 0, 0)
    t.data.align_x = "CENTER"
    put(t, mat("qm", C(color, "yellow"), 0.4, emit=C(color, "yellow"), strength=1.5), r, smooth=False)
    return r


def p_pedestal(color="navy"):
    r = empty("ped"); cyl(0.9, 0.3, (0, 0, 0.15), mat("pd", C(color, "navy"), 0.5), r, verts=40, bevel=0.03); return r


def p_balance(color="gold"):
    r = empty("balance"); m = mat("bal", C(color, "gold"), 0.3, metal=0.8)
    cyl(0.35, 0.08, (0, 0, 0.04), m, r, verts=24); cyl(0.04, 1.2, (0, 0, 0.64), m, r, verts=10)
    box((1.4, 0.06, 0.06), (0, 0, 1.24), m, r)
    for x in (-0.65, 0.65):
        cyl(0.01, 0.4, (x, 0, 1.04), m, r, verts=6)
        cyl(0.26, 0.04, (x, 0, 0.84), m, r, verts=20)
    return r


def p_compass(color="red"):
    r = empty("compass")
    cyl(0.6, 0.12, (0, 0, 0.06), mat("cmb", PAL["gold"], 0.3, metal=0.8), r, verts=32)
    cyl(0.54, 0.02, (0, 0, 0.125), mat("cmf", (0.95, 0.93, 0.85), 0.6), r, verts=32)
    cone(0.07, 0.0, 0.45, (0, 0.22, 0.14), mat("cmn", C(color, "red"), emit=C(color, "red"), strength=0.5), r, rot=(math.radians(-90), 0, 0), verts=4)
    cone(0.07, 0.0, 0.45, (0, -0.22, 0.14), mat("cms", PAL["navy"]), r, rot=(math.radians(90), 0, 0), verts=4)
    return r


def p_hourglass(color="gold"):
    r = empty("hourglass"); w = mat("hgw", PAL["brown"], 0.6)
    for z in (0.04, 1.16):
        cyl(0.42, 0.08, (0, 0, z), w, r, verts=24)
    g = mat("hgg", (0.8, 0.9, 1.0), 0.05, alpha=0.35)
    cone(0.35, 0.04, 0.54, (0, 0, 0.35), g, r, verts=20); cone(0.04, 0.35, 0.54, (0, 0, 0.85), g, r, verts=20)
    sand = mat("sand", C(color, "gold"), 0.8)
    cone(0.28, 0.02, 0.25, (0, 0, 0.21), sand, r, verts=20); cone(0.02, 0.26, 0.22, (0, 0, 0.75), sand, r, verts=20)
    return r


def p_gold_bar(color="gold"):
    r = empty("gold_bar"); m = mat("gb", C(color, "gold"), 0.35, metal=0.5, emit=C(color, "gold"), strength=0.25)
    for k, (x, y, z) in enumerate(((-0.3, 0, 0.12), (0.3, 0, 0.12), (0, 0, 0.36))):
        box((0.55, 0.3, 0.22), (x, y, z), m, r, bevel=0.03)
    return r


def p_piggybank(color="pink"):
    r = empty("piggy"); m = mat("pig", C(color, "pink"), 0.5)
    sphere(0.5, (0, 0, 0.55), m, r, scale=(1.25, 0.9, 0.9))
    cyl(0.17, 0.15, (0.66, 0, 0.6), m, r, rot=(0, math.radians(90), 0), verts=14)
    for x, y in ((-0.3, -0.25), (0.3, -0.25), (-0.3, 0.25), (0.3, 0.25)):
        cyl(0.1, 0.25, (x, y, 0.13), m, r, verts=10)
    for y in (-0.18, 0.18):
        cone(0.1, 0.0, 0.18, (0.45, y, 0.98), m, r, verts=4)
    box((0.3, 0.04, 0.02), (0, 0, 1.04), mat("slot", PAL["black"]), r)
    return r


def p_shield(color="blue"):
    r = empty("shield"); m = mat("sh", C(color, "blue"), 0.3, metal=0.4)
    cyl(0.6, 0.12, (0, 0, 0.7), m, r, rot=(math.radians(90), 0, 0), verts=6)
    cone(0.52, 0.0, 0.55, (0, 0, 0.2), m, r, rot=(math.radians(180), 0, 0), verts=4)
    box((0.12, 0.14, 0.8), (0, -0.04, 0.6), mat("shx", PAL["gold"], 0.3, metal=0.8), r)
    return r


def p_lock(color="gold"):
    r = empty("lock"); m = mat("lk", C(color, "gold"), 0.3, metal=0.8)
    box((0.9, 0.35, 0.75), (0, 0, 0.38), m, r, bevel=0.06)
    torus(0.3, 0.07, (0, 0, 0.8), mat("lks", PAL["gray"], 0.3, metal=0.9), r, rot=(math.radians(90), 0, 0))
    cyl(0.08, 0.05, (0, -0.18, 0.42), mat("kh", PAL["black"]), r, rot=(math.radians(90), 0, 0), verts=12)
    return r


def p_chip(color="green"):
    r = empty("chip")
    box((1.0, 1.0, 0.12), (0, 0, 0.06), mat("pcb", C(color, "green"), 0.6), r)
    box((0.55, 0.55, 0.1), (0, 0, 0.17), mat("die", PAL["black"], 0.3), r, bevel=0.02)
    pin = mat("pin", PAL["gold"], 0.3, metal=0.9)
    for k in range(5):
        for side in (-1, 1):
            box((0.04, 0.18, 0.02), (-0.2 + k * 0.1, side * 0.37, 0.13), pin, r)
            box((0.18, 0.04, 0.02), (side * 0.37, -0.2 + k * 0.1, 0.13), pin, r)
    return r


def p_atom(color="cyan"):
    r = empty("atom"); c = PAL.get(color, (0.3, 0.85, 1.0))
    sphere(0.22, (0, 0, 0.7), mat("nuc", PAL["red"], 0.4, emit=PAL["red"], strength=0.6), r)
    for k in range(3):
        torus(0.55, 0.02, (0, 0, 0.7), mat("orb", c, emit=c, strength=3), r, rot=(math.radians(70), 0, math.radians(60 * k)))
    return r


def p_lightbulb(color="yellow"):
    r = empty("bulb")
    sphere(0.45, (0, 0, 0.85), mat("gl", C(color, "yellow"), 0.1, emit=C(color, "yellow"), strength=4), r)
    cyl(0.2, 0.35, (0, 0, 0.3), mat("base", PAL["gray"], 0.3, metal=0.8), r, verts=16)
    return r


def p_dice(color="white"):
    r = empty("dice")
    for k, (x, rz) in enumerate(((-0.4, 0.3), (0.45, -0.5))):
        d = empty(f"d{k}", (x, 0, 0.3), r); d.rotation_euler = (0, 0, rz)
        box((0.6, 0.6, 0.6), (0, 0, 0), mat("dc", C(color, "white"), 0.4), d, bevel=0.08)
        for px, pz in ((0, 0), (-0.15, 0.15), (0.15, -0.15)):
            sphere(0.06, (px, -0.3, pz), mat("dot", PAL["black"]), d, seg=8)
    return r


def p_chess(color="white"):
    r = empty("chess"); m = mat("ch", C(color, "white"), 0.3)
    cyl(0.35, 0.15, (0, 0, 0.075), m, r, verts=24); cone(0.28, 0.12, 0.7, (0, 0, 0.5), m, r, verts=24)
    sphere(0.16, (0, 0, 0.95), m, r); box((0.06, 0.06, 0.28), (0, 0, 1.2), m, r); box((0.2, 0.06, 0.06), (0, 0, 1.22), m, r)
    return r


def p_gear(color="gray"):
    r = empty("gear"); m = mat("gr", C(color, "gray"), 0.35, metal=0.8)
    g = empty("g", (0, 0, 0.6), r); g.rotation_euler = (math.radians(90), 0, 0)
    cyl(0.45, 0.18, (0, 0, 0), m, g, verts=32)
    for k in range(10):
        a = k * math.pi / 5
        box((0.16, 0.16, 0.18), (0.52 * math.cos(a), 0.52 * math.sin(a), 0), m, g, rot=(0, 0, a))
    cyl(0.14, 0.2, (0, 0, 0), mat("hole", PAL["black"]), g, verts=16)
    return r


def p_eye(color="blue"):
    r = empty("eye")
    sphere(0.55, (0, 0, 0.6), mat("ew", (0.97, 0.97, 0.97), 0.2), r)
    sphere(0.25, (0, -0.42, 0.6), mat("ei", C(color, "blue"), 0.2), r, scale=(1, 0.4, 1))
    sphere(0.12, (0, -0.52, 0.6), mat("ep", PAL["black"], 0.1), r, scale=(1, 0.4, 1))
    return r


def p_globe(color="blue"):
    r = empty("globe_p")
    ico(0.55, (0, 0, 0.75), mat("go", (0.05, 0.25, 0.55), 0.4), r, sub=2)
    for k in range(5):
        a = k * 1.3
        ico(0.22, (0.5 * math.cos(a), 0.5 * math.sin(a), 0.75 + 0.2 * math.sin(k)), mat("gl2", (0.25, 0.45, 0.2), 0.8), r, scale=(1, 1, 0.5))
    cyl(0.05, 0.2, (0, 0, 0.1), mat("gs", PAL["gold"], metal=0.8), r); cyl(0.3, 0.05, (0, 0, 0.02), mat("gs", PAL["gold"], metal=0.8), r)
    return r


def p_motorcycle(color="red"):
    r = empty("moto"); m = mat("mt", C(color, "red"), 0.3, metal=0.3); blk = mat("tire", PAL["black"], 0.8)
    for x in (-0.55, 0.55):
        torus(0.27, 0.08, (x, 0, 0.3), blk, r, rot=(math.radians(90), 0, 0))
    box((0.8, 0.22, 0.25), (0, 0, 0.55), m, r, bevel=0.05)
    box((0.35, 0.2, 0.08), (-0.25, 0, 0.72), mat("seat", PAL["black"]), r)
    cyl(0.03, 0.55, (0.45, 0, 0.6), mat("fork", PAL["gray"], metal=0.9), r, rot=(0, math.radians(-25), 0))
    box((0.05, 0.6, 0.04), (0.55, 0, 0.88), mat("bar", PAL["gray"], metal=0.9), r)
    return r


def p_arrow_up(color="green"):
    r = empty("arrow"); m = mat("ar", C(color, "green"), 0.3, emit=C(color, "green"), strength=1.5)
    box((0.3, 0.3, 0.9), (0, 0, 0.45), m, r); cone(0.4, 0.0, 0.5, (0, 0, 1.15), m, r, verts=4)
    return r


def p_arrow_down(color="red"):
    r = empty("arrowd"); m = mat("ard", C(color, "red"), 0.3, emit=C(color, "red"), strength=1.5)
    box((0.3, 0.3, 0.9), (0, 0, 0.95), m, r); cone(0.4, 0.0, 0.5, (0, 0, 0.25), m, r, rot=(math.radians(180), 0, 0), verts=4)
    return r


def p_microscope(color="white"):
    r = empty("micro"); m = mat("mc", C(color, "white"), 0.4); d = mat("mcd", PAL["black"], 0.5)
    box((0.7, 0.5, 0.08), (0, 0, 0.04), d, r); box((0.12, 0.12, 0.9), (-0.2, 0, 0.5), m, r)
    cyl(0.1, 0.6, (0.0, 0, 0.75), m, r, rot=(0, math.radians(30), 0), verts=16)
    box((0.4, 0.4, 0.04), (0.05, 0, 0.35), d, r)
    return r


def p_diamond(color="cyan"):
    r = empty("diamond"); c = {"cyan": (0.7, 0.95, 1.0), "pink": (1.0, 0.7, 0.85)}.get(color, (0.7, 0.95, 1.0))
    m = mat("dia", c, 0.02, emit=c, strength=0.6, alpha=0.85)
    cone(0.5, 0.35, 0.2, (0, 0, 0.75), m, r, verts=8)
    cone(0.5, 0.0, 0.65, (0, 0, 0.325), m, r, rot=(math.radians(180), 0, 0), verts=8)
    return r


def p_water_drop(color="blue"):
    r = empty("drop"); m = mat("drop", (0.25, 0.6, 1.0), 0.05, emit=(0.2, 0.5, 1.0), strength=0.4, alpha=0.8)
    sphere(0.4, (0, 0, 0.4), m, r)
    cone(0.39, 0.0, 0.55, (0, 0, 0.8), m, r, verts=24)
    return r


def p_glass(color="blue"):
    r = empty("glass")
    cyl(0.32, 0.9, (0, 0, 0.45), mat("gls", (0.85, 0.92, 1.0), 0.02, alpha=0.3), r, verts=28)
    cyl(0.29, 0.6, (0, 0, 0.32), mat("wat", (0.25, 0.6, 1.0), 0.05, emit=(0.2, 0.5, 1.0), strength=0.3, alpha=0.75), r, verts=28)
    return r


PROPS = {k[2:]: v for k, v in globals().items() if k.startswith("p_") and callable(v) and k != "p_palm_into"}


def available():
    names = set(PROPS) | set(lib_index()["groups"])
    if MODELS.exists():
        names |= {p.stem for p in MODELS.glob("*.glb")}
    return sorted(names | set(_aliases()))


def prop(name, loc=(0, 0, 0), scale=1.0, color=None, parent=None, rot=(0, 0, 0), lib=True, action=None, align=None, real=False):
    name = str(name or "question").lower().strip()
    name = _aliases().get(name, name)
    glb = MODELS / f"{name}.glb"
    r = None
    idx = lib_index()
    if glb.exists():
        r = _import_glb(glb, name)
    elif "/" in name and name in idx["models"]:
        r = _import_lib(name, action, align, real)
    else:
        group = name if name in idx["groups"] else PROC2GROUP.get(name)
        use = USE_LIB and lib and name not in NO_LIB and group in idx["groups"]
        if use or (group in idx["groups"] and name not in PROPS):
            key = pick(group, name)
            r = _import_lib(key, action, align, real) if key else None
    if r is None:
        if name in PROPS:
            r = PROPS[name](color) if color else PROPS[name]()
        else:
            print(f"[props] '{name}' no existe; uso signo de pregunta", flush=True)
            r = p_question()
    r.location = loc
    r.rotation_euler = rot
    r.scale = tuple(s * scale for s in r.scale)
    if parent:
        r.parent = parent
    return r
