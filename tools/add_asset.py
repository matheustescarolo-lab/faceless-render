"""Agrega un modelo 3D a la biblioteca: descarga (glb/gltf/fbx/obj o zip), convierte a GLB y lo registra.
Uso: python tools/add_asset.py <url_o_ruta> <nombre> [--file miembro_del_zip] [--alias a,b,c]
Despues de esto, prop("<nombre>") (y sus alias) usa el modelo en vez de la version procedural.
Usa solo modelos con licencia libre (CC0 de Quaternius, Kenney, Poly Pizza CC0...)."""
import json
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parent.parent
MODELS, INDEX = ROOT / "assets" / "models", ROOT / "assets" / "index.json"
args = sys.argv[1:]
src, name = args[0], args[1].lower().strip()
member = args[args.index("--file") + 1] if "--file" in args else None
aliases = [a.strip().lower() for a in args[args.index("--alias") + 1].split(",")] if "--alias" in args else []

tmp = Path(tempfile.mkdtemp())
if src.startswith("http"):
    fn = tmp / Path(src.split("?")[0]).name
    req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(fn, "wb") as f:
        shutil.copyfileobj(r, f)
else:
    fn = Path(src)
if fn.suffix.lower() == ".zip":
    with zipfile.ZipFile(fn) as z:
        names = [n for n in z.namelist() if n.lower().endswith((".glb", ".gltf", ".fbx", ".obj"))]
        pick = next((n for n in names if member and member.lower() in n.lower()), None) or (names[0] if names else None)
        if not pick:
            sys.exit("el zip no trae glb/gltf/fbx/obj")
        z.extractall(tmp / "z")
        fn = tmp / "z" / pick
        print("usando", pick, "de", len(names), "modelos del zip")
bpy.ops.wm.read_factory_settings(use_empty=True)
ext = fn.suffix.lower()
if ext in (".glb", ".gltf"):
    bpy.ops.import_scene.gltf(filepath=str(fn))
elif ext == ".fbx":
    bpy.ops.import_scene.fbx(filepath=str(fn))
elif ext == ".obj":
    bpy.ops.wm.obj_import(filepath=str(fn))
else:
    sys.exit(f"formato no soportado: {ext}")
for o in list(bpy.data.objects):  # fuera camaras/luces que traen algunos modelos
    if o.type in ("CAMERA", "LIGHT"):
        bpy.data.objects.remove(o)
MODELS.mkdir(parents=True, exist_ok=True)
out = MODELS / f"{name}.glb"
bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_animations=False)
idx = json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.exists() else {"aliases": {}, "sources": {}}
for a in aliases:
    if a and a != name:
        idx.setdefault("aliases", {})[a] = name
idx.setdefault("sources", {})[name] = src
INDEX.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"OK {out} ({out.stat().st_size // 1024} KB) alias={aliases}")
