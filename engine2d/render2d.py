"""Motor 2D estilo motion graphics (celulares, mapas, casas de noche, numeros, comparaciones).
Uso: python engine2d/render2d.py <job.json> <dir_salida> [escena]
Escribe sNN_f0000.mp4 + sNN_events.json por escena (mismo formato que el motor 3D, compose no cambia)."""
import hashlib
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

import skia

W, H = 1080, 1920
HERE = Path(__file__).resolve().parent
FD = HERE / "fonts"
try:
    import shutil
    FFMPEG = "ffmpeg" if shutil.which("ffmpeg") else __import__("imageio_ffmpeg").get_ffmpeg_exe()
except Exception:
    FFMPEG = "ffmpeg"

# ---------------- paleta ----------------
ORANGE, ORANGE_D = (245, 158, 56), (190, 104, 34)
RED, GREEN, BLUE = (232, 72, 60), (92, 206, 120), (70, 130, 235)
CREAM, GRAY, DIM = (246, 236, 222), (150, 140, 130), (95, 86, 78)
PANEL, PANEL2, INK = (36, 30, 27), (52, 45, 41), (14, 11, 10)
NAMED = {"orange": ORANGE, "gold": ORANGE, "red": RED, "green": GREEN, "blue": BLUE, "cyan": (90, 200, 235),
         "white": CREAM, "cream": CREAM, "gray": GRAY, "purple": (170, 110, 230)}


def col(c, d=ORANGE):
    if isinstance(c, (list, tuple)):
        return tuple(c)
    return NAMED.get(str(c or "").lower(), d)


def C(rgb, a=255):
    return skia.ColorSetARGB(int(max(0, min(255, a))), *[int(v) for v in rgb[:3]])


# ---------------- fuentes e iconos ----------------
_TF = {}


def tf(w="bold"):
    name = {"medium": "Inter-Medium.otf", "semi": "Inter-SemiBold.otf", "bold": "Inter-Bold.otf",
            "xbold": "Inter-ExtraBold.otf", "black": "Inter-Black.otf", "icon": "fa-solid-900.ttf"}[w]
    if name not in _TF:
        _TF[name] = skia.Typeface.MakeFromFile(str(FD / name))
    return _TF[name]


ICONS = json.loads((FD / "fa_icons.json").read_text())
ICON_ALIAS = {"casa": "house", "home": "house", "banco": "building-columns", "bank": "building-columns", "coche": "car",
              "carro": "car", "auto": "car", "celular": "mobile-screen", "phone": "mobile-screen", "telefono": "phone",
              "dinero": "money-bill-wave", "money": "money-bill-wave", "monedas": "coins", "reloj": "clock",
              "alerta": "triangle-exclamation", "warning": "triangle-exclamation", "grafica": "chart-line",
              "chart": "chart-line", "escuela": "school", "corazon": "heart", "mundo": "earth-americas",
              "globe": "earth-americas", "candado": "lock", "idea": "lightbulb", "persona": "user", "person": "user",
              "alcancia": "piggy-bank", "piggybank": "piggy-bank", "maletin": "briefcase", "calendario": "calendar-days",
              "carrito": "cart-shopping", "avion": "plane", "bolsa": "sack-dollar", "moneybag": "sack-dollar",
              "hospital": "hospital", "gasolina": "gas-pump", "bitcoin": "bitcoin-sign", "ley": "gavel",
              "fabrica": "industry", "tienda": "store", "empresa": "building", "edificio": "building",
              "familia": "people-roof", "gente": "users", "people": "users", "pregunta": "question", "question": "question",
              "fuego": "fire", "rayo": "bolt", "agua": "droplet", "comida": "utensils", "pizza": "pizza-slice",
              "cafe": "mug-hot", "tarjeta": "credit-card", "card": "credit-card", "shield": "shield-halved",
              "escudo": "shield-halved", "balanza": "scale-balanced", "trofeo": "trophy", "cohete": "rocket",
              "barco": "ship", "camion": "truck", "tren": "train", "medicina": "pills", "cerebro": "brain",
              "ojo": "eye", "llave": "key", "regalo": "gift", "estrella": "star", "check": "check", "x": "xmark",
              "flecha_arriba": "arrow-trend-up", "flecha_abajo": "arrow-trend-down", "up": "arrow-trend-up",
              "down": "arrow-trend-down", "porcentaje": "percent", "dolar": "dollar-sign", "oro": "coins",
              "petroleo": "oil-well", "casino": "dice", "dados": "dice", "chip": "microchip", "robot": "robot",
              "laptop": "laptop", "computadora": "computer", "hamburguesa": "burger", "zapato": "shoe-prints",
              "ropa": "shirt", "reloj_arena": "hourglass-half", "hourglass": "hourglass-half", "tiempo": "hourglass-half",
              "virus": "virus", "planta": "seedling", "arbol": "tree", "sol": "sun", "luna": "moon", "nieve": "snowflake",
              "musica": "music", "video": "video", "camara": "camera", "libro": "book", "graduado": "graduation-cap",
              "medalla": "medal", "corona": "crown", "bomba": "bomb", "candado_abierto": "lock-open", "lupa": "magnifying-glass",
              "mensaje": "message", "chat": "comments", "mapa": "map-location-dot", "pin": "location-dot",
              "huella": "fingerprint", "policia": "user-shield", "hombre": "person", "mujer": "person-dress",
              "bebe": "baby", "perro": "dog", "gato": "cat", "pez": "fish", "abeja": "bug", "miel": "jar",
              "frasco": "jar", "contenedor": "box", "caja": "box", "paquete": "box-open", "factura": "receipt",
              "recibo": "receipt", "impuestos": "file-invoice-dollar", "contrato": "file-signature", "votar": "check-to-slot"}


def icon_char(name):
    n = str(name or "question").lower().strip().replace(" ", "_")
    n = ICON_ALIAS.get(n, n).replace("_", "-")
    cp = ICONS.get(n) or ICONS.get(ICON_ALIAS.get(n.split("-")[0], "")) or ICONS["question"]
    return chr(int(cp, 16))


def font(size, w="bold"):
    f = skia.Font(tf(w), size)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f


