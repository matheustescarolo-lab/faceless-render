"""Miniatura 1280x720 del video largo: ilustracion + texto grande con borde + flecha. Uso: thumbnail.py <dir_job> <salida.jpg>"""
import json
import sys
from pathlib import Path

import skia

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render2d as R  # noqa: E402

JOB, OUT = Path(sys.argv[1]), Path(sys.argv[2])
job = json.loads((JOB / "job.json").read_text(encoding="utf-8"))
th = job.get("thumb") or {}
W, H = 1280, 720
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
    for k, l in enumerate(lines):
        size = 120
        while R.tw(l, size, "black") > 720 and size > 60:
            size -= 6
        fnt = R.font(size, "black")
        stroke = skia.Paint(AntiAlias=True, Color=R.C((0, 0, 0)), Style=skia.Paint.kStroke_Style, StrokeWidth=16,
                            StrokeJoin=skia.Paint.kRound_Join)
        c.drawString(l, 60, y + size * 0.36, fnt, stroke)
        c.drawString(l, 60, y + size * 0.36, fnt, R.paint((255, 214, 64) if k % 2 == 0 else (255, 255, 255)))
        y += 140
    R.ring(c, W - 330, H / 2, 150, 1.0, (255, 60, 50), 255, 12)
surf.makeImageSnapshot().save(str(OUT), skia.kJPEG)
print("[thumb] ok")
