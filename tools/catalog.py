"""Genera catalog.json (plantillas + objetos disponibles). Uso: python tools/catalog.py [salida.json]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
import props  # noqa: E402
import templates  # noqa: E402

cat = {"templates": {k: {"desc": v[1], "params": v[2]} for k, v in templates.TEMPLATES.items()},
       "props": props.available(),
       "regions": sorted(templates.REGIONS),
       "groups": {g: len(v) for g, v in props.lib_index()["groups"].items()},
       "lib_keys": sorted(props.lib_index()["models"]),
       "overlays": {"pill": {"text": "texto corto", "color": "gold|cyan|red|green|white", "at": "segundo de aparicion"},
                    "card": {"label": "titulo", "big": "cifra grande (debe estar en facts)", "small": "subtitulo", "color": "..."},
                    "stamp": {"text": "sello rojo", "color": "red"},
                    "label": {"text": "etiqueta", "x": "0-1080", "y": "0-1920", "color": "..."},
                    "none": {}}}
out = Path(sys.argv[1] if len(sys.argv) > 1 else "catalog.json")
out.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{len(cat['templates'])} plantillas, {len(cat['props'])} objetos -> {out}")
