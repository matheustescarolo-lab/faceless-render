"""V_lab: LABORATORIO de animaciones fisicas a partir de una receta JSON (la escribe Gemini segun el tema; no hay codigo libre).

La receta dice QUE piezas hay y COMO estan conectadas; el motor calcula el movimiento, asi que la fisica sale bien por
construccion: engranes que engranan (w2 = -w1*N1/N2, dientes en los huecos), bandas (v = w*r en las dos poleas), biela-manivela
exacta, poleas que conservan el largo de la cuerda, prensa hidraulica que conserva volumen, palanca por torque, caida con
gravedad, orbitas de Kepler, gas que siempre queda dentro de su caja, flujo por tuberias...
Lo que no tiene pieza propia se arma con formas y EXPRESIONES (aritmetica segura: nada de codigo).

audit(spec, T) corre la receta completa y devuelve (errores, avisos, tabla de movimiento medido). El motor encuadra solo y
acomoda las etiquetas para que no se encimen.
Coordenadas del mundo: x a la derecha, y hacia ABAJO, en px; angulos en grados, positivos en sentido horario.
"""
import ast
import json
import math
import random
import re

import skia

import render2d as R
from render2d import C, CREAM, GRAY, ORANGE, RED, cl, icon, lerp, paint, prog, text, tw
from mech import _bg as bg_plan, gear_path, MAX_STEP, FPS

W, H = 1080, 1920
TOP, BOT, SIDE = 500, 1470, 80
PAL = {"steel": (178, 184, 192), "dark": (62, 66, 76), "brass": (214, 164, 92), "copper": (206, 122, 78), "water": (70, 150, 225),
       "ice": (178, 222, 246), "fire": (255, 130, 40), "wood": (150, 104, 66), "stone": (124, 118, 112), "blood": (206, 48, 54),
       "bluish": (92, 120, 205), "air": (190, 214, 236), "yellow": (250, 214, 90), "pink": (238, 140, 160), "black": (26, 26, 30),
       "green": (90, 200, 120), "purple": (170, 110, 230), "sand": (232, 196, 126), "earth": (110, 84, 62), "teal": (64, 200, 186)}


class Bad(Exception):
    pass


def rgb(c, d=(178, 184, 192)):
    n = str(c or "").lower()
    return PAL.get(n) or R.NAMED.get(n) or d


# ============================================================ expresiones seguras
def _smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _pow(a, b):
    if abs(b) > 12 or abs(a) > 1e6:
        raise Bad("potencia demasiado grande")
    return a ** b


def _rnd(i, s=0):
    return random.Random(int(i) * 7919 + int(s) * 104729 + 17).random()


FN = {"sin": math.sin, "cos": math.cos, "tan": math.tan, "sind": lambda a: math.sin(math.radians(a)),
      "cosd": lambda a: math.cos(math.radians(a)), "asin": lambda x: math.asin(max(-1, min(1, x))),
      "acos": lambda x: math.acos(max(-1, min(1, x))), "atan2": math.atan2, "sqrt": lambda x: math.sqrt(max(0.0, x)),
      "abs": abs, "min": min, "max": max, "floor": math.floor, "ceil": math.ceil, "round": round,
      "exp": lambda x: math.exp(max(-60, min(60, x))), "log": lambda x: math.log(max(1e-9, x)), "log2": lambda x: math.log2(max(1e-9, x)),
      "hypot": math.hypot, "clamp": lambda x, a=0.0, b=1.0: min(b, max(a, x)), "lerp": lambda a, b, k: a + (b - a) * k,
      "smooth": _smooth, "ramp": lambda x, a, b: _smooth((x - a) / (b - a)) if b != a else float(x >= a),
      "step": lambda x, a: 1.0 if x >= a else 0.0, "frac": lambda x: x - math.floor(x),
      "tri": lambda x: 1 - abs(2 * (x - math.floor(x)) - 1), "pulse": lambda x, d=0.5: 1.0 if x - math.floor(x) < d else 0.0,
      "rnd": _rnd, "pow": _pow, "degrees": math.degrees, "radians": math.radians}
OPS = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Pow, ast.USub, ast.UAdd, ast.Not, ast.And, ast.Or, ast.Lt, ast.LtE, ast.Gt,
       ast.GtE, ast.Eq, ast.NotEq, ast.Load)
_CACHE: dict = {}


class _Fix(ast.NodeTransformer):
    def visit_Attribute(self, n):
        if not isinstance(n.value, ast.Name):
            raise Bad("solo se permite pieza.dato")
        return ast.copy_location(ast.Name(id=f"{n.value.id}__{n.attr}", ctx=ast.Load()), n)

    def visit_BinOp(self, n):
        self.generic_visit(n)
        if isinstance(n.op, ast.Pow):
            return ast.copy_location(ast.Call(func=ast.Name(id="pow", ctx=ast.Load()), args=[n.left, n.right], keywords=[]), n)
        return n


def comp(src):
    s = str(src).strip()
    if s in _CACHE:
        return _CACHE[s]
    if len(s) > 400:
        raise Bad(f"expresion demasiado larga: {s[:40]}...")
    try:
        tree = _Fix().visit(ast.parse(s, mode="eval"))
    except SyntaxError:
        raise Bad(f"expresion mal escrita: {s[:80]}")
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            if not isinstance(n.func, ast.Name) or n.func.id not in FN or n.keywords:
                raise Bad(f"funcion no permitida en: {s[:80]}")
        elif isinstance(n, ast.Constant):
            if not isinstance(n.value, (int, float)):
                raise Bad(f"solo numeros en: {s[:80]}")
        elif not isinstance(n, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare, ast.IfExp, ast.Name) + OPS):
            raise Bad(f"no permitido en expresion: {s[:80]}")
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} - set(FN)
    _CACHE[s] = (compile(ast.fix_missing_locations(tree), "<receta>", "eval"), names, s)
    return _CACHE[s]


def ev(src, env, what=""):
    if isinstance(src, bool):
        return float(src)
    if isinstance(src, (int, float)):
        return float(src)
    code, names, s = comp(src)
    for n in names:
        if n not in env:
            own = sorted(k.split("__")[1] for k in env if k.startswith(n.split("__")[0] + "__")) if "__" in n else []
            if own:
                raise Bad(f"{what}: {n.split('__')[0]} no tiene '{n.split('__')[1]}' en «{s[:70]}»; sus datos son: {', '.join(own[:14])}")
            raise Bad(f"{what}: '{n.replace('__', '.')}' no existe (o se usa antes de definirse) en «{s[:70]}»")
    try:
        v = float(eval(code, {"__builtins__": {}}, {**FN, **env}))
    except Bad:
        raise
    except Exception as e:
        raise Bad(f"{what}: «{s[:70]}» falla: {str(e)[:60]}")
    if v != v or abs(v) > 1e7:
        raise Bad(f"{what}: «{s[:70]}» da un valor imposible")
    return v


# ============================================================ piezas
TYPES = ("gear", "wheel", "rack", "piston", "link", "joint", "rope", "spring", "lever", "hoist", "hydraulic", "pendulum", "fall", "orbit",
         "tank", "pipe", "flow", "gas", "curve", "grid", "walk", "shape", "arrow", "ground", "gauge", "label")
SOLID = ("gear", "wheel")


LINKS = {"mesh": (("gear", "rack"), "si es un disco que engrana, usa type 'gear'"), "belt": (("wheel",), "usa type 'wheel' o engranes con 'mesh'"),
         "shaft": (("gear", "wheel", "piston"), "para pegar una forma a una pieza que gira usa 'parent'")}


COMMON = set("type id color alpha show must_move ghost frame x y at _x0".split())
FIELDS = {k: set(v.split()) for k, v in {   # lo que el motor de verdad usa: un campo ignorado seria algo que Gemini cree que se ve y no se ve
    "gear": "teeth m mesh dir shaft spin angle phase label", "wheel": "r belt cross roll shaft spin angle phase style letters label", "rack": "mesh dir len",
    "piston": "bore dir phase r rod shaft spin angle chamber chamber_alpha cylinder", "link": "a b w rigid", "joint": "a b la lb side w", "rope": "a b w", "spring": "a b w",
    "lever": "angle h left right loads load_color", "hoist": "drop pull size strands icon load_color", "hydraulic": "gap level push w1 w2 icon load_color", "pendulum": "L amp period r phase",
    "fall": "at_t bounce drag floor g r vx vy icon trail", "orbit": "a center e period phase r rot trail icon style", "tank": "w h level walls shape round", "pipe": "path w closed",
    "flow": "path gap size speed shape color2 split closed icon", "gas": "box n size speed", "curve": "x y fill_to draw n w fill_alpha closed", "grid": "rows cols gap size shape count on on_color shake icon",
    "walk": "r n draw exit seed step w", "shape": "kind w h r pts icon text size rot scale opacity edge line round glow parent turn repeat a0 a1", "arrow": "from to vec w", "ground": "",
    "gauge": "value w label", "label": "of text"}.items()}


