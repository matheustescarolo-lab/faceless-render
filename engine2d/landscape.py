"""Plantillas 16:9 (1920x1080) para videos largos de YouTube. Se registran en render2d.T2D con prefijo L_.
Mapas reales (Natural Earth, dominio publico), globo, ilustraciones con movimiento, documentos, cifras, capitulos."""
import json
import math
import random
from pathlib import Path

import skia

import render2d as R
from render2d import (C, CREAM, GRAY, GREEN, INK, ORANGE, PANEL, PANEL2, RED, BLUE, back, cl, col, ease, icon, lerp, paint,
                      pill, prog, ring, rrect, text, trig, tw, wrap, circle, num_parse, count_text, xmark, check)

LW, LH = 1920, 1080
COUNTRIES = json.loads((Path(__file__).resolve().parent / "data" / "countries.json").read_text(encoding="utf-8"))
ALIAS = {"estados unidos": "USA", "eeuu": "USA", "ee. uu.": "USA", "usa": "USA", "eua": "USA", "reino unido": "GBR",
         "inglaterra": "GBR", "gran bretaña": "GBR", "urss": "RUS", "unión soviética": "RUS", "union sovietica": "RUS",
         "rusia": "RUS", "alemania": "DEU", "corea del norte": "PRK", "corea del sur": "KOR", "china": "CHN",
         "holanda": "NLD", "países bajos": "NLD", "paises bajos": "NLD", "república checa": "CZE", "chequia": "CZE",
         "congo": "COD", "irán": "IRN", "iran": "IRN", "siria": "SYR", "japón": "JPN", "japon": "JPN", "méxico": "MEX",
         "mexico": "MEX", "brasil": "BRA", "perú": "PER", "peru": "PER", "españa": "ESP", "espana": "ESP"}
_BY = {}
for _c in COUNTRIES:
    for _k in (_c["es"], _c["en"], _c["iso"]):
        if _k:
            _BY[str(_k).lower()] = _c


def country(name):
    n = str(name or "").strip().lower()
    iso = ALIAS.get(n)
    return _BY.get(iso.lower()) if iso else _BY.get(n)


REGIONS = {"world": (-170, -58, 190, 80), "europe": (-25, 34, 45, 71), "americas": (-170, -58, -30, 75),
           "north_america": (-170, 7, -50, 75), "latin_america": (-118, -56, -33, 33), "asia": (25, -10, 150, 60),
           "middle_east": (25, 10, 65, 43), "africa": (-20, -36, 55, 38), "east_asia": (95, 15, 150, 50),
           "oceania": (105, -50, 180, 5), "mexico": (-119, 13, -85, 34), "south_america": (-85, -56, -33, 13)}


def merc(lon, lat):
    lat = max(-80.0, min(84.0, lat))
    return lon, math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


class MapView:
    def __init__(self, bbox, pad=0.06):
        x0, y0 = merc(bbox[0], bbox[1]); x1, y1 = merc(bbox[2], bbox[3])
        s = min(LW * (1 - 2 * pad) / (x1 - x0), LH * (1 - 2 * pad) / (y1 - y0))
        self.s, self.cx, self.cy = s, (x0 + x1) / 2, (y0 + y1) / 2

    def pt(self, lon, lat):
        x, y = merc(lon, lat)
        return LW / 2 + (x - self.cx) * self.s, LH / 2 - (y - self.cy) * self.s

    def path(self, c):
        p = skia.Path()
        for ring_ in c["r"]:
            for k, (lo, la) in enumerate(ring_):
                x, y = self.pt(lo, la)
                (p.moveTo if k == 0 else p.lineTo)(x, y)
            p.close()
        return p


_PATHS = {}


def bg_sea(c, top=(14, 30, 48), bot=(8, 16, 28)):
    sh = skia.GradientShader.MakeLinear([skia.Point(0, -400), skia.Point(0, LH + 400)], [C(top), C(bot)])
    c.drawRect(skia.Rect.MakeXYWH(-800, -800, LW + 1600, LH + 1600), skia.Paint(Shader=sh))


def vign(c, k=1.0):
    sh = skia.GradientShader.MakeRadial(skia.Point(LW / 2, LH / 2), 1250, [C(INK, 0), C(INK, 0), C(INK, int(230 * k))], [0, 0.55, 1.0])
    c.drawRect(skia.Rect.MakeXYWH(-800, -800, LW + 1600, LH + 1600), skia.Paint(Shader=sh))


def map_bbox(P):
    reg = P.get("region")
    if isinstance(reg, (list, tuple)) and len(reg) == 4:
        return reg
    if reg in REGIONS:
        return REGIONS[reg]
    pts = [(cc["lx"], cc["ly"]) for cc in (country(n) for n in (P.get("countries") or [])) if cc and cc.get("lx") is not None]
    if not pts:
        return REGIONS["world"]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    w, h = max(25, max(xs) - min(xs)), max(15, max(ys) - min(ys))
    return (min(xs) - w * 0.5, min(ys) - h * 0.6, max(xs) + w * 0.5, max(ys) + h * 0.6)


