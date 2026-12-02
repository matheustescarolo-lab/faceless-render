"""Renderiza una escena de un job. Uso: python engine/render_job.py <job.json> <indice_escena> <salida_dir> [muestras] [--only N | --range F0 F1]"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy  # noqa: E402
from kit import render_range, reset  # noqa: E402
import templates  # noqa: E402

job = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
i, out = int(sys.argv[2]), sys.argv[3]
samples = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4].isdigit() else 10
only = int(sys.argv[sys.argv.index("--only") + 1]) if "--only" in sys.argv else None
rng = (int(sys.argv[sys.argv.index("--range") + 1]), int(sys.argv[sys.argv.index("--range") + 2])) if "--range" in sys.argv else None
sc_def = job["scenes"][i]
import props  # noqa: E402
props.SEED = f"{job.get('id', 'x')}:{i}"
templates.STYLE_SEED = str(job.get("id", "x"))
T = int(sc_def["frames"])
sc = reset(samples)


def use_gpu(scene):
    """En Modal (RENDER_GPU=1): Cycles en GPU NVIDIA (OptiX, si no CUDA). Si no hay, sigue en CPU."""
    if os.environ.get("RENDER_GPU") != "1":
        return
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                devs = [d for d in prefs.devices if d.type == kind]
                if devs:
                    for d in prefs.devices:
                        d.use = d.type == kind
                    scene.cycles.device = "GPU"
                    print(f"[render_job] GPU {kind}: {[d.name for d in devs]}", flush=True)
                    return
            except Exception:
                continue
        print("[render_job] sin GPU, uso CPU", flush=True)
    except Exception as e:
        print(f"[render_job] GPU no disponible ({e})", flush=True)


try:
    templates.render_scene(sc_def.get("template", "object_showcase"), T, sc_def.get("params", {}) or {})
except Exception as e:  # nunca dejar la escena vacia
    print(f"[render_job] error en plantilla {sc_def.get('template')}: {e}; uso respaldo", flush=True)
    sc = reset(samples)
    templates.render_scene("abstract_concept", T, {"prop": "question"})
# direccion de camara: varias tomas por escena (salvo shots con "camera": "single")
import direction  # noqa: E402
fps = int(job.get("fps", 24))
plan = direction.shot_plan(T, fps, job.get("id", "x"), i, first=(i == 0),
                           seq=templates.FOCUS.get("seq"), pool=templates.FOCUS.get("pool"))
if (sc_def.get("params") or {}).get("camera") != "single" and job.get("director", True):
    templates.apply_director(T, plan)
else:
    plan = [{"f0": 0, "f1": T, "kind": "wide"}]
try:  # eventos (cortes + impactos) para los efectos de sonido del compose
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / f"s{i:02d}_events.json").write_text(json.dumps(
        {"scene": i, "cuts": [s["f0"] for s in plan[1:]], "shots": plan, "events": templates.EVENTS}), encoding="utf-8")
except Exception as e:
    print(f"[render_job] eventos: {e}", flush=True)
for a in bpy.data.actions:
    for fc in getattr(a, "fcurves", []):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
use_gpu(bpy.context.scene)
if only is not None:
    render_range(sc, out, f"s{i:02d}", only, only)
elif rng:
    render_range(sc, out, f"s{i:02d}", rng[0], min(rng[1], T))
else:
    render_range(sc, out, f"s{i:02d}", 0, T)
