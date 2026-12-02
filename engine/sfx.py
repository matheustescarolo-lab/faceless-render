"""Efectos de sonido sinteticos (sin licencias): whoosh, impact, thunder, zap, boom, pop, ding.
mix(voice, sr, eventos) -> pista mezclada. Todo con numpy."""
import numpy as np

RNG = np.random.default_rng(7)


def _env(n, a=0.01, d=0.3, sr=48000):
    t = np.arange(n) / sr
    att = np.clip(t / max(a, 1e-4), 0, 1)
    return att * np.exp(-t / max(d, 1e-4))


def _lp(x, k):
    """Pasa bajos simple (promedio movil) con ventana k."""
    k = max(1, int(k))
    c = np.cumsum(np.insert(x, 0, 0.0))
    y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(len(x) - len(y))])


def whoosh(sr, dur=0.45, soft=False):
    n = int(sr * dur); t = np.linspace(0, 1, n)
    noise = RNG.standard_normal(n)
    lo = _lp(noise, 40) ; hi = noise - _lp(noise, 6)
    mixk = np.sin(np.pi * t) ** 2                       # sube y baja
    y = (lo * (1 - t) + hi * t * 0.5) * mixk
    return y / (np.abs(y).max() + 1e-9) * (0.35 if soft else 0.7)


def impact(sr, dur=0.6):
    n = int(sr * dur); t = np.arange(n) / sr
    f = 90 * np.exp(-t * 6) + 40
    body = np.sin(2 * np.pi * np.cumsum(f) / sr) * _env(n, 0.002, 0.18, sr)
    click = _lp(RNG.standard_normal(n), 3) * _env(n, 0.0005, 0.02, sr)
    y = body + 0.6 * click
    return y / (np.abs(y).max() + 1e-9)


def thunder(sr, dur=2.6):
    n = int(sr * dur)
    brown = np.cumsum(RNG.standard_normal(n)); brown -= _lp(brown, 2000)
    crack = (RNG.standard_normal(n) - _lp(RNG.standard_normal(n), 4)) * _env(n, 0.001, 0.08, sr)
    rumble = _lp(brown, 30) * _env(n, 0.02, 0.9, sr) * (1 + 0.4 * np.sin(np.arange(n) / sr * 2 * np.pi * 3))
    y = rumble / (np.abs(rumble).max() + 1e-9) + 0.8 * crack / (np.abs(crack).max() + 1e-9)
    return y / (np.abs(y).max() + 1e-9)


def zap(sr, dur=0.5):
    n = int(sr * dur); t = np.arange(n) / sr
    sq = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 167 * t)) * 0.3
    y = (sq + 0.4 * RNG.standard_normal(n)) * _env(n, 0.002, 0.25, sr) * (0.6 + 0.4 * (RNG.random(n) > 0.5))
    return y / (np.abs(y).max() + 1e-9) * 0.6


def boom(sr, dur=1.2):
    n = int(sr * dur); t = np.arange(n) / sr
    f = 70 * np.exp(-t * 2.5) + 28
    y = np.sin(2 * np.pi * np.cumsum(f) / sr) * _env(n, 0.005, 0.45, sr) + 0.3 * _lp(RNG.standard_normal(n), 20) * _env(n, 0.002, 0.3, sr)
    return y / (np.abs(y).max() + 1e-9)


def pop(sr, dur=0.12):
    n = int(sr * dur); t = np.arange(n) / sr
    f = 900 * np.exp(-t * 25) + 300
    y = np.sin(2 * np.pi * np.cumsum(f) / sr) * _env(n, 0.001, 0.04, sr)
    return y / (np.abs(y).max() + 1e-9) * 0.6


def ding(sr, dur=0.7):
    n = int(sr * dur); t = np.arange(n) / sr
    y = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1318, 1), (2637, 0.35), (3951, 0.15))) * _env(n, 0.002, 0.25, sr)
    return y / (np.abs(y).max() + 1e-9) * 0.5


# volumen relativo de cada efecto contra la voz (dB)
GAIN = {"whoosh": -21, "whoosh_soft": -27, "impact": -10, "thunder": -8, "zap": -16, "boom": -12, "pop": -22, "ding": -20}
MAKE = {"whoosh": whoosh, "whoosh_soft": lambda sr: whoosh(sr, 0.35, True), "impact": impact, "thunder": thunder, "zap": zap,
        "boom": boom, "pop": pop, "ding": ding}


def mix(voice, sr, events):
    """voice: np.float32 mono [-1,1]; events: [(segundos, tipo)]. Devuelve mono mezclado."""
    total = len(voice) + int(sr * 3)
    out = np.zeros(total, dtype=np.float64)
    out[:len(voice)] += voice
    vref = np.sqrt(np.mean(voice[voice != 0] ** 2)) if np.any(voice) else 0.1
    cache, last = {}, {}
    for t, kind in sorted(events):
        if kind not in MAKE:
            continue
        if t - last.get(kind, -9) < 0.25:   # no amontonar el mismo efecto
            continue
        last[kind] = t
        if kind not in cache:
            cache[kind] = MAKE[kind](sr).astype(np.float64)
        s = cache[kind] * vref * 3.0 * (10 ** (GAIN[kind] / 20))
        i = int(max(0, t) * sr)
        j = min(total, i + len(s))
        out[i:j] += s[: j - i]
    peak = np.abs(out).max()
    if peak > 0.98:
        out *= 0.98 / peak
    return out[: len(voice) + int(sr * 0.2)].astype(np.float32)