def L_map(c, t, T, P):
    bbox = map_bbox(P)
    mv = MapView(bbox)
    key = json.dumps(bbox)
    bg_sea(c)
    # graticula suave
    for lo in range(-180, 181, 15):
        p = skia.Path()
        for la in range(-80, 85, 5):
            x, y = mv.pt(lo, la); (p.moveTo if la == -80 else p.lineTo)(x, y)
        c.drawPath(p, paint((60, 90, 120), 40, stroke=1.5))
    if key not in _PATHS:
        _PATHS[key] = [(cc, mv.path(cc)) for cc in COUNTRIES]
    rgb = col(P.get("color"), RED)
    hi = [country(n) for n in (P.get("countries") or [])]
    hi_iso = [h["iso"] for h in hi if h]
    for cc, pa in _PATHS[key]:
        c.drawPath(pa, paint((196, 178, 140)))
        c.drawPath(pa, paint((120, 104, 80), 255, stroke=1.6))
    n = max(1, len(hi_iso))
    for k, iso in enumerate(hi_iso):
        kk = ease(prog(t, 0.2 + k * min(0.5, T * 0.4 / n), 0.5))
        trig(t, 0.2 + k * min(0.5, T * 0.4 / n), "pop")
        for cc, pa in _PATHS[key]:
            if cc["iso"] == iso:
                c.drawPath(pa, paint(rgb, 60 * kk, blur=18))
                c.drawPath(pa, paint(rgb, 235 * kk))
                c.drawPath(pa, paint((255, 230, 200), 200 * kk, stroke=2.5))
    for k, a in enumerate((P.get("arrows") or [])[:4]):
        f, to = country(a.get("from")), country(a.get("to"))
        if not f or not to:
            continue
        x0, y0 = mv.pt(f["lx"], f["ly"]); x1, y1 = mv.pt(to["lx"], to["ly"])
        ka = ease(prog(t, 0.5 + k * 0.5, 1.0))
        trig(t, 0.5 + k * 0.5, "whoosh_soft")
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - 0.25 * math.dist((x0, y0), (x1, y1))
        p = skia.Path(); p.moveTo(x0, y0)
        steps = 40
        last = (x0, y0)
        for s in range(1, int(steps * ka) + 1):
            u = s / steps
            last = ((1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u * u * x1, (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u * u * y1)
            p.lineTo(*last)
        ac = col(a.get("color"), ORANGE)
        c.drawPath(p, paint(ac, 120, stroke=14, blur=8)); c.drawPath(p, paint(ac, 255, stroke=6, cap_round=True))
        if ka > 0.05:
            circle(c, *last, 12, CREAM)
    for k, lab in enumerate((P.get("labels") or [])[:6]):
        cc = country(lab.get("country"))
        if not cc:
            continue
        x, y = mv.pt(cc["lx"], cc["ly"])
        kl = prog(t, 0.6 + k * 0.3, 0.3)
        pill(c, lab.get("text") or cc["es"], x, y, CREAM, 255 * kl, 30)
    vign(c, 0.8)


def ortho(lon, lat, lon0, lat0, r, cx, cy):
    la, lo, la0 = math.radians(lat), math.radians(lon - lon0), math.radians(lat0)
    cosc = math.sin(la0) * math.sin(la) + math.cos(la0) * math.cos(la) * math.cos(lo)
    x = r * math.cos(la) * math.sin(lo)
    y = r * (math.cos(la0) * math.sin(la) - math.sin(la0) * math.cos(la) * math.cos(lo))
    return cx + x, cy - y, cosc >= 0


def L_globe(c, t, T, P):
    bg_sea(c, (6, 10, 22), (2, 4, 10))
    rnd = random.Random(4)
    for _ in range(160):
        circle(c, rnd.uniform(0, LW), rnd.uniform(0, LH), rnd.uniform(0.8, 2.2), CREAM, rnd.randint(40, 170))
    foc = country(P.get("focus")) or (country((P.get("countries") or [None])[0]))
    lon1, lat1 = (foc["lx"], foc["ly"]) if foc else (-40, 20)
    k = ease(prog(t, 0, T * 0.7))
    lon0, lat0 = lerp(lon1 - 80, lon1, k), lerp(0, max(-35, min(45, lat1)), k)
    r, cx, cy = 430, LW / 2, LH / 2 + 10
    circle(c, cx, cy, r + 40, (80, 140, 255), 60, blur=50)
    sh = skia.GradientShader.MakeRadial(skia.Point(cx - 140, cy - 160), r * 1.3, [C((40, 90, 160)), C((12, 30, 70))])
    c.drawCircle(cx, cy, r, skia.Paint(AntiAlias=True, Shader=sh))
    hi_iso = {h["iso"] for h in (country(n) for n in (P.get("countries") or [])) if h}
    rgb = col(P.get("color"), RED)
    for cc in COUNTRIES:
        for ring_ in cc["r"]:
            p, vis, started = skia.Path(), 0, False
            for lo, la in ring_:
                x, y, v = ortho(lo, la, lon0, lat0, r, cx, cy)
                vis += v
                (p.lineTo if started else p.moveTo)(x, y); started = True
            if vis < len(ring_) * 0.6:
                continue
            p.close()
            on = cc["iso"] in hi_iso
            c.drawPath(p, paint(rgb if on else (70, 150, 90), 255 if on else 235))
            c.drawPath(p, paint((20, 60, 40) if not on else (255, 220, 200), 200, stroke=1.4))
    for j, a in enumerate((P.get("arcs") or [])[:4]):
        f, to = country(a.get("from")), country(a.get("to"))
        if not f or not to:
            continue
        ka = ease(prog(t, 0.8 + j * 0.4, 1.0))
        p, last = skia.Path(), None
        for s in range(int(40 * ka) + 1):
            u = s / 40
            lo, la = lerp(f["lx"], to["lx"], u), lerp(f["ly"], to["ly"], u) + 12 * math.sin(math.pi * u)
            x, y, v = ortho(lo, la, lon0, lat0, r * (1 + 0.06 * math.sin(math.pi * u)), cx, cy)
            if not v:
                continue
            (p.lineTo if last else p.moveTo)(x, y); last = (x, y)
        c.drawPath(p, paint((255, 210, 90), 255, stroke=5, cap_round=True))
        if last:
            circle(c, *last, 9, CREAM)
    rim = skia.GradientShader.MakeRadial(skia.Point(cx, cy), r, [C(INK, 0), C(INK, 0), C(INK, 170)], [0, 0.75, 1])
    c.drawCircle(cx, cy, r, skia.Paint(AntiAlias=True, Shader=rim))
    if P.get("label"):
        pill(c, P["label"], LW / 2, LH - 140, CREAM, 255 * prog(t, 0.6, 0.3), 40)


CUR = [0]
# movimientos de camara: continuos, lentos, y alternados escena a escena (nunca el mismo dos veces seguidas)
MOVES = [("in", 0, 0), ("pan", 1, 0), ("out", 0, 0), ("drift", -1, -1), ("pan", -1, 0), ("in", 0, 1), ("drift", 1, -1), ("out", 0, 1)]


def ken(t, T):
    kind, sx, sy = MOVES[CUR[0] % len(MOVES)]
    k = 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, t / T)))   # suave al entrar y al salir
    amp = min(1.0, T / 7.0)                                         # velocidad constante: escenas cortas se mueven menos
    if kind == "in":
        return lerp(1.05, 1.05 + 0.07 * amp, k), 0.0, lerp(0, 18 * sy * amp, k)
    if kind == "out":
        return lerp(1.05 + 0.07 * amp, 1.05, k), 0.0, lerp(18 * sy * amp, 0, k)
    if kind == "pan":
        return 1.10, lerp(-55, 55, k) * sx * amp, 0.0
    return lerp(1.07, 1.07 + 0.04 * amp, k), lerp(-35, 35, k) * sx * amp, lerp(-20, 20, k) * sy * amp


