"""Pruebas numericas de V_lab: python test_lab.py (sin render). Falla si la fisica deja de cuadrar."""
import math
import sys
import render2d as R
sys.modules.setdefault("render2d", R)
import skia
import lab as L
from mech import gear_path


def area(a, b):
    r = skia.Op(a, b, skia.PathOp.kIntersect_PathOp).computeTightBounds()
    return r.width() * r.height()


def st(lab, t):
    return {p["id"]: o for p, o in lab.state(t)[1]}


# 1 tren de engranes en angulos raros: sin traslape y con la relacion exacta
lb = L.Lab({"parts": [{"type": "gear", "id": "a", "teeth": 13, "m": 12, "spin": 0.5}, {"type": "gear", "id": "b", "teeth": 31, "mesh": "a", "dir": 37},
                      {"type": "gear", "id": "c", "teeth": 17, "mesh": "b", "dir": -64}]}, 6)
w = 0
for i in range(120):
    s = st(lb, i * 0.05)
    P = {k: gear_path(o["x"], o["y"], int(o["n"]), o["r"], o["m"], math.radians(o["a"])) for k, o in s.items()}
    w = max(w, area(P["a"], P["b"]), area(P["b"], P["c"]))
a, b = st(lb, 1), st(lb, 3)
assert abs((b["b"]["a"] - a["b"]["a"]) / (b["a"]["a"] - a["a"]["a"]) + 13 / 31) < 1e-9
assert abs((b["c"]["a"] - a["c"]["a"]) / (b["a"]["a"] - a["a"]["a"]) - 13 / 17) < 1e-9
print("engranes: traslape", round(w, 3)); assert w < 1
# 2 cremallera: avanza r*theta y no se encima con los dientes
for d in (90, -90):
    lb = L.Lab({"parts": [{"type": "gear", "id": "g", "teeth": 16, "m": 16, "x": 0, "y": 0, "angle": "120*sin(t)"}, {"type": "rack", "id": "r", "mesh": "g", "dir": d}]}, 6)
    w = 0
    for i in range(80):
        s = st(lb, i * 0.07); g, r = s["g"], s["r"]; pit = math.pi * g["m"]; sd = r["side"]
        q = skia.Path(); j0 = math.floor((-300 - r["s"]) / pit) - 1; q.moveTo(-400, r["y"] + sd * 60)
        for j in range(j0, j0 + 16):
            cx = r["s"] + (j + .5) * pit
            for dx, dy in ((-.30, 1.15), (-.13, -1), (.13, -1), (.30, 1.15)):
                q.lineTo(cx + dx * pit, r["y"] + sd * dy * g["m"])
        q.lineTo(400, r["y"] + sd * 60); q.close()
        w = max(w, area(gear_path(0, 0, 16, g["r"], g["m"], math.radians(g["a"])), q))
    s0, s1 = st(lb, 0), st(lb, 1.2)
    assert abs(abs(s1["r"]["s"] - s0["r"]["s"]) - s0["g"]["r"] * abs(math.radians(s1["g"]["a"] - s0["g"]["a"]))) < 1e-6
    print("cremallera", d, "traslape", round(w, 2)); assert w < 40
# 3 banda: misma velocidad en la orilla; cruzada invierte el giro
for cr in (False, True):
    lb = L.Lab({"parts": [{"type": "wheel", "id": "a", "r": 150, "x": 0, "y": 0, "spin": .4}, {"type": "wheel", "id": "b", "r": 60, "x": 500, "y": 0, "belt": "a", "cross": cr}]}, 5)
    d = [st(lb, 3)[k]["a"] - st(lb, 1)[k]["a"] for k in "ab"]
    assert abs(d[0] * 150 - d[1] * 60 * (-1 if cr else 1)) < 1e-6
# 4 piston: la biela mide siempre lo mismo y no choca con el ciguenal
lb = L.Lab({"parts": [{"type": "piston", "id": "p", "r": 80, "spin": .5}]}, 5)
for i in range(90):
    o = st(lb, i * .05)["p"]
    assert abs(math.hypot(o["x"] - o["jx"], o["y"] - o["jy"]) - o["L"]) < 1e-6 and o["s"] - o["ph"] / 2 > o["r"] + 30
# 5 prensa conserva volumen, polipasto conserva cuerda, joint respeta barras
lb = L.Lab({"parts": [{"type": "hydraulic", "id": "h", "push": "150*k"}, {"type": "hoist", "id": "q", "strands": 3, "pull": "300*k"},
                      {"type": "wheel", "id": "w", "r": 70, "x": 0, "y": 0, "spin": .4}, {"type": "joint", "id": "j", "a": {"on": "w", "r": 60}, "b": [300, 0], "la": 260, "lb": 150}]}, 5)
for i in range(60):
    s = st(lb, i * .08); h, q, j = s["h"], s["q"], s["j"]
    assert abs(h["d1"] * h["w1"] - h["d2"] * h["w2"]) < 1e-6 and abs(q["pull"] - 3 * q["rise"]) < 1e-6
    assert abs(math.hypot(j["x"] - j["x0"], j["y"] - j["y0"]) - 260) < 1e-6 and abs(math.hypot(j["x"] - j["x1"], j["y"] - j["y1"]) - 150) < 1e-6
# 6 orbita: areas iguales en tiempos iguales (Kepler)
lb = L.Lab({"parts": [{"type": "orbit", "id": "o", "e": .6, "a": 300, "period": 5}]}, 5)
A = []
for i in range(50):
    p, q = st(lb, i * .1)["o"], st(lb, i * .1 + .01)["o"]
    A.append(abs((p["x"] - 500) * (q["y"] - 500) - (q["x"] - 500) * (p["y"] - 500)))
assert (max(A) - min(A)) / max(A) < 0.01
# 7 expresiones: nada de codigo
for bad in ("__import__('os')", "t.__class__", "(lambda: 1)()", "[1][0]", "open('x')", "9**9**9**9", "exec('1')", "'a'*9"):
    try:
        L.ev(bad, {"t": 1.0}); raise SystemExit(f"dejo pasar {bad}")
    except L.Bad:
        pass
# 8 el auditor detecta: barra que se estira, flujo al reves, engrane suelto, escena quieta
def e(x):
    return " ".join(L.audit(x, 4)[0])
assert "cambia de largo" in e({"parts": [{"type": "wheel", "id": "w", "spin": .4}, {"type": "link", "id": "l", "a": {"on": "w", "r": 80}, "b": [800, 500]}]})
assert "al reves" in e({"parts": [{"type": "flow", "id": "f", "path": [[0, 0], [600, 0]], "speed": 2000, "gap": 50}]})
assert "al reves" in e({"parts": [{"type": "gear", "id": "g", "teeth": 30, "spin": .5}]})
assert "no esta engranado" in e({"parts": [{"type": "gear", "id": "a", "teeth": 20, "x": 0, "y": 0, "spin": .2}, {"type": "gear", "id": "b", "teeth": 20, "x": 285, "y": 0}]})
assert "quieta" in e({"parts": [{"type": "shape", "id": "s"}]})
print("OK: todas las pruebas")
