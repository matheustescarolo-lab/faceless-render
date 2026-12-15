"""Musica original hecha con codigo (sin derechos de autor) para los Shorts de monitos.
Piano + cuerdas + bajo + percusion cinematica que siguen el arco de la historia: cada beat trae su "mood"
(calm, low, build, tense, high) y la musica sube y baja con el. Antes del climax hay un riser y un golpe.
Uso: make(beats=[(start, dur, mood), ...], total, seed) -> np.ndarray estereo float32 a 44.1 kHz."""
from __future__ import annotations

import math
import random

import numpy as np
from scipy.signal import butter, fftconvolve, lfilter

SR = 44100
INTENS = {"calm": 0.35, "low": 0.22, "build": 0.62, "tense": 0.72, "high": 1.0}
# progresiones (grados en la escala menor natural: 0=i, 5=VI, 2=III, 6=VII, 4=v, 3=iv)
PROG = {"calm": [0, 5, 2, 6], "low": [0, 3, 0, 4], "build": [5, 6, 0, 0], "tense": [0, 6, 5, 4], "high": [5, 6, 2, 0]}
MINOR = [0, 2, 3, 5, 7, 8, 10]


def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def chord(root_midi, degree, octave=0):
    notes = [MINOR[(degree + k) % 7] + 12 * ((degree + k) // 7) for k in (0, 2, 4)]
    return [root_midi + n + 12 * octave for n in notes]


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


MOTIF = [[(4, 1), (2, 0.5), (4, 0.5), (5, 1), (4, 0.5), (2, 0.5)], [(0, 1), (2, 0.5), (4, 0.5), (7, 1.5), (None, 0.5)]]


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


def make(beats, total, seed=0):
    rnd = random.Random(seed)
    random.seed(seed); np.random.seed(seed % (2 ** 31))
    root = rnd.choice([57, 55, 60, 62, 52])   # A, G, C, D, E menor
    bpm = rnd.choice([84, 90, 96])
    beat = 60 / bpm
    bar = beat * 4
    n = int((total + 3) * SR)
    mel, harm, low, perc, fx, lead = (np.zeros(n) for _ in range(6))

    def mood_at(t):
        for st, du, mo in beats:
            if st <= t < st + du:
                return mo
        return beats[-1][2] if beats else "calm"

    # intensidad suavizada y primer climax
    first_high = next((st for st, du, mo in beats if mo == "high"), None)
    nb = int(math.ceil(total / bar)) + 1
    for b in range(nb):
        t0 = b * bar
        if t0 > total + 0.5:
            break
        mo = mood_at(t0 + 0.01)
        I = INTENS.get(mo, 0.4)
        deg = PROG.get(mo, PROG["calm"])[b % 4]
        ch = chord(root, deg)
        add(harm, pad([midi_hz(m) for m in ch], bar + 0.8), t0, 0.22 + 0.2 * I)
        # arpegio de piano (corcheas; mas notas cuando sube la intensidad)
        step = beat / 2 if I >= 0.5 else beat
        pat = [0, 1, 2, 1, 2, 3, 2, 1] if I >= 0.5 else [0, 2, 1, 2]
        tones = ch + [ch[0] + 12]
        k = 0
        tt = t0
        while tt < t0 + bar - 1e-6:
            m = tones[pat[k % len(pat)]] + 12
            add(mel, piano(midi_hz(m), 2.2, 0.5 + 0.35 * I + rnd.uniform(-0.06, 0.06)), tt + rnd.uniform(0, 0.012), 0.55)
            k += 1; tt += step
        # melodia (gancho) cuando hay energia: motivo de 8 notas que se repite y se reconoce
        if I >= 0.6:
            motif = MOTIF[b % 2]
            for q, (deg_off, ln) in enumerate(motif):
                if deg_off is None:
                    continue
                m = ch[0] + 24 + MINOR[deg_off % 7] - MINOR[0] + 12 * (deg_off // 7)
                add(lead, bell(midi_hz(m), ln * beat * 1.6, 0.5 + 0.3 * I), t0 + sum(x[1] for x in motif[:q]) * beat, 0.42 + 0.25 * (I - 0.6))
        # bajo
        bn = midi_hz(ch[0] - 12)
        if I >= 0.6:
            for q in range(8):
                nn = int(beat / 2 * SR)
                tq = np.arange(nn) / SR
                add(low, lp(saw(bn, nn), 500) * np.exp(-tq * 6), t0 + q * beat / 2, 0.42)
        else:
            nn = int(bar * SR)
            add(low, np.sin(2 * np.pi * bn * np.arange(nn) / SR) * env_adsr(nn, 0.05, 0.3, 0.7, 0.4), t0, 0.35)
        # percusion
        if I >= 0.6:
            for q in range(4):
                add(perc, kick(), t0 + q * beat, 0.9 if q % 2 == 0 else 0.6)
            add(perc, taiko(), t0, 0.6)
        if I >= 0.9:
            for q in (1, 3):
                add(perc, snare(), t0 + q * beat, 0.55)
            for q in range(8):
                add(perc, hat(), t0 + q * beat / 2, 0.5)
        elif mo == "tense":
            add(perc, taiko(), t0 + beat * 2, 0.5)
    if first_high:
        add(fx, riser(2.2), first_high - 2.2, 0.55)
        add(fx, boom(), first_high, 0.9)
    for st, du, mo in beats:   # golpe suave en cada cambio de escena
        if st > 0.1 and mo != "high":
            add(fx, taiko(0.7), st, 0.25)
    mix_ = reverb(lead, 2.0, 0.35) * 0.8 + reverb(mel, 2.4, 0.35) * 0.9 + reverb(harm, 3.0, 0.4) * 0.7 + low * 0.8 + reverb(perc, 1.2, 0.15) + reverb(fx, 2.0, 0.3)
    mix_ = mix_[: int((total + 0.2) * SR)]
    fade = np.ones(len(mix_))
    fi, fo = int(0.4 * SR), int(1.6 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo)
    mix_ *= fade
    mix_ = np.tanh(mix_ / (np.abs(mix_).max() + 1e-9) * 1.4) * 0.85
    # estereo con un poco de ancho
    d = int(0.012 * SR)
    left = mix_
    right = np.concatenate([np.zeros(d), mix_[:-d]]) * 0.9 + mix_ * 0.1
    return np.stack([left, right], axis=1).astype(np.float32)


if __name__ == "__main__":   # prueba: python music.py out.wav
    import sys
    import wave
    beats = [(0, 4, "low"), (4, 4, "calm"), (8, 6, "build"), (14, 6, "tense"), (20, 8, "high"), (28, 5, "calm")]
    x = make(beats, 33, seed=int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print("ok", x.shape)