def L_illustration(c, t, T, P):
    img = R.load_img(P.get("image"))
    if img is None:
        bg_sea(c, (30, 22, 18), (12, 9, 8))
        icon(c, P.get("icon", "image"), LW / 2, LH / 2, 260, ORANGE, glow=20)
    else:
        s, dx, dy = ken(t, T)
        fit = max(LW / img.width(), LH / img.height()) * s
        w, h = img.width() * fit, img.height() * fit
        c.drawImageRect(img, skia.Rect.MakeXYWH(LW / 2 - w / 2 + dx, LH / 2 - h / 2 + dy, w, h),
                        skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    actor(c, t, T, P.get("actor"))
    fx(c, t, T, P.get("fx"))
    vign(c, 0.75)
    for j, co in enumerate((P.get("callouts") or [])[:2]):
        x, y = float(co.get("x", 0.5)) * LW, float(co.get("y", 0.5)) * LH
        kc = prog(t, 0.6 + j * 0.6, 0.35)
        trig(t, 0.6 + j * 0.6, "pop")
        ring(c, x, y, 70, kc, ORANGE)
        if kc > 0:
            lx, ly = (x + 260 if x < LW * 0.6 else x - 260), max(110, y - 130)
            c.drawLine(x + (50 if lx > x else -50), y - 40, lx, ly + 30, paint(ORANGE, 255 * kc, stroke=4, cap_round=True))
            pill(c, co.get("text", ""), lx, ly, ORANGE, 255 * kc, 30)
    if P.get("label"):
        pill(c, P["label"], LW / 2, 120, CREAM, 255 * prog(t, 0.3, 0.3), 34)


def fx(c, t, T, kind):
    """Particulas de ambiente sobre la ilustracion (deterministas por cuadro)."""
    if not kind:
        return
    rnd = random.Random(hash(kind) & 0xffff)
    if kind in ("dust", "fireflies", "embers", "snow", "sparks"):
        n = {"dust": 70, "fireflies": 40, "embers": 60, "snow": 110, "sparks": 50}[kind]
        for i in range(n):
            x0, y0, sp, ph, r = rnd.uniform(0, LW), rnd.uniform(0, LH), rnd.uniform(0.3, 1.0), rnd.uniform(0, 6.3), rnd.uniform(1.5, 4.5)
            if kind == "snow":
                x, y, col_, a = (x0 + 40 * math.sin(t * sp + ph)) % LW, (y0 + t * 90 * sp) % LH, (240, 245, 255), 200
            elif kind == "embers" or kind == "sparks":
                x, y, col_, a = (x0 + 30 * math.sin(t * 2 * sp + ph)) % LW, (y0 - t * 120 * sp) % LH, (255, 140 + int(80 * sp), 40), 230
            elif kind == "fireflies":
                x, y, col_, a = x0 + 40 * math.sin(t * sp + ph), y0 + 30 * math.cos(t * sp * 1.3 + ph), (255, 230, 120), 150 + 100 * math.sin(t * 3 + ph)
            else:
                x, y, col_, a = (x0 + t * 14 * sp) % LW, (y0 + 12 * math.sin(t * sp + ph)) % LH, (255, 235, 200), 90
            circle(c, x, y, r * 2.5, col_, a * 0.35, blur=6)
            circle(c, x, y, r, col_, a)
    elif kind == "rain":
        p = paint((200, 215, 235), 110, stroke=2)
        for i in range(160):
            x0, y0, sp = rnd.uniform(0, LW + 300), rnd.uniform(0, LH), rnd.uniform(0.8, 1.3)
            y = (y0 + t * 1400 * sp) % (LH + 100) - 50
            x = x0 - (y / LH) * 150
            c.drawLine(x, y, x - 12, y + 40, p)
    elif kind in ("smoke", "fog"):
        for i in range(9 if kind == "smoke" else 6):
            x0, y0, sp, r = rnd.uniform(-200, LW), rnd.uniform(LH * 0.3, LH), rnd.uniform(0.3, 1.0), rnd.uniform(180, 380)
            x = (x0 + t * 25 * sp) % (LW + 400) - 200
            y = y0 - (t * 30 * sp if kind == "smoke" else 0)
            circle(c, x, y, r, (190, 185, 180) if kind == "smoke" else (220, 225, 235), 45 if kind == "smoke" else 38, blur=90)
    elif kind == "rays":
        for i in range(5):
            a = 40 + 25 * math.sin(t * 0.8 + i)
            pa = skia.Path(); x = 300 + i * 300 + 60 * math.sin(t * 0.3 + i)
            pa.moveTo(x, -50); pa.lineTo(x + 140, -50); pa.lineTo(x + 520, LH + 50); pa.lineTo(x + 260, LH + 50); pa.close()
            c.drawPath(pa, paint((255, 230, 170), a, blur=40))
    elif kind == "water":
        for i in range(40):
            x0, y0 = rnd.uniform(0, LW), rnd.uniform(LH * 0.55, LH)
            w = 60 + 40 * math.sin(t * 2 + i)
            c.drawLine(x0, y0 + 4 * math.sin(t * 3 + i), x0 + w, y0 + 4 * math.sin(t * 3 + i), paint((235, 245, 255), 90, stroke=3, cap_round=True))


def actor(c, t, T, A):
    """Objeto recortado (barco, avion, coche, persona en silueta...) que se mueve sobre el fondo."""
    if not A or not A.get("image"):
        return
    img = R.load_img(A["image"])
    if img is None:
        return
    sc = float(A.get("scale", 0.35))
    w = LW * sc
    h = w * img.height() / img.width()
    x, y = float(A.get("x", 0.5)) * LW, float(A.get("y", 0.68)) * LH
    mo = str(A.get("motion", "float"))
    k = t / T
    rot = 0.0
    if mo == "drive_right":
        x = lerp(-w * 0.6, LW + w * 0.6, k)
    elif mo == "drive_left":
        x = lerp(LW + w * 0.6, -w * 0.6, k)
    elif mo == "fly":
        x, y = lerp(-w * 0.6, LW + w * 0.6, k), y - 120 * k
        rot = -4
    elif mo == "fall":
        kk = cl(t / 0.9)
        y = lerp(-h, y, kk ** 2)
        if kk >= 1:
            y += -25 * math.exp(-(t - 0.9) * 6) * abs(math.sin((t - 0.9) * 12))
        trig(t, 0.9, "impact")
    elif mo == "rise":
        y = lerp(LH + h * 0.6, y, ease(cl(t / 1.2)))
    elif mo == "walk":
        x = lerp(x - 220, x + 220, k); y += 6 * abs(math.sin(t * 7))
    else:   # float / bob
        y += 14 * math.sin(t * 1.6); rot = 2 * math.sin(t * 1.1)
    c.drawOval(skia.Rect.MakeXYWH(x - w * 0.35, y + h * 0.42, w * 0.7, h * 0.12), paint(INK, 110, blur=18))
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawImageRect(img, skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    c.restore()


def L_document(c, t, T, P):
    R.bg_wood(c, 41)
    k = ease(prog(t, 0, 0.5))
    c.save(); c.translate(LW / 2, LH / 2 + 40 + 60 * (1 - k)); c.rotate(-2.5 + 1.5 * (1 - k))
    pw, ph = 900, 1000
    rrect(c, -pw / 2, -ph / 2, pw, ph, 6, fill=(236, 226, 200), shadow=50)
    for j in range(60):
        c.drawLine(-pw / 2, -ph / 2 + 18 * j, pw / 2, -ph / 2 + 18 * j, paint((210, 198, 170), 40, stroke=1))
    text(c, str(P.get("title", "")).upper(), 0, -ph / 2 + 80, 54, INK, 255, "black", maxw=pw - 80)
    if P.get("subtitle"):
        text(c, P["subtitle"], 0, -ph / 2 + 140, 28, (90, 70, 60), 255, "semi", maxw=pw - 80)
    c.drawLine(-pw / 2 + 50, -ph / 2 + 175, pw / 2 - 50, -ph / 2 + 175, paint((90, 70, 60), 255, stroke=3))
    y = -ph / 2 + 230
    rows = (P.get("rows") or [])[:9]
    for j, r in enumerate(rows):
        kr = prog(t, 0.4 + j * 0.25, 0.2)
        trig(t, 0.4 + j * 0.25, "pop")
        text(c, str(r[0]), -pw / 2 + 70, y, 32, (50, 40, 34), 255 * kr, "semi", "left", maxw=pw * 0.48)
        text(c, str(r[1]) if len(r) > 1 else "", pw / 2 - 70, y, 34, INK, 255 * kr, "bold", "right", maxw=pw * 0.32)
        y += 62
    for j, l in enumerate(wrap(P.get("text", ""), 32, pw - 140, "semi")[:10] if not rows else []):
        kr = prog(t, 0.4 + j * 0.2, 0.2)
        text(c, l, -pw / 2 + 70, y, 32, (50, 40, 34), 255 * kr, "semi", "left")
        y += 52
    if P.get("total"):
        kt = prog(t, 0.5 + len(rows) * 0.25, 0.3)
        c.drawLine(-pw / 2 + 50, y - 20, pw / 2 - 50, y - 20, paint((90, 70, 60), 255 * kt, stroke=3))
        text(c, P.get("total_label", "TOTAL"), -pw / 2 + 70, y + 30, 40, INK, 255 * kt, "black", "left")
        text(c, P["total"], pw / 2 - 70, y + 30, 46, RED, 255 * kt, "black", "right")
        ring(c, pw / 2 - 70 - tw(P["total"], 46, "black") / 2, y + 30, 120, prog(t, 0.8 + len(rows) * 0.25, 0.45), RED)
    c.restore()
    if P.get("stamp"):
        ks = prog(t, T * 0.5, 0.22)
        trig(t, T * 0.5, "impact")
        if ks > 0:
            c.save(); c.translate(LW / 2 + 160, LH / 2 - 120); c.rotate(-14); sc = 1.7 - 0.7 * ease(ks); c.scale(sc, sc)
            s = str(P["stamp"]).upper()
            w = tw(s, 96, "black") + 70
            rrect(c, -w / 2, -75, w, 150, 12, stroke=RED, sw=11, sa=235 * ks)
            text(c, s, 0, 0, 96, RED, 235 * ks, "black")
            c.restore()


def L_number(c, t, T, P):
    rgb = col(P.get("color"), ORANGE)
    R.bg_wood(c, 42, glow=rgb)
    if P.get("icon"):
        icon(c, P["icon"], LW / 2, 280, 140 * back(prog(t, 0, 0.35)), rgb, glow=20)
    k = prog(t, 0.15, min(1.6, T * 0.55))
    v = str(P.get("value", "0"))
    yr = v.strip().isdigit() and 1000 <= int(v.strip()) <= 2100
    st = num_parse(P.get("from", "0"))
    text(c, v if yr else count_text(v, k, st[1] if st else 0.0), LW / 2, LH / 2, 230, rgb, 255, "black", glow=30, maxw=LW - 200)
    trig(t, 0.15 + min(1.6, T * 0.55), "ding")
    if P.get("label"):
        text(c, P["label"], LW / 2, LH / 2 + 190, 56, CREAM, 255 * prog(t, 0.4, 0.3), "bold", maxw=LW - 240)
    if P.get("sub"):
        pill(c, P["sub"], LW / 2, LH / 2 + 300, rgb, 255 * prog(t, 0.7, 0.3), 32)


def L_chapter(c, t, T, P):
    img = R.load_img(P.get("image"))
    if img is not None:
        fit = max(LW / img.width(), LH / img.height()) * (1.1 + 0.05 * t / T)
        c.drawImageRect(img, skia.Rect.MakeXYWH(LW / 2 - img.width() * fit / 2, LH / 2 - img.height() * fit / 2,
                                                img.width() * fit, img.height() * fit),
                        skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(Color=C(CREAM, 90)))
        c.drawRect(skia.Rect.MakeXYWH(-50, -50, LW + 100, LH + 100), paint(INK, 170))
    else:
        R.bg_wood(c, 43)
    k = prog(t, 0.1, 0.5)
    trig(t, 0.1, "whoosh")
    text(c, str(P.get("number", "")).upper(), LW / 2, LH / 2 - 110, 44, ORANGE, 255 * k, "xbold")
    c.drawLine(LW / 2 - 300 * ease(k), LH / 2 - 60, LW / 2 + 300 * ease(k), LH / 2 - 60, paint(ORANGE, 255, stroke=4))
    for j, l in enumerate(wrap(P.get("title", ""), 96, LW - 300, "black")[:2]):
        text(c, l, LW / 2, LH / 2 + 40 + j * 110, 96, CREAM, 255 * prog(t, 0.3, 0.4), "black", glow=10)


def L_timeline(c, t, T, P):
    bg_sea(c, (26, 20, 16), (10, 8, 7))
    labels = [str(x) for x in (P.get("labels") or [])][:6]
    notes = P.get("notes") or []
    n = max(1, len(labels))
    k = ease(prog(t, 0.1, T * 0.6))
    c.drawLine(180, LH / 2, 180 + (LW - 360) * k, LH / 2, paint(ORANGE, 255, stroke=10, cap_round=True))
    for i, l in enumerate(labels):
        x = 180 + (LW - 360) * i / max(1, n - 1)
        ki = prog(t, 0.1 + T * 0.6 * i / max(1, n - 1), 0.3)
        trig(t, 0.1 + T * 0.6 * i / max(1, n - 1), "pop")
        circle(c, x, LH / 2, 24 * back(ki), CREAM)
        up = i % 2 == 0
        text(c, l, x, LH / 2 + (-110 if up else 110), 64, CREAM, 255 * ki, "black", maxw=380)
        if i < len(notes) and notes[i]:
            for j, ln in enumerate(wrap(notes[i], 30, 380, "semi")[:2]):
                text(c, ln, x, LH / 2 + (-190 - j * 38 if up else 180 + j * 38), 30, GRAY, 255 * ki, "semi")
    vign(c, 0.7)


def L_versus(c, t, T, P):
    R.bg_wood(c, 44)
    for i, side in enumerate(("left", "right")):
        d = P.get(side) or {}
        x = LW / 2 + (-430 if i == 0 else 430)
        k = prog(t, 0.1 + i * 0.3, 0.4)
        rgb = col(d.get("color"), ORANGE if i == 0 else BLUE)
        rrect(c, x - 330, 170, 660, 760, 40, fill=(34, 28, 25), a=255 * k, stroke=rgb, sw=6, sa=255 * k, shadow=30)
        icon(c, d.get("icon", "user"), x, 380, 170, rgb, 255 * k, glow=12)
        for j, l in enumerate(wrap(d.get("label", ""), 52, 580, "bold")[:2]):
            text(c, l, x, 600 + j * 64, 52, CREAM, 255 * k, "bold")
        if d.get("value"):
            text(c, count_text(d["value"], prog(t, 0.6 + i * 0.3, 0.8)), x, 820, 84, rgb, 255 * k, "black", maxw=600)
    kv = prog(t, 0.5, 0.3)
    circle(c, LW / 2, LH / 2, 80 * back(kv), RED)
    if kv > 0:
        text(c, "VS", LW / 2, LH / 2, 60 * back(kv), (255, 240, 230), 255, "black")


def L_quote(c, t, T, P):
    R.bg_wood(c, 45)
    k = prog(t, 0.05, 0.4)
    circle(c, 330, LH / 2, 170 * back(k), (70, 62, 58))
    icon(c, P.get("icon", "user"), 330, LH / 2, 150 * back(k), CREAM)
    text(c, P.get("name", ""), 330, LH / 2 + 250, 46, CREAM, 255 * k, "xbold", maxw=520)
    if P.get("role"):
        text(c, P["role"], 330, LH / 2 + 305, 28, GRAY, 255 * k, "semi", maxw=520)
    q = "“" + str(P.get("quote", "")) + "”"
    lines = wrap(q, 60, 1100, "bold")[:6]
    shown = int(len(q.split()) * ease(prog(t, 0.4, T * 0.55))) + 1
    acc, y0 = 0, LH / 2 - (len(lines) - 1) * 40
    for li, l in enumerate(lines):
        ws = l.split(); vis = " ".join(ws[:max(0, shown - acc)]); acc += len(ws)
        if vis:
            text(c, vis, 640, y0 + li * 80, 60, CREAM, 255, "bold", "left")


def L_bars(c, t, T, P):
    R.bg_wood(c, 46)
    vals = [float(v) for v in (P.get("values") or [1, 2])][:5]
    labels = P.get("labels") or [""] * len(vals)
    texts = P.get("texts") or [R.num_fmt(v, 0 if v == int(v) else 2) for v in vals]
    cols = [col(x) for x in (P.get("colors") or ["gray", "orange", "red", "green", "blue"])]
    n, mx = len(vals), max(vals) or 1
    bw = min(260, (LW - 400) / n - 60)
    for i, v in enumerate(vals):
        x = LW / 2 + (i - (n - 1) / 2) * (bw + 80)
        k = ease(prog(t, 0.2 + i * 0.3, min(1.2, T * 0.4)))
        h = 620 * (v / mx) * k
        rrect(c, x - bw / 2, 900 - h, bw, h, 16, fill=cols[i % len(cols)], shadow=24)
        trig(t, 0.2 + i * 0.3, "pop")
        if k > 0.05:
            text(c, count_text(texts[i], k) if num_parse(texts[i]) else texts[i], x, 900 - h - 55, 58, CREAM, 255 * k, "black", maxw=bw + 80)
        text(c, labels[i] if i < len(labels) else "", x, 960, 36, CREAM, 255, "bold", maxw=bw + 80)
    c.drawLine(200, 900, LW - 200, 900, paint(CREAM, 160, stroke=5))


# ---------------------------------------------------------------- L_sim: recreacion animada (arranque del video)
SIM_BG = {"radar", "map", "street", "sea", "sky"}
FACE_LEFT = {"helicopter"}
GROUND = {"car", "car-side", "truck", "horse", "carriage", "train", "person-walking", "person", "bus", "motorcycle", "ship", "sailboat"}


def _sim_view(P):
    bg = P.get("bg") if P.get("bg") in SIM_BG else "street"
    geo = bg in ("map", "radar") and (P.get("region") or P.get("countries"))
    mv = MapView(map_bbox(P)) if geo else None

    def pt(xy):
        try:
            a, b = float(xy[0]), float(xy[1])
        except Exception:
            return LW / 2, LH / 2
        if mv:
            return mv.pt(a, b)
        return 120 + cl(a) * (LW - 240), 100 + cl(b) * (LH - 200)
    return bg, mv, pt


def _poly_at(pts, u):
    """posicion y rumbo a lo largo de una polilinea (u de 0 a 1, por distancia)."""
    if len(pts) == 1:
        return pts[0][0], pts[0][1], 0.0
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(seg) or 1
    d = cl(u) * tot
    for i, L in enumerate(seg):
        if d <= L or i == len(seg) - 1:
            k = cl(d / L) if L else 0
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            return lerp(x0, x1, k), lerp(y0, y1, k), math.atan2(y1 - y0, x1 - x0)
        d -= L


def _sim_bg(c, t, T, bg, mv, P, roads):
    if bg == "radar":
        c.drawRect(skia.Rect.MakeXYWH(-800, -800, LW + 1600, LH + 1600), paint((4, 18, 12)))
        if mv:
            key = "radar" + json.dumps(map_bbox(P))
            if key not in _PATHS:
                _PATHS[key] = [(cc, mv.path(cc)) for cc in COUNTRIES]
            for cc, pa in _PATHS[key]:
                c.drawPath(pa, paint((14, 60, 36)))
                c.drawPath(pa, paint((60, 200, 120), 150, stroke=2))
        for x in range(0, LW + 1, 120):
            c.drawLine(x, 0, x, LH, paint((40, 140, 80), 35, stroke=1))
        for y in range(0, LH + 1, 120):
            c.drawLine(0, y, LW, y, paint((40, 140, 80), 35, stroke=1))
        cx, cy = LW / 2, LH / 2
        for r in (180, 360, 540, 720):
            circle(c, cx, cy, r, (60, 220, 130), 60, stroke=2)
        ang = (t * 1.6) % (2 * math.pi)
        for k in range(24):   # estela del barrido
            a2 = ang - k * 0.03
            c.drawLine(cx, cy, cx + 1200 * math.cos(a2), cy + 1200 * math.sin(a2), paint((80, 255, 150), 70 * (1 - k / 24), stroke=6))
        return
    if bg == "map" and mv:
        bg_sea(c)
        key = json.dumps(map_bbox(P))
        if key not in _PATHS:
            _PATHS[key] = [(cc, mv.path(cc)) for cc in COUNTRIES]
        for cc, pa in _PATHS[key]:
            c.drawPath(pa, paint((196, 178, 140)))
            c.drawPath(pa, paint((120, 104, 80), 255, stroke=1.6))
        return
    if bg == "sea":
        bg_sea(c, (18, 44, 70), (6, 16, 30))
        rnd = random.Random(3)
        for k in range(70):
            x = (rnd.uniform(0, LW) + t * 30) % (LW + 200) - 100
            y = rnd.uniform(0, LH)
            c.drawLine(x, y, x + 60, y, paint((120, 170, 210), 50, stroke=3, cap_round=True))
        return
    if bg == "sky":
        sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, LH)], [C((30, 60, 110)), C((200, 140, 90))])
        c.drawRect(skia.Rect.MakeXYWH(-800, -800, LW + 1600, LH + 1600), skia.Paint(Shader=sh))
        rnd = random.Random(5)
        for k in range(9):
            x = (rnd.uniform(0, LW) - t * rnd.uniform(40, 90)) % (LW + 600) - 300
            y = rnd.uniform(80, LH - 200)
            for j in range(4):
                circle(c, x + j * 70, y + (j % 2) * 18, 70, (240, 230, 220), 70, blur=18)
        return
    # street: ciudad de noche vista desde arriba
    c.drawRect(skia.Rect.MakeXYWH(-800, -800, LW + 1600, LH + 1600), paint((18, 18, 22)))
    rnd = random.Random(11)
    for gx in range(-2, 13):
        for gy in range(-2, 8):
            x, y = gx * 170 + 20, gy * 170 + 20
            rrect(c, x, y, 130, 130, 10, fill=(38 + rnd.randint(0, 14), 34 + rnd.randint(0, 10), 32), a=255)
            if rnd.random() < 0.4:
                circle(c, x + rnd.uniform(20, 110), y + rnd.uniform(20, 110), 4, (250, 200, 120), 160, blur=3)
    for pts in roads:   # calles por donde pasa la accion
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        c.drawPath(p, paint((70, 66, 62), 255, stroke=92, cap_round=True))
        c.drawPath(p, paint((52, 50, 48), 255, stroke=78, cap_round=True))
        dash = skia.Paint(AntiAlias=True, Color=C((230, 200, 120), 150), Style=skia.Paint.kStroke_Style, StrokeWidth=4,
                          PathEffect=skia.DashPathEffect.Make([26, 22], 0))
        c.drawPath(p, dash)


