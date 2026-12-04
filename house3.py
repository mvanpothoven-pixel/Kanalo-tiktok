"""Punchy deep/tech-house loop for short reels, fully synthesised (no samples).
124 BPM, sidechained chord stabs, rolling offbeat bass, claps, open hats, a short riser into an impact.
Variants (key + progression) are picked by seed, so a series of reels doesn't all sound the same.
Usage: python3 house3.py OUT.wav DUR [seed]"""
import sys, wave
import numpy as np
from scipy.signal import lfilter, butter

SR = 44100
BPM = 124
BEAT = 60 / BPM

PROGS = [  # semitone offsets of 4-note voicings, one chord per bar
    [[0, 3, 7, 10], [-4, 0, 3, 7], [-2, 2, 5, 9], [-5, -2, 2, 5]],   # i7 VI III VII  (classic deep house)
    [[0, 3, 7, 10], [5, 8, 12, 15], [-2, 2, 5, 9], [3, 7, 10, 14]],   # i7 iv7 VII III
    [[0, 4, 7, 11], [-3, 0, 4, 7], [2, 5, 9, 12], [-5, -1, 2, 5]],    # Imaj7 vi ii V  (brighter)
    [[0, 3, 7, 10], [0, 3, 7, 10], [-4, 0, 3, 7], [-2, 2, 5, 9]],     # i7 i7 VI VII
]
KEYS = [57, 55, 60, 53, 58]  # A, G, C, F, Bb


def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)


def lowpass(x, fc, order=2):
    b, a = butter(order, min(fc, SR / 2 - 100) / (SR / 2), "low"); return lfilter(b, a, x)


def highpass(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), "high"); return lfilter(b, a, x)


def saw(f, n, det=0.0):
    t = np.arange(n) / SR
    return sum(2 * ((t * f * (1 + d)) % 1) - 1 for d in (-det, 0, det)) / 3


def place(out, sig, t, gain=1.0):
    i = int(t * SR)
    if i >= len(out): return
    j = min(len(out), i + len(sig)); out[i:j] += sig[: j - i] * gain