class Lab:
    """una receta compilada para una toma de T segundos."""

    def __init__(self, spec, T):
        if not isinstance(spec, dict):
            raise Bad("la receta no es un objeto JSON")
        self.T = max(0.8, float(T))
        self.vars = spec.get("vars") or {}
        if isinstance(self.vars, list):   # [["n","expr"]] o [{"n":"expr"}]
            self.vars = {k: v for it in self.vars for k, v in (it.items() if isinstance(it, dict) else [it[:2]])}
        self.parts, self.ids = [], {}
        raw = spec.get("parts") or []
        if not isinstance(raw, list) or not raw:
            raise Bad("la receta no tiene 'parts'")
        if len(raw) > 60:
            raise Bad("demasiadas piezas (max 60)")
        for i, p in enumerate(raw):
            if not isinstance(p, dict) or p.get("type") not in TYPES:
                raise Bad(f"pieza {i}: tipo invalido {p.get('type') if isinstance(p, dict) else p}; usa {', '.join(TYPES)}")
            p = dict(p)
            pid = str(p.get("id") or f"_{i}").replace("-", "_").replace(" ", "_")
            if pid in self.ids:
                raise Bad(f"id repetido: {pid}")
            p["id"] = pid
            sh = p.get("shape") if p["type"] in ("grid", "flow") and p.get("shape") not in ("rect", "circle", "dot", "arrow", None) else None
            for ic in [p.get("icon"), sh] + [q.get("icon") for q in (p.get("loads") or []) if isinstance(q, dict)]:
                if ic and str(ic).lower() not in R.ICONS and str(ic).lower().replace(" ", "_") not in R.ICON_ALIAS:
                    raise Bad(f"{pid}: el icono '{ic}' no existe")
            if p["type"] == "shape" and p.get("kind") in ("circle", "ring", "arc") and p.get("r") is None and p.get("w") is not None:
                p["r"] = f"({p['w']})/2"   # pidio el circulo por su ancho
                p.pop("w"); p.pop("h", None)
            for k, (ok, alt) in LINKS.items():   # una conexion que el motor no calcula seria un movimiento falso
                if p.get(k) and p["type"] not in ok:
                    raise Bad(f"{pid}: '{k}' no existe en una pieza '{p['type']}' (solo en {', '.join(ok)}); {alt}")
            if p.get("mesh") and p.get("belt"):
                raise Bad(f"{pid}: 'mesh' y 'belt' a la vez; deja una sola conexion")
            odd = [k for k in p if k not in COMMON and k not in FIELDS[p["type"]]]
            if odd:
                raise Bad(f"{pid} ({p['type']}): el motor no usa {', '.join(odd)}; campos validos: {', '.join(sorted(FIELDS[p['type']]))}")
            self.ids[pid] = p
            self.parts.append(p)
        self.checks = [str(x) for x in (spec.get("checks") or [])][:12]
        # integrales (giro por 'spin', avance de 'flow'...): se acumulan una vez, a 60 pasos por segundo
        self.dt = 1 / 60
        self.n = int((self.T + 0.6) / self.dt) + 2
        self.acc: dict = {}
        self.sim: dict = {}
        self._prepare()

    # ---- helpers de lectura
    def num(self, p, k, env, d=None):
        v = p.get(k, d)
        if v is None:
            raise Bad(f"{p['id']} ({p['type']}): falta '{k}'")
        return ev(v, env, p["id"])

    def pt(self, v, env, who):
        """[x, y] | 'id' | {'on': id, 'r': px, 'deg': grados} (gira con la pieza) | {'on': id, 'dx':, 'dy':} (sin girar)."""
        if isinstance(v, str):
            v = {"on": v}
        if isinstance(v, dict):
            o = str(v.get("on", "")).replace("-", "_").replace(" ", "_")
            if f"{o}__x" not in env:
                raise Bad(f"{who}: se apoya en '{o}', que no existe o esta mas abajo en la lista")
            x, y = env[f"{o}__x"], env[f"{o}__y"]
            if "r" in v:
                a = math.radians(env.get(f"{o}__a", 0.0) + ev(v.get("deg", 0), env, who))
                r = ev(v["r"], env, who)
                return x + r * math.cos(a), y + r * math.sin(a)
            return x + ev(v.get("dx", 0), env, who), y + ev(v.get("dy", 0), env, who)
        if isinstance(v, (list, tuple)) and len(v) >= 2:
            return ev(v[0], env, who), ev(v[1], env, who)
        raise Bad(f"{who}: punto invalido {str(v)[:50]}")

    def integ(self, key, t):
        a = self.acc.get(key)
        if not a:
            return 0.0
        u = max(0.0, t) / self.dt
        i = min(len(a) - 2, int(u)) if len(a) > 1 else 0
        return a[i] + (a[min(i + 1, len(a) - 1)] - a[i]) * min(1.0, u - i)

    def _prepare(self):
        rates = [(p, "spin", 360.0) for p in self.parts if p.get("spin") is not None and p["type"] in ("gear", "wheel", "piston")]
        rates += [(p, "speed", 1.0) for p in self.parts if p["type"] in ("flow",)]
        rates += [(p, "speed", 1.0) for p in self.parts if p["type"] == "gas"]
        for p in self.parts:
            if p["type"] == "fall":
                self._sim_fall(p)
        for p, k, _ in rates:
            self.acc[p["id"]] = [0.0]
        if rates:
            for j in range(self.n):
                t = j * self.dt
                env, _ = self.state(t, only_env=True)
                for p, k, mul in rates:
                    v = ev(p.get(k, 120 if p["type"] == "flow" else 1), env, p["id"]) * mul
                    self.acc[p["id"]].append(self.acc[p["id"]][-1] + v * self.dt)

    def _sim_fall(self, p):
        env = {"T": self.T, "t": 0.0, "k": 0.0, "pi": math.pi}
        for k, v in self.vars.items():
            env[k] = ev(v, env, f"vars.{k}")
        x, y = self.num(p, "x", env, 500), self.num(p, "y", env, 200)
        vx, vy = self.num(p, "vx", env, 0), self.num(p, "vy", env, 0)
        g, b = self.num(p, "g", env, 1400), min(0.95, max(0.0, self.num(p, "bounce", env, 0.5)))
        drag, r = self.num(p, "drag", env, 0), self.num(p, "r", env, 36)
        fl = ev(p["floor"], env, p["id"]) if p.get("floor") is not None else None
        at = self.num(p, "at_t", env, 0.0)
        out, a, sub = [], 0.0, 4
        for j in range(self.n):
            out.append((x, y, a, vx, vy))
            if j * self.dt < at:
                continue
            for _ in range(sub):
                h = self.dt / sub
                vy += (g - drag * vy) * h
                vx -= drag * vx * h
                x += vx * h; y += vy * h
                if fl is not None and y > fl - r:
                    y = fl - r
                    vy = -vy * b if abs(vy) > 60 else 0.0
                    vx *= 0.995
                    a += math.degrees(vx * h / r)
        self.sim[p["id"]] = out

    # ---- estado en el instante t
    def state(self, t, only_env=False):
        env = {"t": t, "T": self.T, "k": min(1.0, max(0.0, t / self.T)), "pi": math.pi}
        for k, v in self.vars.items():
            if not str(k).isidentifier() or k in FN:
                raise Bad(f"vars: nombre invalido {k}")
            env[k] = ev(v, env, f"vars.{k}")
        out = []
        for p in self.parts:
            o = getattr(self, "e_" + p["type"])(p, env, t)
            for k, v in o.items():
                if isinstance(v, (int, float)) and not k.startswith("_"):
                    env[f"{p['id']}__{k}"] = float(v)
            if "alpha" in p:
                o["_al"] = min(1.0, max(0.0, ev(p["alpha"], env, p["id"])))
            else:
                o["_al"] = 1.0
            sh = p.get("show")
            if isinstance(sh, (list, tuple)) and len(sh) == 2:
                a, b = ev(sh[0], env, p["id"]) * self.T, ev(sh[1], env, p["id"]) * self.T
                o["_al"] *= _smooth((t - a) / 0.25 + (1 if a <= 0.01 else 0)) * (1 - _smooth((t - b) / 0.25) if b < self.T * 0.99 else 1)
            out.append((p, o))
        return env, out

    def ref(self, p, k, env):
        o = str(p[k]).replace("-", "_").replace(" ", "_")
        if o not in self.ids:
            raise Bad(f"{p['id']}: '{k}' apunta a '{o}', que no existe")
        if f"{o}__x" not in env:
            raise Bad(f"{p['id']}: '{o}' tiene que ir ANTES en la lista")
        return o

    def _angle(self, p, env, t):
        if p.get("spin") is not None:
            return self.integ(p["id"], t) + (ev(p["phase"], env, p["id"]) if p.get("phase") is not None else 0.0)
        if p.get("angle") is not None:
            return ev(p["angle"], env, p["id"])
        return 0.0

    def _at(self, p, env, d=(500, 500)):
        if p.get("at") is not None:
            return self.pt(p["at"], env, p["id"])
        if p.get("x") is not None or p.get("y") is not None:
            return self.num(p, "x", env, d[0]), self.num(p, "y", env, d[1])
        return float(d[0]), float(d[1])

    def e_gear(self, p, env, t):
        n = int(round(self.num(p, "teeth", env, 20)))
        if not 6 <= n <= 90:
            raise Bad(f"{p['id']}: teeth entre 6 y 90")
        if p.get("mesh"):
            g = self.ref(p, "mesh", env)
            if self.ids[g]["type"] != "gear":
                raise Bad(f"{p['id']}: mesh solo con otro gear")
            m = env[f"{g}__m"]
            n1, a1 = env[f"{g}__n"], env[f"{g}__a"]
            phi = ev(p.get("dir", 0), env, p["id"])
            r = m * n / 2
            d = env[f"{g}__r"] + r
            x, y = env[f"{g}__x"] + d * math.cos(math.radians(phi)), env[f"{g}__y"] + d * math.sin(math.radians(phi))
            a = phi + 180 - 180.0 / n + (n1 / n) * (phi - a1)
            return {"x": x, "y": y, "a": a, "r": r, "m": m, "n": n}
        m = self.num(p, "m", env, 14)
        if p.get("shaft"):
            g = self.ref(p, "shaft", env)
            x, y, a = env[f"{g}__x"], env[f"{g}__y"], env.get(f"{g}__a", 0.0)
        else:
            (x, y), a = self._at(p, env), self._angle(p, env, t)
        return {"x": x, "y": y, "a": a, "r": m * n / 2, "m": m, "n": n}

    def e_wheel(self, p, env, t):
        r = self.num(p, "r", env, 90)
        if r <= 0:
            raise Bad(f"{p['id']}: r debe ser positivo")
        if p.get("shaft"):
            g = self.ref(p, "shaft", env)
            return {"x": env[f"{g}__x"], "y": env[f"{g}__y"], "a": env.get(f"{g}__a", 0.0), "r": r}
        x, y = self._at(p, env)
        o = {"x": x, "y": y, "r": r}
        if p.get("belt"):
            g = self.ref(p, "belt", env)
            r1 = env[f"{g}__r"]
            if math.hypot(x - env[f"{g}__x"], y - env[f"{g}__y"]) < r1 + r + 10:
                raise Bad(f"{p['id']}: la polea esta encima de '{g}'; separalas mas de {r1 + r + 10:.0f} px")
            o["a"] = env.get(f"{g}__a", 0.0) * r1 / r * (-1 if p.get("cross") else 1)
        elif p.get("roll"):   # rueda sin resbalar: el giro sale de lo que avanza
            if "_x0" not in p:
                p["_x0"] = x
            o["a"] = math.degrees((x - p["_x0"]) / r)
        else:
            o["a"] = self._angle(p, env, t)
        return o

    def e_rack(self, p, env, t):
        g = self.ref(p, "mesh", env)
        if self.ids[g]["type"] != "gear":
            raise Bad(f"{p['id']}: rack engrana con un gear")
        side = -1 if ev(p.get("dir", 90), env, p["id"]) < 0 else 1
        r, a, m = env[f"{g}__r"], env[f"{g}__a"], env[f"{g}__m"]
        s = -side * r * math.radians(a - 90 * side)
        s0 = -side * r * math.radians(-90 * side)
        return {"x": env[f"{g}__x"] + s - s0, "y": env[f"{g}__y"] + side * r, "s": s, "gx": env[f"{g}__x"], "m": m, "side": side,
                "len": self.num(p, "len", env, 600)}

    def e_piston(self, p, env, t):
        r = self.num(p, "r", env, 80)
        bore = self.num(p, "bore", env, 200)
        ph = bore * 0.5
        L = max(self.num(p, "rod", env, r * 3), 2 * r + ph / 2 + 60)   # la falda nunca toca el ciguenal
        if p.get("shaft"):
            g = self.ref(p, "shaft", env)
            x, y, a = env[f"{g}__x"], env[f"{g}__y"], env.get(f"{g}__a", 0.0)
        else:
            (x, y), a = self._at(p, env), self._angle(p, env, t)
        d = ev(p.get("dir", -90), env, p["id"])
        th = math.radians(a - d + (ev(p["phase"], env, p["id"]) if p.get("phase") is not None and p.get("shaft") else 0))
        s = r * math.cos(th) + math.sqrt(L * L - (r * math.sin(th)) ** 2)
        ux, uy = math.cos(math.radians(d)), math.sin(math.radians(d))
        ca = th + math.radians(d)
        return {"x": x + ux * s, "y": y + uy * s, "a": a, "s": s, "k": (r + L - s) / (2 * r), "cx": x, "cy": y, "r": r, "L": L, "d": d,
                "jx": x + r * math.cos(ca), "jy": y + r * math.sin(ca), "bore": bore, "ph": ph,
                "hx": x + ux * (r + L + ph / 2 + 24), "hy": y + uy * (r + L + ph / 2 + 24)}

    def e_link(self, p, env, t):
        (x0, y0), (x1, y1) = self.pt(p.get("a"), env, p["id"]), self.pt(p.get("b"), env, p["id"])
        return {"x": (x0 + x1) / 2, "y": (y0 + y1) / 2, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "len": math.hypot(x1 - x0, y1 - y0),
                "a": math.degrees(math.atan2(y1 - y0, x1 - x0))}

    e_rope = e_spring = e_link

    def e_joint(self, p, env, t):
        """articulacion: a distancia la de 'a' y lb de 'b' (cuatro barras, patas, brazos)."""
        (x0, y0), (x1, y1) = self.pt(p.get("a"), env, p["id"]), self.pt(p.get("b"), env, p["id"])
        la, lb = self.num(p, "la", env), self.num(p, "lb", env)
        d = math.hypot(x1 - x0, y1 - y0)
        if d > la + lb - 1 or d < abs(la - lb) + 1:
            raise Bad(f"{p['id']}: las barras no alcanzan (distancia {d:.0f}, barras {la:.0f} y {lb:.0f}); alargalas o acerca los apoyos")
        k = (la * la - lb * lb + d * d) / (2 * d)
        hh = math.sqrt(max(0.0, la * la - k * k)) * (-1 if ev(p.get("side", 1), env, p["id"]) < 0 else 1)
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        return {"x": x0 + ux * k - uy * hh, "y": y0 + uy * k + ux * hh, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "a": 0.0}

    def e_lever(self, p, env, t):
        x, y = self._at(p, env)
        L1, L2 = self.num(p, "left", env, 300), self.num(p, "right", env, 300)
        loads, net, tot = [], 0.0, 0.0
        for q in (p.get("loads") or [])[:6]:
            lx, ms = ev(q.get("x", 0), env, p["id"]), max(0.0, ev(q.get("mass", 1), env, p["id"]))
            if not -L1 - 1 <= lx <= L2 + 1:
                raise Bad(f"{p['id']}: carga en x={lx:.0f} fuera de la barra")
            loads.append((lx, ms, q)); net += lx * ms; tot += abs(lx) * ms
        if p.get("angle") is not None:
            a = ev(p["angle"], env, p["id"])
        else:   # se inclina hacia donde hay mas torque
            a = 13 * math.tanh(4 * net / tot if tot else 0) * _smooth((t - 0.25) / 0.9)
        return {"x": x, "y": y, "a": a, "L1": L1, "L2": L2, "net": net, "_loads": loads, "h": self.num(p, "h", env, 130)}

    def e_hoist(self, p, env, t):
        """polipasto: n tramos sostienen la carga -> la carga sube pull/n y la fuerza baja a 1/n."""
        x, y = self._at(p, env, (500, 150))
        n = int(min(6, max(1, round(self.num(p, "strands", env, 2)))))
        drop, pull = self.num(p, "drop", env, 520), max(0.0, self.num(p, "pull", env, "300*smooth(k)"))
        rise = pull / n
        if rise > drop - 150:
            raise Bad(f"{p['id']}: la carga choca con la polea de arriba; baja 'pull' a menos de {(drop - 150) * n:.0f}")
        return {"x": x, "y": y + drop - rise, "a": math.degrees(pull / 46), "top": y, "topx": x, "n": n, "pull": pull, "rise": rise,
                "size": self.num(p, "size", env, 120), "handx": x + 210, "handy": y + 170 + pull}

    def e_hydraulic(self, p, env, t):
        """dos pistones unidos por liquido: el volumen que baja en uno sube en el otro (d2 = d1*w1/w2)."""
        x, y = self._at(p, env, (500, 700))
        w1, w2 = self.num(p, "w1", env, 90), self.num(p, "w2", env, 300)
        d1 = self.num(p, "push", env, "180*smooth(k)")
        d2 = d1 * w1 / w2
        lv = self.num(p, "level", env, 260)
        if d1 > lv - 30:
            raise Bad(f"{p['id']}: el piston chico toca el fondo; 'push' menor que {lv - 30:.0f}")
        g = self.num(p, "gap", env, 200)
        return {"x": x, "y": y, "a": 0.0, "w1": w1, "w2": w2, "d1": d1, "d2": d2, "lv": lv, "x1": x - (g + w2) / 2, "x2": x + (g + w1) / 2,
                "y1": y - lv + d1, "y2": y - lv - d2}

    def e_pendulum(self, p, env, t):
        x, y = self._at(p, env, (500, 200))
        L = self.num(p, "L", env, 400)
        per = max(0.3, self.num(p, "period", env, 1.6 * math.sqrt(L / 400)))
        a = self.num(p, "amp", env, 25) * math.cos(2 * math.pi * t / per)
        return {"x": x + L * math.sin(math.radians(a)), "y": y + L * math.cos(math.radians(a)), "a": -a, "px": x, "py": y, "r": self.num(p, "r", env, 40)}

    def e_fall(self, p, env, t):
        s = self.sim[p["id"]]
        u = max(0.0, t) / self.dt
        i = min(len(s) - 2, int(u)); f = min(1.0, u - i)
        x, y, a, vx, vy = (s[i][j] + (s[i + 1][j] - s[i][j]) * f for j in range(5))
        return {"x": x, "y": y, "a": a, "vx": vx, "vy": vy, "r": self.num(p, "r", env, 36)}

    def e_orbit(self, p, env, t):
        cx, cy = self.pt(p.get("center", [500, 500]), env, p["id"])
        A, e = self.num(p, "a", env, 300), min(0.9, max(0.0, self.num(p, "e", env, 0)))
        per, rot = self.num(p, "period", env, 4), math.radians(self.num(p, "rot", env, 0))
        M = 2 * math.pi * (t / per + self.num(p, "phase", env, 0) / 360)
        E = M
        for _ in range(8):
            E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
        X, Y = A * (math.cos(E) - e), A * math.sqrt(1 - e * e) * math.sin(E)
        return {"x": cx + X * math.cos(rot) - Y * math.sin(rot), "y": cy + X * math.sin(rot) + Y * math.cos(rot), "a": math.degrees(E),
                "cx": cx, "cy": cy, "A": A, "e": e, "rot": rot, "r": self.num(p, "r", env, 24)}

    def e_tank(self, p, env, t):
        x, y = self._at(p, env)
        w, h = self.num(p, "w", env, 260), self.num(p, "h", env, 320)
        lv = self.num(p, "level", env, 0.5)
        if not -0.02 <= lv <= 1.02:
            raise Bad(f"{p['id']}: level debe quedarse entre 0 y 1 (da {lv:.2f})")
        lv = min(1.0, max(0.0, lv))
        return {"x": x, "y": y, "a": 0.0, "w": w, "h": h, "level": lv, "top": y + h / 2 - h * lv}

    def _path(self, p, env):
        pts = p.get("path")
        if isinstance(pts, str):   # recorrido de una tuberia ya definida
            o = pts.replace("-", "_")
            if o not in self.ids or not self.ids[o].get("path"):
                raise Bad(f"{p['id']}: path '{o}' no es una tuberia")
            return self._path(self.ids[o], env)
        if not isinstance(pts, list) or len(pts) < 2:
            raise Bad(f"{p['id']}: 'path' necesita 2 o mas puntos")
        P = [self.pt(q, env, p["id"]) for q in pts[:40]]
        if p.get("closed"):
            P.append(P[0])
        return P

    def e_pipe(self, p, env, t):
        P = self._path(p, env)
        return {"x": P[len(P) // 2][0], "y": P[len(P) // 2][1], "a": 0.0, "w": self.num(p, "w", env, 60), "_p": P}

    def e_flow(self, p, env, t):
        P = self._path(p, env)
        L = sum(math.dist(P[i], P[i + 1]) for i in range(len(P) - 1))
        gap = max(14.0, self.num(p, "gap", env, 60))
        src = self.ids.get(str(p.get("path"))) if isinstance(p.get("path"), str) else p
        if (src or p).get("closed") and L > gap:
            gap = L / max(1, round(L / gap))   # sin salto en el cierre
        return {"x": P[0][0], "y": P[0][1], "a": 0.0, "s": self.integ(p["id"], t), "gap": gap, "len": L, "size": self.num(p, "size", env, 13), "_p": P}

    def e_gas(self, p, env, t):
        b = p.get("box") or [300, 300, 700, 700]
        x0, y0, x1, y1 = (ev(v, env, p["id"]) for v in b[:4])
        if x1 - x0 < 8 or y1 - y0 < 8:
            raise Bad(f"{p['id']}: la caja del gas se cierra (minimo 8 px)")
        return {"x": (x0 + x1) / 2, "y": (y0 + y1) / 2, "a": 0.0, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "s": self.integ(p["id"], t),
                "n": int(min(120, max(1, self.num(p, "n", env, 30)))), "size": self.num(p, "size", env, 9)}

    def e_curve(self, p, env, t):
        n = int(min(200, max(8, float(p.get("n", 80)))))
        d = min(1.0, max(0.0, self.num(p, "draw", env, 1)))
        P, e2 = [], dict(env)
        m = max(1, int(round(n * d)))
        for i in range(m + 1):
            e2["u"] = min(d, i / n)
            P.append((ev(p.get("x", "100+800*u"), e2, p["id"]), ev(p.get("y", 500), e2, p["id"])))
        o = {"x": P[-1][0], "y": P[-1][1], "a": 0.0, "w": self.num(p, "w", env, 8), "_p": P}
        if p.get("fill_to") is not None:
            o["base"] = ev(p["fill_to"], env, p["id"])
        return o

    def e_grid(self, p, env, t):
        x, y = self._at(p, env)
        rows, cols = int(self.num(p, "rows", env, 4)), int(self.num(p, "cols", env, 4))
        if not 1 <= rows * cols <= 1100:
            raise Bad(f"{p['id']}: maximo 1100 celdas")
        gap = self.num(p, "gap", env, 60)
        return {"x": x, "y": y, "a": 0.0, "rows": rows, "cols": cols, "gap": gap, "size": self.num(p, "size", env, gap * 0.7),
                "count": self.num(p, "count", env, rows * cols), "on": self.num(p, "on", env, 0), "shake": self.num(p, "shake", env, 0)}

    def e_walk(self, p, env, t):
        """camino al azar dentro de un circulo hasta salir (fotones, difusion)."""
        x, y = self._at(p, env)
        rad, n = self.num(p, "r", env, 260), int(min(1500, max(10, self.num(p, "n", env, 300))))
        if p["id"] not in self.sim:
            rnd, best = random.Random(int(float(p.get("seed", 3)))), None
            st = self.num(p, "step", env, rad * 0.13)
            for _ in range(60):   # el paseo tiene que quedarse dentro hasta el final y luego salir recto
                q = [(0.0, 0.0)]
                while len(q) < n:
                    an = rnd.uniform(0, 2 * math.pi)
                    nx, ny = q[-1][0] + st * math.cos(an), q[-1][1] + st * math.sin(an)
                    if math.hypot(nx, ny) < rad * 0.94:
                        q.append((nx, ny))
                if best is None or math.hypot(*q[-1]) > math.hypot(*best[-1]):
                    best = q
            if p.get("exit"):
                an = math.atan2(best[-1][1], best[-1][0])
                best = best + [(best[-1][0] + (j + 1) * rad * 0.09 * math.cos(an), best[-1][1] + (j + 1) * rad * 0.09 * math.sin(an)) for j in range(11)]
            self.sim[p["id"]] = best
        q = self.sim[p["id"]]
        u = min(1.0, max(0.0, self.num(p, "draw", env, "k"))) * (len(q) - 1)
        i = min(len(q) - 2, int(u)); f = u - i
        hx, hy = q[i][0] + (q[i + 1][0] - q[i][0]) * f, q[i][1] + (q[i + 1][1] - q[i][1]) * f
        return {"x": x + hx, "y": y + hy, "a": 0.0, "cx": x, "cy": y, "R": rad, "_p": [(x + a, y + b) for a, b in q[:i + 1]] + [(x + hx, y + hy)]}

    def e_shape(self, p, env, t):
        n = int(min(150, max(1, float(p.get("repeat", 1)))))
        items, e2 = [], dict(env)
        par = None
        if p.get("parent"):
            g = self.ref(p, "parent", env)
            par = (env[f"{g}__x"], env[f"{g}__y"], env.get(f"{g}__a", 0.0) if p.get("turn", True) is not False else 0.0)
        for i in range(n):
            e2["i"], e2["n"] = float(i), float(n)
            if p.get("at") is not None:
                x, y = self.pt(p["at"], e2, p["id"])
            else:
                x, y = self.num(p, "x", e2, 0 if par else 500), self.num(p, "y", e2, 0 if par else 500)
            a = self.num(p, "rot", e2, 0)
            if par:
                ca, sa = math.cos(math.radians(par[2])), math.sin(math.radians(par[2]))
                x, y, a = par[0] + x * ca - y * sa, par[1] + x * sa + y * ca, a + par[2]
            sc = self.num(p, "scale", e2, 1)
            it = {"x": x, "y": y, "a": a, "sc": max(0.0, sc), "al": min(1.0, max(0.0, self.num(p, "opacity", e2, 1)))}
            for k, d in (("w", 100), ("h", 60), ("r", 40), ("size", 80), ("a0", 0), ("a1", 360), ("line", 8)):
                it[k] = self.num(p, k, e2, d)
            items.append(it)
        f = items[0]
        return {"x": f["x"], "y": f["y"], "a": f["a"], "w": f["w"], "h": f["h"], "scale": f["sc"], "_i": items}

    def e_arrow(self, p, env, t):
        x0, y0 = self.pt(p.get("from", p.get("at")), env, p["id"])
        if p.get("vec") is not None:
            x1, y1 = x0 + ev(p["vec"][0], env, p["id"]), y0 + ev(p["vec"][1], env, p["id"])
        else:
            x1, y1 = self.pt(p.get("to"), env, p["id"])
        return {"x": x1, "y": y1, "a": 0.0, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "w": self.num(p, "w", env, 14)}

    def e_ground(self, p, env, t):
        return {"x": 500.0, "y": self.num(p, "y", env, 800), "a": 0.0}

    def e_gauge(self, p, env, t):
        x, y = self._at(p, env, (500, 100))
        return {"x": x, "y": y, "a": 0.0, "value": min(1.0, max(0.0, self.num(p, "value", env, "k"))), "w": self.num(p, "w", env, 300)}

    def e_label(self, p, env, t):
        g = self.ref(p, "of", env) if p.get("of") else None
        x, y = (env[f"{g}__x"], env[f"{g}__y"]) if g else self._at(p, env)
        return {"x": x, "y": y, "a": 0.0}

    # ---- caja que ocupa cada pieza (mundo)
    def box(self, p, o):
        k = p["type"]
        if k in ("label", "ground") or o["_al"] < 0.03:
            return None
        x, y = o["x"], o["y"]
        if k == "gear":
            r = o["r"] + o["m"]
            return x - r, y - r, x + r, y + r
        if k == "wheel":
            r = o["r"] + 6
            return x - r, y - r, x + r, y + r
        if k == "rack":
            return o["gx"] - o["len"] / 2 - 10, min(y, y + o["side"] * 70) - 10, o["gx"] + o["len"] / 2 + 10, max(y, y + o["side"] * 70) + 10
        if k == "piston":
            q = [(o["cx"] - o["r"] - 34, o["cy"] - o["r"] - 34), (o["cx"] + o["r"] + 34, o["cy"] + o["r"] + 34)]
            b = o["bore"] / 2 + 26
            q += [(o["hx"] - b, o["hy"] - b * 0.3), (o["hx"] + b, o["hy"] + b * 0.3)] if abs(math.sin(math.radians(o["d"]))) > 0.7 else \
                 [(o["hx"] - b * 0.3, o["hy"] - b), (o["hx"] + b * 0.3, o["hy"] + b)]
            return min(a for a, _ in q), min(b for _, b in q), max(a for a, _ in q), max(b for _, b in q)
        if k in ("link", "rope", "spring", "joint", "arrow"):
            xs, ys = [o["x0"], o["x1"], x], [o["y0"], o["y1"], y]
            return min(xs) - 14, min(ys) - 14, max(xs) + 14, max(ys) + 14
        if k == "lever":
            q = [(-o["L1"], 0), (o["L2"], 0), (-o["L1"], -110), (o["L2"], -110)]
            a = math.radians(o["a"])
            P = [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in q] + [(x, y + o["h"])]
            return min(a for a, _ in P), min(b for _, b in P), max(a for a, _ in P), max(b for _, b in P)
        if k == "hoist":
            return o["topx"] - 130, o["top"] - 60, o["handx"] + 60, max(y + o["size"] + 90, o["handy"] + 70)
        if k == "hydraulic":
            return o["x1"] - o["w2"] / 2 - 80, min(o["y1"] - 200, o["y2"] - (225 if p.get("icon") else 120)), o["x2"] + o["w1"] / 2 + 24, y + 20
        if k == "pendulum":
            return min(x, o["px"]) - o["r"], min(y, o["py"]) - 20, max(x, o["px"]) + o["r"], max(y, o["py"]) + o["r"]
        if k in ("fall", "orbit"):
            r = o["r"]
            if k == "orbit":
                A = o["A"] * (1 + o["e"])
                return o["cx"] - A - r, o["cy"] - A - r, o["cx"] + A + r, o["cy"] + A + r
            return x - r, y - r, x + r, y + r
        if k == "tank":
            return x - o["w"] / 2 - 12, y - o["h"] / 2 - 12, x + o["w"] / 2 + 12, y + o["h"] / 2 + 12
        if k in ("pipe", "flow", "curve"):
            w = o.get("w", 30) / 2 if k != "flow" else o["size"]
            xs, ys = [a for a, _ in o["_p"]], [b for _, b in o["_p"]] + ([o["base"]] if "base" in o else [])
            return min(xs) - w, min(ys) - w, max(xs) + w, max(ys) + w
        if k == "gas":
            return o["x0"], o["y0"], o["x1"], o["y1"]
        if k == "grid":
            w, h = (o["cols"] - 1) * o["gap"] / 2 + o["size"] / 2, (o["rows"] - 1) * o["gap"] / 2 + o["size"] / 2
            return x - w, y - h, x + w, y + h
        if k == "walk":
            xs, ys = [a for a, _ in o["_p"]], [b for _, b in o["_p"]]
            return min(xs + [o["cx"] - o["R"]]), min(ys + [o["cy"] - o["R"]]), max(xs + [o["cx"] + o["R"]]), max(ys + [o["cy"] + o["R"]])
        if k == "gauge":
            return x - o["w"] / 2, y - 60, x + o["w"] / 2, y + 30
        B = None
        for it in o["_i"]:
            if it["al"] < 0.03 or it["sc"] < 0.02:
                continue
            a = math.radians(it["a"])
            if p.get("kind") in ("poly", "line") and p.get("pts"):
                Q = [(float(u) * it["sc"], float(v) * it["sc"]) for u, v in p["pts"][:40]]
                Q = [(it["x"] + u * math.cos(a) - v * math.sin(a), it["y"] + u * math.sin(a) + v * math.cos(a)) for u, v in Q]
                b = (min(u for u, _ in Q), min(v for _, v in Q), max(u for u, _ in Q), max(v for _, v in Q))
                B = b if B is None else _union(B, b)
                continue
            hw, hh = self._half(p, it)
            ex, ey = abs(hw * math.cos(a)) + abs(hh * math.sin(a)), abs(hw * math.sin(a)) + abs(hh * math.cos(a))
            b = (it["x"] - ex, it["y"] - ey, it["x"] + ex, it["y"] + ey)
            B = b if B is None else (min(B[0], b[0]), min(B[1], b[1]), max(B[2], b[2]), max(B[3], b[3]))
        return B

    @staticmethod
    def _half(p, it):
        k, s = p.get("kind", "rect"), it["sc"]
        if k in ("circle", "ring", "arc"):
            return it["r"] * s, it["r"] * s
        if k == "icon":
            return it["size"] * 0.6 * s, it["size"] * 0.55 * s
        if k == "text":
            return tw(str(p.get("text", "")), it["size"], "black") / 2 * s, it["size"] * 0.55 * s
        if k in ("poly", "line"):
            P = p.get("pts") or [[0, 0]]
            return max(abs(float(a)) for a, _ in P) * s, max(abs(float(b)) for _, b in P) * s
        return it["w"] / 2 * s, it["h"] / 2 * s


# ============================================================ dibujo
def _shade(c, k):
    return tuple(int(min(255, max(0, v * k))) for v in c)


def _disc(c, x, y, r, a, col, al, style, letters=None):
    """rueda con marcas que dejan ver el giro."""
    if style == "tire":
        R.circle(c, x, y, r, (26, 26, 30), al)
        R.circle(c, x, y, r - 7, (64, 64, 72), al, stroke=12)
        for k in range(18):
            an = math.radians(a + k * 20)
            c.drawLine(x + (r - 12) * math.cos(an), y + (r - 12) * math.sin(an), x + r * math.cos(an), y + r * math.sin(an), paint((92, 92, 100), al, stroke=5))
        rr = r * 0.66
        R.circle(c, x, y, rr, _shade(col, 0.8), al)
        for k in range(5):
            an = math.radians(a + k * 72)
            R.circle(c, x + rr * 0.58 * math.cos(an), y + rr * 0.58 * math.sin(an), rr * 0.2, (34, 34, 40), al)
        R.circle(c, x, y, rr * 0.2, _shade(col, 1.2), al)
        return
    R.circle(c, x, y, r, _shade(col, 0.55), al)
    R.circle(c, x, y, r * 0.93, col, al)
    if style == "planet":
        R.circle(c, x - r * 0.25, y - r * 0.3, r * 0.45, _shade(col, 1.3), al * 0.5, blur=max(1, r * 0.25))
        return
    if letters:   # rotor con letras o numeros alrededor
        n = len(letters)
        R.circle(c, x, y, r * 0.62, _shade(col, 0.5), al)
        for k, ch in enumerate(letters):
            an = a + k * 360 / n
            c.save(); c.translate(x + r * 0.78 * math.cos(math.radians(an)), y + r * 0.78 * math.sin(math.radians(an))); c.rotate(an + 90)
            text(c, ch, 0, 0, max(12, min(r * 0.26, 2 * math.pi * r * 0.78 / n * 0.85)), (24, 24, 28), al, "black")
            c.restore()
    elif style == "pulley":
        R.circle(c, x, y, r * 0.8, _shade(col, 0.72), al)
    for k in range(3 if letters else 4):
        an = math.radians(a + k * (120 if letters else 90))
        q = r * (0.56 if letters else 0.68)
        c.drawLine(x, y, x + q * math.cos(an), y + q * math.sin(an), paint(ORANGE if k == 0 else _shade(col, 0.5), al, stroke=max(3, r * 0.06), cap_round=True))
    R.circle(c, x, y, max(5, r * 0.13), (44, 46, 54), al)


def _poly(c, P, pnt, close=False):
    q = skia.Path(); q.moveTo(*P[0])
    for a in P[1:]:
        q.lineTo(*a)
    if close:
        q.close()
    c.drawPath(q, pnt)


def _arrow(c, x0, y0, x1, y1, w, col, al):
    d = math.hypot(x1 - x0, y1 - y0)
    if d < 6:
        return
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    hd = min(d * 0.6, w * 2.4)
    bx, by = x1 - ux * hd, y1 - uy * hd
    c.drawLine(x0, y0, bx, by, paint(col, al, stroke=w, cap_round=True))
    _poly(c, [(x1, y1), (bx - uy * w * 1.4, by + ux * w * 1.4), (bx + uy * w * 1.4, by - ux * w * 1.4)], paint(col, al), True)


def _belt(c, x1, y1, r1, a1, x2, y2, r2, cross, al):
    d = math.hypot(x2 - x1, y2 - y1)
    base = math.atan2(y2 - y1, x2 - x1)
    s = (r1 + r2) if cross else (r1 - r2)
    phi = math.acos(max(-1, min(1, s / d)))
    seg, L = [], 0.0

    def on(cx, cy, r, an):
        return cx + r * math.cos(an), cy + r * math.sin(an)
    # recorrido en el sentido en que la rueda 1 gira positivo (horario en pantalla)
    st = [on(x1, y1, r1, base + 2 * math.pi - phi)]
    sg = -1 if cross else 1
    p2a = base - phi + (math.pi if cross else 0)
    p2b = base + phi + (math.pi if cross else 0)
    pts = [st[0], on(x2, y2, r2, p2a)]
    sweep2 = (2 * phi) if not cross else -(2 * math.pi - 2 * (math.pi - phi))
    for k in range(1, 25):
        pts.append(on(x2, y2, r2, p2a + sweep2 * k / 24))
    pts.append(on(x1, y1, r1, base + phi))
    sweep1 = 2 * math.pi - 2 * phi
    for k in range(1, 25):
        pts.append(on(x1, y1, r1, base + phi + sweep1 * k / 24))
    _poly(c, pts, paint((30, 30, 34), al, stroke=20, cap_round=True), True)
    _poly(c, pts, paint((86, 88, 98), al, stroke=12, cap_round=True), True)
    L = [0.0]
    for i in range(1, len(pts)):
        L.append(L[-1] + math.dist(pts[i - 1], pts[i]))
    n = max(4, round(L[-1] / 90))
    for k in range(n):   # marcas que caminan a v = w*r
        u = (k * L[-1] / n + r1 * math.radians(a1)) % L[-1]
        for i in range(1, len(pts)):
            if L[i] >= u:
                f = (u - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
                R.circle(c, lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f), 7, ORANGE, al)
                break


def _on_path(P, s):
    for i in range(len(P) - 1):
        d = math.dist(P[i], P[i + 1])
        if s <= d or i == len(P) - 2:
            f = min(1.0, s / d) if d else 0
            return lerp(P[i][0], P[i + 1][0], f), lerp(P[i][1], P[i + 1][1], f), math.degrees(math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0]))
        s -= d