def paint(rgb=CREAM, a=255, stroke=None, blur=0, cap_round=False):
    p = skia.Paint(AntiAlias=True, Color=C(rgb, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        if cap_round:
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def tw(s, size, w="bold"):
    return font(size, w).measureText(str(s))


def text(c, s, x, y, size, rgb=CREAM, a=255, w="bold", align="center", maxw=None, glow=0):
    s = str(s)
    while maxw and size > 14 and tw(s, size, w) > maxw:
        size -= 2
    f = font(size, w)
    wd = f.measureText(s)
    x0 = x - wd / 2 if align == "center" else (x - wd if align == "right" else x)
    if glow:
        c.drawString(s, x0, y + size * 0.36, f, paint(rgb, a * 0.6, blur=glow))
    c.drawString(s, x0, y + size * 0.36, f, paint(rgb, a))
    return wd


def wrap(s, size, maxw, w="semi"):
    out, cur = [], ""
    for word in str(s).split():
        t = (cur + " " + word).strip()
        if cur and tw(t, size, w) > maxw:
            out.append(cur)
            cur = word
        else:
            cur = t
    if cur:
        out.append(cur)
    return out or [""]


def icon(c, name, x, y, size, rgb=CREAM, a=255, glow=0):
    ch = icon_char(name)
    f = skia.Font(tf("icon"), size)
    wd = f.measureText(ch)
    if glow:
        c.drawString(ch, x - wd / 2, y + size * 0.36, f, paint(rgb, a * 0.7, blur=glow))
    c.drawString(ch, x - wd / 2, y + size * 0.36, f, paint(rgb, a))


def rrect(c, x, y, w, h, r, fill=None, a=255, stroke=None, sw=4, sa=255, shadow=0):
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    if shadow:
        c.drawRRect(rr.makeOffset(0, shadow * 0.4), paint(INK, 150 * a / 255, blur=shadow))
    if fill is not None:
        c.drawRRect(rr, paint(fill, a))
    if stroke is not None:
        c.drawRRect(rr, paint(stroke, sa, stroke=sw))


def circle(c, x, y, r, rgb, a=255, stroke=None, blur=0):
    c.drawCircle(x, y, r, paint(rgb, a, stroke=stroke, blur=blur))


# ---------------- animacion ----------------
def cl(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(t):
    t = cl(t)
    return 1 - (1 - t) ** 3


def back(t):
    t = cl(t)
    s = 1.70158
    return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2


def prog(t, t0, d=0.35):
    return cl((t - t0) / d) if d > 0 else float(t >= t0)


def lerp(a, b, k):
    return a + (b - a) * k


EV = []          # (segundo, tipo) de la escena actual
_PREV = [-1.0]


def trig(t, t0, kind):
    if _PREV[0] < t0 <= t:
        EV.append((t0, kind))


# ---------------- piezas comunes ----------------
def bg_wood(c, seed=1, glow=(255, 170, 90)):
    c.clear(C((24, 17, 13)))
    rnd = random.Random(seed)
    x = -40
    while x < W + 40:
        pw = rnd.randint(120, 170)
        sh = rnd.randint(-5, 6)
        c.drawRect(skia.Rect.MakeXYWH(x, -60, pw, H + 120), paint((30 + sh, 22 + sh, 16 + sh)))
        c.drawRect(skia.Rect.MakeXYWH(x, -60, 3, H + 120), paint((14, 10, 8), 200))
        for _ in range(4):
            gx = x + rnd.uniform(10, pw - 10)
            c.drawLine(gx, -60, gx + rnd.uniform(-8, 8), H + 60, paint((40, 29, 21), 60, stroke=2))
        x += pw
    c.drawCircle(W / 2, H * 0.48, 760, paint(glow, 34, blur=220))
    vignette(c)


def vignette(c, k=1.0):
    sh = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 1150, [C(INK, 0), C(INK, 0), C(INK, int(235 * k))], [0, 0.55, 1.0])
    c.drawRect(skia.Rect.MakeXYWH(-300, -300, W + 600, H + 600), skia.Paint(Shader=sh))


def bg_map(c, seed=3, lit=None):
    c.clear(C((19, 17, 16)))
    rnd = random.Random(seed)
    for gx in range(-260, W + 260, 200):
        for gy in range(-260, H + 260, 200):
            c.drawRect(skia.Rect.MakeXYWH(gx + 14, gy + 14, 172, 172), paint((27 + rnd.randint(-3, 3), 24, 22)))
            if rnd.random() < 0.25:
                c.drawRect(skia.Rect.MakeXYWH(gx + 40, gy + 40, rnd.randint(40, 110), rnd.randint(40, 110)), paint((33, 38, 36), 200))
    for gx in range(-260, W + 260, 200):
        c.drawRect(skia.Rect.MakeXYWH(gx - 14, -300, 28, H + 600), paint((44, 39, 35)))
    for gy in range(-260, H + 260, 200):
        c.drawRect(skia.Rect.MakeXYWH(-300, gy - 14, W + 600, 28), paint((44, 39, 35)))
    p = paint((52, 46, 41), stroke=34)
    c.drawLine(-200, H * 0.95, W + 200, H * 0.2, p)
    vignette(c, 0.9)


def bg_night(c, top=(10, 12, 20), bot=(26, 20, 17)):
    sh = skia.GradientShader.MakeLinear([skia.Point(0, -300), skia.Point(0, H + 300)], [C(top), C(bot)])
    c.drawRect(skia.Rect.MakeXYWH(-300, -300, W + 600, H + 600), skia.Paint(Shader=sh))


def pill(c, s, x, y, rgb=ORANGE, a=255, size=40, small=None, scale=1.0):
    if a <= 0:
        return
    s = str(s).upper()
    c.save(); c.translate(x, y); c.scale(scale, scale)
    w = tw(s, size, "xbold") + 60
    hh = size + 34 + (26 if small else 0)
    rrect(c, -w / 2, -hh / 2, w, hh, 16, fill=(22, 17, 14), a=a * 0.92, stroke=rgb, sw=4, sa=a, shadow=14)
    if small:
        text(c, small, 0, -hh / 2 + 24, 22, GRAY, a, "semi")
        text(c, s, 0, 10, size, rgb, a, "xbold")
    else:
        text(c, s, 0, 0, size, rgb, a, "xbold")
    c.restore()


def ring(c, x, y, r, k, rgb=ORANGE, a=255, sw=7):
    """Circulo que se dibuja (resaltar algo)."""
    if k <= 0:
        return
    rect = skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r)
    pa = skia.Path(); pa.addArc(rect, -90, 360 * ease(k))
    c.drawPath(pa, paint(rgb, a * 0.5, stroke=sw + 6, blur=8))
    c.drawPath(pa, paint(rgb, a, stroke=sw, cap_round=True))


def xmark(c, x, y, r, k, rgb=RED):
    if k <= 0:
        return
    p = paint(rgb, 255, stroke=r * 0.22, cap_round=True)
    k1, k2 = ease(k * 2), ease(k * 2 - 1)
    c.drawLine(x - r, y - r, x - r + 2 * r * k1, y - r + 2 * r * k1, p)
    if k2 > 0:
        c.drawLine(x + r, y - r, x + r - 2 * r * k2, y - r + 2 * r * k2, p)


def check(c, x, y, r, k, rgb=GREEN):
    if k <= 0:
        return
    sc = back(k)
    circle(c, x, y, r * sc, rgb)
    icon(c, "check", x, y, r * 1.05 * sc, (255, 255, 255))


def phone(c, cx, cy, pw, ph, tilt, draw_screen, t, clock="2:00"):
    c.save()
    c.translate(cx, cy); c.rotate(tilt); c.scale(1.18, 1.18)
    rrect(c, -pw / 2 - 14, -ph / 2 - 14, pw + 28, ph + 28, 74, fill=(12, 10, 10), shadow=60)
    rrect(c, -pw / 2 - 14, -ph / 2 - 14, pw + 28, ph + 28, 74, stroke=(70, 62, 58), sw=3)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-pw / 2, -ph / 2, pw, ph), 60, 60)
    c.save(); c.clipRRect(rr, True)
    c.drawRect(skia.Rect.MakeXYWH(-pw / 2, -ph / 2, pw, ph), paint((28, 25, 25)))
    sh = skia.GradientShader.MakeLinear([skia.Point(0, -ph / 2), skia.Point(0, ph / 2)], [C((40, 33, 30)), C((22, 20, 20))])
    c.drawRect(skia.Rect.MakeXYWH(-pw / 2, -ph / 2, pw, ph), skia.Paint(Shader=sh))
    text(c, clock, -pw / 2 + 60, -ph / 2 + 36, 24, CREAM, 230, "semi", align="left")
    rrect(c, pw / 2 - 86, -ph / 2 + 26, 42, 20, 6, stroke=CREAM, sw=2, sa=200)
    rrect(c, -70, -ph / 2 + 18, 140, 38, 19, fill=(0, 0, 0))
    draw_screen(c, pw, ph, t)
    c.restore(); c.restore()


def to_world(cx, cy, tilt, x, y):
    a = math.radians(tilt)
    return cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)


def num_parse(s):
    """'$410 mil' -> (prefijo, numero, sufijo, decimales)."""
    m = re.search(r"-?\d[\d,]*(?:\.\d+)?", str(s))
    if not m:
        return None
    raw = m.group(0)
    dec = len(raw.split(".")[1]) if "." in raw else 0
    return str(s)[:m.start()], float(raw.replace(",", "")), str(s)[m.end():], dec


def num_fmt(v, dec, sep=True):
    s = f"{v:,.{dec}f}" if sep else f"{v:.{dec}f}"
    return s


def count_text(s, k, start=0.0):
    p = num_parse(s)
    if not p:
        return str(s)
    pre, v, suf, dec = p
    sep = "," in str(s) or abs(v) >= 10000
    return f"{pre}{num_fmt(lerp(start, v, ease(k)), dec, sep)}{suf}"


# ---------------- plantillas ----------------
T2D = {}
NOCAM: set = set()   # plantillas con una sola toma (sin cortes de camara)


def tpl(name, foci):
    def deco(fn):
        T2D[name] = (fn, foci)
        return fn
    return deco


# --- celular: chat ---
def chat_layout(P, pw):
    msgs = [m if isinstance(m, dict) else {"text": str(m), "side": "in"} for m in (P.get("messages") or [])][:6]
    out, y = [], 0
    for m in msgs:
        lines = wrap(m.get("text", ""), 30, pw * 0.62)
        bw = max(tw(l, 30, "semi") for l in lines) + 48
        bh = 30 + 40 * len(lines) + 18
        out.append((m, lines, bw, bh, y))
        y += bh + 22
    return out, y


@tpl("phone_chat", lambda P: [(540, 960, 1.0), (540, 1140, 1.32), (540, 1000, 1.12)])
def t_phone_chat(c, t, T, P):
    bg_wood(c, 11)
    pw, ph, tilt = 600, 1180, -2.5 + 1.5 * math.sin(t * 0.6)
    lay, total = chat_layout(P, pw)
    n = max(1, len(lay))
    times = [0.25 + i * (T * 0.72 / n) for i in range(n)]

    def screen(c, pw, ph, t):
        hy = -ph / 2 + 80
        c.drawRect(skia.Rect.MakeXYWH(-pw / 2, hy - 10, pw, 120), paint((34, 29, 27)))
        circle(c, -pw / 2 + 70, hy + 48, 32, ORANGE)
        text(c, (P.get("initial") or P.get("contact", "?"))[:1].upper(), -pw / 2 + 70, hy + 48, 30, (40, 25, 15), 255, "xbold")
        text(c, P.get("contact", "Contacto"), -pw / 2 + 118, hy + 34, 30, CREAM, 255, "bold", "left", maxw=pw - 160)
        text(c, P.get("status", "en línea"), -pw / 2 + 118, hy + 66, 22, GRAY, 255, "medium", "left")
        top, bottom = hy + 130, ph / 2 - 120
        shown = [i for i in range(n) if t >= times[i]]
        last = shown[-1] if shown else -1
        cur_h = (lay[last][4] + lay[last][3]) if last >= 0 else 0
        off = max(0, cur_h - (bottom - top))
        for i, (m, lines, bw, bh, y) in enumerate(lay):
            if t < times[i] - 0.45:
                continue
            side = m.get("side", "in")
            alert = m.get("alert") or (P.get("alert") and i == n - 1)
            x0 = -pw / 2 + 28 if side == "in" else pw / 2 - 28 - bw
            yy = top + y - off
            if t < times[i]:   # escribiendo...
                rrect(c, x0, yy, 110, 60, 26, fill=PANEL2)
                for d in range(3):
                    circle(c, x0 + 32 + d * 23, yy + 30 + 5 * math.sin(t * 12 + d), 7, GRAY)
                continue
            k = ease((t - times[i]) / 0.25)
            trig(t, times[i], "pop")
            c.save(); c.translate(x0 + bw / 2, yy + bh / 2); c.scale(0.85 + 0.15 * k, 0.85 + 0.15 * k); c.translate(-(x0 + bw / 2), -(yy + bh / 2))
            fill = (150, 82, 36) if side == "out" else (56, 49, 46)
            if alert:
                fill = (120, 34, 30)
            rrect(c, x0, yy, bw, bh, 26, fill=fill, a=255 * k, stroke=RED if alert else None, sw=5, sa=255 * k)
            for li, l in enumerate(lines):
                text(c, l, x0 + 24, yy + 36 + li * 40, 30, CREAM, 255 * k, "semi", "left")
            text(c, m.get("time", ""), x0 + bw - 16, yy + bh - 16, 18, (210, 190, 170), 200 * k, "medium", "right")
            c.restore()
            if alert:
                ka = prog(t, times[i] + 0.25, 0.3)
                if ka > 0:
                    trig(t, times[i] + 0.25, "impact")
                    icon(c, "triangle-exclamation", x0 + bw + (40 if side == "in" else -bw - 40), yy + bh / 2, 64 * back(ka), (250, 200, 40))
        rrect(c, -pw / 2 + 24, ph / 2 - 100, pw - 130, 64, 32, fill=(44, 39, 37))
        text(c, "Mensaje", -pw / 2 + 56, ph / 2 - 68, 24, GRAY, 200, "medium", "left")
        circle(c, pw / 2 - 60, ph / 2 - 68, 32, ORANGE)
    phone(c, 540, 1000, pw, ph, tilt, screen, t, P.get("clock", "2:00"))


