"""Musica original hecha con codigo (sin derechos de autor) para los Shorts de monitos: UNA CANCION DISTINTA POR VIDEO.
Lo que NO cambia (la identidad): instrumentos acusticos/calidos, una sola tonalidad, tempo y progresion en todo el video, y la
emocion que sube y baja por capas con el "mood" de cada beat (calm, low, build, tense, high), con riser y golpe en el climax.
Lo que cambia siempre (pedido de Matheus, 24/12/2026: "un sound track diferente siempre, similar mas no igual"): estilo
(instrumentos + bateria + bajo + compas), escala, tonalidad, progresion, patron de acompañamiento, tempo y MELODIA propia.
  choose(seed, used) -> receta que no repite las de los videos anteriores (used = recetas ya publicadas, la mas nueva al final)
  make(beats=[(start, dur, mood), ...], total, seed, rec) -> np.ndarray estereo float32 a 44.1 kHz."""
from __future__ import annotations

import math
import random

import numpy as np
from scipy.signal import butter, fftconvolve, lfilter

SR = 44100
INTENS = {"calm": 0.35, "low": 0.22, "build": 0.62, "tense": 0.72, "high": 1.0}
def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, f, order=2):
    b, a = butter(order, min(0.99, f / (SR / 2)), "low")
    return lfilter(b, a, x)


def hp(x, f, order=2):
    b, a = butter(order, min(0.99, f / (SR / 2)), "high")
    return lfilter(b, a, x)


def env_adsr(n, a=0.01, d=0.2, s=0.6, r=0.3):
    t = np.arange(n) / SR
    dur = n / SR
    e = np.where(t < a, t / max(a, 1e-4), np.where(t < a + d, 1 - (1 - s) * (t - a) / max(d, 1e-4), s))
    rel = np.clip((dur - t) / max(r, 1e-4), 0, 1)
    return e * rel


def saw(f, n, phase=0.0):
    t = np.arange(n) / SR
    return 2 * ((f * t + phase) % 1.0) - 1


def piano(f, dur, vel=0.8):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k, amp in enumerate([1, 0.55, 0.3, 0.18, 0.1, 0.06], start=1):
        x += amp * np.sin(2 * np.pi * f * k * t * (1 + 0.0004 * k * k)) * np.exp(-t * (1.6 + 1.1 * k))
    x += 0.08 * np.random.randn(n) * np.exp(-t * 60)   # martillo
    return x * vel * np.clip(t / 0.004, 0, 1)