def draw(lab, c, t, st, env):
    for p, o in st:   # bandas primero: quedan detras de las poleas
        if p["type"] == "wheel" and p.get("belt"):
            g = str(p["belt"]).replace("-", "_").replace(" ", "_")
            _belt(c, env[f"{g}__x"], env[f"{g}__y"], env[f"{g}__r"], env[f"{g}__a"], o["x"], o["y"], o["r"], bool(p.get("cross")), 255 * o["_al"])
    for p, o in st:
        al = 255 * o["_al"]
        if al < 4:
            continue
        k, col = p["type"], rgb(p.get("color"))
        x, y = o["x"], o["y"]
        if k == "gear":
            from mech import draw_gear
            draw_gear(c, x, y, o["n"] if isinstance(o["n"], int) else int(o["n"]), o["r"], o["m"], math.radians(o["a"]), col, a=al)
        elif k == "wheel":
            _disc(c, x, y, o["r"], o["a"], col, al, str(p.get("style", "disc")), str(p["letters"])[:30] if p.get("letters") else None)
        elif k == "rack":
            pit, sd = math.pi * o["m"], o["side"]
            x0, x1 = o["gx"] - o["len"] / 2, o["gx"] + o["len"] / 2
            c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, y - 100, x1, y + 100))
            q = skia.Path()
            j0 = math.floor((x0 - o["gx"] - o["s"]) / pit) - 1
            q.moveTo(x0 - 50, y + sd * 60)
            for j in range(j0, j0 + int(o["len"] / pit) + 4):
                cx = o["gx"] + o["s"] + (j + 0.5) * pit
                for dx, dy in ((-0.30, 1.15), (-0.13, -1.0), (0.13, -1.0), (0.30, 1.15)):
                    q.lineTo(cx + dx * pit, y + sd * dy * o["m"])
            q.lineTo(x1 + 50, y + sd * 60); q.close()
            c.drawPath(q, paint(col, al)); c.restore()
        elif k == "piston":
            c.save(); c.translate(o["cx"], o["cy"]); c.rotate(o["d"] + 90)   # local: el piston sube hacia -y
            b, s, ph = o["bore"], o["s"], o["ph"]
            top = -(o["r"] + o["L"] + ph / 2 + 24)
            low = -(o["L"] - o["r"] - ph / 2) + 10
            if p.get("cylinder", True) is not False:
                c.drawRect(skia.Rect.MakeLTRB(-b / 2 - 22, top - 20, b / 2 + 22, low), paint((74, 78, 88), al))
                c.drawRect(skia.Rect.MakeLTRB(-b / 2, top, b / 2, low + 2), paint((24, 24, 28), al))
                if p.get("chamber"):
                    c.drawRect(skia.Rect.MakeLTRB(-b / 2, top, b / 2, -s - ph / 2), paint(rgb(p["chamber"]), al * min(1, max(0, ev(p.get("chamber_alpha", 0.6), env, p["id"])))))
            R.circle(c, 0, 0, o["r"] + 30, (52, 54, 62), al)
            c.drawRect(skia.Rect.MakeLTRB(-b / 2 + 4, -s - ph / 2, b / 2 - 4, -s + ph / 2), paint(col, al))
            for j in range(3):
                c.drawLine(-b / 2 + 4, -s - ph / 2 + 14 + j * 12, b / 2 - 4, -s - ph / 2 + 14 + j * 12, paint(_shade(col, 0.6), al, stroke=4))
            c.restore()
            c.drawLine(x, y, o["jx"], o["jy"], paint((150, 154, 164), al, stroke=26, cap_round=True))
            c.drawLine(o["cx"], o["cy"], o["jx"], o["jy"], paint((196, 200, 210), al, stroke=24, cap_round=True))
            for a, b2, rr, cc in ((x, y, 12, (60, 62, 70)), (o["jx"], o["jy"], 14, (60, 62, 70)), (o["cx"], o["cy"], 16, ORANGE)):
                R.circle(c, a, b2, rr, cc, al)
        elif k == "link":
            w = float(p.get("w", 18))
            c.drawLine(o["x0"], o["y0"], o["x1"], o["y1"], paint(_shade(col, 0.6), al, stroke=w + 6, cap_round=True))
            c.drawLine(o["x0"], o["y0"], o["x1"], o["y1"], paint(col, al, stroke=w, cap_round=True))
            for a, b in ((o["x0"], o["y0"]), (o["x1"], o["y1"])):
                R.circle(c, a, b, w * 0.42, (40, 42, 50), al)
        elif k == "rope":
            c.drawLine(o["x0"], o["y0"], o["x1"], o["y1"], paint(rgb(p.get("color"), (214, 190, 150)), al, stroke=float(p.get("w", 8)), cap_round=True))
        elif k == "spring":
            n, w = 11, float(p.get("w", 34))
            d = max(1.0, o["len"]); ux, uy = (o["x1"] - o["x0"]) / d, (o["y1"] - o["y0"]) / d
            P = [(o["x0"], o["y0"])] + [(o["x0"] + ux * d * (j + 0.5) / n - uy * w * (1 if j % 2 else -1), o["y0"] + uy * d * (j + 0.5) / n + ux * w * (1 if j % 2 else -1))
                                        for j in range(n)] + [(o["x1"], o["y1"])]
            _poly(c, P, paint(col, al, stroke=9, cap_round=True))
        elif k == "joint":
            for a, b in ((o["x0"], o["y0"]), (o["x1"], o["y1"])):
                c.drawLine(x, y, a, b, paint(col, al, stroke=18, cap_round=True))
                R.circle(c, a, b, 9, (40, 42, 50), al)
            R.circle(c, x, y, 13, ORANGE, al)
        elif k == "lever":
            _poly(c, [(x, y), (x - 60, y + o["h"]), (x + 60, y + o["h"])], paint((96, 100, 112), al), True)
            c.save(); c.translate(x, y); c.rotate(o["a"])
            R.rrect(c, -o["L1"], -12, o["L1"] + o["L2"], 24, 8, fill=rgb(p.get("color"), PAL["wood"]), a=al)
            for lx, ms, q in o["_loads"]:
                if ms <= 0.01:
                    continue
                s = 46 + 34 * min(2.2, math.sqrt(ms))
                qc = rgb(q.get("color"), ORANGE)
                if q.get("icon"):
                    icon(c, str(q["icon"]), lx, -14 - s * 0.5, s, qc, al)
                else:
                    R.rrect(c, lx - s / 2, -12 - s, s, s, 10, fill=qc, a=al)
            c.restore()
            R.circle(c, x, y, 13, (230, 230, 236), al)
        elif k == "hoist":
            n, top, tx, pull = o["n"], o["top"], o["topx"], o["pull"]
            ly = y   # polea movil / gancho
            rope = paint((226, 200, 154), al, stroke=8, cap_round=True)
            R.rrect(c, tx - 150, top - 60, 320, 24, 6, fill=(96, 100, 112), a=al)
            sp = 92 / max(1, n - 1) if n > 1 else 0
            for j in range(n):
                xx = tx - 46 + j * sp if n > 1 else tx - 46
                c.drawLine(xx, top, xx, ly - (0 if n > 1 else 30), rope)
            c.drawLine(tx + 46, top - 8, o["handx"], top + 40, rope)
            c.drawLine(o["handx"], top + 40, o["handx"], o["handy"], rope)
            for cx, cy, r, sg in ([(tx, top, 46, 1)] + ([(tx, ly, 46, -1)] if n > 1 else [])):
                _disc(c, cx, cy, r, sg * math.degrees(pull / 46) / (1 if sg > 0 else n), PAL["brass"], al, "pulley")
            _disc(c, o["handx"] - 16, top + 38, 20, math.degrees(pull / 20), PAL["steel"], al, "pulley")
            hx = tx if n > 1 else tx - 46
            c.drawLine(hx, ly + (40 if n > 1 else -34), hx, ly + 74, paint((200, 204, 212), al, stroke=12))
            s = o["size"]
            R.rrect(c, hx - s / 2, ly + 74, s, s, 10, fill=rgb(p.get("load_color"), PAL["stone"]), a=al)
            if p.get("icon"):
                icon(c, str(p["icon"]), hx, ly + 74 + s / 2, s * 0.6, CREAM, al)
            _arrow(c, o["handx"], o["handy"] - 10, o["handx"], o["handy"] + 62, 14, ORANGE, al)
        elif k == "hydraulic":
            lq = rgb(p.get("color"), PAL["water"])
            wall = (92, 96, 108)
            x1, x2, w1, w2, lv = o["x1"], o["x2"], o["w1"], o["w2"], o["lv"]
            for cx, w in ((x1, w2), (x2, w1)):   # grande a la izquierda, chico a la derecha
                c.drawRect(skia.Rect.MakeLTRB(cx - w / 2 - 14, y - lv - 150, cx + w / 2 + 14, y + 14), paint(wall, al))
            c.drawRect(skia.Rect.MakeLTRB(x1 - w2 / 2 - 14, y - 60, x2 + w1 / 2 + 14, y + 14), paint(wall, al))
            for cx, w in ((x1, w2), (x2, w1)):
                c.drawRect(skia.Rect.MakeLTRB(cx - w / 2, y - lv - 152, cx + w / 2, y), paint((22, 22, 27), al))
            c.drawRect(skia.Rect.MakeLTRB(x1 - w2 / 2, y - 46, x2 + w1 / 2, y), paint(lq, al))
            c.drawRect(skia.Rect.MakeLTRB(x1 - w2 / 2, o["y2"], x1 + w2 / 2, y), paint(lq, al))
            c.drawRect(skia.Rect.MakeLTRB(x2 - w1 / 2, o["y1"], x2 + w1 / 2, y), paint(lq, al))
            for cx, w, py in ((x1, w2, o["y2"]), (x2, w1, o["y1"])):
                c.drawRect(skia.Rect.MakeLTRB(cx - w / 2 + 2, py - 40, cx + w / 2 - 2, py), paint(PAL["steel"], al))
                c.drawLine(cx, py - 40, cx, py - 110, paint(PAL["steel"], al, stroke=16))
            if p.get("icon"):
                icon(c, str(p["icon"]), x1, o["y2"] - 160, 110, CREAM, al)
            _arrow(c, x2, o["y1"] - 190, x2, o["y1"] - 118, 12, ORANGE, al)
            _arrow(c, x1 - w2 / 2 - 50, o["y2"] + 40, x1 - w2 / 2 - 50, o["y2"] - 70, 22, PAL["green"], al)
        elif k == "pendulum":
            c.drawLine(o["px"], o["py"], x, y, paint((200, 204, 212), al, stroke=7))
            R.circle(c, o["px"], o["py"], 11, (120, 124, 136), al)
            _disc(c, x, y, o["r"], 0, col, al, "planet")
        elif k in ("fall", "orbit"):
            if k == "orbit" and p.get("trail", True) is not False:
                c.save(); c.translate(o["cx"], o["cy"]); c.rotate(math.degrees(o["rot"]))
                A, e = o["A"], o["e"]
                c.drawOval(skia.Rect.MakeLTRB(-A - A * e, -A * math.sqrt(1 - e * e), A - A * e, A * math.sqrt(1 - e * e)), paint((200, 210, 230), al * 0.3, stroke=3))
                c.restore()
            if p.get("icon"):
                c.save(); c.translate(x, y); c.rotate(o["a"] if k == "fall" else 0)
                icon(c, str(p["icon"]), 0, 0, o["r"] * 2, col, al); c.restore()
            else:
                _disc(c, x, y, o["r"], o["a"], col, al, "planet" if k == "orbit" else "disc")
        elif k == "tank":
            w, h = o["w"], o["h"]
            lq = rgb(p.get("color"), PAL["water"])
            sh = p.get("shape") == "round"
            c.save()
            if sh:
                c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), w / 2, w / 2), True)
            else:
                c.clipRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h))
            c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), paint((34, 38, 48), al * 0.75))
            if o["level"] > 0.002:
                q = skia.Path(); q.moveTo(x - w / 2, y + h / 2)
                for j in range(25):
                    xx = x - w / 2 + w * j / 24
                    q.lineTo(xx, o["top"] + 3 * math.sin(xx / 34 + t * 3))
                q.lineTo(x + w / 2, y + h / 2); q.close()
                c.drawPath(q, paint(lq, al * 0.85))
            c.restore()
            if p.get("walls", True) is not False:
                if sh:
                    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), w / 2, w / 2), paint((150, 156, 170), al, stroke=10))
                else:
                    _poly(c, [(x - w / 2, y - h / 2), (x - w / 2, y + h / 2), (x + w / 2, y + h / 2), (x + w / 2, y - h / 2)], paint((150, 156, 170), al, stroke=10))
        elif k == "pipe":
            P = o["_p"]
            for w, cc in ((o["w"] + 14, (96, 102, 116)), (o["w"], rgb(p.get("color"), (34, 38, 48)))):
                _poly(c, P, paint(cc, al, stroke=w, cap_round=True))
        elif k == "flow":
            P, L, gap = o["_p"], o["len"], o["gap"]
            c2 = rgb(p["color2"]) if p.get("color2") else None
            sp = float(p.get("split", 0.5))
            col = rgb(p.get("color"), PAL["yellow"])
            sh = str(p.get("shape", "dot"))
            j, s = 0, o["s"] % gap
            while s <= L:
                xx, yy, an = _on_path(P, s)
                cc = c2 if c2 and s / L > sp else col
                fade = 1.0 if p.get("closed") or isinstance(p.get("path"), str) else min(1.0, s / 30, (L - s) / 30)
                if sh == "arrow":
                    q = o["size"]
                    c.save(); c.translate(xx, yy); c.rotate(an)
                    _poly(c, [(q, 0), (-q * 0.7, -q * 0.8), (-q * 0.7, q * 0.8)], paint(cc, al * fade), True); c.restore()
                elif sh == "dot":
                    R.circle(c, xx, yy, o["size"] * 1.5, cc, al * 0.35 * fade, blur=6)
                    R.circle(c, xx, yy, o["size"], cc, al * fade)
                else:
                    icon(c, sh, xx, yy, o["size"] * 2.4, cc, al * fade)
                s += gap
        elif k == "gas":
            w, h = o["x1"] - o["x0"] - 2 * o["size"], o["y1"] - o["y0"] - 2 * o["size"]
            col = rgb(p.get("color"), PAL["yellow"])
            for j in range(o["n"]):
                an = _rnd(j, 1) * 2 * math.pi
                v = 190 * (0.6 + 0.8 * _rnd(j, 2)) * o["s"]
                ux, uy = _rnd(j, 3) * 2 + v * math.cos(an) / 400, _rnd(j, 4) * 2 + v * math.sin(an) / 400
                R.circle(c, o["x0"] + o["size"] + max(0, w) * FN["tri"](ux / 2), o["y0"] + o["size"] + max(0, h) * FN["tri"](uy / 2), o["size"], col, al)
        elif k == "curve":
            P = o["_p"]
            col = rgb(p.get("color"), ORANGE)
            if "base" in o:
                _poly(c, P + [(P[-1][0], o["base"]), (P[0][0], o["base"])], paint(col, al * float(p.get("fill_alpha", 0.8))), True)
            if o["w"] > 0:
                _poly(c, P, paint(_shade(col, 1.25) if "base" in o else col, al, stroke=o["w"], cap_round=True))
        elif k == "grid":
            on, cnt, sz = o["on"], o["count"], o["size"]
            c1, kd = rgb(p.get("color"), CREAM), str(p.get("shape", "rect"))
            c2 = rgb(p.get("on_color"), ORANGE)
            for j in range(min(o["rows"] * o["cols"], int(math.ceil(cnt)))):
                rr, cc = divmod(j, o["cols"])
                kk = min(1.0, cnt - j)
                xx, yy = x + (cc - (o["cols"] - 1) / 2) * o["gap"], y + (rr - (o["rows"] - 1) / 2) * o["gap"]
                if o["shake"]:
                    xx += o["shake"] * math.sin(t * 13 + j * 2.1); yy += o["shake"] * math.cos(t * 11 + j * 1.7)
                q = c2 if j < on else c1
                s = sz * (0.4 + 0.6 * kk)
                if kd == "rect":
                    R.rrect(c, xx - s / 2, yy - s / 2, s, s, s * 0.16, fill=q, a=al * kk)
                elif kd == "circle":
                    R.circle(c, xx, yy, s / 2, q, al * kk)
                else:
                    icon(c, kd, xx, yy, s, q, al * kk)
        elif k == "walk":
            P = o["_p"]
            if len(P) > 1:
                _poly(c, P, paint(rgb(p.get("color"), PAL["yellow"]), al * 0.75, stroke=4, cap_round=True))
            R.circle(c, x, y, 24, rgb(p.get("color"), PAL["yellow"]), al * 0.5, blur=10)
            R.circle(c, x, y, 12, (255, 250, 225), al)
        elif k == "arrow":
            _arrow(c, o["x0"], o["y0"], o["x1"], o["y1"], o["w"], rgb(p.get("color"), ORANGE), al)
        elif k == "ground":
            col = rgb(p.get("color"), (74, 70, 68))
            c.drawRect(skia.Rect.MakeLTRB(-6000, y, 7000, y + 6000), paint(_shade(col, 0.8), al))
            c.drawLine(-6000, y, 7000, y, paint(_shade(col, 1.6), al, stroke=6))
        elif k == "gauge":
            w = o["w"]
            R.rrect(c, x - w / 2, y - 14, w, 28, 14, fill=(48, 50, 58), a=al)
            if o["value"] > 0.02:
                R.rrect(c, x - w / 2, y - 14, max(28, w * o["value"]), 28, 14, fill=rgb(p.get("color"), ORANGE), a=al)
            if p.get("label"):
                text(c, str(p["label"])[:34], x, y - 42, 34, CREAM, al, "bold", maxw=max(420, w + 120))
        elif k == "shape":
            _shapes(c, p, o, al)