# --- celular: llamada ---
@tpl("phone_call", lambda P: [(540, 960, 1.0), (540, 1180, 1.45), (540, 800, 1.3)])
def t_phone_call(c, t, T, P):
    bg_wood(c, 12, glow=(255, 120, 80))
    pw, ph, tilt = 560, 1100, 2.0 - 1.2 * math.sin(t * 0.7)
    count = max(1, int(P.get("count", 1)))
    status = P.get("status", "Llamando...")

    def screen(c, pw, ph, t):
        cy = -ph / 2 + 300
        for k in range(3):
            ph_ = (t * 0.9 + k / 3) % 1
            circle(c, 0, cy, 90 + 110 * ph_, ORANGE, 120 * (1 - ph_), stroke=4)
        circle(c, 0, cy, 92, RED)
        text(c, (P.get("initial") or P.get("name", "?"))[:1].upper(), 0, cy, 84, (255, 235, 225), 255, "xbold")
        text(c, P.get("name", "Contacto"), 0, cy + 150, 44, CREAM, 255, "bold", maxw=pw - 60)
        text(c, status, 0, cy + 200, 26, GRAY, 255, "medium")
        if count > 1:
            k = ease(t / (T * 0.8))
            n = max(1, min(count, 1 + int(k * count)))
            for j in range(2, n + 1):
                trig(t, (j - 1) / count * T * 0.8, "pop")
            rrect(c, -110, cy + 270, 220, 150, 22, fill=(36, 31, 30), stroke=(90, 80, 74), sw=3)
            text(c, P.get("count_label", "Llamadas"), 0, cy + 300, 24, GRAY, 255, "semi")
            bump = 1 + 0.25 * (1 - prog(t, (n - 1) / count * T * 0.8, 0.18)) if n > 1 else 1
            c.save(); c.translate(0, cy + 370); c.scale(bump, bump)
            text(c, str(n), 0, 0, 72, CREAM, 255, "xbold")
            c.restore()
        if P.get("final"):
            kf = prog(t, T * 0.78, 0.25)
            trig(t, T * 0.78, "impact")
            pill(c, P["final"], 0, cy + 470, RED, 255 * kf, 30, scale=0.8 + 0.2 * back(kf))
        circle(c, 0, ph / 2 - 130, 56, RED)
        c.save(); c.translate(0, ph / 2 - 130); c.rotate(135); icon(c, "phone", 0, 0, 50, (255, 255, 255)); c.restore()
    phone(c, 540, 980, pw, ph, tilt, screen, t, P.get("clock", "2:09"))


# --- celular: pantalla de bloqueo + notificacion ---
@tpl("phone_lock", lambda P: [(540, 960, 1.0), (540, 720, 1.35), (540, 1100, 1.2)])
def t_phone_lock(c, t, T, P):
    bg_wood(c, 13)
    pw, ph = 560, 1100
    tilt = -3 + 2 * ease(t / T)

    def screen(c, pw, ph, t):
        text(c, P.get("date", ""), 0, -ph / 2 + 190, 30, CREAM, 220, "semi")
        text(c, P.get("time", "2:00"), 0, -ph / 2 + 320, 170, CREAM, 255, "bold", glow=18, maxw=pw - 40)
        n = P.get("notification")
        if n:
            k = ease(prog(t, T * 0.3, 0.35))
            trig(t, T * 0.3, "ding")
            y = -ph / 2 + 470 - 60 * (1 - k)
            rrect(c, -pw / 2 + 26, y, pw - 52, 170, 30, fill=(58, 50, 46), a=240 * k, shadow=20)
            circle(c, -pw / 2 + 86, y + 62, 30, ORANGE, 255 * k)
            text(c, str(n.get("app", n.get("title", "?")))[:1].upper(), -pw / 2 + 86, y + 62, 28, (40, 25, 15), 255 * k, "xbold")
            text(c, n.get("title", ""), -pw / 2 + 132, y + 48, 26, CREAM, 255 * k, "bold", "left", maxw=pw - 230)
            text(c, "ahora", pw / 2 - 50, y + 48, 20, GRAY, 255 * k, "medium", "right")
            for li, l in enumerate(wrap(n.get("text", ""), 24, pw - 190)[:3]):
                text(c, l, -pw / 2 + 132, y + 88 + li * 32, 24, (225, 215, 205), 255 * k, "medium", "left")
    phone(c, 540, 1000, pw, ph, tilt, screen, t, "")


# --- celular: app (banco, inversion, tienda) ---
@tpl("phone_app", lambda P: [(540, 960, 1.0), (540, 760, 1.4), (540, 1220, 1.25)])
def t_phone_app(c, t, T, P):
    bg_wood(c, 14, glow=(255, 190, 110))
    pw, ph, tilt = 580, 1140, 2.5 - 1.5 * math.sin(t * 0.5)
    up = str(P.get("trend", "up")).lower() != "down"
    tc = GREEN if up else RED

    def screen(c, pw, ph, t):
        y0 = -ph / 2 + 110
        icon(c, P.get("icon", "building-columns"), -pw / 2 + 64, y0 + 10, 36, ORANGE)
        text(c, P.get("title", "Mi cuenta"), -pw / 2 + 104, y0 + 10, 32, CREAM, 255, "bold", "left", maxw=pw - 150)
        text(c, P.get("label", "Saldo"), 0, y0 + 120, 28, GRAY, 255, "semi")
        k = prog(t, 0.2, T * 0.55)
        start = num_parse(P.get("from", "0"))
        text(c, count_text(P.get("value", "$0"), k, start[1] if start else 0.0), 0, y0 + 210, 92, CREAM, 255, "xbold", maxw=pw - 50)
        if P.get("delta"):
            kd = prog(t, 0.2 + T * 0.55, 0.3)
            trig(t, 0.2 + T * 0.55, "ding")
            pill(c, ("▲ " if up else "▼ ") + str(P["delta"]), 0, y0 + 310, tc, 255 * kd, 30)
        # mini grafica
        vals = P.get("values") or ([1, 1.3, 1.2, 1.8, 2.4, 3.2] if up else [3.2, 2.9, 3.1, 2.2, 1.6, 1.1])
        gx, gy, gw, gh = -pw / 2 + 40, y0 + 380, pw - 80, 220
        lo, hi = min(vals), max(vals)
        pts = [(gx + gw * i / (len(vals) - 1), gy + gh - gh * (v - lo) / ((hi - lo) or 1)) for i, v in enumerate(vals)]
        kk = ease(prog(t, 0.2, T * 0.6))
        pa = skia.Path(); pa.moveTo(*pts[0])
        segs = (len(pts) - 1) * kk
        for i in range(1, len(pts)):
            if i <= segs:
                pa.lineTo(*pts[i])
            else:
                f = segs - (i - 1)
                if f > 0:
                    pa.lineTo(lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f))
                break
        c.drawPath(pa, paint(tc, 120, stroke=14, blur=10))
        c.drawPath(pa, paint(tc, 255, stroke=7, cap_round=True))
        for j, row in enumerate((P.get("rows") or [])[:3]):
            ry = gy + gh + 50 + j * 74
            kr = ease(prog(t, 0.4 + j * 0.25, 0.3))
            rrect(c, -pw / 2 + 30, ry, pw - 60, 60, 16, fill=(44, 38, 36), a=255 * kr)
            text(c, row[0], -pw / 2 + 54, ry + 30, 24, CREAM, 255 * kr, "semi", "left", maxw=pw * 0.5)
            text(c, row[1] if len(row) > 1 else "", pw / 2 - 54, ry + 30, 26, ORANGE, 255 * kr, "bold", "right")
    phone(c, 540, 1000, pw, ph, tilt, screen, t, P.get("clock", "9:41"))


