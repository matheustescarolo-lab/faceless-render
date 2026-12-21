"""Plantillas V3 del video largo (16:9): video stock real, "estudio" (objeto con reflector + datos animados) y foto de
archivo con fecha y credito. Las registra landscape.register(). Archivo del chat de LARGOS.
- L_stock:  clip real (Pixabay) con grade, empuje suave y, opcional, contador o rotulo encima.
- L_studio: fondo oscuro con reflector y un objeto al centro (recorte PNG o icono) + contador / pasos / diagrama / etiqueta.
- L_photo:  foto real de archivo como impresion sobre su propio fondo desenfocado, con fecha grande y credito."""
import hashlib
import math
import subprocess
import urllib.request
from pathlib import Path

import numpy as np
import skia

import render2d as R
from render2d import C, CREAM, INK, back, circle, count_text, ease, icon, lerp, num_parse, paint, prog, rrect, text, trig, wrap

LW, LH = 1920, 1080
ACC = (64, 214, 196)          # acento propio del canal (turquesa), no el naranja de otros canales
ACC2 = (255, 196, 92)         # acento secundario (cifras que suben)
STEEL = (150, 160, 172)
SAMPLE = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


# ---------------------------------------------------------------- video stock
class _Clip:
    """Lee cuadros de un mp4 en orden (un proceso ffmpeg por escena). Si el clip es corto, se repite en espejo."""

    def __init__(self, path: Path, ss: float, fps: int):
        self.p = subprocess.Popen([R.FFMPEG, "-v", "error", "-stream_loop", "-1", "-ss", f"{ss:.2f}", "-i", str(path),
                                   "-vf", f"scale={LW}:{LH}:force_original_aspect_ratio=increase,crop={LW}:{LH},fps={fps}",
                                   "-f", "rawvideo", "-pix_fmt", "rgba", "-an", "-"], stdout=subprocess.PIPE)
        self.n, self.img = -1, None

    def frame(self, k: int):
        while self.n < k:
            b = self.p.stdout.read(LW * LH * 4)
            if len(b) < LW * LH * 4:
                break
            self.n += 1
            if self.n >= k:
                self.img = skia.Image.fromarray(np.frombuffer(b, np.uint8).reshape(LH, LW, 4).copy(),
                                                colorType=skia.kRGBA_8888_ColorType)
        return self.img


_CLIPS: dict = {}


def _local(url: str) -> Path | None:
    """Baja el clip una vez (cdn de Pixabay) a <job>/stock/."""
    d = R.JOB_DIR[0] / "stock"
    d.mkdir(exist_ok=True)
    f = d / (hashlib.md5(url.encode()).hexdigest()[:12] + ".mp4")
    if not f.exists():
        for k in range(3):
            try:
                rq = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 FacelessFactory"})
                f.write_bytes(urllib.request.urlopen(rq, timeout=120).read())
                break
            except Exception as e:
                print(f"[studio] clip {url[-50:]} intento {k + 1}: {e}", flush=True)
    return f if f.exists() and f.stat().st_size > 50_000 else None


def _grade(c, k=1.0, top=True):
    """Look comun: oscurece bordes y abajo (subtitulos legibles), un velo frio muy leve."""
    c.drawRect(skia.Rect.MakeWH(LW, LH), skia.Paint(Shader=skia.GradientShader.MakeRadial(
        skia.Point(LW / 2, LH * 0.45), LW * 0.75, [C(INK, 0), C(INK, 0), C(INK, int(190 * k))], [0, 0.55, 1])))
    c.drawRect(skia.Rect.MakeXYWH(0, LH * 0.62, LW, LH * 0.38), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, LH * 0.62), skia.Point(0, LH)], [C(INK, 0), C(INK, int(170 * k))])))
    if top:
        c.drawRect(skia.Rect.MakeXYWH(0, 0, LW, 220), skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [skia.Point(0, 0), skia.Point(0, 220)], [C(INK, int(120 * k)), C(INK, 0)])))


def _lower(c, t, s, sub=""):
    """Rotulo de la toma (arriba a la izquierda): barra de acento + texto."""
    if not s:
        return
    k = prog(t, 0.25, 0.4)
    x, y = 90, 120
    c.drawRect(skia.Rect.MakeXYWH(x, y - 38, 8, 76 if sub else 52), paint(ACC, 255 * k))
    text(c, s, x + 30 - 30 * (1 - ease(k)), y - 4, 46, CREAM, 255 * k, "xbold", "left", maxw=1100)
    if sub:
        text(c, sub, x + 30, y + 34, 28, STEEL, 230 * prog(t, 0.45, 0.4), "bold", "left", maxw=1100)