def _shapes(c, p, o, al0):
    kd = str(p.get("kind", "rect"))
    fill = rgb(p.get("color"), CREAM) if p.get("color") != "none" else None
    edge = rgb(p["edge"]) if p.get("edge") else None
    for it in o["_i"]:
        al = al0 * it["al"]
        if al < 4 or it["sc"] <= 0.01:
            continue
        c.save(); c.translate(it["x"], it["y"]); c.rotate(it["a"]); c.scale(it["sc"], it["sc"])
        w, h, r, ln = it["w"], it["h"], it["r"], it["line"]
        if p.get("glow"):
            R.circle(c, 0, 0, (r if kd in ("circle", "ring") else max(w, h) / 2) * 1.25, fill or CREAM, al * 0.35, blur=30)
        if kd == "rect":
            R.rrect(c, -w / 2, -h / 2, w, h, float(p.get("round", 6)), fill=fill, a=al, stroke=edge, sw=ln, sa=al)
        elif kd == "circle":
            if fill:
                R.circle(c, 0, 0, r, fill, al)
            if edge:
                R.circle(c, 0, 0, r, edge, al, stroke=ln)
        elif kd == "ring":
            R.circle(c, 0, 0, r, fill or CREAM, al, stroke=ln)
        elif kd == "ellipse":
            c.drawOval(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), paint(fill or CREAM, al))
            if edge:
                c.drawOval(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), paint(edge, al, stroke=ln))
        elif kd == "arc":
            c.drawArc(skia.Rect.MakeXYWH(-r, -r, 2 * r, 2 * r), it["a0"], it["a1"] - it["a0"], False, paint(fill or CREAM, al, stroke=ln, cap_round=True))
        elif kd in ("poly", "line"):
            P = [(float(a), float(b)) for a, b in (p.get("pts") or [])[:40]]
            if len(P) >= 2:
                if kd == "poly" and fill:
                    _poly(c, P, paint(fill, al), True)
                if kd == "line" or edge:
                    _poly(c, P, paint(edge or fill or CREAM, al, stroke=ln, cap_round=True), kd == "poly")
        elif kd == "icon":
            icon(c, str(p.get("icon", "circle")), 0, 0, it["size"], fill or CREAM, al)
        elif kd == "text":
            text(c, str(p.get("text", ""))[:24], 0, 0, it["size"], fill or CREAM, al, "black")
        c.restore()