def _draw_actor(c, a, x, y, hd, size, rgb, alpha, bg):
    name = str(a.get("icon") or "car-side").lower()
    if bg == "radar":   # blip de radar
        circle(c, x, y, size * 0.45, (80, 255, 150), alpha * 0.5, blur=14)
        p = skia.Path(); s = size * 0.32
        p.moveTo(x + s * math.cos(hd), y + s * math.sin(hd))
        p.lineTo(x + s * math.cos(hd + 2.5), y + s * math.sin(hd + 2.5))
        p.lineTo(x + s * math.cos(hd - 2.5), y + s * math.sin(hd - 2.5)); p.close()
        c.drawPath(p, paint((170, 255, 200), alpha))
        if a.get("label"):
            text(c, a["label"], x + 26, y - 36, 30, (170, 255, 200), alpha, "bold", align="left")
        return
    c.save(); c.translate(x, y)
    if name in ("plane", "plane-up") or (bg in ("map", "sea", "sky") and name not in GROUND and name not in FACE_LEFT):
        c.rotate(math.degrees(hd if name == "plane" else hd + math.pi / 2 if name == "plane-up" else 0))
    elif (math.cos(hd) < -0.2) != (name in FACE_LEFT):
        c.scale(-1, 1)
    circle(c, 0, 0, size * 0.62, rgb, alpha * 0.28, blur=22)
    if name == "carriage":
        icon(c, "horse", size * 0.45, 0, size * 0.7, CREAM, alpha)
        rrect(c, -size * 0.75, -size * 0.38, size * 0.75, size * 0.6, 10, fill=rgb, a=alpha)
        circle(c, -size * 0.6, size * 0.25, size * 0.16, CREAM, alpha); circle(c, -size * 0.15, size * 0.25, size * 0.16, CREAM, alpha)
    else:
        icon(c, name, 0, 0, size, rgb, alpha, glow=10)
    c.restore()
    if a.get("label"):
        pill(c, a["label"], x, y - size * 0.95, rgb, alpha, 24)


