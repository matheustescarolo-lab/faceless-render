"""Convierte modelos de una carpeta fuente a GLB autocontenidos + metadatos + miniaturas.
Uso: python tools/import_lib.py <dir_fuente> <pack> <salida_dir> [--source nombre] [--license CC0]
Salida: <salida>/<pack>/<slug>.glb, <salida>/<pack>/meta.json, <salida>/thumbs/<pack>/<slug>.png
"""
import json
import re
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

SRC, PACK, OUT = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
SOURCE = sys.argv[sys.argv.index("--source") + 1] if "--source" in sys.argv else ""
LIC = sys.argv[sys.argv.index("--license") + 1] if "--license" in sys.argv else "CC0-1.0"
EXTS = (".glb", ".gltf", ".fbx", ".obj")
MAX_MB = 6


def slug(s):
    s = re.sub(r"([a-z])([A-Z])", r"\1_\2", s)
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def importer(f):
    e = f.suffix.lower()
    if e in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(f))
    elif e == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(f))
    elif e == ".obj":
        bpy.ops.wm.obj_import(filepath=str(f))


def setup_thumb():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = 6; sc.cycles.use_denoising = False
    sc.render.resolution_x = sc.render.resolution_y = 160
    sc.render.film_transparent = False
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.08, 0.1, 0.16, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.5
    bpy.ops.object.light_add(type="SUN", rotation=(0.8, 0.2, 0.6)); bpy.context.object.data.energy = 4
    bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
    return cam


def main():
    files = sorted(p for p in SRC.rglob("*") if p.suffix.lower() in EXTS and p.stat().st_size < MAX_MB * 1e6)
    # si hay el mismo modelo en varios formatos, preferir glb > gltf > fbx > obj
    best = {}
    rank = {".glb": 0, ".gltf": 1, ".fbx": 2, ".obj": 3}
    for f in files:
        k = slug(f.stem)
        if k not in best or rank[f.suffix.lower()] < rank[best[k].suffix.lower()]:
            best[k] = f
    od, td = OUT / PACK, OUT / "thumbs" / PACK
    od.mkdir(parents=True, exist_ok=True); td.mkdir(parents=True, exist_ok=True)
    meta, t0 = [], time.time()
    for k, f in sorted(best.items()):
        try:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            importer(f)
            for o in list(bpy.data.objects):
                if o.type in ("CAMERA", "LIGHT"):
                    bpy.data.objects.remove(o)
            meshes = [o for o in bpy.data.objects if o.type == "MESH"]
            if not meshes:
                continue
            bpy.context.view_layer.update()
            pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
            mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
            dims = [round(mx[i] - mn[i], 3) for i in range(3)]
            if max(dims) <= 0:
                continue
            acts = [a.name.split("|")[-1] for a in bpy.data.actions]
            out = od / f"{k}.glb"
            bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_animations=bool(acts), export_yup=True)
            # miniatura
            cam = setup_thumb()
            c = (mn + mx) / 2; r = max(dims) * 1.6 + 0.01
            cam.location = c + Vector((r * 0.75, -r, r * 0.6))
            cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
            bpy.context.scene.render.filepath = str(td / f"{k}.png")
            bpy.ops.render.render(write_still=True)
            meta.append({"key": f"{PACK}/{k}", "file": f"{PACK}/{k}.glb", "name": k, "dims": dims, "anims": acts[:40],
                         "kb": out.stat().st_size // 1024, "source": SOURCE, "license": LIC, "orig": str(f.relative_to(SRC))})
        except Exception as e:
            print(f"[import] {f.name}: {e}", flush=True)
    (od / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"[import] {PACK}: {len(meta)} modelos en {time.time() - t0:.0f}s", flush=True)


main()