# ============================================================ encuadre, etiquetas y escena
_LABS: dict = {}
FONT = 38


def _union(a, b):
    return b if a is None else a if b is None else (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


class Scene:
    """una o dos recetas (comparacion), encuadradas en la zona segura y con etiquetas acomodadas."""

    def __init__(self, P, T):
        self.T = T
        pans = P.get("panels") if isinstance(P.get("panels"), list) and P["panels"] else [P]
        self.pan = []
        shared = P.get("vars") if P.get("panels") else None
        for q in pans[:2]:
            q = dict(q)
            if shared:
                a, b = (dict(v) if isinstance(v, dict) else {} for v in (shared, q.get("vars") or {}))
                q["vars"] = {**a, **b}
            self.pan.append({"lab": Lab(q, T), "label": str(q.get("label") or "")[:28]})
        top = TOP + (70 if P.get("title") else 0)
        self.top0 = top - 24 if P.get("title") else TOP - 20   # las etiquetas nunca tapan el titulo
        slot = (BOT - top) / len(self.pan)
        N = 26
        for i, q in enumerate(self.pan):
            lab, q["sw"], B = q["lab"], {}, None
            ctr, q["half"] = {}, {}
            for j in range(N):
                env, st = lab.state(T * j / (N - 1))
                for p, o in st:
                    b = lab.box(p, o)
                    if b:
                        q["sw"][p["id"]] = _union(q["sw"].get(p["id"]), b)
                        ctr.setdefault(p["id"], []).append((o["x"], o["y"]))
                        q["half"][p["id"]] = max(q["half"].get(p["id"], 0), o.get("r", 24) if p["type"] in ("orbit", "walk", "fall", "pendulum") else min(140.0, (b[3] - b[1]) / 2))
            q["trip"] = {k: math.hypot(max(a for a, _ in v) - min(a for a, _ in v), max(b for _, b in v) - min(b for _, b in v)) for k, v in ctr.items()}
            for p in lab.parts:
                if p["id"] in q["sw"] and p.get("frame", True) is not False:
                    B = _union(B, q["sw"][p["id"]])
            if B is None:
                raise Bad("no se dibuja nada visible")
            q["B"] = B
            q["nl"] = sum(1 for p in lab.parts if p["type"] == "label")
            q["y0"] = top + slot * i + (64 if q["label"] else 0)
            q["y1"] = top + slot * (i + 1) - (24 if len(self.pan) > 1 else 0)
        s = 9.0
        for q in self.pan:
            pad = 70 if q["nl"] else 0
            bw, bh = max(60, q["B"][2] - q["B"][0]), max(60, q["B"][3] - q["B"][1])
            s = min(s, (W - 2 * SIDE - pad) / bw, (q["y1"] - q["y0"] - (110 if q["nl"] else 0)) / bh)
        self.fit = s
        self.s = s = min(s, 1.9)
        for i, q in enumerate(self.pan):
            B = q["B"]
            q["tx"], q["ty"] = W / 2 - s * (B[0] + B[2]) / 2, (q["y0"] + q["y1"]) / 2 - s * (B[1] + B[3]) / 2
            self._labels(q)

    def _labels(self, q):
        """cada etiqueta en un lugar fijo (se lee), con una linea que sigue a la pieza."""
        lab, s = q["lab"], self.s
        X = lambda b: (b[0] * s + q["tx"], b[1] * s + q["ty"], b[2] * s + q["tx"], b[3] * s + q["ty"])
        sw = {k: X(b) for k, b in q["sw"].items()}
        placed, q["lbl"] = [], []
        for p in lab.parts:
            if p["type"] != "label":
                continue
            tx = R.wrap(str(p.get("text", ""))[:44], FONT, 400, "xbold")[:2]
            hw, hh = max(tw(x, FONT, "xbold") for x in tx) / 2 + 24, len(tx) * (FONT + 6) / 2 + 13
            g = str(p.get("of") or "").replace("-", "_").replace(" ", "_")
            if g in sw:
                b = sw[g]
            else:
                _, st = lab.state(self.T / 2)
                o = next(o for r, o in st if r is p)
                x, y = o["x"] * s + q["tx"], o["y"] * s + q["ty"]
                b = (x - 4, y - 4, x + 4, y + 4)
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            cand = []
            for d in (26, 70, 120, 180):
                cand += [(cx, b[1] - d - hh), (cx, b[3] + d + hh), (b[0] - d - hw, cy), (b[2] + d + hw, cy),
                         (b[0], b[1] - d - hh), (b[2], b[1] - d - hh), (b[0], b[3] + d + hh), (b[2], b[3] + d + hh)]
            if b[2] - b[0] > 2 * hw + 30 and b[3] - b[1] > 2 * hh + 40:
                cand += [(cx, b[1] + hh + 16), (cx, b[3] - hh - 16), (cx, cy)]
            best = None
            for x, y in cand:
                x = min(W - 44 - hw, max(44 + hw, x)); y = min(BOT + 40 - hh, max(self.top0 + hh, y))
                r = (x - hw, y - hh, x + hw, y + hh)
                ov = lambda a, m=0: max(0, min(a[2], r[2] + m) - max(a[0], r[0] - m)) * max(0, min(a[3], r[3] + m) - max(a[1], r[1] - m))
                cost = 60 * sum(ov(a, 10) for a in placed) + 0.02 * math.hypot(x - cx, y - cy) * 60
                for k, a in sw.items():
                    ar = max(1.0, (a[2] - a[0]) * (a[3] - a[1]))
                    big = ar > 0.35 * (W - 160) * (q["y1"] - q["y0"])
                    cost += ov(a) * (0.15 if big else 1.0)
                if best is None or cost < best[0]:
                    best = (cost, x, y, r)
            fol = None
            if g and g in q["trip"] and q["trip"][g] * s > 260:   # la pieza viaja: la etiqueta va con ella
                fol = q["half"][g] * s + hh + 26
            else:
                placed.append(best[3])
            q["lbl"].append((p, best[1], best[2], hw, hh, tx, g, fol))
        q["placed"] = placed

    def draw(self, c, t):
        kin = 1.0
        for q in self.pan:
            lab, s = q["lab"], self.s
            env, st = lab.state(t)
            c.save()
            if len(self.pan) > 1:
                c.clipRect(skia.Rect.MakeLTRB(-50, q["y0"] - 74, W + 50, q["y1"] + 24))
            c.save(); c.translate(q["tx"], q["ty"]); c.scale(s, s)
            draw(lab, c, t, st, env)
            c.restore(); c.restore()
            by = {p["id"]: o for p, o in st}
            for p, x, y, hw, hh, tx, g, fol in q["lbl"]:
                al = 255 * by[p["id"]]["_al"] * prog(t, 0.15, 0.3)
                if al < 4:
                    continue
                col = rgb(p.get("color"), ORANGE)
                o = by.get(g) or by[p["id"]]
                px, py = o["x"] * s + q["tx"], o["y"] * s + q["ty"]
                if fol:
                    x = min(W - 44 - hw, max(44 + hw, px))
                    y = py - fol if py - fol - hh > TOP - 30 else py + fol
                elif g and g in by:   # la linea llega al borde de la pieza, no la cruza
                    b = lab.box(lab.ids[g], o)
                    if b:
                        b = (b[0] * s + q["tx"], b[1] * s + q["ty"], b[2] * s + q["tx"], b[3] * s + q["ty"])
                        qx, qy = min(b[2], max(b[0], x)), min(b[3], max(b[1], y))
                        d = math.hypot(px - qx, py - qy)
                        ins = min(d, 22 + 0.12 * min(b[2] - b[0], b[3] - b[1]))
                        if d > 1:
                            px, py = qx + (px - qx) * ins / d, qy + (py - qy) * ins / d
                if not fol and (abs(px - x) > hw + 6 or abs(py - y) > hh + 6):   # linea a la pieza viva
                    ex, ey = min(x + hw, max(x - hw, px)), min(y + hh, max(y - hh, py))
                    c.drawLine(ex, ey, px, py, paint(col, al * 0.8, stroke=4, cap_round=True))
                    R.circle(c, px, py, 9, col, al)
                R.rrect(c, x - hw, y - hh, 2 * hw, 2 * hh, 14, fill=(20, 18, 20), a=al * 0.92, stroke=col, sw=4, sa=al)
                for j, l in enumerate(tx):
                    text(c, l, x, y + (j - (len(tx) - 1) / 2) * (FONT + 6), FONT, col, al, "xbold")
            if q["label"]:
                R.pill(c, q["label"], W / 2, q["y0"] - 34, ORANGE, 255 * kin, 34)


def _back(c, t, name):
    if name in (None, "", "plano"):
        return bg_plan(c)
    top, bot = {"noche": ((14, 16, 30), (30, 24, 28)), "agua": ((16, 60, 96), (6, 20, 40)), "cielo": ((70, 130, 190), (190, 206, 214)),
                "espacio": ((6, 7, 16), (14, 12, 28)), "cuerpo": ((58, 16, 22), (24, 8, 12)), "calido": ((52, 34, 24), (22, 15, 12))}.get(name, ((30, 32, 38), (12, 12, 16)))
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H)], [C(top), C(bot)])
    c.drawRect(skia.Rect.MakeXYWH(-400, -400, W + 800, H + 800), skia.Paint(Shader=sh))
    if name in ("espacio", "noche"):
        for j in range(110):
            R.circle(c, _rnd(j, 5) * W, _rnd(j, 6) * H * (1 if name == "espacio" else 0.5), 1 + 2 * _rnd(j, 7), (230, 235, 255), 90 + 90 * math.sin(t * 2 + j))


