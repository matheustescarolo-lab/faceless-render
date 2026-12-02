"""Direccion de camara sin bpy: parte cada escena en 2-3 tomas con tipos de plano distintos.
render_job la aplica a la camara de la plantilla; compose usa los cortes para los efectos de sonido."""
import hashlib

KINDS = ["wide", "close", "low", "push", "side", "top", "detail", "pull"]
HOOK = ["push", "close", "detail"]


def _h(*a):
    return int(hashlib.md5("|".join(map(str, a)).encode()).hexdigest(), 16)


def shot_plan(T, fps=24, seed="x", scene=0, first=False, n=None):
    """Lista de tomas [{f0, f1, kind}] que cubren 0..T. Toma ~1.6-2.6 s; nunca dos tipos iguales seguidos."""
    secs = T / fps
    if n is None:
        n = 1 if secs < 1.8 else 2 if secs < 4.2 else 3 if secs < 6.5 else 4
    bounds = [0]
    for k in range(1, n):
        jitter = ((_h(seed, scene, "j", k) % 21) - 10) / 100.0  # +-10 % para que no se sienta mecanico
        bounds.append(int(T * (k / n + jitter / n)))
    bounds.append(T)
    shots, prev = [], None
    for k in range(n):
        pool = HOOK if (first and k == 0) else KINDS
        cand = [x for x in pool if x != prev]
        kind = cand[_h(seed, scene, k) % len(cand)]
        shots.append({"f0": bounds[k], "f1": bounds[k + 1], "kind": kind})
        prev = kind
    return shots


def cut_frames(T, fps=24, seed="x", scene=0, first=False):
    return [s["f0"] for s in shot_plan(T, fps, seed, scene, first)[1:]]