def L_sim(c, t, T, P):
    bg, mv, pt = _sim_view(P)
    actors = []
    for a in (P.get("actors") or [])[:4]:
        path = [pt(q) for q in (a.get("path") or [])[:12]]
        if not path:
            continue
        actors.append((a, path))
    events = sorted((P.get("events") or [])[:8], key=lambda e: float(e.get("at", 0) or 0))
    ids = {str(a.get("id", k)): k for k, (a, _) in enumerate(actors)}

    def ev_actor(e):
        if e.get("actor") is None:
            return None
        k = ids.get(str(e["actor"]))
        if k is None and str(e["actor"]).isdigit():
            k = int(e["actor"])
        return k if k is not None and k < len(actors) else None

    # estado de cada actor en el tiempo t
    pos = []
    for k, (a, path) in enumerate(actors):
        t0, t1 = float(a.get("start", 0) or 0) * T, float(a.get("end", 1) or 1) * T
        stop = min([float(e.get("at", 1) or 1) * T for e in events
                    if e.get("type") in ("stop", "shot", "vanish", "signal_lost") and ev_actor(e) == k] or [T * 9])
        tt = min(t, stop)
        u = cl((tt - t0) / max(0.1, t1 - t0))
        u = u * u * (3 - 2 * u) if a.get("smooth") else u
        x, y, hd = _poly_at(path, u)
        alpha = 255 * prog(t, t0 - 0.2, 0.3)
        trail = [q for q in path if math.dist(q, path[0]) <= math.dist((x, y), path[0]) + 1]
        pos.append([x, y, hd, alpha, trail + [(x, y)]])
    # camara: sigue suave al protagonista
    focus = pos[0][:2] if pos else (LW / 2, LH / 2)
    z = 1.0 + 0.10 * ease(t / max(T, 0.1))
    fx_, fy_ = lerp(LW / 2, focus[0], 0.35), lerp(LH / 2, focus[1], 0.35)
    shake = 0.0
    for e in events:
        if e.get("type") in ("explode", "shot"):
            d = t - float(e.get("at", 0)) * T
            if 0 <= d < 0.45:
                shake = max(shake, 18 * (1 - d / 0.45))
    c.save()
    c.translate(LW / 2 + math.sin(t * 60) * shake, LH / 2 + math.cos(t * 47) * shake); c.scale(z, z); c.translate(-fx_, -fy_)
    roads = [path for a, path in actors if str(a.get("icon", "")).lower() in GROUND] if bg == "street" else []
    _sim_bg(c, t, T, bg, mv, P, roads)
    for pl in (P.get("places") or [])[:5]:
        x, y = pt(pl.get("at") or [0.5, 0.5])
        rgb = col(pl.get("color"), CREAM if bg != "radar" else (120, 255, 170))
        icon(c, pl.get("icon") or "location-dot", x, y, 54, rgb, 230)
        if pl.get("label"):
            text(c, pl["label"], x, y + 62, 28, rgb, 230, "bold")
    # estela + actores
    for k, (a, path) in enumerate(actors):
        x, y, hd, alpha, tr = pos[k]
        rgb = col(a.get("color"), ORANGE if bg != "radar" else (120, 255, 170))
        gone = 1.0
        for e in events:
            if e.get("type") in ("vanish", "signal_lost") and ev_actor(e) == k:
                d = t - float(e.get("at", 0)) * T
                if d >= 0:   # parpadea y se apaga
                    gone = 0.0 if d > 1.2 else (1.0 if int(d * 8) % 2 == 0 else 0.15) * (1 - d / 1.2)
        if len(tr) > 1 and bg in ("map", "radar", "sea", "sky"):
            p = skia.Path(); p.moveTo(*tr[0])
            for q in tr[1:]:
                p.lineTo(*q)
            dash = skia.Paint(AntiAlias=True, Color=C(rgb, 170 * alpha / 255), Style=skia.Paint.kStroke_Style, StrokeWidth=5,
                              PathEffect=skia.DashPathEffect.Make([18, 14], -t * 60))
            c.drawPath(p, dash)
        if alpha * gone > 3:
            _draw_actor(c, a, x, y, hd, float(a.get("size", 1) or 1) * 86, rgb, alpha * gone, bg)
    # efectos
    for e in events:
        at = float(e.get("at", 0) or 0) * T
        d = t - at
        k = ev_actor(e)
        if e.get("where") is not None:
            ex, ey = pt(e["where"])
        elif k is not None:
            ex, ey = pos[k][0], pos[k][1]
        else:
            ex, ey = pt([0.5, 0.5])
        ty = e.get("type")
        if d < 0:
            continue
        if ty == "explode" and d < 2.0:
            trig(t, at, "impact")
            kk = ease(d / 0.6)
            fade = cl(1 - d / 1.1)
            circle(c, ex, ey, 90 + 330 * kk, (255, 120, 30), 200 * fade, blur=40)
            circle(c, ex, ey, 60 + 200 * kk, (255, 170, 50), 255 * fade, blur=12)
            circle(c, ex, ey, 30 + 110 * kk, (255, 240, 190), 255 * cl(1 - d / 0.7))
            rnd = random.Random(int(at * 100))
            for j in range(26):
                an, sp = rnd.uniform(0, 6.28), rnd.uniform(150, 520)
                r_ = sp * min(d, 1.2)
                circle(c, ex + math.cos(an) * r_, ey + math.sin(an) * r_ + 120 * d * d, 7, (255, 170, 60), 255 * cl(1 - d / 1.6))
            for j in range(8):   # humo
                circle(c, ex + rnd.uniform(-90, 90), ey - 60 * d - j * 14, 50 + 40 * d, (60, 56, 54), 120 * cl(1 - d / 2.0), blur=20)
        elif ty == "shot" and d < 1.4:
            trig(t, at, "impact")
            ring(c, ex, ey, 70 + 30 * ease(d / 0.3), ease(d / 0.25), RED, 255 * cl(1.4 - d))
            icon(c, "crosshairs", ex, ey, 120, RED, 255 * cl(1.2 - d))
        elif ty == "ping" and d < 2.0:
            trig(t, at, "pop")
            for j in range(3):
                kk = cl((d - j * 0.3) / 1.0)
                if kk > 0:
                    circle(c, ex, ey, 30 + 160 * kk, col(e.get("color"), ORANGE if bg != "radar" else (120, 255, 170)), 255 * (1 - kk), stroke=5)
        elif ty in ("label", "signal_lost", "stop") and e.get("text"):
            if ty == "signal_lost":
                trig(t, at, "ding")
            ka = prog(t, at, 0.25)
            pill(c, e["text"], ex, ey - 130, RED if ty == "signal_lost" else col(e.get("color"), CREAM), 255 * ka, 34)
    c.restore()
    # fogonazo de pantalla y reloj (sin camara)
    for e in events:
        d = t - float(e.get("at", 0) or 0) * T
        if e.get("type") in ("flash", "explode", "shot") and 0 <= d < 0.35:
            c.drawRect(skia.Rect.MakeWH(LW, LH), paint((255, 250, 235), 200 * (1 - d / 0.35) * (1 if e.get("type") != "explode" else 0.6)))
    if P.get("clock"):
        ck = P["clock"] if isinstance(P["clock"], list) else [P["clock"], P["clock"]]
        try:
            h0, m0 = map(int, str(ck[0]).split(":")[:2]); h1, m1 = map(int, str(ck[-1]).split(":")[:2])
            mins = int(lerp(h0 * 60 + m0, h1 * 60 + m1 + (1440 if h1 * 60 + m1 < h0 * 60 + m0 else 0), cl(t / max(T, 0.1)))) % 1440
            rrect(c, 60, 50, 250, 96, 14, fill=(10, 10, 12), a=210, stroke=RED, sw=3)
            text(c, f"{mins // 60:02d}:{mins % 60:02d}", 185, 98, 56, RED, 255, "xbold")
        except Exception:
            pass
    if P.get("caption"):
        text(c, P["caption"], LW - 70, 90, 34, CREAM, 230 * prog(t, 0.1, 0.4), "bold", align="right")
    vign(c, 0.7)