def scene(P, T):
    P = {k: v for k, v in P.items() if k not in ("_t0", "_T", "_idea")}
    key = json.dumps(P, sort_keys=True, default=str) + f"|{T:.3f}"
    if key not in _LABS:
        if len(_LABS) > 40:
            _LABS.clear()
        _LABS[key] = Scene(P, T)
    return _LABS[key]


def V_lab(c, t, T, P):
    if P.get("_T"):   # la misma animacion sigue en varias frases: reloj comun
        t, T = t + float(P.get("_t0", 0)), float(P["_T"])
    _back(c, t, P.get("bg"))
    scene(P, T).draw(c, max(0.0, t))
    if P.get("title"):
        text(c, str(P["title"])[:34], W / 2, TOP + 6, 54, CREAM, 255 * prog(t, 0.05, 0.3), "black", maxw=W - 120)


# ============================================================ revision por codigo
def visual(P, T):
    """(tinta, movimiento) medidos en pixeles: cuanto se dibuja y cuanto de eso cambia. Un numero que cambia y no se ve no cuenta."""
    import numpy as np
    k = 0.2
    sf = skia.Surface.MakeRaster(skia.ImageInfo.Make(int(W * k), int(H * k), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    y0, y1 = int((TOP - 30) * k), int((BOT + 50) * k)

    def shot(q, t):
        with sf as c:
            c.clear(skia.ColorBLACK)
            c.save(); c.scale(k, k)
            q.draw(c, t)
            c.restore()
        return sf.makeImageSnapshot().toarray()[y0:y1, :, :3].astype(np.int16).copy()
    S = scene(P, T)
    lb = [q["lbl"] for q in S.pan]
    for q in S.pan:
        q["lbl"] = []          # sin etiquetas: solo cuenta el dibujo
    try:
        fr = [shot(S, 0.3 + (T - 0.35) * j / 6) for j in range(7)]
    finally:
        for q, l in zip(S.pan, lb):
            q["lbl"] = l
    on = np.mean([(f.max(2) > 22).mean() for f in fr])
    ch = np.mean([(np.abs(a - b).max(2) > 22).mean() for a, b in zip(fr, fr[1:])])
    return float(on), float(ch / max(on, 1e-6))


def audit(P, T):
    """(errores, avisos, tabla): corre toda la receta y mide. Los errores impiden usarla."""
    err, warn, tab = [], [], []
    try:
        S = Scene(P, T)
    except Bad as e:
        return [str(e)], [], []
    except Exception as e:
        return [f"receta invalida: {type(e).__name__}: {str(e)[:140]}"], [], []
    if S.fit < 0.4:
        err.append(f"la escena ocupa demasiado (habria que reducirla a {S.fit * 100:.0f}%): junta las piezas o hazlas menos")
    N = 48
    for pi, q in enumerate(S.pan):
        lab = q["lab"]
        tag = f"[{q['label'] or 'panel ' + str(pi + 1)}] " if len(S.pan) > 1 else ""
        bw, bh = S.s * (q["B"][2] - q["B"][0]), S.s * (q["B"][3] - q["B"][1])
        fill = bw * bh / ((W - 2 * SIDE) * (q["y1"] - q["y0"]))
        if fill < (0.24 if len(S.pan) == 1 else 0.16):   # tira delgada o dibujo chiquito: en el celular no se ve nada
            err.append(f"{tag}la escena se ve chica y vacia (llena {fill * 100:.0f}% de la pantalla vertical): " + (
                "es una tira horizontal; acomoda las piezas en 2 o 3 filas, hazlas mas grandes o agrega el objeto que las contiene" if bw > bh else "ensanchala: piezas mas grandes o el objeto que las contiene"))
        # cada giro con velocidad propia es una "isla"; en un mecanismo real alguien mueve a alguien
        names = set(lab.ids) | {str(k) for k in lab.vars}
        isl = [p["id"] for p in lab.parts if p["type"] in SOLID and str(p.get("style")) != "planet" and not p.get("ghost") and not any(p.get(k) for k in ("mesh", "belt", "shaft", "roll"))
               and any(p.get(k) not in (None, 0, "0") for k in ("spin", "angle")) and not (set(re.findall(r"[A-Za-z_]\w*", f"{p.get('spin')} {p.get('angle')}")) & names)]
        if len(isl) > 1:
            err.append(f"{tag}{', '.join(isl)} giran cada una por su cuenta: en la realidad una mueve a la otra; conecta con mesh, belt o shaft, o calcula el angulo de una con el de la otra (p. ej. si a la da una vuelta b avanza un paso: angle \"30*floor(a.a/360)\")")
        con = [f"{p['id']} {k} {p[k]}" for p in lab.parts for k in ("mesh", "belt", "shaft", "parent") if isinstance(p.get(k), str)]
        tab.append(f"{tag}CONEXIONES: {'; '.join(con) or 'ninguna pieza esta conectada a otra'}")
        hist = {p["id"]: [] for p in lab.parts}
        still = run = 0   # la pausa mas larga seguida (un mecanismo a saltos, como un reloj, es valido)
        prev = None
        for j in range(N):
            t = T * j / (N - 1)
            try:
                env, st = lab.state(t)
            except Bad as e:
                err.append(f"{tag}t={t:.1f}s: {e}")
                return err, warn, tab
            now = []
            for p, o in st:
                vals = {k: v for k, v in o.items() if isinstance(v, (int, float)) and not k.startswith("_")}
                if p["type"] == "shape":
                    vals.update({f"i{n}{k}": it[k] for n, it in enumerate(o["_i"][:40]) for k in ("x", "y", "a", "sc", "al", "w", "h", "r", "a1")})
                vals["al"] = o["_al"]
                hist[p["id"]].append(vals)
                if p["type"] not in ("label", "ground"):
                    now += [v * (60 if k in ("al", "level", "value", "sc", "scale", "k") or k.endswith(("sc", "al")) else 1) for k, v in sorted(vals.items())]
                    if p["type"] == "curve":
                        now += [v for a in o["_p"][::10] for v in a]
            if prev and len(prev) == len(now) and max((abs(a - b) for a, b in zip(prev, now)), default=0) < 0.35:
                run += 1
                still = max(still, run)
            else:
                run = 0
            prev = now
            for ck in lab.checks:
                try:
                    if not ev(ck, env, "checks"):
                        err.append(f"{tag}no se cumple tu propia comprobacion «{ck}» en t={t:.1f}s")
                        return err, warn, tab
                except Bad as e:
                    err.append(f"{tag}{e}")
                    return err, warn, tab
            # piezas solidas encimadas sin estar conectadas
            ds = [(p, o) for p, o in st if p["type"] in SOLID and o["_al"] > 0.5 and str(p.get("style")) != "planet" and not p.get("ghost")]
            for a in range(len(ds)):
                for b in range(a):
                    (p1, o1), (p2, o2) = ds[a], ds[b]
                    d = math.hypot(o1["x"] - o2["x"], o1["y"] - o2["y"])
                    if d < 3:
                        continue   # mismo eje
                    linked = p1.get("mesh") == p2["id"] or p2.get("mesh") == p1["id"]
                    ax = lambda q_: q_.get("shaft") or q_["id"]   # otro plano: engrana con un pinon montado en el eje del otro
                    if any(u.get("mesh") and ax(lab.ids.get(str(u["mesh"]), {"id": ""})) == ax(v) and str(u["mesh"]) != v["id"] for u, v in ((p1, p2), (p2, p1))):
                        continue
                    lim = o1["r"] + o2["r"]
                    if not linked and d < lim - 4:
                        m = f"{tag}{p1['id']} y {p2['id']} se enciman sin estar conectados (distancia {d:.0f}, radios {lim:.0f}); separalos, ponlos en el mismo eje ('shaft') o engranalos ('mesh')"
                        if m.split(" (")[0] not in " ".join(err):
                            err.append(m)
                    elif not linked and "gear" != p1["type"] and p1.get("belt") != p2["id"] and p2.get("belt") != p1["id"] and d < lim + 8 and (p1.get("spin") or p1.get("angle") or p1.get("belt")) and not (p1.get("roll") or p2.get("roll")):
                        m = f"{tag}{p1['id']} toca a {p2['id']} sin conexion: si se tocan una arrastra a la otra al reves; separalas o usa engranes con 'mesh'"
                        if m not in err:
                            err.append(m)
                    elif not linked and p1["type"] == p2["type"] == "gear" and d < lim + o1["m"] * 1.8:
                        m = f"{tag}{p1['id']} casi toca a {p2['id']} pero no esta engranado: usa mesh o separalo"
                        if m not in err:
                            err.append(m)
        if still * T / (N - 1) > max(0.9, 0.28 * T):
            err.append(f"{tag}la escena se queda quieta {still * T / (N - 1):.1f}s seguidos: el movimiento debe durar toda la toma")
        # tabla de movimiento + efecto estroboscopico + piezas rigidas
        for p in lab.parts:
            hs = hist[p["id"]]
            if p["type"] in ("label", "ground") or not hs:
                continue
            rng = lambda k: max(h.get(k, 0) for h in hs) - min(h.get(k, 0) for h in hs)
            bits = []
            da = hs[-1].get("a", 0) - hs[0].get("a", 0)
            if p["type"] in ("gear", "wheel", "piston") and rng("a") > 1:
                bits.append(f"gira {abs(da):.0f} grados en sentido {'horario' if da > 0 else 'antihorario'}")
            if rng("x") + rng("y") > 3:
                bits.append(f"se mueve de ({hs[0]['x']:.0f},{hs[0]['y']:.0f}) a ({hs[-1]['x']:.0f},{hs[-1]['y']:.0f}), recorrido {math.hypot(rng('x'), rng('y')):.0f}px")
            for k, nm in (("level", "nivel"), ("value", "valor"), ("count", "cuenta"), ("on", "encendidos"), ("gap", "separacion entre figuras"), ("size", "tamaño de figuras") if p["type"] == "grid" else ("_", ""), ("shake", "vibracion"), ("rise", "sube"), ("pull", "cuerda jalada"), ("d1", "baja el chico"),
                          ("d2", "sube el grande"), ("s", "avance") if p["type"] in ("flow", "gas") else ("_", ""), ("a", "inclinacion") if p["type"] in ("lever", "shape") else ("_", "")):
                if k != "_" and rng(k) > 1e-3:
                    bits.append(f"{nm} {hs[0].get(k, 0):.2f} -> {hs[-1].get(k, 0):.2f}")
            if p["type"] in ("curve", "walk") or (p["type"] == "shape" and not bits and any(rng(k) > 0.5 for k in hs[0])):
                bits.append("cambia de forma")
            tab.append(f"{tag}{p['id']} ({p['type']}{'/' + str(p.get('kind')) if p.get('kind') else ''}): {'; '.join(bits) or 'fijo'}")
            dt = T / (N - 1)
            if p["type"] in ("gear", "wheel"):
                per = 360.0 / hs[0]["n"] if p["type"] == "gear" else 90.0
                v = max(abs(hs[j + 1]["a"] - hs[j]["a"]) for j in range(N - 1)) / dt / FPS
                if v / per > 0.3:
                    err.append(f"{tag}{p['id']} gira tan rapido que en video se vera quieto o al reves ({v / per:.2f} dientes por cuadro): baja la velocidad {v / per / 0.2:.1f} veces")
            if p["type"] == "flow":
                v = max(abs(hs[j + 1]["s"] - hs[j]["s"]) for j in range(N - 1)) / dt / FPS
                if v > 0.33 * hs[0]["gap"]:
                    err.append(f"{tag}{p['id']}: el flujo va tan rapido que parecera ir al reves; speed maximo {0.3 * hs[0]['gap'] * FPS:.0f} con gap {hs[0]['gap']:.0f}")
            if p["type"] == "link" and p.get("rigid", True) is not False:
                a, b = min(h["len"] for h in hs), max(h["len"] for h in hs)
                if b - a > 0.02 * b + 1:
                    err.append(f"{tag}la barra {p['id']} cambia de largo ({a:.0f} a {b:.0f} px): una barra rigida no se estira; usa 'joint' o 'piston' para calcular la articulacion")
            if p["type"] == "grid":
                w_ = max(h["size"] / max(1.0, h["gap"]) for h in hs)
                if w_ > 1.04:
                    err.append(f"{tag}{p['id']}: las figuras se enciman (size llega a {w_:.2f} veces el gap) y se ve una mancha: size maximo = 0.9 del gap mas chico")
            if p.get("must_move") and not bits:
                err.append(f"{tag}{p['id']} deberia moverse y esta fijo: conectalo (mesh, belt, shaft, spin, expresion)")
        for i in range(len(q["placed"])):
            for k in range(i):
                a, b = q["placed"][i], q["placed"][k]
                if min(a[2], b[2]) - max(a[0], b[0]) > 4 and min(a[3], b[3]) - max(a[1], b[1]) > 4:
                    warn.append(f"{tag}etiquetas encimadas: usa menos etiquetas (max 4) o textos mas cortos")
    if not err:
        ink, mov = visual(P, T)
        tab.append(f"EN PIXELES: el dibujo cubre {ink * 100:.0f}% de la zona; entre momentos cambia {mov * 100:.0f}% de lo dibujado")
        if ink < 0.015:
            err.append(f"la pantalla se ve casi vacia (dibujo {ink * 100:.0f}% de la zona): piezas mas grandes o agrega el objeto que las contiene")
        if mov < 0.035 and mov * ink < 0.008:
            err.append(f"casi no se nota movimiento (cambia {mov * 100:.1f}% de lo dibujado): haz el cambio mas grande; si el cambio real es chico, muestralo con una linea o contorno fijo de antes y una flecha")
    if sum(1 for q in S.pan for p in q["lab"].parts if p["type"] == "label") > 6:
        warn.append("demasiadas etiquetas (max 4)")
    return err, list(dict.fromkeys(warn)), tab