def _counter(c, t, T, Q, x, y, align="left", size=170):
    """Cifra que sube (0 -> valor) con unidad y una regla vertical de avance, como un medidor."""
    if not Q or not str(Q.get("value", "")).strip():
        return
    v = str(Q["value"])
    yr = v.strip().isdigit() and 1000 <= int(v.strip()) <= 2100
    k = prog(t, 0.3, min(1.8, T * 0.5))
    st = num_parse(Q.get("from", "0"))
    s = v if yr else count_text(v, k, st[1] if st else 0.0)
    a = 255 * prog(t, 0.2, 0.3)
    gx = x - 40 if align == "left" else x + 40
    c.drawLine(gx, y - size * 0.75, gx, y + size * 0.55, paint(STEEL, a * 0.5, stroke=3))
    for j in range(9):
        yy = y + size * 0.55 - j * size * 1.3 / 8
        c.drawLine(gx - 10, yy, gx + 10, yy, paint(STEEL, a * 0.5, stroke=2))
    hy = y + size * 0.55 - ease(k) * size * 1.3
    c.drawLine(gx, y + size * 0.55, gx, hy, paint(ACC2, a, stroke=6, cap_round=True))
    circle(c, gx, hy, 9, ACC2, a)
    text(c, s, x, y, size, CREAM, a, "black", align, glow=18)
    trig(t, 0.3 + min(1.8, T * 0.5), "ding")
    ux = x + (R.tw(s, size, "black") + 22 if align == "left" else 0)
    if Q.get("unit"):
        text(c, Q["unit"], ux if align == "left" else x, y + (0 if align == "left" else size * 0.62), 54, ACC2, a, "xbold",
             "left" if align == "left" else "right")
    if Q.get("label"):
        text(c, Q["label"], x, y + size * 0.62 + (56 if align == "right" else 0), 36, STEEL, a, "bold", align, maxw=760)


def L_stock(c, t, T, P):
    url = P.get("video_url")
    f = _local(url) if url else None
    fps = int(P.get("_fps", 24))
    img = None
    if f is not None:
        key = (id(P), url)
        if key not in _CLIPS:
            _CLIPS.clear()
            _CLIPS[key] = _Clip(f, float(P.get("ss", 0)), fps)
        img = _CLIPS[key].frame(int(round(t * fps)))
    if img is None:   # sin clip: foto de respaldo o estudio con icono
        if P.get("image"):
            return L_photo(c, t, T, {"image": P["image"], "full": True, "label": P.get("label")})
        return L_studio(c, t, T, {"icon": P.get("icon", "film"), "label": P.get("label"), "counter": P.get("counter")})
    z = 1.0 + 0.04 * ease(min(1.0, t / max(T, 0.1)))      # empuje lento y continuo (camara tranquila)
    w, h = LW * z, LH * z
    c.drawImageRect(img, skia.Rect.MakeXYWH(LW / 2 - w / 2, LH / 2 - h / 2, w, h), SAMPLE)
    _grade(c, 0.9)
    if P.get("counter"):
        _counter(c, t, T, P["counter"], LW - 120, LH * 0.42, "right", 160)
    _lower(c, t, P.get("label"), P.get("sub", ""))
    if P.get("flash"):   # gancho: destello de entrada
        c.drawRect(skia.Rect.MakeWH(LW, LH), paint(CREAM, 200 * max(0.0, 1 - t / 0.18)))


# ---------------------------------------------------------------- estudio
def studio_bg(c, t, warm=True):
    c.drawRect(skia.Rect.MakeWH(LW, LH), paint((16, 18, 22)))
    cx = LW * 0.5 + 40 * math.sin(t * 0.25)
    c.drawRect(skia.Rect.MakeWH(LW, LH), skia.Paint(Shader=skia.GradientShader.MakeRadial(
        skia.Point(cx, LH * 0.30), LW * 0.55, [C((96, 84, 70) if warm else (70, 84, 96), 200), C((30, 30, 34), 120), C(INK, 0)],
        [0, 0.45, 1])))
    c.drawRect(skia.Rect.MakeXYWH(0, LH * 0.70, LW, LH * 0.30), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, LH * 0.70), skia.Point(0, LH)], [C((24, 26, 30), 0), C((8, 9, 11), 255)])))
    c.drawRect(skia.Rect.MakeWH(LW, LH), skia.Paint(Shader=skia.GradientShader.MakeRadial(
        skia.Point(LW / 2, LH / 2), LW * 0.78, [C(INK, 0), C(INK, 0), C(INK, 210)], [0, 0.6, 1])))