# --- mapa con ruta ---
@tpl("map_route", lambda P: [(540, 960, 1.0), (330, 1250, 1.45), (760, 640, 1.45)])
def t_map_route(c, t, T, P):
    bg_map(c, 21)
    a, b = (330, 1300), (760, 600)
    path = [a, (330, 1100), (530, 1100), (530, 900), (760, 900), b]
    L = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    tot = sum(L)
    k = ease(prog(t, 0.3, T * 0.65))

    def at(d):
        for i, l in enumerate(L):
            if d <= l:
                return lerp(path[i][0], path[i + 1][0], d / l), lerp(path[i][1], path[i + 1][1], d / l), i
            d -= l
        return b[0], b[1], len(L) - 1
    d = 0.0
    while d < tot * k:
        x, y, _ = at(d)
        circle(c, x, y, 7, ORANGE, 240)
        d += 26
    pin(c, *a, P.get("from_icon", "house"), ORANGE, 1.0)
    if P.get("from"):
        pill(c, P["from"], a[0], a[1] + 70, ORANGE, 255, 26)
    kb = prog(t, 0.3 + T * 0.65, 0.3)
    trig(t, 0.3 + T * 0.65, "pop")
    pin(c, *b, P.get("to_icon", "location-dot"), RED, back(kb))
    if P.get("to") and kb > 0:
        pill(c, P["to"], b[0], b[1] + 70, RED, 255 * kb, 26)
    x, y, i = at(tot * k)
    ang = math.degrees(math.atan2(path[i + 1][1] - path[i][1], path[i + 1][0] - path[i][0])) if i < len(path) - 1 else 0
    car_top(c, x, y, ang, 0.7)
    if P.get("minutes"):
        km = prog(t, T * 0.35, 0.3)
        pill(c, P["minutes"], 760, 1180, ORANGE, 255 * km, 44, small=P.get("minutes_small", "en carro"), scale=0.9 + 0.1 * back(km))


def pin(c, x, y, ic, rgb, s):
    if s <= 0:
        return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawCircle(0, 6, 40, paint(INK, 160, blur=12))
    pa = skia.Path(); pa.moveTo(0, 0); pa.cubicTo(-30, -40, -56, -62, -56, -100); pa.arcTo(skia.Rect.MakeXYWH(-56, -156, 112, 112), 180, 180, False)
    pa.cubicTo(56, -62, 30, -40, 0, 0); pa.close()
    c.drawPath(pa, paint(rgb, 255))
    circle(c, 0, -100, 38, (30, 24, 22))
    icon(c, ic, 0, -100, 40, rgb)
    c.restore()


