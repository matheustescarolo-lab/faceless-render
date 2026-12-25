"""Compone el video final: escenas 3D + karaoke arriba + overlays (pill/card/stamp/label) + voz + cierre "Dale like y comenta".
Uso: python engine/compose.py <dir_job> <dir_clips> <salida.mp4>
  dir_job: job.json + voice.wav     dir_clips: sNN_fFFFF.mp4 (trozos de cada escena; FFFF = cuadro inicial)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

JOB, CLIPS, OUTF = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
FR = Path("/tmp/compose_frames")
W, H = 1080, 1920
FONT_DIRS = [str(Path(__file__).resolve().parent / "fonts"), "/usr/share/fonts/truetype/liberation", "/usr/share/fonts/truetype/dejavu"]
try:  # ffmpeg estatico (pip imageio-ffmpeg) si el sistema no lo trae
    import shutil as _sh
    if not _sh.which("ffmpeg"):
        import imageio_ffmpeg as _iff
        FFMPEG = _iff.get_ffmpeg_exe()
    else:
        FFMPEG = "ffmpeg"
except Exception:
    FFMPEG = "ffmpeg"
NAVY = (14, 20, 38)
COLORS = {"gold": (255, 184, 51), "cyan": (77, 217, 255), "red": (226, 52, 52), "green": (90, 220, 120), "white": (240, 240, 245)}
HANDLE = "@facelessfactorytv"


def font(bold, size):
    names = ["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"] if bold else ["LiberationSans-Regular.ttf", "DejaVuSans.ttf"]
    for d in FONT_DIRS:
        for n in names:
            if Path(d, n).exists():
                return ImageFont.truetype(str(Path(d, n)), size)
    return ImageFont.load_default()


FB = {s: font(True, s) for s in (26, 30, 42, 48, 58, 78, 96)}
FR44 = font(False, 44)
job = json.loads((JOB / "job.json").read_text(encoding="utf-8"))
FPS = int(job.get("fps", 24))
scenes = job["scenes"]
words = job.get("words", [])
STYLE2D = job.get("style") == "2d"
if STYLE2D:
    NAVY = (22, 17, 14)
END = float(job.get("end_card", 0))   # 0 = sin placa final (el video termina en la ultima toma, para que haga bucle)
BODY = scenes[-1]["start"] + scenes[-1]["duration"]
TOTAL = BODY + END


def col(c):
    return COLORS.get(c or "gold", COLORS["gold"]) if not isinstance(c, (list, tuple)) else tuple(c)


def ease(t):
    return 1 - (1 - max(0.0, min(1.0, t))) ** 3


# ---------- karaoke ----------
chunks, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) >= 5 or (w["text"].endswith((".", ",", "?", "!", ":", ";")) and len(cur) >= 2):
        chunks.append(cur); cur = []
if cur:
    chunks.append(cur)
if job.get("loop"):   # formato corto: cada bloque es de una sola frase (antes salia "metros. Con 23 rebasa al") y el primero ya esta en el cuadro 1
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        fin = w["text"].endswith((".", "?", "!"))
        if fin and len(cur) == 1 and chunks and not chunks[-1][-1]["text"].endswith((".", "?", "!")):
            chunks[-1] += cur; cur = []          # la ultima palabra suelta se queda con su frase
        elif fin or len(cur) >= 5 or (w["text"].endswith((",", ":", ";")) and len(cur) >= 3):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)


def karaoke(d, t):
    ch = next((c for c in chunks if c[0]["start"] - (0.6 if job.get("loop") and c is chunks[0] else 0.05) <= t <= c[-1]["end"] + 0.25), None)
    if not ch:
        return
    f = FB[58]
    sp = d.textlength(" ", font=f)
    lines, line, lw = [], [], 0
    for w in ch:
        wd = d.textlength(w["text"], font=f)
        if line and lw + sp + wd > W - 160:
            lines.append(line); line, lw = [], 0
        line.append((w, wd)); lw += wd + (sp if lw else 0)
    lines.append(line)
    y = 250
    for ln in lines:
        x = (W - (sum(wd for _, wd in ln) + sp * (len(ln) - 1))) / 2
        for w, wd in ln:
            active = w["start"] <= t < w["end"] + 0.05
            c = (255, 255, 255, 255) if active or t >= w["end"] else (150, 155, 170, 255)
            if active:
                d.rounded_rectangle([x - 10, y - 4, x + wd + 10, y + 66], 12, fill=(40, 90, 200, 200), outline=(120, 170, 255, 255), width=3)
            d.text((x + 3, y + 3), w["text"], font=f, fill=(0, 0, 0, 160))
            d.text((x, y), w["text"], font=f, fill=c)
            x += wd + sp
        y += 78


# ---------- overlays ----------
def fit(d, txt, sizes, maxw):
    for s in sizes:
        if d.textlength(txt, font=FB[s]) <= maxw:
            return FB[s]
    return FB[sizes[-1]]


def pill(base, t, txt, color, y=1560):
    a = ease(t / 0.3)
    if a <= 0:
        return
    d = ImageDraw.Draw(base); f = fit(d, txt, (42, 30, 26), W - 160)
    tw = d.textlength(txt, font=f); x = (W - tw) / 2
    d.rounded_rectangle([x - 34, y, x + tw + 34, y + 80], 40, fill=(*NAVY, int(220 * a)), outline=(*color, int(255 * a)), width=4)
    d.text((x, y + 40 - f.size * 0.6), txt, font=f, fill=(*color, int(255 * a)))


def card(base, t, label, big, small, color, y0=470):
    a = ease(t / 0.35)
    if a <= 0:
        return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x0, y = 70, y0 - int((1 - a) * 30)
    fb = fit(d, big, (96, 78, 58), W - 240)
    w = max(d.textlength(label, font=FB[26]), d.textlength(big, font=fb), d.textlength(small, font=FB[30])) + 64
    d.rounded_rectangle([x0, y, x0 + w, y + 214], 18, fill=(*NAVY, int(230 * a)), outline=(*color, int(160 * a)), width=3)
    d.text((x0 + 32, y + 22), label, font=FB[26], fill=(*color, int(255 * a)))
    d.text((x0 + 28, y + 54 + (96 - fb.size) // 2), big, font=fb, fill=(*color, int(255 * a)))
    d.text((x0 + 32, y + 162), small, font=FB[30], fill=(230, 232, 240, int(255 * a)))
    base.alpha_composite(L)


def stamp(base, t, txt, color, y=900):
    a = ease(t / 0.22)
    if a <= 0:
        return
    sc = 1.6 - 0.6 * a
    tmp = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
    f = fit(d, txt, (78, 58, 48), W - 140)
    tw = d.textlength(txt, font=f); x0 = (W - tw) / 2
    d.rectangle([x0 - 30, 70, x0 + tw + 30, 190], outline=(*color, int(240 * a)), width=10)
    d.text((x0, 130 - f.size * 0.6), txt, font=f, fill=(*color, int(240 * a)))
    tmp = tmp.resize((int(W * sc), int(260 * sc)), Image.LANCZOS).rotate(-7, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(tmp, ((W - tmp.width) // 2, y - tmp.height // 2))


def label(base, t, txt, xy, color):
    a = ease(t / 0.3)
    if a <= 0:
        return
    d = ImageDraw.Draw(base); f = FB[48]
    x, y = xy; tw = d.textlength(txt, font=f)
    x = min(x, W - tw - 40)
    d.rounded_rectangle([x - 18, y - 10, x + tw + 18, y + 62], 14, fill=(*NAVY, int(220 * a)), outline=(*color, int(255 * a)), width=3)
    d.text((x, y), txt, font=f, fill=(*color, int(255 * a)))


def handle(d):
    d.rounded_rectangle([W - 330, 120, W - 60, 168], 24, fill=(0, 0, 0, 90))
    d.text((W - 312, 129), HANDLE, font=FB[26], fill=(235, 235, 240, 220))


def draw_overlays(fr, ov, t):
    items = ov if isinstance(ov, list) else ([ov] if ov else [])
    for o in items:
        ty = o.get("type", "none")
        tt = t - float(o.get("at", 0.3))
        c = col(o.get("color"))
        if ty == "pill" and o.get("text"):
            pill(fr, tt, str(o["text"]).upper(), c)
        elif ty == "card":
            card(fr, tt, str(o.get("label", "")).upper(), str(o.get("big", "")), str(o.get("small", "")), c)
        elif ty == "stamp" and o.get("text"):
            stamp(fr, tt, str(o["text"]).upper(), col(o.get("color", "red")))
        elif ty == "label" and o.get("text"):
            label(fr, tt, str(o["text"]), (int(o.get("x", 120)), int(o.get("y", 800))), c)


def end_card(t):
    im = Image.new("RGBA", (W, H), (12, 16, 30, 255)); d = ImageDraw.Draw(im); a = ease(t / 0.4)

    def ctext(y, txt, f, c):
        d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=(*c, int(255 * a)))
    ctext(700, "Dale like", FB[96], (255, 255, 255))
    ctext(820, "y comenta", FB[96], COLORS["gold"])
    ctext(1000, HANDLE, FR44, (180, 185, 200))
    return im


# ---------- cuadros de cada escena ----------
FR.mkdir(parents=True, exist_ok=True)
for c in sorted(CLIPS.glob("s*_f*.mp4")):
    m = re.match(r"s(\d+)_f(\d+)\.mp4", c.name)
    if c.stat().st_size < 1000:          # trozo sin cuadros: no debe tirar el video entero
        print(f"[compose] trozo vacio, lo salto: {c.name}", flush=True)
        continue
    i, f0 = int(m.group(1)), int(m.group(2))
    (FR / f"s{i:02d}").mkdir(exist_ok=True)
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(c), "-start_number", str(f0), str(FR / f"s{i:02d}" / "%05d.png")], check=True)
clips = [sorted((FR / f"s{i:02d}").glob("*.png")) if (FR / f"s{i:02d}").exists() else [] for i in range(len(scenes))]
missing = [i for i, c in enumerate(clips) if not c]
if missing:
    print(f"[compose] escenas sin cuadros: {missing}", flush=True)
    if len(missing) > len(scenes) // 3:
        sys.exit(f"demasiadas escenas faltantes: {missing}")

# ---------- sonido: voz + efectos sincronizados (cortes, impactos, tarjetas) ----------
AUDIO = JOB / "voice.wav"
try:
    import wave
    import numpy as np
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import sfx
    with wave.open(str(JOB / "voice.wav")) as wf:
        sr, ch, sw, nfr = wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(nfr)
    v = np.frombuffer(raw, dtype={2: np.int16, 4: np.int32}[sw]).astype(np.float32) / (32768.0 if sw == 2 else 2147483648.0)
    if ch > 1:
        v = v.reshape(-1, ch).mean(axis=1)
    ev = []
    SFX_MAP = {"impact": "impact", "ding": "ding", "whoosh": "whoosh", "pop": "pop", "boom": "boom", "zap": "zap", "thunder": "thunder"}
    for i, sc in enumerate(scenes):
        st = sc["start"]
        if i > 0:
            ev.append((st - 0.12, "whoosh"))
        if sc.get("sfx") in SFX_MAP and sc.get("sfx") != "whoosh":
            ev.append((st + 0.05, SFX_MAP[sc["sfx"]]))
        evf = CLIPS / f"s{i:02d}_events.json"
        if evf.exists():
            e = json.loads(evf.read_text(encoding="utf-8"))
            ev += [(st + f / FPS - 0.08, "whoosh_soft") for f in e.get("cuts", [])]
            ev += [(st + f / FPS, k) for f, k in e.get("events", [])]
        for o in (sc.get("overlay") if isinstance(sc.get("overlay"), list) else [sc.get("overlay")] if sc.get("overlay") else []):
            if o.get("type") in ("card", "stamp"):
                ev.append((st + float(o.get("at", 0.3)), "pop" if o["type"] == "card" else "impact"))
    mixed = sfx.mix(v, sr, ev)
    AUDIO = Path("/tmp/compose_mix.wav")
    with wave.open(str(AUDIO), "wb") as wo:
        wo.setnchannels(1); wo.setsampwidth(2); wo.setframerate(sr)
        wo.writeframes((np.clip(mixed, -1, 1) * 32767).astype(np.int16).tobytes())
    print(f"[compose] {len(ev)} efectos de sonido", flush=True)
except Exception as e:
    print(f"[compose] sin efectos ({e}); solo voz", flush=True)

enc = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", str(AUDIO), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,apad", "-shortest",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                        "-movflags", "+faststart", str(OUTF)], stdin=subprocess.PIPE)
last = None
for k in range(int(TOTAL * FPS)):
    T = k / FPS
    if T >= BODY:
        fr = end_card(T - BODY)
    else:
        i = max(j for j, s in enumerate(scenes) if s["start"] <= T + 1e-6)
        t = T - scenes[i]["start"]
        c = clips[i] or (clips[i - 1] if i and clips[i - 1] else None)
        if c:
            fr = Image.open(c[min(len(c) - 1, int(t * FPS))]).convert("RGBA").resize((W, H), Image.LANCZOS)
        else:
            fr = Image.new("RGBA", (W, H), (12, 16, 30, 255))
        draw_overlays(fr, scenes[i].get("overlay"), t)
        d = ImageDraw.Draw(fr)
        handle(d)
        karaoke(d, T)
        if END == 0 and T >= BODY - 2.2 and not job.get("cta_question") and not job.get("loop"):   # llamado corto dentro de la ultima toma (sin placa final)
            pill(fr, T - (BODY - 2.2), "DALE LIKE Y COMENTA", COLORS["gold"], y=1700)
        if t < 0.05 and i > 0 and not STYLE2D:
            fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(70 * (1 - t / 0.05)))))
    enc.stdin.write(fr.convert("RGB").tobytes())
enc.stdin.close()
if enc.wait() != 0:
    sys.exit("ffmpeg fallo")
print(f"[compose] OK {OUTF} {TOTAL:.1f}s", flush=True)
