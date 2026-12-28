"""Etapa 3-4: pone la voz sobre el video YA TERMINADO. python encaja.py <dir cine/nombre> <dir voz> <visual.mp4> <salida.mp4>
guion.json: escenas[].reacciona = {palabra, en}: segundo de la escena en que pasa la accion. La palabra clave cae ahi (sin pisar la
frase anterior ni invadir la siguiente). Si no cabe: acelera hasta 6 % y, si aun asi no, avisa que hay que acortar la frase."""
import json, os, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
C, V, VIS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]); SR = 48000; AIRE = .30
sh = lambda *a: subprocess.run(a, check=True)
def load(p, tempo=1.):
    af = ["-af", f"atempo={tempo:.4f}"] if tempo != 1 else []
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), *af, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, "f4").copy()
J = json.load(open(C / "job.json")); G = json.load(open(C / "guion.json"))["escenas"]; D = json.load(open(V / "voz.json")); S = J["scenes"]; fps = J["fps"]; T = sum(s["frames"] for s in S) / fps
assert [g["frase"] for g in G] == D["lineas"], "la voz grabada no es la del guion"
nz = lambda t: re.sub(r"[^\w]", "", t.lower()); pos = []; malas = []
for i, (s, g) in enumerate(zip(S, G)):
    d, ws = D["dur"][i], D["palabras"][i]; a = s["start"]; z = a + s["duration"]; k = 1.
    lo = a + .06 if i == 0 else max(a - .10, pos[-1][0] + pos[-1][1] + AIRE); hi = z - (.12 if i < len(S) - 1 else .05)
    if lo + d > hi + .12:
        k = min(1.06, d / max(hi + .12 - lo, .1))
        if lo + d / k > hi + .45: malas.append((i, g["frase"], round(lo + d / k - hi, 2)))
    r = g.get("reacciona") or {}; w = next((x["start"] for x in ws if nz(x["text"]) == nz(r.get("palabra", ""))), None)
    ini = lo if w is None else a + r["en"] - w / k
    ini = max(lo, min(ini, max(hi - d / k, lo))); pos.append((ini, d / k, k))
if malas: print("NO CABEN:", malas); sys.exit(3)
x = np.zeros(int(T * SR) + SR, "f4"); W = []
for i, (t, d, k) in enumerate(pos):
    y = load(V / f"{i:02d}.wav", k); a = int(t * SR); x[a:a + len(y)] += y[:len(x) - a]
    W += [dict(text=q["text"], start=round(t + q["start"] / k, 3), end=round(t + q["end"] / k, 3)) for q in D["palabras"][i]]
    r = G[i].get("reacciona") or {}; w = next((q for q in D["palabras"][i] if nz(q["text"]) == nz(r.get("palabra", ""))), None)
    print(i, f"voz {t - S[i]['start']:+.2f}s", f"dura {d:.2f} de {S[i]['duration']:.2f}", f"«{r.get('palabra')}» a {t - S[i]['start'] + w['start'] / k:.2f} (accion {r['en']})" if w else "")
wavfile.write("/tmp/_v.wav", SR, x[:int(T * SR)]); job = Path("/tmp/_job"); shutil.rmtree(job, ignore_errors=True); job.mkdir()
sh("ffmpeg", "-v", "error", "-y", "-i", "/tmp/_v.wav", "-af", "highpass=f=65,acompressor=threshold=0.14:ratio=2:attack=8:release=160:makeup=1.3,loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1", str(job / "voice.wav"))
J["words"] = W; json.dump(J, open(job / "job.json", "w"), ensure_ascii=False)
cl = Path("/tmp/_clips"); shutil.rmtree(cl, ignore_errors=True); cl.mkdir(); f = 0
for i, s in enumerate(S):
    sh("ffmpeg", "-v", "error", "-y", "-i", str(VIS), "-vf", f"trim=start_frame={f}:end_frame={f + s['frames']},setpts=PTS-STARTPTS", "-an", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(cl / f"s{i:02d}_f00000.mp4")); f += s["frames"]
eng = Path(__file__).resolve().parent.parent / "engine" / "compose.py"; sh(sys.executable, str(eng), str(job), str(cl), "/tmp/_c.mp4")
sh(sys.executable, str(C / "bed.py"), str(job / "job.json"), "/tmp/_bed.wav", f"{T:.3f}")
sh("ffmpeg", "-v", "error", "-y", "-i", "/tmp/_c.mp4", "-i", "/tmp/_bed.wav", "-filter_complex", "[0:a]asplit[a][k];[1:a]volume=0.45[b];[b][k]sidechaincompress=threshold=0.03:ratio=3.5:attack=20:release=260[d];[a][d]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[o]", "-map", "0:v", "-map", "[o]", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(OUT)); print("listo", OUT, round(T, 2), "s")