def car_top(c, x, y, ang, s=1.0, rgb=(80, 96, 128), lights=True):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    if lights:
        pa = skia.Path(); pa.moveTo(70, -30); pa.lineTo(420, -150); pa.lineTo(420, 150); pa.lineTo(70, 30); pa.close()
        sh = skia.GradientShader.MakeLinear([skia.Point(70, 0), skia.Point(420, 0)], [C((255, 230, 180), 170), C((255, 230, 180), 0)])
        c.drawPath(pa, skia.Paint(AntiAlias=True, Shader=sh, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
    rrect(c, -80, -42, 160, 84, 26, fill=INK, a=150, shadow=16)
    rrect(c, -80, -42, 160, 84, 26, fill=rgb)
    rrect(c, -22, -34, 52, 68, 12, fill=(40, 48, 66))
    rrect(c, -66, -32, 30, 64, 10, fill=(40, 48, 66))
    circle(c, 74, -26, 9, (255, 240, 200)); circle(c, 74, 26, 9, (255, 240, 200))
    circle(c, -78, -28, 7, RED); circle(c, -78, 28, 7, RED)
    c.restore()


# --- mapa con pin ---
@tpl("map_pin", lambda P: [(540, 960, 1.0), (540, 900, 1.5)])
def t_map_pin(c, t, T, P):
    bg_map(c, 22)
    k = prog(t, 0.15, 0.4)
    trig(t, 0.4, "pop")
    y = 980 - 260 * (1 - ease(k))
    pin(c, 540, y, P.get("icon", "house"), col(P.get("color"), ORANGE), 1.6 * back(k) if k < 1 else 1.6)
    if P.get("label"):
        pill(c, P["label"], 540, 1080, CREAM, 255 * prog(t, 0.5, 0.3), 42)
    if P.get("crossed"):
        kx = prog(t, T * 0.55, 0.35)
        trig(t, T * 0.55, "impact")
        xmark(c, 540, 820, 120, kx)
        if P.get("note"):
            pill(c, P["note"], 540, 1170, RED, 255 * prog(t, T * 0.65, 0.3), 32)


# --- calle de noche vista desde arriba, coche con faros ---
@tpl("street_car", lambda P: [(540, 960, 1.0), (540, 1000, 1.35)])
def t_street_car(c, t, T, P):
    c.clear(C((20, 17, 15)))
    c.drawRect(skia.Rect.MakeXYWH(-300, 880, W + 600, 300), paint((40, 36, 34)))
    for x in range(-300, W + 300, 120):
        c.drawRect(skia.Rect.MakeXYWH(x, 1026, 60, 8, ), paint((210, 200, 180), 150))
    for side, yy in ((0, 700), (1, 1200)):
        c.drawRect(skia.Rect.MakeXYWH(-300, yy if side else yy + 120, W + 600, 60), paint((54, 48, 44)))
        for hx in range(-200, W + 200, 330):
            hy = yy - 160 if not side else yy + 80
            rrect(c, hx, hy, 260, 200, 10, fill=(38, 33, 30), shadow=12)
            for wx in range(3):
                circle(c, hx + 60 + wx * 70, hy + 100, 16, (255, 200, 120), 160 if (hx + wx) % 3 else 40)
    for lx in (160, 600, 980):
        circle(c, lx, 860, 150, (255, 190, 110), 50, blur=60)
        circle(c, lx, 860, 12, (255, 230, 180))
    rtl = str(P.get("direction", "right")) == "left"
    k = prog(t, 0, T)
    x = lerp(-180, 1260, k) if not rtl else lerp(1260, -180, k)
    if P.get("person"):
        px, py = 760, 1250
        if P.get("person") == "leaves":
            py += 0
        person_top(c, px, py, t, P.get("person_color", RED))
        if P.get("person_label"):
            pill(c, P["person_label"], px, py + 120, CREAM, 255 * prog(t, T * 0.4, 0.3), 30)
    car_top(c, x, 1080, 180 if rtl else 0, 1.0, col(P.get("car_color"), (80, 96, 128)))
    vignette(c, 0.9)


def person_top(c, x, y, t, shirt=RED):
    circle(c, x, y + 8, 60, INK, 140, blur=14)
    rrect(c, x - 56, y - 30, 112, 64, 32, fill=shirt)
    circle(c, x, y, 34, (60, 38, 28))
    circle(c, x - 4, y - 6, 26, (90, 58, 40))
    circle(c, x, y + 40 * 0, 4, (0, 0, 0), 0)


# --- casa de noche ---
@tpl("house_night", lambda P: [(540, 960, 1.0), (540, 760, 1.5), (760, 1260, 1.4)])
def t_house_night(c, t, T, P):
    bg_night(c)
    rnd = random.Random(5)
    for _ in range(40):
        circle(c, rnd.uniform(0, W), rnd.uniform(0, 500), rnd.uniform(1, 2.5), CREAM, rnd.randint(60, 160))
    hx, hy, hw, hh = 170, 520, 740, 860
    pa = skia.Path(); pa.moveTo(hx - 40, hy); pa.lineTo(hx + hw / 2, hy - 200); pa.lineTo(hx + hw + 40, hy); pa.close()
    c.drawPath(pa, paint((50, 38, 32)))
    c.drawRect(skia.Rect.MakeXYWH(hx, hy, hw, hh), paint((92, 70, 56)))
    for row in range(0, hh, 28):
        off = 0 if (row // 28) % 2 else 40
        for bx in range(-40 + off, hw, 80):
            c.drawRect(skia.Rect.MakeXYWH(hx + bx + 2, hy + row + 2, 76, 24), paint((104 + (bx * 7 + row) % 14, 80, 64)))
    off_t = T * 0.6 if P.get("lights_off") else 1e9
    trig(t, off_t, "impact")
    hl = P.get("highlight", "window")
    wins = [(hx + 90, hy + 110), (hx + 310, hy + 110), (hx + 530, hy + 110), (hx + 90, hy + 470), (hx + 530, hy + 470)]
    lit = P.get("lit", [1])
    for j, (wx, wy) in enumerate(wins):
        on = (j in lit or "all" in lit) and t < off_t
        rrect(c, wx, wy, 120, 170, 6, fill=(255, 205, 120) if on else (34, 32, 40))
        if on:
            circle(c, wx + 60, wy + 85, 150, (255, 190, 100), 70, blur=60)
        c.drawLine(wx + 60, wy, wx + 60, wy + 170, paint((60, 44, 36), 255, stroke=6))
        c.drawLine(wx, wy + 85, wx + 120, wy + 85, paint((60, 44, 36), 255, stroke=6))
    rrect(c, hx + 315, hy + 560, 110, 300, 8, fill=(70, 44, 30))
    circle(c, hx + 405, hy + 720, 7, (230, 180, 90))
    for fx in range(0, W, 34):
        c.drawLine(fx, 1250, fx, 1400, paint((15, 14, 16), 255, stroke=8))
    c.drawRect(skia.Rect.MakeXYWH(0, 1255, W, 12), paint((15, 14, 16)))
    c.drawRect(skia.Rect.MakeXYWH(0, 1395, W, H), paint((28, 26, 26)))
    if P.get("car", True):
        car_rear_small(c, 830, 1430)
    if hl in ("window", "door", "car"):
        cx, cy, r = {"window": (wins[1][0] + 60, wins[1][1] + 85, 150), "door": (hx + 370, hy + 710, 190),
                     "car": (830, 1440, 150)}[hl]
        ring(c, cx, cy, r, prog(t, T * 0.3, 0.45))
    vignette(c, 0.8)


def car_rear_small(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -150, -70, 300, 110, 30, fill=(118, 122, 130), shadow=20)
    rrect(c, -110, -120, 220, 70, 24, fill=(96, 100, 110))
    rrect(c, -92, -110, 184, 52, 14, fill=(40, 44, 52))
    rrect(c, -140, -40, 50, 22, 8, fill=RED); rrect(c, 90, -40, 50, 22, 8, fill=RED)
    rrect(c, -46, -10, 92, 34, 6, fill=CREAM)
    rrect(c, -150, 34, 60, 30, 8, fill=INK); rrect(c, 90, 34, 60, 30, 8, fill=INK)
    c.restore()


# --- trasera de coche (detalle) ---
@tpl("car_rear", lambda P: [(540, 960, 1.0), (540, 780, 1.6)])
def t_car_rear(c, t, T, P):
    bg_night(c, (14, 14, 20), (30, 26, 24))
    c.drawRect(skia.Rect.MakeXYWH(-300, 1350, W + 600, H), paint((32, 30, 30)))
    s = 2.6 + 0.12 * ease(t / T)
    car_rear_small(c, 540, 1150, s)
    if P.get("plate"):
        text(c, P["plate"], 540, 1150 + 7 * s, 30, INK, 255, "xbold")
    if P.get("sticker"):
        rrect(c, 540 - 100, 1150 - 118 * s + 6, 200, 70, 35, fill=CREAM)
        text(c, P["sticker"], 540, 1150 - 118 * s + 41, 22, (30, 60, 120), 255, "xbold", maxw=180)
        ring(c, 540, 1150 - 118 * s + 41, 130, prog(t, T * 0.35, 0.45))
    for x in (540 - 115 * s, 540 + 115 * s):
        circle(c, x, 1150 - 29 * s, 80, RED, 90, blur=40)


# --- numero grande ---
@tpl("big_number", lambda P: [(540, 960, 1.0), (540, 930, 1.08)])
def t_big_number(c, t, T, P):
    bg_wood(c, 15, glow=col(P.get("color"), ORANGE))
    rgb = col(P.get("color"), ORANGE)
    if P.get("icon"):
        ki = prog(t, 0.05, 0.35)
        icon(c, P["icon"], 540, 640, 150 * back(ki), rgb, glow=20)
    k = prog(t, 0.15, min(1.6, T * 0.6))
    start = num_parse(P.get("from", "0"))
    v = str(P.get("value", "0"))
    year = re.fullmatch(r"\s*(1[0-9]{3}|20[0-9]{2})\s*", v)
    s = v if year else count_text(v, k, start[1] if start else 0.0)
    trig(t, 0.15 + min(1.6, T * 0.6), "ding")
    pop = 1 + 0.08 * (1 - prog(t, 0.15 + min(1.6, T * 0.6), 0.25)) * (k >= 1)
    c.save(); c.translate(540, 900); c.scale(pop, pop)
    text(c, s, 0, 0, 210, rgb, 255, "black", glow=30, maxw=820)
    c.restore()
    if P.get("label"):
        kl = prog(t, 0.4, 0.3)
        for li, l in enumerate(wrap(P["label"], 52, 900, "bold")[:2]):
            text(c, l, 540, 1090 + li * 64, 52, CREAM, 255 * kl, "bold")
    if P.get("sub"):
        pill(c, P["sub"], 540, 1290, rgb, 255 * prog(t, 0.7, 0.3), 32)


# --- A / B ---
@tpl("choice_ab", lambda P: [(540, 960, 1.0), (540, 760, 1.35)])
def t_choice_ab(c, t, T, P):
    bg_map(c, 23)
    opts = [str(o) for o in (P.get("options") or ["A", "B"])][:3]
    corr = [str(x) for x in (P.get("correct") or [])]
    n = len(opts)
    for i, o in enumerate(opts):
        x = 540 + (i - (n - 1) / 2) * 300
        k = prog(t, 0.1 + i * 0.25, 0.35)
        trig(t, 0.1 + i * 0.25, "pop")
        r = 110 * back(k)
        if r <= 0:
            continue
        circle(c, x, 760, r, (24, 20, 18))
        circle(c, x, 760, r, ORANGE, stroke=10)
        text(c, o, x, 760, 120 if len(o) <= 2 else 46, ORANGE, 255, "xbold", maxw=r * 1.7)
        if o in corr:
            kc = prog(t, T * 0.5 + i * 0.2, 0.3)
            trig(t, T * 0.5 + i * 0.2, "ding")
            check(c, x + 82, 680, 40, kc)
    if P.get("title"):
        pill(c, P["title"], 540, 1120, CREAM, 255 * prog(t, 0.4, 0.3), 64, small=P.get("small"))


# --- barras ---
@tpl("bars", lambda P: [(540, 960, 1.0), (540, 1000, 1.2)])
def t_bars(c, t, T, P):
    bg_wood(c, 16)
    vals = [float(v) for v in (P.get("values") or [1, 2])][:4]
    labels = P.get("labels") or [""] * len(vals)
    texts = P.get("texts") or [num_fmt(v, 0 if v == int(v) else 2) for v in vals]
    cols = [col(x) for x in (P.get("colors") or ["gray", "orange", "red", "green"])]
    n = len(vals)
    mx = max(vals) or 1
    bw = 560 / n
    for i, v in enumerate(vals):
        x = 540 + (i - (n - 1) / 2) * (bw + 60)
        k = ease(prog(t, 0.2 + i * 0.35, min(1.2, T * 0.45)))
        h = 760 * (v / mx) * k
        rrect(c, x - bw / 2, 1400 - h, bw, h, 18, fill=cols[i % len(cols)], shadow=24)
        if k > 0.05:
            text(c, count_text(texts[i], k) if num_parse(texts[i]) else texts[i], x, 1400 - h - 60, 64, CREAM, 255 * k, "black", maxw=bw + 50)
        text(c, labels[i] if i < len(labels) else "", x, 1470, 40, CREAM, 255, "bold", maxw=bw + 50)
        trig(t, 0.2 + i * 0.35, "pop")
    c.drawRect(skia.Rect.MakeXYWH(150, 1400, 780, 6), paint(CREAM, 160))


# --- grafica de linea ---
@tpl("line_chart", lambda P: [(540, 960, 1.0), (760, 800, 1.35)])
def t_line_chart(c, t, T, P):
    bg_wood(c, 17)
    vals = [float(v) for v in (P.get("values") or [1, 2, 1.5, 3, 4])][:12]
    up = vals[-1] >= vals[0]
    rgb = col(P.get("color"), GREEN if up else RED)
    gx, gy, gw, gh = 140, 600, 800, 760
    for j in range(5):
        c.drawLine(gx, gy + gh * j / 4, gx + gw, gy + gh * j / 4, paint(CREAM, 30, stroke=2))
    lo, hi = min(vals), max(vals)
    pts = [(gx + gw * i / max(1, len(vals) - 1), gy + gh - gh * (v - lo) / ((hi - lo) or 1)) for i, v in enumerate(vals)]
    k = ease(prog(t, 0.2, T * 0.7))
    segs = (len(pts) - 1) * k
    pa = skia.Path(); pa.moveTo(*pts[0])
    last = pts[0]
    for i in range(1, len(pts)):
        f = cl(segs - (i - 1))
        if f <= 0:
            break
        last = (lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f))
        pa.lineTo(*last)
    fillp = skia.Path(pa); fillp.lineTo(last[0], gy + gh); fillp.lineTo(pts[0][0], gy + gh); fillp.close()
    sh = skia.GradientShader.MakeLinear([skia.Point(0, gy), skia.Point(0, gy + gh)], [C(rgb, 90), C(rgb, 0)])
    c.drawPath(fillp, skia.Paint(AntiAlias=True, Shader=sh))
    c.drawPath(pa, paint(rgb, 140, stroke=22, blur=14))
    c.drawPath(pa, paint(rgb, 255, stroke=10, cap_round=True))
    circle(c, *last, 18, CREAM)
    labels = P.get("labels") or []
    if labels:
        text(c, labels[0], gx, gy + gh + 60, 36, GRAY, 255, "bold", "left")
        text(c, labels[-1], gx + gw, gy + gh + 60, 36, GRAY, 255, "bold", "right")
    if P.get("end_label"):
        ke = prog(t, 0.2 + T * 0.7, 0.3)
        trig(t, 0.2 + T * 0.7, "ding")
        pill(c, P["end_label"], min(800, last[0]), last[1] - 90, rgb, 255 * ke, 40, scale=0.9 + 0.1 * back(ke))


# --- icono grande (concepto) ---
@tpl("icon_card", lambda P: [(540, 960, 1.0), (540, 860, 1.3)])
def t_icon_card(c, t, T, P):
    bg_wood(c, 18, glow=col(P.get("color"), ORANGE))
    icons = (P.get("icons") or [P.get("icon", "lightbulb")])[:3]
    rgb = col(P.get("color"), ORANGE)
    n = len(icons)
    for i, ic in enumerate(icons):
        k = prog(t, 0.1 + i * 0.35, 0.4)
        trig(t, 0.1 + i * 0.35, "pop")
        x = 540 + (i - (n - 1) / 2) * 320
        r = (190 if n == 1 else 130) * back(k)
        if r <= 0:
            continue
        y = 860 + 10 * math.sin(t * 2 + i)
        circle(c, x, y, r + 30, rgb, 60, blur=40)
        circle(c, x, y, r, (30, 24, 21))
        circle(c, x, y, r, rgb, stroke=8)
        icon(c, ic, x, y, r * 0.95, rgb, glow=10)
    if P.get("label"):
        pill(c, P["label"], 540, 1180, rgb, 255 * prog(t, 0.45, 0.3), 46)
    if P.get("crossed"):
        trig(t, T * 0.55, "impact")
        xmark(c, 540, 860, 160, prog(t, T * 0.55, 0.35))


# --- versus con tarjetas ---
@tpl("versus2d", lambda P: [(540, 960, 1.0), (540, 940, 1.12)])
def t_versus2d(c, t, T, P):
    bg_wood(c, 19)
    win = P.get("winner")
    for i, side in enumerate(("left", "right")):
        d = P.get(side) or {}
        x = 290 + i * 500
        k = prog(t, 0.1 + i * 0.3, 0.4)
        trig(t, 0.1 + i * 0.3, "whoosh_soft")
        dx = (-1 if i == 0 else 1) * 200 * (1 - ease(k))
        rgb = col(d.get("color"), ORANGE if i == 0 else BLUE)
        hl = win == side and t > T * 0.6
        rrect(c, x - 210 + dx, 560, 420, 760, 36, fill=(34, 28, 25), a=255 * k, stroke=rgb, sw=8 if hl else 4, sa=255 * k, shadow=30)
        if hl:
            trig(t, T * 0.6, "ding")
            rrect(c, x - 210, 560, 420, 760, 36, stroke=rgb, sw=24, sa=90)
        icon(c, d.get("icon", "user"), x + dx, 760, 150, rgb, 255 * k, glow=12)
        for li, l in enumerate(wrap(d.get("label", ""), 40, 360, "bold")[:2]):
            text(c, l, x + dx, 950 + li * 50, 40, CREAM, 255 * k, "bold")
        if d.get("value"):
            kv = prog(t, 0.6 + i * 0.3, 0.8)
            text(c, count_text(d["value"], kv), x + dx, 1150, 72, rgb, 255 * k, "black", maxw=360)
    kv = prog(t, 0.5, 0.3)
    circle(c, 540, 940, 70 * back(kv), RED)
    if kv > 0:
        text(c, "VS", 540, 940, 52 * back(kv), (255, 240, 230), 255, "black")


# --- perfil de persona ---
@tpl("person_card", lambda P: [(540, 960, 1.0), (540, 900, 1.35)])
def t_person_card(c, t, T, P):
    bg_wood(c, 20, glow=(240, 90, 70))
    k = prog(t, 0.1, 0.4)
    rrect(c, 230, 520, 620, 860, 50, fill=(30, 25, 23), stroke=(200, 70, 60), sw=5, shadow=40)
    circle(c, 540, 760, 130 * back(k), (70, 62, 58))
    if P.get("icon"):
        icon(c, P["icon"], 540, 760, 120 * back(k), CREAM)
    else:
        text(c, "?", 540, 760, 140 * back(k), CREAM, 255, "black")
    text(c, P.get("name", "?"), 540, 960, 64, CREAM, 255 * k, "xbold", maxw=560)
    text(c, P.get("status", "en línea"), 540, 1020, 28, GRAY, 255 * k, "medium")
    if P.get("tag"):
        kt = prog(t, 0.6, 0.3)
        trig(t, 0.6, "pop")
        pill(c, P["tag"], 540, 1130, ORANGE, 255 * kt, 40, scale=0.8 + 0.2 * back(kt))
    if P.get("correction"):
        kc = prog(t, T * 0.6, 0.3)
        trig(t, T * 0.6, "impact")
        if kc > 0:
            c.drawLine(380, 1130, 380 + 280 * ease(kc), 1130, paint(RED, 255, stroke=8, cap_round=True))
            pill(c, P["correction"], 540, 1250, RED, 255 * kc, 36)


# --- calendario ---
@tpl("calendar", lambda P: [(540, 960, 1.0), (540, 980, 1.3)])
def t_calendar(c, t, T, P):
    bg_wood(c, 24)
    k = prog(t, 0.05, 0.4)
    c.save(); c.translate(540, 960); c.rotate(-4 + 4 * ease(t / T)); c.scale(0.9 + 0.1 * back(k), 0.9 + 0.1 * back(k))
    rrect(c, -300, -360, 600, 720, 40, fill=CREAM, shadow=40)
    rrect(c, -300, -360, 600, 180, 40, fill=RED)
    c.drawRect(skia.Rect.MakeXYWH(-300, -230, 600, 50), paint(RED))
    text(c, str(P.get("month", "")).upper(), 0, -270, 64, (255, 240, 230), 255, "black", maxw=540)
    text(c, str(P.get("day", "")), 0, 40, 260, INK, 255, "black", maxw=540)
    text(c, P.get("weekday", ""), 0, 250, 44, (110, 90, 80), 255, "bold")
    for x in (-180, 180):
        circle(c, x, -360, 22, (60, 50, 46))
    c.restore()
    if P.get("label"):
        pill(c, P["label"], 540, 1420, ORANGE, 255 * prog(t, 0.5, 0.3), 40)


# --- recibo / ticket ---
@tpl("receipt", lambda P: [(540, 960, 1.0), (540, 1220, 1.4)])
def t_receipt(c, t, T, P):
    bg_wood(c, 25)
    rows = (P.get("rows") or [["Producto", "$0"]])[:6]
    k = ease(prog(t, 0.05, 0.5))
    y0 = 1600 - 1080 * k
    rrect(c, 250, y0, 580, 1000, 10, fill=(240, 234, 222), shadow=40)
    text(c, P.get("title", "TICKET"), 540, y0 + 80, 44, INK, 255, "black", maxw=520)
    c.drawLine(290, y0 + 130, 790, y0 + 130, paint(DIM, 255, stroke=3))
    for j, r in enumerate(rows):
        kr = prog(t, 0.5 + j * 0.3, 0.2)
        trig(t, 0.5 + j * 0.3, "pop")
        yy = y0 + 190 + j * 80
        text(c, r[0], 290, yy, 32, (60, 50, 46), 255 * kr, "semi", "left", maxw=320)
        text(c, r[1] if len(r) > 1 else "", 790, yy, 34, INK, 255 * kr, "bold", "right")
    if P.get("total"):
        yy = y0 + 190 + len(rows) * 80 + 30
        kt = prog(t, 0.5 + len(rows) * 0.3, 0.3)
        c.drawLine(290, yy - 40, 790, yy - 40, paint(DIM, 255 * kt, stroke=3))
        text(c, P.get("total_label", "TOTAL"), 290, yy + 10, 40, INK, 255 * kt, "black", "left")
        text(c, P["total"], 790, yy + 10, 48, RED, 255 * kt, "black", "right")
        ring(c, 690, yy + 10, 120, prog(t, 0.5 + len(rows) * 0.3 + 0.3, 0.4), RED)


# --- pilas de monedas ---
@tpl("coin_stacks", lambda P: [(540, 960, 1.0), (700, 1000, 1.3)])
def t_coin_stacks(c, t, T, P):
    bg_wood(c, 26, glow=(255, 200, 90))
    vals = [float(v) for v in (P.get("values") or [1, 2, 4, 8])][:5]
    labels = P.get("labels") or [""] * len(vals)
    n = len(vals)
    mx = max(vals) or 1
    for i, v in enumerate(vals):
        x = 540 + (i - (n - 1) / 2) * 190
        k = ease(prog(t, 0.15 + i * 0.3, 0.6))
        coins = max(1, int(22 * v / mx * k))
        for j in range(coins):
            y = 1420 - j * 30
            c.drawOval(skia.Rect.MakeXYWH(x - 70, y - 10, 140, 44), paint((150, 100, 20)))
            c.drawOval(skia.Rect.MakeXYWH(x - 70, y - 22, 140, 44), paint((245, 190, 60)))
            c.drawOval(skia.Rect.MakeXYWH(x - 50, y - 15, 100, 30), paint((220, 160, 40), 255, stroke=3))
        trig(t, 0.15 + i * 0.3, "pop")
        text(c, labels[i] if i < len(labels) else "", x, 1500, 34, CREAM, 255, "bold", maxw=180)
    if P.get("label"):
        pill(c, P["label"], 540, 560, ORANGE, 255 * prog(t, 0.5, 0.3), 44)


# --- linea de tiempo ---
@tpl("timeline2d", lambda P: [(540, 960, 1.0)])
def t_timeline2d(c, t, T, P):
    bg_map(c, 27)
    labels = [str(x) for x in (P.get("labels") or ["1990", "2026"])][:5]
    notes = P.get("notes") or [""] * len(labels)
    n = len(labels)
    k = ease(prog(t, 0.1, T * 0.6))
    c.drawLine(140, 960, 140 + 800 * k, 960, paint(ORANGE, 255, stroke=10, cap_round=True))
    for i, l in enumerate(labels):
        x = 140 + 800 * i / max(1, n - 1)
        ki = prog(t, 0.1 + T * 0.6 * i / max(1, n - 1), 0.3)
        trig(t, 0.1 + T * 0.6 * i / max(1, n - 1), "pop")
        circle(c, x, 960, 26 * back(ki), CREAM)
        text(c, l, x, 870 if i % 2 == 0 else 1050, 56, CREAM, 255 * ki, "black", maxw=300)
        if i < len(notes) and notes[i]:
            text(c, notes[i], x, 800 if i % 2 == 0 else 1120, 28, GRAY, 255 * ki, "semi", maxw=320)


# --- periodico ---
@tpl("newspaper", lambda P: [(540, 960, 1.0), (540, 820, 1.35)])
def t_newspaper(c, t, T, P):
    bg_wood(c, 28)
    k = prog(t, 0.05, 0.5)
    c.save(); c.translate(540, 980); c.rotate(-8 * (1 - ease(k)) + 2); c.scale(0.6 + 0.4 * back(k), 0.6 + 0.4 * back(k))
    trig(t, 0.3, "whoosh")
    rrect(c, -380, -560, 760, 1120, 8, fill=(232, 224, 206), shadow=50)
    text(c, str(P.get("paper", "EL DIARIO")).upper(), 0, -480, 64, INK, 255, "black", maxw=700)
    c.drawLine(-340, -430, 340, -430, paint(INK, 255, stroke=4)); c.drawLine(-340, -418, 340, -418, paint(INK, 255, stroke=2))
    text(c, P.get("date", ""), -340, -390, 24, (90, 80, 70), 255, "semi", "left")
    for li, l in enumerate(wrap(str(P.get("headline", "")).upper(), 70, 680, "black")[:3]):
        text(c, l, 0, -300 + li * 82, 70, INK, 255, "black", maxw=700)
    rrect(c, -340, -40, 680, 300, 6, fill=(180, 170, 150))
    icon(c, P.get("icon", "newspaper") if P.get("icon") else "image", 0, 110, 130, (120, 110, 95))
    for j in range(6):
        c.drawLine(-340, 300 + j * 36, 340 - (120 if j == 5 else 0), 300 + j * 36, paint((150, 140, 125), 255, stroke=10))
    c.restore()
    if P.get("stamp"):
        ks = prog(t, T * 0.55, 0.25)
        trig(t, T * 0.55, "impact")
        if ks > 0:
            c.save(); c.translate(540, 1000); c.rotate(-12); sc = 1.6 - 0.6 * ease(ks); c.scale(sc, sc)
            w = tw(str(P["stamp"]).upper(), 110, "black") + 80
            rrect(c, -w / 2, -90, w, 180, 14, stroke=RED, sw=12, sa=255 * ks)
            text(c, str(P["stamp"]).upper(), 0, 0, 110, RED, 255 * ks, "black")
            c.restore()


# --- cita de una persona ---
@tpl("quote_card", lambda P: [(540, 960, 1.0), (540, 760, 1.3)])
def t_quote_card(c, t, T, P):
    bg_wood(c, 29)
    k = prog(t, 0.05, 0.4)
    circle(c, 540, 1240, 130 * back(k), (70, 62, 58))
    icon(c, P.get("icon", "user"), 540, 1240, 120 * back(k), CREAM)
    text(c, P.get("name", ""), 540, 1430, 52, CREAM, 255 * k, "xbold", maxw=900)
    if P.get("role"):
        text(c, P["role"], 540, 1490, 30, GRAY, 255 * k, "semi", maxw=900)
    q = str(P.get("quote", ""))
    lines = wrap("“" + q + "”", 50, 780, "bold")[:5]
    kb = prog(t, 0.35, 0.35)
    trig(t, 0.35, "pop")
    bh = 90 + 66 * len(lines)
    y0 = 1060 - bh
    c.save(); c.translate(540, 1060); c.scale(0.8 + 0.2 * back(kb), 0.8 + 0.2 * back(kb)); c.translate(-540, -1060)
    rrect(c, 110, y0, 860, bh, 40, fill=(245, 236, 222), a=255 * kb, shadow=30)
    pa = skia.Path(); pa.moveTo(500, 1058); pa.lineTo(540, 1110); pa.lineTo(580, 1058); pa.close()
    c.drawPath(pa, paint((245, 236, 222), 255 * kb))
    # se escribe palabra por palabra
    shown = int(len(q.split()) * ease(prog(t, 0.5, T * 0.55))) + 1
    acc = 0
    for li, l in enumerate(lines):
        ws = l.split()
        vis = " ".join(ws[:max(0, shown - acc)])
        acc += len(ws)
        if vis:
            text(c, vis, 160, y0 + 70 + li * 66, 50, INK, 255 * kb, "bold", "left")
    c.restore()


# --- pregunta final (comentarios) ---
@tpl("question_card", lambda P: [(540, 960, 1.0), (540, 900, 1.08)])
def t_question_card(c, t, T, P):
    bg_wood(c, 31, glow=(255, 120, 60))
    q = str(P.get("question", "¿Tú qué opinas?"))
    k = prog(t, 0.0, 0.4)
    trig(t, 0.05, "ding")
    # signo de pregunta gigante que late
    beat = 1 + 0.05 * math.sin(t * 6)
    c.save(); c.translate(540, 560); c.scale(back(k) * beat, back(k) * beat)
    circle(c, 0, 0, 170, ORANGE, 70, blur=60)
    circle(c, 0, 0, 140, (30, 24, 21)); circle(c, 0, 0, 140, ORANGE, stroke=10)
    text(c, "?", 0, 0, 200, ORANGE, 255, "black", glow=20)
    c.restore()
    # la pregunta en una tarjeta
    lines = wrap(q, 64, 840, "xbold")[:4]
    kh = prog(t, 0.25, 0.35)
    bh = 80 + 80 * len(lines)
    rrect(c, 90, 790, 900, bh, 40, fill=(28, 22, 19), a=240 * kh, stroke=ORANGE, sw=5, sa=255 * kh, shadow=40)
    shown = int(len(q.split()) * ease(prog(t, 0.3, min(1.6, T * 0.45)))) + 1
    acc = 0
    for li, l in enumerate(lines):
        ws = l.split(); vis = " ".join(ws[:max(0, shown - acc)]); acc += len(ws)
        if vis:
            text(c, vis, 540 - tw(l, 64, "xbold") / 2, 790 + 80 + li * 80, 64, CREAM, 255 * kh, "xbold", "left")
    # comentarios que van llegando
    y0 = 810 + bh + 50
    for j in range(3):
        tj = 0.8 + j * max(0.4, T * 0.18)
        kj = prog(t, tj, 0.3)
        trig(t, tj, "pop")
        if kj <= 0:
            continue
        x = 160 + (j % 2) * 160
        yy = y0 + j * 120 + 30 * (1 - ease(kj))
        circle(c, x, yy + 40, 34, [ORANGE, BLUE, GREEN][j], 255 * kj)
        icon(c, "user", x, yy + 40, 30, (30, 24, 21), 255 * kj)
        rrect(c, x + 56, yy, [520, 420, 600][j] - (j % 2) * 160, 80, 30, fill=PANEL2, a=230 * kj)
        for d in range(3):
            circle(c, x + 100 + d * 26, yy + 40 + 5 * math.sin(t * 10 + d), 8, GRAY, 255 * kj)
    # boton comentar que late + flecha
    kb = prog(t, 0.6, 0.35)
    pill(c, "COMENTA TU RESPUESTA", 540, 1700 - 18 * abs(math.sin(t * 4)), ORANGE, 255 * kb, 40, scale=0.9 + 0.1 * back(kb))


# --- ilustracion generada (low poly) ---
JOB_DIR = [Path(".")]
_IMG = {}


def load_img(rel):
    if not rel:
        return None
    if rel not in _IMG:
        f = JOB_DIR[0] / rel
        _IMG[rel] = skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(str(f))) if f.exists() else None
    return _IMG[rel]


@tpl("illustration", lambda P: [(540, 960, 1.0), (540, 900, 1.25)])
def t_illustration(c, t, T, P):
    rgb = col(P.get("color"), ORANGE)
    bg_wood(c, 30, glow=rgb)
    img = load_img(P.get("image"))
    if img is None:
        return T2D["icon_card"][0](c, t, T, {"icons": [P.get("icon", "lightbulb")], "label": P.get("label"), "color": P.get("color")})
    mo = str(P.get("motion", "float")).lower()
    fit = min(860.0 / img.width(), 720.0 / img.height())
    iw, ih = img.width() * fit, img.height() * fit
    x, y, rot, sc = 540.0, 900.0, 0.0, 1.0
    if mo == "drive":
        k = prog(t, 0.0, min(1.0, T * 0.4))
        x = lerp(-600, 540, ease(k)) + 18 * math.sin(t * 9) * (k < 1)
        out = prog(t, T - 0.5, 0.5)
        x += 1500 * out ** 2
        for j in range(5):   # lineas de velocidad
            a = 200 * (1 - k) + 60
            yy = y - 120 + j * 70
            c.drawLine(x - iw / 2 - 40 - j * 30, yy, x - iw / 2 - 260 - j * 30, yy, paint(CREAM, a, stroke=6, cap_round=True))
        trig(t, 0.05, "whoosh")
    elif mo == "drop":
        k = prog(t, 0.0, 0.45)
        y = lerp(-500, 900, k ** 2) if k < 1 else 900 - 40 * math.exp(-(t - 0.45) * 8) * abs(math.sin((t - 0.45) * 14))
        trig(t, 0.45, "impact")
    elif mo == "spin":
        rot = 6 * math.sin(t * 1.8)
        sc = 0.6 + 0.4 * back(prog(t, 0, 0.45))
    elif mo == "zoom":
        sc = 0.85 + 0.25 * ease(t / T)
    else:   # float
        sc = 0.6 + 0.4 * back(prog(t, 0, 0.45))
        y += 18 * math.sin(t * 2.2)
        rot = 2 * math.sin(t * 1.3)
    trig(t, 0.1, "pop")
    sh_k = cl(1 - (900 - y) / 900) if mo == "drop" else 1
    c.drawOval(skia.Rect.MakeXYWH(x - iw * 0.38 * sc, 900 + ih * 0.42 * sc, iw * 0.76 * sc, 60 * sc), paint(INK, 170 * sh_k, blur=22))
    circle(c, x, y, 380 * sc, rgb, 55, blur=120)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.drawImageRect(img, skia.Rect.MakeXYWH(-iw / 2, -ih / 2, iw, ih), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    c.restore()
    _ambient(c, t, str(P.get("fx") or "dust"))
    if P.get("label"):
        pill(c, P["label"], 540, 1420, rgb, 255 * prog(t, 0.45, 0.3), 46)


def _ambient(c, t, kind):
    """particulas de ambiente sobre la ilustracion (deterministas): dust | sparks | snow | rain | smoke | none."""
    rnd = random.Random(77)
    if kind == "rain":
        for i in range(140):
            x0, y0, sp = rnd.uniform(0, W + 300), rnd.uniform(0, H), rnd.uniform(0.8, 1.3)
            y = (y0 + t * 1500 * sp) % (H + 100) - 50
            c.drawLine(x0 - y * 0.08, y, x0 - y * 0.08 - 10, y + 44, paint((200, 215, 235), 100, stroke=2))
        return
    if kind == "smoke":
        for i in range(7):
            x0, y0, sp, r = rnd.uniform(-100, W), rnd.uniform(H * 0.35, H), rnd.uniform(0.3, 1.0), rnd.uniform(160, 300)
            circle(c, (x0 + t * 25 * sp) % (W + 300) - 150, y0 - t * 30 * sp, r, (190, 185, 180), 40, blur=80)
        return
    n = {"sparks": 45, "snow": 90, "dust": 40}.get(kind, 0)
    for i in range(n):
        x0, y0, sp, ph = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0.3, 1.0), rnd.uniform(0, 6.3)
        if kind == "snow":
            x, y, cc, a, r = (x0 + 30 * math.sin(t * sp + ph)) % W, (y0 + t * 90 * sp) % H, (240, 245, 255), 200, 3.5
        elif kind == "sparks":
            x, y, cc, a, r = (x0 + 25 * math.sin(t * 2 * sp + ph)) % W, (y0 - t * 140 * sp) % H, (255, 170, 60), 230, 3
        else:
            x, y, cc, a, r = (x0 + t * 12 * sp) % W, (y0 - t * 10 * sp + 10 * math.sin(t * sp + ph)) % H, (255, 232, 196), 70 + 50 * math.sin(t * 2 + ph), 2.5
        circle(c, x, y, r * 2.4, cc, a * 0.3, blur=6)
        circle(c, x, y, r, cc, a)


# ---------------- camara: tomas con cortes ----------------
def shot_plan(T, foci, seed, first):
    if T:   # UNA toma quieta por escena: el acercamiento de 6 % que se reiniciaba cada 2 s mareaba (queja de Matheus, 23/12). No reintroducir.
        return [(0.0, T, (W / 2, H / 2, 1.0))]
    secs = T
    n = 1 if secs < 2.2 else 2 if secs < 4.6 else 3 if secs < 7 else 4
    h = int(hashlib.md5(seed.encode()).hexdigest(), 16)
    b = [0.0] + [T * (k / n + ((h >> k) % 11 - 5) / 100 / n) for k in range(1, n)] + [T]
    shots = []
    for k in range(n):
        f = foci[(k + (1 if first else 0)) % len(foci)] if k or first else foci[0]
        shots.append((b[k], b[k + 1], f))
    return shots


def cam_apply(c, t, shots):
    s0, s1, (fx, fy, z) = next((s for s in shots if s[0] <= t < s[1]), shots[-1])
    z = min(z, 1.15)   # acercamientos fuertes cortaban textos y los subian a la zona de los subtitulos
    k = (t - s0) / max(0.01, s1 - s0)
    zz = z   # sin zoom: el movimiento va en los objetos, no en la pantalla
    hw, hh = W / (2 * zz), H / (2 * zz)
    fx, fy = cl(fx, hw, W - hw), cl(fy, hh, H - hh)
    c.translate(W / 2, H / 2); c.scale(zz, zz); c.translate(-fx, -fy)


def still(name, P, t, T, path, shot=0):
    """Cuadro suelto para revisar plantillas."""
    fn, foci = T2D[name]
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    EV.clear(); _PREV[0] = -1.0
    with surf as c:
        c.clear(C((20, 16, 14)))
        c.save()
        f = foci(P)[shot % len(foci(P))]
        cam_apply(c, 0, [(0, T, f)])
        fn(c, t, T, P)
        c.restore()
    surf.makeImageSnapshot().save(str(path), skia.kPNG)


CAPS = [None, None]


def render_scene(job, i, out, P_override=None):
    sc = job["scenes"][i]
    fps = int(job.get("fps", 24))
    T = max(0.5, float(sc.get("duration", 3.0)))
    n = int(round(T * fps))
    if job.get("orientation") == "landscape" and "start" in sc:   # sin deriva acumulada contra el audio
        st = float(sc["start"])
        n = max(1, int(round((st + T) * fps)) - int(round(st * fps)))
    name = sc.get("template", "icon_card")
    fn, foci = T2D.get(name, T2D["icon_card"])
    P = P_override or sc.get("params", {}) or {}
    shots = [(0.0, T, (W / 2, H / 2, 1.0))] if name in NOCAM else shot_plan(T, foci(P), f"{job.get('id')}:{i}", i == 0)
    EV.clear(); _PREV[0] = -1.0
    out = Path(out)
    enc = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps),
                            "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "veryfast",
                            str(out / f"s{i:02d}_f0000.mp4")], stdin=subprocess.PIPE)
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    for f in range(n):
        t = f / fps
        with surf as c:
            c.clear(C((20, 16, 14)))
            c.save()
            cam_apply(c, t, shots)
            try:
                fn(c, t + 0.18, T, P)
            except Exception as e:  # una escena rota no tumba el video
                print(f"[2d] escena {i} {name}: {e}", flush=True)
                c.restore(); c.save()
                T2D["icon_card"][0](c, t, T, {"icon": "lightbulb"})
            c.restore()
            if CAPS[0] is not None:   # video largo: subtitulos abajo dentro del cuadro
                CAPS[1](c, float(sc.get("start", 0)) + t, CAPS[0])
            if job.get("watermark"):   # marca de agua chiquita (contenido propio)
                text(c, job["watermark"], W - 34, 52 if W > H else 96, 24 if W > H else 28, (240, 236, 230), 120, "bold", align="right")
        _PREV[0] = t + 0.18
        enc.stdin.write(surf.makeImageSnapshot().tobytes())
    enc.stdin.close(); enc.wait()
    cuts = [int(s0 * fps) for s0, _, _ in shots[1:]]
    evs = sorted({(int(s * fps), k) for s, k in EV})
    (out / f"s{i:02d}_events.json").write_text(json.dumps({"scene": i, "cuts": cuts, "events": [list(e) for e in evs][:12]}))