def bell(f, dur, vel=0.7):
    """pluck/campana brillante para la melodia."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 3)
         + 0.18 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 6))
    return x * np.exp(-t * 2.4) * vel * np.clip(t / 0.003, 0, 1)


def pad(freqs, dur):
    n = int(dur * SR)
    x = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.0, 0.13):
            x += saw(f * 2 ** (det / 12), n, random.random())
    x = lp(x / (len(freqs) * 3), 1400)
    return x * env_adsr(n, 0.6, 0.4, 0.85, 0.7)


def kick(dur=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 45 + 90 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)


def taiko(dur=0.9):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 70 + 40 * np.exp(-t * 18)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    return body + lp(np.random.randn(n), 900) * np.exp(-t * 30) * 0.5


def snare(dur=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    return hp(np.random.randn(n), 1500) * np.exp(-t * 18) * 0.6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * 0.4


def hat(dur=0.08):
    n = int(dur * SR); t = np.arange(n) / SR
    return hp(np.random.randn(n), 7000) * np.exp(-t * 60) * 0.35


def riser(dur=2.0):
    n = int(dur * SR); t = np.arange(n) / SR
    noise = hp(np.random.randn(n), 600) * (t / dur) ** 2
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * (t / dur) ** 2) / SR) * (t / dur) ** 3 * 0.3
    return (noise * 0.4 + tone)


def boom(dur=2.5):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(38 + 50 * np.exp(-t * 6)) / SR) * np.exp(-t * 1.6)
            + lp(np.random.randn(n), 400) * np.exp(-t * 3) * 0.5)


def reverb(x, sec=2.2, mix=0.28):
    n = int(sec * SR)
    ir = np.random.randn(n) * np.exp(-np.arange(n) / SR * (6.9 / sec))
    ir = lp(ir, 5000)
    ir /= np.sqrt((ir ** 2).sum())
    wet = fftconvolve(x, ir)[: len(x)]
    return x * (1 - mix) + wet * mix * 3


def add(buf, x, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    j = min(len(buf), i + len(x))
    buf[max(0, i):j] += gain * x[max(0, -i): j - i]


SCALES = {"menor": [0, 2, 3, 5, 7, 8, 10], "dorico": [0, 2, 3, 5, 7, 9, 10], "mayor": [0, 2, 4, 5, 7, 9, 11]}
# progresiones por escala (grados; sin acordes disminuidos)
PROGS = {"menor": [[0, 5, 2, 6], [0, 3, 5, 4], [5, 6, 0, 0], [0, 5, 3, 4], [0, 6, 5, 6], [0, 2, 6, 3], [5, 2, 6, 0], [0, 4, 5, 2], [3, 0, 5, 6], [0, 2, 5, 3]],
         "dorico": [[0, 3, 0, 6], [0, 3, 6, 2], [0, 6, 3, 0], [0, 2, 3, 6], [6, 3, 0, 0], [0, 4, 3, 3]],
         "mayor": [[0, 4, 5, 3], [0, 5, 3, 4], [3, 0, 4, 5], [5, 3, 0, 4], [0, 2, 3, 4], [0, 3, 5, 4], [0, 1, 5, 3], [3, 4, 5, 0]]}
# acompañamiento: indices sobre las notas del acorde abiertas en 2 octavas (0..5), None = silencio; en corcheas (4/4 = 8, 3/4 = 6)
PATS = {8: [[0, 2, 1, 2, 3, 2, 1, 2], [0, 1, 2, 3, 4, 3, 2, 1], [0, 2, 4, 2, 3, 2, 4, 2], [0, None, 2, 3, None, 2, 4, None], [0, 3, 2, 3, 1, 3, 2, 3],
            [0, 2, 3, 5, 4, 3, 2, 3], [0, None, 3, None, 2, 4, None, 3], [3, 2, 0, 2, 4, 2, 1, 2], [0, 1, 3, 1, 4, 1, 3, 1], [0, 4, 3, None, 2, 4, 3, None]],
        6: [[0, 2, 3, 4, 3, 2], [0, 3, 2, 4, 2, 3], [0, None, 2, 3, 4, 3], [0, 4, 3, 2, 3, 4], [0, 2, 4, 5, 4, 2], [0, None, 3, None, 4, None]]}
# baterias en 16 (o 12) pasos: s = suave (desde "build"), f = llena (climax)
KITS = {"cine": {"kick": ([0, 8], [0, 8, 10]), "snare": ([], [4, 12]), "hat": ([], [0, 2, 4, 6, 8, 10, 12, 14])},
        "vals": {"kick": ([0], [0]), "brush": ([4, 8], [4, 8]), "hat": ([], [2, 4, 6, 8, 10])},
        "madera": {"kick": ([0, 6], [0, 6, 10]), "wood": ([4, 12], [4, 7, 12, 15]), "shaker": (list(range(0, 16, 2)), list(range(16)))},
        "folk": {"kick": ([0, 8], [0, 7, 8]), "clap": ([], [4, 12]), "shaker": ([2, 6, 10, 14], list(range(0, 16, 2)))},
        "electro": {"kick": ([0, 8], [0, 4, 8, 12]), "clap": ([], [4, 12]), "hat": ([2, 6, 10, 14], [2, 6, 10, 14, 15])},
        "lofi": {"kick": ([0, 10], [0, 7, 10]), "wood": ([4, 12], [4, 12]), "hat": ([0, 4, 8, 12], [0, 2, 4, 6, 8, 10, 12, 14])},
        "marcha": {"kick": ([0, 8], [0, 8]), "brush": ([4, 12], [4, 10, 12, 14]), "hat": ([], [2, 6, 10, 14])},
        "tambores": {"taiko": ([0], [0, 6, 8, 14]), "tom": ([10, 14], [3, 10, 11, 12]), "shaker": ([], list(range(0, 16, 2)))}}
# estilo: acompañamiento, melodia, colchon, bateria, bajo, pulsos por compas, tempo, escalas, octava del acompañamiento, swing
STYLES = {"piano": dict(arp="piano", lead="campana", pad="cuerdas", kit="cine", bass="largo", met=4, bpm=(84, 100), esc=("menor",), up=12, sw=0.0),
          "cajita": dict(arp="cajita", lead="flauta", pad="calido", kit="vals", bass="largo", met=3, bpm=(104, 126), esc=("menor", "mayor"), up=24, sw=0.0),
          "marimba": dict(arp="marimba", lead="kalimba", pad="calido", kit="madera", bass="salto", met=4, bpm=(98, 114), esc=("dorico", "mayor"), up=12, sw=0.0),
          "guitarra": dict(arp="guitarra", lead="flauta", pad="cuerdas", kit="folk", bass="quinta", met=4, bpm=(88, 104), esc=("mayor", "menor"), up=0, sw=0.0),
          "sinte": dict(arp="pluck", lead="sinte", pad="cuerdas", kit="electro", bass="octavas", met=4, bpm=(100, 116), esc=("menor", "dorico"), up=12, sw=0.0),
          "lofi": dict(arp="rhodes", lead="kalimba", pad="calido", kit="lofi", bass="sincopa", met=4, bpm=(74, 88), esc=("dorico", "menor"), up=0, sw=0.16),
          "pizzicato": dict(arp="pizz", lead="clarinete", pad="cuerdas", kit="marcha", bass="quinta", met=4, bpm=(104, 122), esc=("menor", "mayor"), up=12, sw=0.0),
          "epico": dict(arp="arco", lead="corno", pad="cuerdas", kit="tambores", bass="largo", met=4, bpm=(90, 106), esc=("menor", "dorico"), up=0, sw=0.0)}


def choose(seed, used=()):
    """receta nueva: el estilo no sale en los 5 anteriores, ni la progresion/patron/tonalidad/tempo del ultimo; la combinacion nunca se repite."""
    used = [u or {"style": "piano"} for u in used]      # los videos viejos eran todos de piano
    rnd = random.Random(f"monitos-{seed}")
    last = used[-1] if used else {}
    sig = {(u.get("style"), str(u.get("prog")), str(u.get("pat"))) for u in used}
    recent = [u.get("style") for u in used[-5:]]
    for k in range(400):
        st = rnd.choice([x for x in STYLES if x not in recent] or list(STYLES)); S = STYLES[st]; esc = rnd.choice(S["esc"])
        r = {"style": st, "esc": esc, "prog": rnd.choice(PROGS[esc]), "pat": rnd.choice(PATS[S["met"] * 2]), "root": rnd.choice(range(50, 62)),
             "bpm": rnd.randint(*S["bpm"]), "mel": rnd.randint(1, 10 ** 6)}
        near = r["prog"] in [u.get("prog") for u in used[-6:]] or r["pat"] in [u.get("pat") for u in used[-4:]] or r["root"] == last.get("root") \
            or abs(r["bpm"] - last.get("bpm", 0)) < 4
        if (st, str(r["prog"]), str(r["pat"])) not in sig and (not near or k > 300):
            return r
    return r


# ---------- instrumentos ----------
def _t(dur):
    return np.arange(int(dur * SR)) / SR


def cajita(f, dur, v):
    t = _t(max(dur, 1.6)); return v * (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + 0.32 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 7) + 0.14 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16)) * np.clip(t / 0.002, 0, 1)


def marimba(f, dur, v):
    t = _t(1.1); return v * 1.25 * (np.sin(2 * np.pi * f * t) * np.exp(-t * 6.5) + 0.28 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 20) + 0.08 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 50)) * np.clip(t / 0.002, 0, 1)


def kalimba(f, dur, v):
    t = _t(max(dur, 1.4)); return v * (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.4) + 0.22 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 6) + 0.20 * np.sin(2 * np.pi * f * 5.9 * t) * np.exp(-t * 28)) * np.clip(t / 0.002, 0, 1)


def cuerda(f, dur, v, damp=0.996, bright=3200):
    """cuerda pulsada (Karplus-Strong) afinada con retardo fraccionario."""
    n = int(dur * SR); P = SR / f; N = int(P - 0.25); a = P - N; ex = np.zeros(n); m = min(n, N + 1); ex[:m] = np.random.uniform(-1, 1, m); ex = lp(ex, bright)
    den = np.zeros(N + 2); den[0] = 1.0; den[N] = -damp * (1 - a) if a < 1 else 0.0; den[N + 1] = -damp * min(a, 1.0)
    y = lfilter([1.0], den, ex); y = hp(y, 60); return v * 0.9 * y / (np.abs(y).max() + 1e-9) * np.clip((dur - np.arange(n) / SR) / 0.08, 0, 1)


def guitarra(f, dur, v):
    return cuerda(f, 2.0, v, 0.996, 2600)


def pizz(f, dur, v):
    x = cuerda(f, 0.55, v, 0.975, 1900); t = np.arange(len(x)) / SR; return x * np.exp(-t * 4) * 1.15


def rhodes(f, dur, v):
    t = _t(max(dur, 1.8)); m = np.sin(2 * np.pi * f * t) * 1.3 * v * np.exp(-t * 3); tine = 0.10 * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t * 18)
    return v * (np.sin(2 * np.pi * f * t + m) + tine) * np.exp(-t * 1.7) * (1 + 0.12 * np.sin(2 * np.pi * 4.6 * t)) * np.clip(t / 0.005, 0, 1)


def pluck(f, dur, v):
    t = _t(0.75); return v * 0.75 * sum(np.sin(2 * np.pi * f * k * t) / k * np.exp(-t * (3.5 + 3.4 * k)) for k in range(1, min(14, int(9000 / f) + 1))) * np.clip(t / 0.003, 0, 1)


def _vib(f, t, d=0.0035, r=5.2):
    return 2 * np.pi * np.cumsum(f * (1 + d * np.sin(2 * np.pi * r * t) * np.clip((t - 0.18) / 0.25, 0, 1))) / SR


def flauta(f, dur, v):
    t = _t(dur * 1.05 + 0.1); p = _vib(f, t); x = np.sin(p) + 0.22 * np.sin(2 * p) + 0.07 * np.sin(3 * p) + 0.05 * lp(np.random.randn(len(t)), 3500); return v * 0.8 * x * env_adsr(len(t), 0.06, 0.15, 0.8, 0.16)


def clarinete(f, dur, v):
    t = _t(dur * 0.95 + 0.08); p = _vib(f, t, 0.002); x = np.sin(p) + 0.42 * np.sin(3 * p) + 0.18 * np.sin(5 * p) + 0.06 * np.sin(7 * p); return v * 0.6 * lp(x, 3800) * env_adsr(len(t), 0.03, 0.12, 0.8, 0.10)


def corno(f, dur, v):
    t = _t(dur * 1.05 + 0.15); p = _vib(f, t, 0.002, 4.5); x = sum(np.sin(k * p) / k ** 1.25 for k in range(1, 9)); return v * 0.62 * lp(x, 1500) * env_adsr(len(t), 0.09, 0.25, 0.8, 0.22)


def sinte(f, dur, v):
    t = _t(dur + 0.15); x = sum(np.sin(2 * np.pi * f * 2 ** (d / 12) * k * t) / k for d in (-0.07, 0.07) for k in range(1, min(11, int(8000 / f) + 1))); return v * 0.42 * lp(x, 2600) * env_adsr(len(t), 0.02, 0.2, 0.65, 0.18)


def arco(f, dur, v):
    n = int(0.30 * SR); x = sum(saw(f * 2 ** (d / 12), n, random.random()) for d in (-0.09, 0.0, 0.10)); return v * 0.42 * lp(x, 2400) * env_adsr(n, 0.018, 0.10, 0.45, 0.12)


INST = {"piano": lambda f, d, v: piano(f, 1.8, v), "campana": bell, "cajita": cajita, "marimba": marimba, "kalimba": kalimba, "guitarra": guitarra, "pizz": pizz, "rhodes": rhodes,
        "pluck": pluck, "flauta": flauta, "clarinete": clarinete, "corno": corno, "sinte": sinte, "arco": arco}


def calido(freqs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * f * 2 ** (d / 12) * t + random.random() * 6) + 0.18 * np.sin(4 * np.pi * f * t) for f in freqs for d in (-0.06, 0.07)); return x / len(freqs) * 0.42 * env_adsr(n, 0.7, 0.4, 0.85, 0.8)


def shaker():
    t = _t(0.09); return hp(np.random.randn(len(t)), 5000) * np.sin(np.pi * np.clip(t / 0.09, 0, 1)) ** 1.5 * 0.22


def wood():
    t = _t(0.12); return (np.sin(2 * np.pi * 820 * t) + 0.5 * np.sin(2 * np.pi * 1330 * t)) * np.exp(-t * 55) * 0.40


def clap():
    t = _t(0.25); e = sum(np.where(t >= d, np.exp(-(t - d) * 70), 0) for d in (0, 0.011, 0.023)) + np.exp(-t * 16) * 0.5; return lp(hp(np.random.randn(len(t)), 900), 6000) * e * 0.26


def brush():
    t = _t(0.28); return lp(hp(np.random.randn(len(t)), 1800), 7500) * np.exp(-t * 14) * np.clip(t / 0.012, 0, 1) * 0.30


def tom():
    t = _t(0.6); return np.sin(2 * np.pi * np.cumsum(105 + 45 * np.exp(-t * 20)) / SR) * np.exp(-t * 7) * 0.8


DRUM = {"kick": (kick, 0.75), "snare": (snare, 0.32), "hat": (hat, 0.26), "shaker": (shaker, 0.5), "wood": (wood, 0.40), "clap": (clap, 0.55), "brush": (brush, 0.45), "taiko": (taiko, 0.62), "tom": (tom, 0.42)}


def melody(rec, met):
    """tema propio de 4 compases (A A' B A''): ritmo que se repite, notas del acorde en los tiempos fuertes y paso por grado en los debiles."""
    rnd = random.Random(rec["mel"]); sc = SCALES[rec["esc"]]; R4 = [[2, 1, 1], [1, 1, 2], [1.5, 0.5, 2], [1, 0.5, 0.5, 1, 1], [3, 1], [1.5, 1.5, 1], [0.5, 0.5, 1, 2], [2, 1.5, 0.5]]; R3 = [[2, 1], [1, 1, 1], [1.5, 0.5, 1], [3], [1, 2], [0.5, 0.5, 2]]
    R = R4 if met == 4 else R3; ra = rnd.choice(R); rb = rnd.choice([r for r in R if r != ra]); out = []; g = rnd.choice([2, 4, 4, 7]); dirs = [rnd.choice([-1, 1]) for _ in range(8)]
    for b, deg in enumerate(rec["prog"]):
        pos = 0.0; tones = [d for o in (-7, 0, 7, 14) for d in (deg + o, deg + o + 2, deg + o + 4)]
        for i, d in enumerate(rb if b == 2 else ra):
            if pos == int(pos) and (int(pos) % 2 == 0 or d >= 1):
                g = min(tones, key=lambda x: abs(x - (g + dirs[(i + 3 * (b == 2)) % 8] * rnd.choice([1, 2]))) + (3 if x == g and i else 0) + 4 * max(0, x - 10) + 4 * max(0, 0 - x))
            else:
                g += dirs[(i + b) % 8] if 0 <= g + dirs[(i + b) % 8] <= 10 else -dirs[(i + b) % 8]
            out.append((b, pos, d, rec["root"] + 12 + sc[g % 7] + 12 * (g // 7))); pos += d
    return out


def make(beats, total, seed=0, rec=None):
    rec = rec or choose(seed); S = STYLES[rec["style"]]; met = S["met"]
    rnd = random.Random(seed); random.seed(seed); np.random.seed(seed % (2 ** 31))
    first_high = next((st for st, du, mo in beats if mo == "high" and st > 6), None)      # el climax, no un gancho que ya arranca arriba
    bpm = float(rec["bpm"])
    if first_high:      # ajuste minimo del tempo para que el climax caiga justo al empezar un compas
        k = max(1, round(first_high / (60 / bpm * met))); b2 = 60 * met * k / first_high
        bpm = b2 if abs(b2 / bpm - 1) < 0.09 else bpm
    beat = 60 / bpm; bar = beat * met; n = int((total + 4) * SR); L = {k: np.zeros(n) for k in ("arp", "harm", "low", "perc", "fx", "lead")}
    sc = SCALES[rec["esc"]]; root = rec["root"]

    def inten(t):
        for st, du, mo in beats:
            if st <= t < st + du:
                return INTENS.get(mo, 0.4)
        return INTENS.get(beats[-1][2], 0.35) if beats else 0.35
    nb = int(math.ceil(total / bar)) + 1; raw = [sum(inten((b + q / 4) * bar) for q in range(4)) / 4 for b in range(nb)]; lev = []
    for b in range(nb):                    # intensidad suavizada por compas; al climax se llega de golpe (ahi pega el boom)
        prev = lev[-1] if lev else raw[0]; lev.append(raw[b] if raw[b] >= 0.95 else prev + (raw[b] - prev) * 0.6)
    theme = melody(rec, met); arp, lead = INST[S["arp"]], INST[S["lead"]]; cache = {}; prev_v = None

    def play(inst, m, d, v):               # las notas iguales se calculan una sola vez
        k = (inst, m, round(d, 2), round(v * 12)); cache[k] = cache[k] if k in cache else inst(midi_hz(m), d, round(v * 12) / 12); return cache[k]
    for b in range(nb):
        t0 = b * bar
        if t0 > total + 0.5:
            break
        I, deg = lev[b], rec["prog"][b % 4]; ch = [root + sc[(deg + k) % 7] + 12 * ((deg + k) // 7) for k in (0, 2, 4)]
        inv = [sorted([ch[0] + a, ch[1] + c, ch[2] + e]) for a in (-12, 0, 12) for c in (-12, 0, 12) for e in (-12, 0, 12)]; v0 = prev_v or [root, root + 4, root + 7]
        prev_v = min((x for x in inv if x[2] - x[0] <= 12), key=lambda x: sum(abs(p - q) for p, q in zip(x, v0)) + 0.5 * abs(sum(x) / 3 - root - 5)); P = calido if S["pad"] == "calido" else pad
        add(L["harm"], P([midi_hz(m) for m in prev_v], bar + 0.8), t0, 0.15 + 0.15 * I)
        base = ch if ch[0] - root < 9 else [m - 12 for m in ch]; tones = base + [m + 12 for m in base]
        for q, ix in enumerate(rec["pat"]):
            if ix is None or (I < 0.27 and q % 2):       # en lo mas triste respira: la mitad de las notas
                continue
            sw = S["sw"] * beat / 2 if q % 2 else 0.0; add(L["arp"], play(arp, tones[ix] + S["up"], beat / 2, (0.44 + 0.34 * I) * (1.0 if q % 2 == 0 else 0.85)), t0 + q * beat / 2 + sw + rnd.uniform(0, 0.006), 0.5)
            if S["arp"] in ("pluck", "arco") and I >= 0.6 and q % 2 == 0:
                add(L["arp"], play(arp, tones[ix] + S["up"], beat / 2, 0.40), t0 + (q + 0.5) * beat / 2, 0.42)
        r = base[0] - 12 if base[0] - 12 >= 36 else base[0]
        if I >= 0.45:                      # bajo
            fig = {"largo": [(0, met, 0)], "quinta": [(0, 1.8, 0), (2, 1.8, 7)], "salto": [(0, 1.3, 0), (1.5, 0.45, 0), (2.5, 1.2, 7)], "octavas": [(q / 2, 0.42, 12 * (q % 2)) for q in range(met * 2)], "sincopa": [(0, 1.4, 0), (1.75, 0.7, 0), (2.5, 1.3, 7)]}[S["bass"]]
            for p, d, iv in fig:
                nn = int(d * beat * SR); f = midi_hz(r + iv); tt = np.arange(nn) / SR; add(L["low"], (np.sin(2 * np.pi * f * tt) + 0.22 * np.sin(4 * np.pi * f * tt) + 0.08 * np.sin(6 * np.pi * f * tt)) * env_adsr(nn, 0.02, 0.25, 0.75, 0.10), t0 + p * beat, 0.20 + 0.24 * cl01(I))
        if I >= 0.55:                      # bateria: suave en la subida, llena en el climax
            for name, (soft, full) in KITS[S["kit"]].items():
                fn, g = DRUM[name]
                for q in (full if I >= 0.85 else soft):
                    add(L["perc"], fn(), t0 + q * beat / 4 + (S["sw"] * beat / 2 if q % 4 == 2 else 0), g * (0.55 + 0.45 * cl01((I - 0.5) * 2)) * (1.0 if q % 4 == 0 else 0.75))
        full = I >= 0.85
        if full or (0.3 <= I and b % 4 in (0, 1) and b >= 2):   # el tema se insinua bajito y en el climax sale completo
            for bb, p, d, m in theme:
                if bb == b % 4:
                    add(L["lead"], play(lead, m, d * beat, 0.62 if full else 0.36), t0 + p * beat, 0.40 if full else 0.26)
                    if full and b % 8 >= 4:
                        add(L["lead"], play(lead, m + 12, d * beat, 0.30), t0 + p * beat, 0.18)
    if first_high:
        add(L["fx"], riser(2.0), first_high - 2.0, 0.30); add(L["fx"], boom(), first_high, 0.50)
    end = nb * bar if nb * bar < total else total - 1.6   # acorde final que se apaga: la cancion cierra, no se corta
    for m in ([root - 12, root, root + 7, root + 12]):
        add(L["arp"], play(arp, m + S["up"], 1.5, 0.5), max(0, end), 0.35)
    m_ = int((total + 0.2) * SR); PAN = {"arp": -0.22, "harm": 0.0, "low": 0.0, "perc": 0.05, "fx": 0.0, "lead": 0.20}; REV = {"arp": (2.2, 0.30, 1.0), "harm": (3.0, 0.40, 0.62), "low": (0, 0, 0.72), "perc": (1.0, 0.12, 0.8), "fx": (2.0, 0.3, 1.0), "lead": (2.2, 0.36, 0.95)}; out = np.zeros((m_, 2))
    for k, x in L.items():
        x = x[:m_]; sec, wet, g = REV[k]
        for c, s in ((0, -1), (1, 1)):     # reverb distinta por oido: ancho de verdad
            out[:, c] += (reverb(x, sec, wet) if sec else x) * g * (1 + s * PAN[k])
    fi, fo = int(0.35 * SR), int(1.6 * SR); fade = np.ones(m_); fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo) ** 1.3
    w = int(1.6 * SR); cs = np.cumsum(np.concatenate([np.zeros(w), (out ** 2).mean(1), np.zeros(w)])); env = np.sqrt(np.maximum((cs[2 * w:] - cs[:-2 * w]) / (2 * w), 1e-12))[:m_]
    ref = np.percentile(env, 95) + 1e-9; out = out * (np.clip(env / ref, 0.10, 1.0) ** -0.42)[:, None]      # nivela: lo suave se oye en el celular y el climax sigue siendo lo mas fuerte
    out = hp(out.T, 32).T * fade[:, None]; out = out / (np.abs(out).max() + 1e-9) * 0.9; return (np.tanh(out * 1.25) / np.tanh(1.25) * 0.82).astype(np.float32)


def cl01(v):
    return max(0.0, min(1.0, v))


if __name__ == "__main__":   # prueba: python music.py out.wav [semilla] [estilo]
    import sys
    import wave
    beats = [(0, 4, "low"), (4, 4, "calm"), (8, 6, "build"), (14, 6, "tense"), (20, 8, "high"), (28, 5, "calm")]; sd = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    x = make(beats, 33, sd, choose(sd, [{"style": s} for s in STYLES if s != sys.argv[3]][-7:]) if len(sys.argv) > 3 else None)
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    print("ok", x.shape)