# ---------------------------------------------------------------- explicativas animadas
def L_icons(c, t, T, P):
    """Cuadricula de iconos que se llenan (personas, barcos, casas...) y una parte se resalta: '239 personas', '1 de cada 10'."""
    R.bg_night(c) if hasattr(R, "bg_night") else bg_sea(c, (24, 20, 18), (12, 10, 9))
    total_txt = str(P.get("total") or "")
    tv = (num_parse(total_txt) or ("", 100, "", 0))[1]
    n = int(max(1, min(100, tv if tv <= 100 else 100)))
    hl_txt = str(P.get("highlight") or "")
    hv = (num_parse(hl_txt) or ("", 0, "", 0))[1]
    nh = int(round(n * hv / tv)) if tv > 100 and hv else int(min(n, hv))
    cols_ = 20 if n > 50 else 10 if n > 20 else max(1, min(n, 6))
    rows = math.ceil(n / cols_)
    cell = min(1500 / cols_, 640 / rows)
    x0, y0 = LW / 2 - cols_ * cell / 2 + cell / 2, 600 - rows * cell / 2 + cell / 2
    ic, rgb, hrgb = P.get("icon") or "person", col(P.get("color"), CREAM), col(P.get("highlight_color"), RED)
    fill_t = min(1.6, T * 0.4)
    for i in range(n):
        r_, c_ = divmod(i, cols_)
        k = ease(prog(t, 0.15 + fill_t * i / n, 0.25))
        if k <= 0:
            continue
        hi = i >= n - nh and t > 0.4 + fill_t
        kh = ease(prog(t, 0.4 + fill_t + 0.4 * (i - (n - nh)) / max(1, nh), 0.25)) if hi else 0
        icon(c, ic, x0 + c_ * cell, y0 + r_ * cell, cell * 0.72 * (0.6 + 0.4 * k), tuple(int(lerp(a, b, kh)) for a, b in zip(rgb, hrgb)),
             255 * k, glow=8 if kh > 0.5 else 0)
    trig(t, 0.15, "pop")
    if nh:
        trig(t, 0.4 + fill_t, "ding")
    kk = prog(t, 0.15, fill_t)
    text(c, count_text(total_txt, kk) if num_parse(total_txt) else total_txt, LW / 2, 130, 96, ORANGE, 255, "black", glow=12)
    if P.get("label"):
        text(c, P["label"], LW / 2, 215, 40, CREAM, 255 * prog(t, 0.3, 0.4), "bold", maxw=1600)
    if nh and P.get("highlight_label"):
        pill(c, P["highlight_label"], LW / 2, 890, hrgb, 255 * prog(t, 0.5 + fill_t, 0.3), 36)
    if tv > 100:
        text(c, f"cada icono ≈ {R.num_fmt(tv / n, 0)}", LW - 60, 1040, 26, GRAY, 200, "semi", align="right")