def main():
    job = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    JOB_DIR[0] = Path(sys.argv[1]).resolve().parent
    if any(str(sc.get("template", "")).startswith("S_") for sc in job["scenes"]):   # monitos animados
        sys.path.insert(0, str(HERE))
        sys.modules.setdefault("render2d", sys.modules[__name__])
        import stickman
        stickman.register()
    if job.get("orientation") != "landscape" and any(str(sc.get("template", "")).startswith("V_") for sc in job["scenes"]):
        sys.path.insert(0, str(HERE))   # plantillas animadas verticales de los Shorts con voz
        sys.modules.setdefault("render2d", sys.modules[__name__])
        import vertical
        vertical.register()
    if job.get("orientation") == "landscape":
        sys.path.insert(0, str(HERE))
        sys.modules.setdefault("render2d", sys.modules[__name__])   # landscape usa este mismo modulo
        import landscape
        landscape.register()
        if job.get("words"):
            CAPS[0], CAPS[1] = landscape.make_chunks(job["words"]), landscape.captions
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    idx = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(len(job["scenes"]))
    for i in idx:
        if job["scenes"][i].get("template") == "V_3d":   # la hace engine3d/render3d.py en Blender
            continue
        render_scene(job, i, out)
        print(f"[2d] escena {i} {job['scenes'][i].get('template')} ok", flush=True)


if __name__ == "__main__":
    main()