def make(path, dur, seed=1):
    rng = np.random.default_rng(seed)
    prog = PROGS[seed % len(PROGS)]; key = KEYS[seed % len(KEYS)]
    n = int(dur * SR); t = np.arange(n) / SR
    drums = np.zeros(n); bass = np.zeros(n); stabs = np.zeros(n); fx = np.zeros(n)
    nbeats = int(dur / BEAT) + 1
    riser_start, impact = 10 * BEAT, 12 * BEAT

    # kick
    kl = int(0.32 * SR); kt = np.arange(kl) / SR
    kick = np.sin(2 * np.pi * np.cumsum(48 + 140 * np.exp(-kt * 38)) / SR) * np.exp(-kt * 7.5)
    kick[: int(0.004 * SR)] += rng.standard_normal(int(0.004 * SR)) * 0.4      # click
    # clap: 3 short noise bursts
    cl = int(0.22 * SR); ct = np.arange(cl) / SR; clap = np.zeros(cl)
    for k, off in enumerate((0, 0.011, 0.022)):
        s = int(off * SR); m = cl - s
        clap[s:] += rng.standard_normal(m) * np.exp(-ct[:m] * (60 if k < 2 else 16))
    clap = highpass(lowpass(clap, 6000), 900) * 0.55
    # hats
    hl = int(0.04 * SR); hc = highpass(rng.standard_normal(hl), 7000) * np.exp(-np.arange(hl) / SR * 90) * 0.22
    ol = int(0.16 * SR); ho = highpass(rng.standard_normal(ol), 6000) * np.exp(-np.arange(ol) / SR * 22) * 0.24

    duck = np.ones(n)  # sidechain envelope
    for b in range(nbeats):
        tb = b * BEAT
        if riser_start <= tb < impact and b % 2: pass      # thin the groove during the riser
        else: place(drums, kick, tb, 0.95)
        i = int(tb * SR); m = min(n - i, int(0.22 * SR))
        if m > 0: duck[i:i + m] = np.minimum(duck[i:i + m], 0.25 + 0.75 * (np.arange(m) / m) ** 0.6)
        if b % 2 == 1: place(drums, clap, tb)
        place(drums, ho, tb + BEAT / 2, 0.9 if tb < riser_start or tb >= impact else 0.5)
        for s16 in range(4):
            if s16 != 2: place(drums, hc, tb + s16 * BEAT / 4, (1.0 if s16 == 0 else 0.55) * rng.uniform(0.7, 1.0))

    # rolling bass: offbeat 8ths + a 16th pickup, following the chord root
    for b in range(nbeats):
        tb = b * BEAT; ch = prog[(b // 4) % 4]; root = key - 24 + ch[0]
        for off, ln, oct_ in ((BEAT / 2, BEAT * 0.42, 0), (BEAT * 0.75, BEAT * 0.2, 12 if b % 4 == 3 else 0)):
            nn = int(ln * SR); tt = np.arange(nn) / SR
            f = mtof(root + oct_)
            sig = (np.sin(2 * np.pi * f * tt) * 0.8 + saw(f, nn) * 0.25) * np.minimum(1, tt * 400) * np.exp(-tt * 6)
            place(bass, lowpass(sig, 900), tb + off, 0.55)

    # chord stabs: syncopated pattern per bar, filtered saws
    pattern = [0.0, 0.75, 1.5, 2.5, 3.25]
    for bar in range(int(dur / (4 * BEAT)) + 1):
        ch = prog[bar % 4]
        for p in pattern:
            ts = bar * 4 * BEAT + p * BEAT
            nn = int(0.24 * SR); tt = np.arange(nn) / SR
            sig = sum(saw(mtof(key + 12 + v), nn, 0.004) for v in ch) / len(ch)
            cutoff = 1800 + 2600 * min(1, max(0, (ts - riser_start) / (impact - riser_start))) if ts < impact else 3400
            sig = lowpass(sig, cutoff) * np.exp(-tt * 9) * np.minimum(1, tt * 300)
            place(stabs, sig, ts, 0.5)
    # airy pad underneath (very soft)
    pad = np.zeros(n)
    for bar in range(int(dur / (4 * BEAT)) + 1):
        ch = prog[bar % 4]; nn = int(4 * BEAT * SR); tt = np.arange(nn) / SR
        sig = sum(np.sin(2 * np.pi * mtof(key + v) * tt) for v in ch) / len(ch)
        place(pad, sig * np.minimum(1, tt * 4) * np.minimum(1, (4 * BEAT - tt) * 6), bar * 4 * BEAT, 0.16)

    # riser (noise sweep) + impact
    rl = int((impact - riser_start) * SR); rt = np.arange(rl) / rl
    noise = rng.standard_normal(rl)
    riser = np.concatenate([highpass(lowpass(noise[k:k + 2205], 1500 + 9000 * rt[k]), 400) for k in range(0, rl, 2205)])[:rl]
    place(fx, riser * rt ** 2 * 0.35, riser_start)
    il = int(1.2 * SR); it = np.arange(il) / SR
    boom = np.sin(2 * np.pi * np.cumsum(40 + 60 * np.exp(-it * 10)) / SR) * np.exp(-it * 3.5) * 0.7
    crash = highpass(rng.standard_normal(il), 4000) * np.exp(-it * 3.0) * 0.22
    place(fx, boom + crash, impact)

    mix = drums + bass * duck + stabs * duck + pad * duck + fx
    mix = np.tanh(mix * 1.3) / np.tanh(1.3)                    # glue / soft clip
    fade = int(0.45 * SR); mix[-fade:] *= np.linspace(1, 0, fade) ** 1.5
    mix[: int(0.005 * SR)] *= np.linspace(0, 1, int(0.005 * SR))
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
    st = np.stack([mix, np.roll(mix, 9) * 0.98 + mix * 0.02], 1)  # tiny stereo width
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    make(sys.argv[1], float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1)