def L_flow(c, t, T, P):
    """Proceso paso a paso: nodos con icono que aparecen en orden y flechas que se dibujan entre ellos."""
    R.bg_wood(c, 46) if hasattr(R, "bg_wood") else bg_sea(c)
    steps = [s for s in (P.get("steps") or []) if isinstance(s, dict)][:5] or [{"icon": "question", "text": ""}]
    n = len(steps)
    rgb = col(P.get("color"), ORANGE)
    gap = min(420, 1600 / n)
    xs = [LW / 2 + (i - (n - 1) / 2) * gap for i in range(n)]
    y = 520
    per = max(0.45, (T - 0.6) / n)
    if P.get("title"):
        text(c, P["title"], LW / 2, 150, 54, CREAM, 255 * prog(t, 0.05, 0.3), "black", maxw=1700)
    for i, st in enumerate(steps):
        t0 = 0.2 + i * per
        k = R.back(prog(t, t0, 0.35)) if hasattr(R, "back") else ease(prog(t, t0, 0.35))
        trig(t, t0, "pop")
        if i > 0:   # flecha desde el paso anterior
            ka = ease(prog(t, t0 - 0.25, 0.3))
            if ka > 0:
                xa, xb = xs[i - 1] + 105, xs[i] - 105
                xe = lerp(xa, xb, ka)
                c.drawLine(xa, y, xe, y, paint(rgb, 230, stroke=8, cap_round=True))
                if ka > 0.9:
                    p = skia.Path(); p.moveTo(xb + 6, y); p.lineTo(xb - 22, y - 18); p.lineTo(xb - 22, y + 18); p.close()
                    c.drawPath(p, paint(rgb))
        if k <= 0:
            continue
        last = i == n - 1
        c.save(); c.translate(xs[i], y); c.scale(k, k)
        circle(c, 0, 0, 95, rgb if last else (40, 34, 30), 255, )
        circle(c, 0, 0, 95, rgb, 255, stroke=6)
        icon(c, st.get("icon") or "circle", 0, 0, 84, INK if last else CREAM, 255)
        c.restore()
        text(c, st.get("text", ""), xs[i], y + 150, 34, CREAM, 255 * prog(t, t0 + 0.15, 0.3), "bold", maxw=gap - 30)
        if st.get("sub"):
            text(c, st["sub"], xs[i], y + 198, 26, GRAY, 255 * prog(t, t0 + 0.25, 0.3), "semi", maxw=gap - 30)


