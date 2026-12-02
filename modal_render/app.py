"""Render 3D en Modal (GPU). GitHub solo da la orden y compone.
Uso (desde render.yml): modal run modal_render/app.py --job job/job.json --out clips [--chunk 120] [--samples 10]
Cada trozo devuelve un mp4 sNN_fFFFFF.mp4 + sNN_events.json, igual que el render en GitHub."""
import json
import os
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parent.parent
GPU = os.environ.get("MODAL_GPU", "L4")

image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("libxrender1", "libxxf86vm1", "libxfixes3", "libxi6", "libxkbcommon0", "libsm6", "libgl1", "libegl1",
                 "libgomp1", "libxext6", "libx11-6")
    .pip_install("bpy==5.3.0", "imageio-ffmpeg==0.6.0", "numpy", "pillow")
    .add_local_dir(ROOT / "engine", "/root/engine")
    .add_local_file(ROOT / "assets" / "index.json", "/root/assets/index.json")
    .add_local_file(ROOT / "assets" / "lib" / "index.json", "/root/assets/lib/index.json")
)
if (ROOT / "assets" / "models").is_dir() and any((ROOT / "assets" / "models").iterdir()):
    image = image.add_local_dir(ROOT / "assets" / "models", "/root/assets/models")
app = modal.App("faceless-render", image=image)


@app.function(gpu=GPU, timeout=1800, max_containers=12, retries=1)
def render_chunk(job: dict, scene: int, f0: int, f1: int, samples: int) -> dict:
    import subprocess
    import imageio_ffmpeg
    work = Path("/tmp/w"); (work / "frames").mkdir(parents=True, exist_ok=True)
    (work / "job.json").write_text(json.dumps(job), encoding="utf-8")
    env = {**os.environ, "RENDER_GPU": "1"}
    r = subprocess.run(["python", "/root/engine/render_job.py", str(work / "job.json"), str(scene), str(work / "frames"), str(samples),
                        "--range", str(f0), str(f1)], env=env, capture_output=True, text=True)
    log = (r.stdout + r.stderr)[-1500:]
    s = f"{scene:02d}"
    out = work / f"s{s}_f{f0:05d}.mp4"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-framerate", str(job.get("fps", 24)), "-start_number", str(f0),
                    "-i", str(work / "frames" / f"s{s}_%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14",
                    "-preset", "veryfast", str(out)], check=True)
    ev = work / "frames" / f"s{s}_events.json"
    return {"name": out.name, "mp4": out.read_bytes(), "events": ev.read_text() if ev.exists() else None, "log": log}


@app.local_entrypoint()
def main(job: str, out: str = "clips", chunk: int = 120, samples: int = 0):
    jd = json.loads(Path(job).read_text(encoding="utf-8"))
    samples = samples or int(jd.get("samples", 10))
    tasks = []
    for i, sc in enumerate(jd["scenes"]):
        T = int(sc["frames"])
        for f0 in range(0, T + 1, chunk):
            tasks.append((jd, i, f0, min(T, f0 + chunk - 1), samples))
    print(f"[modal] {len(tasks)} trozos en GPU {GPU}", flush=True)
    od = Path(out); od.mkdir(parents=True, exist_ok=True)
    n = 0
    for res in render_chunk.starmap(tasks, return_exceptions=True):
        if isinstance(res, Exception):
            print(f"[modal] trozo fallido: {res}", flush=True)
            continue
        (od / res["name"]).write_bytes(res["mp4"])
        if res["events"]:
            (od / (res["name"][:3] + "_events.json")).write_text(res["events"], encoding="utf-8")
        n += 1
        if n == 1:
            print(res["log"][-600:], flush=True)
    print(f"[modal] listo: {n}/{len(tasks)} trozos", flush=True)
    if n < len(tasks):
        raise SystemExit(f"faltaron {len(tasks) - n} trozos")
