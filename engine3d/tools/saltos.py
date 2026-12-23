"""saltos.py video.mp4 job.json: tirones = un cambio AISLADO entre dos cuadros (mucho mayor que el de sus vecinos) lejos de un corte de escena.
El movimiento continuo rapido (una rueda, un avion) no cuenta."""
import json, subprocess, sys
import numpy as np
W, H = 108, 192
job = json.load(open(sys.argv[2])); fps = 24
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", f"crop=iw:ih*0.72:0:ih*0.20,scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
v = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)
d = np.abs(np.diff(v, axis=0)).mean(axis=(1, 2)); cortes = [s["start"] for s in job["scenes"][1:]]; malos = []
for k in range(len(d)):
    t = (k + 1) / fps; vec = np.r_[d[max(0, k - 5):max(0, k - 1)], d[k + 2:k + 6]]
    if len(vec) and d[k] > 2.5 and d[k] > 3.0 * (np.median(vec) + 0.3) and min((abs(t - c) for c in cortes), default=9) > 0.25:
        malos.append((round(t, 2), round(float(d[k]), 1)))
print("cuadros", len(v), "cambio tipico", round(float(np.median(d)), 2), "| tirones fuera de cortes:", malos)
