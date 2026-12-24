"""Short de monitos (sin voz): une las escenas + musica original (music.py) + efectos -> final.mp4 (1080x1920, 48 kHz).
Uso: python engine2d/compose_monitos.py <dir_job> <dir_clips> <salida.mp4> [monitos_queue.json]   (la cola dice que canciones ya se usaron)"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "engine"))
import music  # noqa: E402
import sfx  # noqa: E402

try:
    import shutil
    FF = "ffmpeg" if shutil.which("ffmpeg") else __import__("imageio_ffmpeg").get_ffmpeg_exe()
except Exception:
    FF = "ffmpeg"

JOB, CLIPS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
job = json.loads((JOB / "job.json").read_text(encoding="utf-8"))
fps = int(job.get("fps", 24))
scenes = job["scenes"]
miss = [i for i in range(len(scenes)) if not (CLIPS / f"s{i:02d}_f0000.mp4").exists()]
if miss:
    sys.exit(f"faltan escenas: {miss}")
(CLIPS / "list.txt").write_text("".join(f"file 's{i:02d}_f0000.mp4'\n" for i in range(len(scenes))))
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(CLIPS / "list.txt"), "-c", "copy",
                str(CLIPS / "video.mp4")], check=True)
total = sum(float(s["duration"]) for s in scenes)
ORDER = ["low", "calm", "build", "tense", "high"]


def acts_of(P):
    return {e.get("act") for a in (P.get("actors") or []) for e in (a.get("timeline") or []) if isinstance(e, dict)}


def mood_of(sc):
    """la musica sigue lo que pasa en pantalla: correr sube la energia, caer/lluvia la baja, celebrar es climax."""
    P = sc.get("params") or {}
    mo = P.get("mood", "calm") if P.get("mood") in ORDER else "calm"
    acts = acts_of(P)
    if acts & {"celebrate"} or P.get("fx") == "confetti":
        return "high"
    if acts & {"run", "sprint", "climb", "lift", "push"} and ORDER.index(mo) < 2:
        return "build"
    if (acts & {"fall", "sad", "kneel"} or P.get("scene") == "rain") and mo in ("calm", "build"):
        return "tense" if acts & {"fall"} else "low"
    return mo


beats = [(float(s["start"]), float(s["duration"]), mood_of(s)) for s in scenes]
import zlib
seed = zlib.crc32(str(job.get("id", "x")).encode()) % 100000


def usadas():
    """canciones de los monitos ya publicados, la mas nueva al final (cola del repo faceless-factory, 4o argumento)."""
    try:
        its = [i for i in json.loads(Path(sys.argv[4]).read_text(encoding="utf-8"))["items"] if i.get("status") == "done" and i.get("id") != job.get("id")]
        return [i.get("music") for i in sorted(its, key=lambda i: str(i.get("published_at") or ""))]
    except Exception as e:  # noqa: BLE001
        print("sin lista de canciones usadas:", str(e)[:100]); return []


used, song = usadas(), job.get("music")   # job["music"]: cancion de una vista previa aprobada, si nadie la uso despues
key = ("style", "prog", "pat")
if not song or any(u and all(u.get(k) == song.get(k) for k in key) for u in used):
    song = music.choose(seed, used)
job["music"] = song                       # publish_monitos.py la guarda en la cola: asi nunca se repite
(JOB / "job.json").write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8")
print("cancion:", json.dumps(song), f"({len(used)} publicadas antes)")
mus = music.make(beats, total, seed=seed, rec=song)
sr = music.SR
ev = []
for i, sc in enumerate(scenes):   # efectos por lo que pasa en cada escena
    st, P = float(sc["start"]), sc.get("params") or {}
    if i:
        ev.append((st - 0.12, "whoosh_soft"))
    for a in P.get("actors") or []:
        for e in a.get("timeline") or []:
            if not isinstance(e, dict):
                continue
            te = st + float(e.get("at", 0) or 0) * float(sc["duration"])
            if e.get("act") == "fall":
                ev.append((te + 0.35, "impact"))
            elif e.get("act") in ("celebrate", "jump") and float(e.get("at", 0) or 0) > 0:
                ev.append((te, "ding"))
    if P.get("fx") == "confetti":
        ev.append((st + 0.2, "pop"))
    if sc.get("template") == "S_title":
        ev.append((st, "boom"))
for i, sc in enumerate(scenes):
    f = CLIPS / f"s{i:02d}_events.json"
    if f.exists():
        e = json.loads(f.read_text())
        ev += [(float(sc["start"]) + k / fps, kind) for k, kind in e.get("events", [])][:3]
fxs = sfx.mix(np.zeros(len(mus), np.float32), sr, ev)[: len(mus)] * 0.55
mix = mus * 0.9 + fxs[:, None]
with wave.open("/tmp/monitos_mix.wav", "wb") as wo:
    wo.setnchannels(2); wo.setsampwidth(2); wo.setframerate(sr)
    wo.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run([FF, "-v", "error", "-y", "-i", str(CLIPS / "video.mp4"), "-i", "/tmp/monitos_mix.wav",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
                "-shortest", "-movflags", "+faststart", str(OUT)], check=True)
print(f"[monitos] {OUT} listo ({total:.1f}s, {len(ev)} efectos)")
