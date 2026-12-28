"""Miniatura 1280x720 del video largo: ilustracion + texto grande con borde + flecha. Uso: thumbnail.py <dir_job> <salida.jpg>"""
import json
import sys
from pathlib import Path

import numpy as np
import skia

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render2d as R  # noqa: E402

JOB, OUT = Path(sys.argv[1]), Path(sys.argv[2])
job = json.loads((JOB / "job.json").read_text(encoding="utf-8"))
th = job.get("thumb") or {}
W, H = 1280, 720


def _blur(a, k):
    """Desenfoque de caja separable (k impar)."""
    if k < 2:
        return a
    pad = k // 2
    for ax in (0, 1):
        b = np.pad(a, [(pad, pad) if i == ax else (0, 0) for i in range(2)], mode="edge")
        cs = np.cumsum(b, axis=ax, dtype=np.float64)
        cs = np.concatenate([np.zeros_like(np.take(cs, [0], axis=ax)), cs], axis=ax)
        a = (np.take(cs, range(k, cs.shape[ax]), axis=ax) - np.take(cs, range(0, cs.shape[ax] - k), axis=ax)) / k
    return a


def focus(img: skia.Image, left: float):
    """Donde esta el objeto llamativo de la mitad derecha (saliencia por residuo espectral sobre la imagen ya encuadrada).
    Devuelve (x, y, radio) en pixeles de la miniatura, o None si no hay nada que destaque (mejor sin circulo)."""
    small = img.resize(256, 144)
    a = small.toarray()[:, :, :3].astype(np.float64) / 255.0
    g = a @ np.array([0.299, 0.587, 0.114])
    F = np.fft.fft2(g)
    logA = np.log(np.abs(F) + 1e-9)
    sal = np.abs(np.fft.ifft2(np.exp(logA - _blur(logA, 3) + 1j * np.angle(F)))) ** 2
    sal = _blur(_blur(sal, 9), 9)
    sat = a.max(axis=2) - a.min(axis=2)                       # color: lo saturado/brillante suele ser el objeto
    sal = sal / (sal.max() + 1e-9) * (0.6 + 0.4 * _blur(sat, 9) / (sat.max() + 1e-9))
    h, w = sal.shape
    x0, x1, y0, y1 = int(w * max(0.5, left / W)), int(w * 0.95), int(h * 0.15), int(h * 0.85)
    reg = sal[y0:y1, x0:x1]
    iy, ix = np.unravel_index(np.argmax(reg), reg.shape)
    peak, base = reg[iy, ix], np.median(reg) + 1e-9
    print(f"[thumb] saliencia pico/mediana {peak / base:.1f}")
    if peak / base < 2.6:      # imagen pareja (cielo, fondo liso): no hay donde senalar
        return None
    # radio: que tan grande es la mancha saliente alrededor del pico
    blob = (reg > peak * 0.5).sum() / (reg.shape[0] * reg.shape[1])
    r0 = float(np.sqrt(blob) * 520)
    if r0 < 80:                # solo una motita o un borde: no es un objeto
        return None
    r = float(np.clip(r0, 90, 170))
    x = (x0 + ix + 0.5) / w * W
    y = (y0 + iy + 0.5) / h * H
    r = min(r, (W - 14 - left) / 2)
    return min(max(x, left + r), W - r - 14), min(max(y, r + 14), H - r - 14), r


surf = skia.Surface(W, H)
with surf as c:
    c.clear(R.C((20, 14, 10)))
    f = JOB / th.get("image", "")
    if f.is_file():
        img = skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(str(f)))
        s = max(W / img.width(), H / img.height()) * 1.05
        c.drawImageRect(img, skia.Rect.MakeXYWH(W / 2 - img.width() * s / 2, H / 2 - img.height() * s / 2, img.width() * s, img.height() * s))
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(W * 0.75, 0)], [R.C(R.INK, 235), R.C(R.INK, 0)])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))
    words = str(th.get("text") or job.get("title", "")).upper().split()[:5]
    lines, cur = [], ""
    for w in words:
        if cur and R.tw(cur + " " + w, 120, "black") > 700:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    y = H / 2 - (len(lines) - 1) * 70
    text_right = 60
    for k, l in enumerate(lines):
        size = 120
        while R.tw(l, size, "black") > 720 and size > 60:
            size -= 6
        fnt = R.font(size, "black")
        text_right = max(text_right, 60 + R.tw(l, size, "black"))
        stroke = skia.Paint(AntiAlias=True, Color=R.C((0, 0, 0)), Style=skia.Paint.kStroke_Style, StrokeWidth=16,
                            StrokeJoin=skia.Paint.kRound_Join)
        c.drawString(l, 60, y + size * 0.36, fnt, stroke)
        c.drawString(l, 60, y + size * 0.36, fnt, R.paint((255, 214, 64) if k % 2 == 0 else (255, 255, 255)))
        y += 140
    spot = None
    if f.is_file():
        bg = skia.Surface(W, H)
        with bg as cb:
            cb.drawImageRect(img, skia.Rect.MakeXYWH(W / 2 - img.width() * s / 2, H / 2 - img.height() * s / 2,
                                                     img.width() * s, img.height() * s))
        spot = focus(bg.makeImageSnapshot(), text_right + 40)   # nunca encima del texto
    if spot:   # el circulo va donde hay algo; si la imagen no tiene un objeto claro, no se pone
        R.ring(c, spot[0], spot[1], spot[2], 1.0, (255, 60, 50), 255, 12)
    print(f"[thumb] circulo: {spot and tuple(round(v) for v in spot)}")
surf.makeImageSnapshot().save(str(OUT), skia.kJPEG)
print("[thumb] ok")
