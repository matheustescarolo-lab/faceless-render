"""Short de monitos (sin voz): une las escenas + musica original (music.py) + efectos -> final.mp4 (1080x1920, 48 kHz).
Uso: python engine2d/compose_monitos.py <dir_job> <dir_clips> <salida.mp4>"""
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
beats = [(float(s["start"]), float(s["duration"]), (s.get("params") or {}).get("mood", "calm")) for s in scenes]
import zlib
mus = music.make(beats, total, seed=zlib.crc32(str(job.get("id", "x")).encode()) % 100000)
sr = music.SR
ev = []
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
