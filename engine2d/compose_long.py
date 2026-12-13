"""Une las escenas del video largo (ya traen subtitulos) + voz + efectos -> final.mp4 (1920x1080, 48 kHz).
Uso: python engine2d/compose_long.py <dir_job> <dir_clips> <salida.mp4>"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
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
lst = CLIPS / "list.txt"
miss = [i for i in range(len(scenes)) if not (CLIPS / f"s{i:02d}_f0000.mp4").exists()]
if miss:
    sys.exit(f"faltan escenas: {miss[:20]}")
lst.write_text("".join(f"file 's{i:02d}_f0000.mp4'\n" for i in range(len(scenes))))
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(CLIPS / "video.mp4")], check=True)

with wave.open(str(JOB / "voice.wav")) as wf:
    sr, ch, sw, n = wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
    v = np.frombuffer(wf.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
if ch > 1:
    v = v.reshape(-1, ch).mean(axis=1)
ev = []
for i, sc in enumerate(scenes):
    st = float(sc["start"])
    if i:
        ev.append((st - 0.1, sc.get("sfx") or "whoosh_soft"))
    f = CLIPS / f"s{i:02d}_events.json"
    if f.exists():
        e = json.loads(f.read_text())
        ev += [(st + k / fps, kind) for k, kind in e.get("events", [])][:4]
mixed = sfx.mix(v, sr, ev)
with wave.open("/tmp/long_mix.wav", "wb") as wo:
    wo.setnchannels(1); wo.setsampwidth(2); wo.setframerate(sr)
    wo.writeframes((np.clip(mixed, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run([FF, "-v", "error", "-y", "-i", str(CLIPS / "video.mp4"), "-i", "/tmp/long_mix.wav",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
                "-shortest", "-movflags", "+faststart", str(OUT)], check=True)
print(f"[compose-long] {OUT} listo, {len(ev)} efectos")