def _hero(c, t, T, P, cx, cy, size):
    """Objeto principal: recorte PNG (con sombra en el piso) o icono grande con brillo."""
    k = back(prog(t, 0.05, 0.5))
    fl = 8 * math.sin(t * 1.4)
    c.drawOval(skia.Rect.MakeXYWH(cx - size * 0.42, cy + size * 0.46, size * 0.84, size * 0.12), paint(INK, 170 * k, blur=18))
    img = R.load_img(P.get("image"))
    if img is not None:
        s = size / max(img.width(), img.height()) * (0.92 + 0.08 * k) * (1 + 0.025 * t / max(T, 1))
        w, h = img.width() * s, img.height() * s
        c.drawImageRect(img, skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2 + fl, w, h), SAMPLE,
                        skia.Paint(Color=C(CREAM, int(255 * min(1, k)))))
    elif P.get("icon") and P["icon"] not in ("circle-info", "info", "image"):
        circle(c, cx, cy + fl, size * 0.42 * min(1, k), (26, 30, 34), 235)
        circle(c, cx, cy + fl, size * 0.42 * min(1, k), ACC, 200 * min(1, k), stroke=5)
        icon(c, P["icon"], cx, cy + fl, size * 0.40 * k, CREAM, 255 * min(1, k), glow=26)
    else:   # sin objeto ni icono util: solo un halo (nunca la "i" generica)
        circle(c, cx, cy, size * 0.30, ACC, 40 * min(1, k), blur=60)


def L_studio(c, t, T, P):
    studio_bg(c, t, P.get("warm", True))
    mode = "steps" if P.get("steps") else "hub" if P.get("hub") else "counter" if P.get("counter") else "tag" if P.get("tag") else "solo"
    if mode == "steps":
        _hero(c, t, T, P, LW * 0.68, LH * 0.50, 600)
        steps = [str(s) for s in P["steps"]][:5]
        per = max(0.5, min(1.4, (T - 0.8) / max(1, len(steps))))
        y0 = LH / 2 - (len(steps) - 1) * 70
        for j, s in enumerate(steps):
            kk = prog(t, 0.3 + j * per, 0.35)
            trig(t, 0.3 + j * per, "pop")
            on = t >= 0.3 + j * per
            text(c, str(j + 1), 150, y0 + j * 140, 64, ACC if on else STEEL, 255 * max(0.35, kk), "black", "left")
            for li, ln in enumerate(wrap(s, 44, 620, "xbold")[:2]):
                text(c, ln, 230, y0 + j * 140 - 8 + li * 48, 44, CREAM, 255 * kk, "xbold", "left")
    elif mode == "hub":
        cx, cy = LW / 2, LH * 0.50
        _hero(c, t, T, P, cx, cy, 420)
        nodes = P["hub"][:6]
        n = len(nodes)
        for j, nd in enumerate(nodes):
            ang = -math.pi / 2 + j * 2 * math.pi / max(n, 1)
            x, y = cx + 520 * math.cos(ang), cy + 330 * math.sin(ang)
            kk = prog(t, 0.4 + j * 0.35, 0.4)
            trig(t, 0.4 + j * 0.35, "pop")
            if kk <= 0:
                continue
            nx, ny = (x + cx) / 2, (y + cy) / 2
            c.drawLine(lerp(cx, nx, 0.45), lerp(cy, ny, 0.45), lerp(cx, x, 0.45 + 0.4 * ease(kk)) if kk < 1 else x - 70 * math.cos(ang),
                       lerp(cy, y, 0.45 + 0.4 * ease(kk)) if kk < 1 else y - 70 * math.sin(ang), paint(ACC, 160 * kk, stroke=3))
            circle(c, x, y, 62 * back(kk), (22, 26, 30), 235)
            circle(c, x, y, 62 * back(kk), ACC, 255 * kk, stroke=4)
            icon(c, nd.get("icon", "circle") if isinstance(nd, dict) else "circle", x, y, 58 * kk, CREAM, 255 * kk)
            lab = nd.get("label", "") if isinstance(nd, dict) else str(nd)
            if lab:
                text(c, lab, x, y + (100 if y >= cy - 5 else -92), 32, CREAM, 255 * kk, "bold", maxw=360)
        if n:   # anillo que une a todos al final
            kr = prog(t, 0.4 + n * 0.35, 0.6)
            if kr > 0:
                pa = skia.Path()
                for j in range(n + 1):
                    ang = -math.pi / 2 + (j % n) * 2 * math.pi / n
                    x, y = cx + 520 * math.cos(ang), cy + 330 * math.sin(ang)
                    pa.moveTo(x, y) if j == 0 else pa.lineTo(x, y)
                c.drawPath(pa, paint(ACC, 110 * kr, stroke=2))
    elif mode == "counter":
        _hero(c, t, T, P, LW * 0.62, LH * 0.52, 640)
        _counter(c, t, T, P["counter"], 160, LH * 0.48, "left", 190)
    else:
        _hero(c, t, T, P, LW / 2, LH * 0.50, 680)
        if mode == "tag":   # etiqueta colgando del objeto (peso, precio, fecha...)
            k = prog(t, 0.5, 0.45)
            trig(t, 0.5, "pop")
            tx, ty = LW / 2 + 430, LH * 0.30
            c.drawLine(LW / 2 + 160, LH * 0.45, tx - 20, ty + 46, paint(STEEL, 220 * k, stroke=3))
            circle(c, LW / 2 + 160, LH * 0.45, 9, STEEL, 255 * k)
            tag = str(P["tag"])
            w = R.tw(tag, 64, "black") + 70
            rrect(c, tx - 20, ty - 46, w * ease(k), 104, 10, fill=(14, 16, 20), a=235 * k, stroke=ACC2, sw=3, sa=255 * k)
            text(c, tag, tx + 15, ty + 4, 64, ACC2, 255 * k, "black", "left")
    if P.get("label"):
        _lower(c, t, P["label"], P.get("sub", ""))


