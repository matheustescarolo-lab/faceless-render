"""python render3d.py job.json salida_dir escena [--range F0 F1] [--samples N] [--size WxH] [--only F]
Renderiza las escenas "V_3d" (params.scene = nombre en scenes.py) y encima dibuja las etiquetas pegadas a las piezas. Salida: sNN_fFFFFF.mp4"""
import json
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

import forge as F  # noqa: E402
import scenes  # noqa: E402
sys.path.insert(0, str(HERE / "videos"))

W, H = 1080, 1920
FT = {}


def font(s):
    if s not in FT:
        for f in (HERE.parent / "engine2d" / "fonts" / "Inter-ExtraBold.otf", HERE.parent / "engine" / "fonts" / "LiberationSans-Bold.ttf"):
            if f.exists():
                FT[s] = ImageFont.truetype(str(f), s); break
    return FT[s]


def norm(x):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", str(x).lower()))


def timing(job, sc):
    """w(palabra, n): segundo (dentro de la escena) en que se dice."""
    a, b = float(sc["start"]), float(sc["start"]) + float(sc["duration"])
    ws = [(norm(x["text"]), float(x["start"]) - a) for x in job.get("words", []) if a - 0.3 <= float(x["start"]) < b]

    def w(q, n=0, default=None):
        hit = [t for k, t in ws if k == norm(q)] or [t for k, t in ws if k and k.startswith(norm(q)[:7])]   # exacta primero: '10' no es '100'
        return max(0.0, hit[min(n, len(hit) - 1)] - 0.08) if hit else (default if default is not None else 0.35 * (b - a))
    return w


def labels(im, S, t, T):
    """etiqueta con linea fina a la pieza; entra con un crecimiento corto y sigue a la pieza."""
    P = S.project(t); L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); done = []
    for g, (x, y, z) in zip(S.tags, P):
        k = F.cl((t - g["t0"]) / 0.22) * F.cl((g["t1"] - t) / 0.15)
        if k <= 0 or z <= 0:
            continue
        k = F.smooth(k); s = g["text"]; s = s(t) if callable(s) else s
        f = font(58 if g["big"] else 46); c = tuple(int(F.PAL.get(g["color"], g["color"]).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
        px, py = x * W, y * H; tw = d.textlength(s, font=f); hw, hh = tw / 2 + 30, (52 if g["big"] else 42)
        off = {0: (0, -150), 1: (170, -120), -1: (-170, -120)}[g["side"]]
        lx, ly = px + off[0], py + off[1] + g["dy"] * H
        lx = min(W - 40 - hw, max(40 + hw, lx)); ly = min(1690, max(470 + hh, ly))
        for q in done:                       # nunca una etiqueta sobre otra
            if abs(q[0] - lx) < q[2] + hw + 14 and abs(q[1] - ly) < q[3] + hh + 14:
                ly = q[1] + (q[3] + hh + 18) * (1 if ly >= q[1] else -1)
        done.append((lx, ly, hw, hh))
        ey = ly + hh if py > ly else ly - hh
        if abs(py - ey) > 26:
            d.line([(lx, ey), (px, py)], fill=(*c, int(230 * k)), width=5); d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=(*c, int(255 * k)), outline=(255, 255, 255, int(255 * k)), width=3)
        q = 0.85 + 0.15 * k
        d.rounded_rectangle([lx - hw * q, ly - hh * q, lx + hw * q, ly + hh * q], 24, fill=(14, 18, 28, int(225 * k)), outline=(*c, int(255 * k)), width=5)
        d.text((lx, ly), s, font=f, fill=(255, 255, 255, int(255 * k)), anchor="mm")
    im.alpha_composite(L)


def main():
    a = sys.argv; opt = lambda n, d: a[a.index(n) + 1] if n in a else d
    job = json.loads(Path(a[1]).read_text(encoding="utf-8")); out = Path(a[2]); out.mkdir(parents=True, exist_ok=True); i = int(a[3])
    sc = job["scenes"][i]; P = sc.get("params") or {}; fps = int(job.get("fps", 24)); T = float(sc["duration"]); n = max(1, int(round(T * fps)), int(sc.get("frames") or 0))   # el plan reparte por "frames": sin esto un trozo final podia salir vacio
    f0, f1 = (int(a[a.index("--range") + 1]), int(a[a.index("--range") + 2])) if "--range" in a else (0, n)
    if "--only" in a:
        f0 = f1 = int(opt("--only", 0))
    sz = tuple(int(v) for v in opt("--size", "720x1280").split("x"))
    S = F.Stage(samples=int(opt("--samples", 16)), size=sz)
    w = timing(job, sc)
    try:
        if P.get("mod"):                     # modelos y escenas propias de este video: engine3d/videos/<id>.py
            m = __import__("importlib").import_module(re.sub(r"[^a-z0-9_]", "_", P["mod"].lower()))
            getattr(m, P["scene"])(S, T, P, w)
        else:
            scenes.REG[P.get("scene")](S, T, P, w)
    except Exception as e:                   # nunca un hueco negro
        print(f"[3d] escena {i} {P.get('scene')}: {type(e).__name__}: {e}", flush=True)
        raise
    S.sc.render.image_settings.file_format = "PNG"; tmp = out / f"_t{i}_{f0}.png"; enc = None
    f1 = min(f1, n)
    if "--only" not in a:
        import imageio_ffmpeg
        enc = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                                "-crf", "15", "-preset", "veryfast", str(out / f"s{i:02d}_f{f0:05d}.mp4")], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(f0, f1 + 1):
        t = f / fps; S.pose(t, T); S.sc.render.filepath = str(tmp); bpy.ops.render.render(write_still=True)
        im = Image.open(tmp).convert("RGBA").resize((W, H), Image.LANCZOS); labels(im, S, t, T)
        if enc:
            enc.stdin.write(im.convert("RGB").tobytes())
        else:
            im.convert("RGB").save(out / f"s{i:02d}_{f:05d}.jpg", quality=90)
    if enc:
        enc.stdin.close(); enc.wait()
    tmp.unlink(missing_ok=True)
    print(f"[3d] escena {i} {P.get('scene')} {f0}-{f1}: {(time.time() - t0) / max(1, f1 - f0 + 1):.1f} s/cuadro", flush=True)


if __name__ == "__main__":
    main()