ONE = lambda P: [(960, 540, 1.0)]
TEMPLATES = {k: (globals()[k], ONE) for k in ("L_sim", "L_icons", "L_flow", "L_illustration", "L_map", "L_globe", "L_document", "L_number", "L_chapter",
                                              "L_timeline", "L_versus", "L_quote", "L_bars")}


# ---------------- subtitulos abajo (estilo YouTube) ----------------
def make_chunks(words):
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 7 or (str(w["text"]).endswith((".", ",", "?", "!", ":", ";")) and len(cur) >= 3):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    return chunks


def captions(c, T, chunks):
    ch = next((x for x in chunks if x[0]["start"] - 0.05 <= T <= x[-1]["end"] + 0.2), None)
    if not ch:
        return
    size = 50
    sp = tw(" ", size, "xbold")
    ws = [(w, tw(w["text"], size, "xbold")) for w in ch]
    total = sum(x for _, x in ws) + sp * (len(ws) - 1)
    x, y = LW / 2 - total / 2, LH - 95
    rrect(c, x - 26, y - 46, total + 52, 92, 20, fill=INK, a=150)
    for w, wd in ws:
        active = w["start"] <= T < w["end"] + 0.05
        if active:
            rrect(c, x - 8, y - 36, wd + 16, 72, 12, fill=(64, 214, 196), a=235)   # acento propio del canal
        text(c, w["text"], x, y, size, (30, 20, 12) if active else CREAM, 255 if (active or T >= w["end"]) else 170, "xbold", "left")
        x += wd + sp


def _shot_plan(T, foci, seed, first):
    return [(0.0, T, (LW / 2, LH / 2, 1.0))]


def _cam_apply(c, t, shots):
    """Sin camara global en horizontal: cada plantilla se mueve sola (graficos quietos = se leen mejor)."""
    s0, s1, _ = shots[0]
    k = (t - s0) / max(0.01, s1 - s0)
    z = 1.0 + 0.015 * k
    c.translate(LW / 2, LH / 2); c.scale(z, z); c.translate(-LW / 2, -LH / 2)


def register():
    R.W, R.H = LW, LH
    R.T2D.update(TEMPLATES)
    import studio   # plantillas V3: video stock, estudio y foto de archivo
    R.T2D.update({k: (fn, ONE) for k, fn in studio.TEMPLATES.items()})
    R.shot_plan, R.cam_apply = _shot_plan, _cam_apply
    _rs = R.render_scene

    def render_scene(job, i, *a, **kw):
        CUR[0] = i
        return _rs(job, i, *a, **kw)
    R.render_scene = render_scene