# ---------------------------------------------------------------- foto de archivo
def L_photo(c, t, T, P):
    img = R.load_img(P.get("image"))
    if img is None:
        return L_studio(c, t, T, {"icon": P.get("icon", "image"), "label": P.get("label")})
    if P.get("full"):   # foto a pantalla completa (respaldo de un clip)
        z = 1.04 + 0.05 * ease(min(1.0, t / max(T, 0.1)))
        fit = max(LW / img.width(), LH / img.height()) * z
        w, h = img.width() * fit, img.height() * fit
        c.drawImageRect(img, skia.Rect.MakeXYWH(LW / 2 - w / 2, LH / 2 - h / 2, w, h), SAMPLE)
        _grade(c, 0.9)
        _lower(c, t, P.get("label"), P.get("sub", ""))
        return
    # fondo: la misma foto agrandada, desenfocada y oscura
    fit = max(LW / img.width(), LH / img.height()) * 1.15
    w, h = img.width() * fit, img.height() * fit
    c.drawImageRect(img, skia.Rect.MakeXYWH(LW / 2 - w / 2, LH / 2 - h / 2, w, h), SAMPLE,
                    skia.Paint(ImageFilter=skia.ImageFilters.Blur(28, 28)))
    c.drawRect(skia.Rect.MakeWH(LW, LH), paint(INK, 150))
    # impresion con borde, entra desde abajo y se inclina poco; fecha arriba y credito abajo, fuera de la foto
    k = ease(prog(t, 0.0, 0.6))
    s = min(1180 / img.width(), 640 / img.height())
    w, h = img.width() * s, img.height() * s
    cx, cy = LW * 0.5, LH * 0.55 + 60 * (1 - k)
    c.save()
    c.translate(cx, cy)
    c.rotate(-1.2 + 0.5 * t / max(T, 1))
    c.scale(1 + 0.03 * t / max(T, 1), 1 + 0.03 * t / max(T, 1))
    rrect(c, -w / 2 - 16, -h / 2 - 16, w + 32, h + 32, 6, fill=(236, 232, 224), a=255 * k, shadow=30)
    c.drawImageRect(img, skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), SAMPLE, skia.Paint(Color=C(CREAM, int(255 * k))))
    c.restore()
    top = cy - h / 2 - 16
    if P.get("date"):
        kd = prog(t, 0.4, 0.4)
        trig(t, 0.4, "pop")
        text(c, str(P["date"]), cx - w / 2, top - 58, 76, CREAM, 255 * kd, "black", "left", glow=12)
        c.drawRect(skia.Rect.MakeXYWH(cx - w / 2, top - 22, 260 * ease(kd), 6), paint(ACC, 255 * kd))
    if P.get("credit"):
        text(c, str(P["credit"])[:80], cx + w / 2, cy + h / 2 + 50, 24, STEEL, 220 * k, "bold", "right")
    _lower(c, t, P.get("label"), P.get("sub", ""))


TEMPLATES = {"L_stock": L_stock, "L_studio": L_studio, "L_photo": L_photo}
