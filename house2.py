"""Punchier synthesised house for reels (no samples, no rights issues).

make(path, dur, seed=1, bpm=124): stereo 44.1 kHz WAV. Four-on-the-floor kick with click, offbeat open hats,
16th closed hats, layered clap, sidechained sub bass, detuned supersaw chord stabs and a filter that opens
over the first bars. Usage: python3 house2.py OUT.wav DUR [seed]
"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100


def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def lp(x, fc, o=2): return sosfilt(butter(o, min(fc, SR / 2 - 100), "low", fs=SR, output="sos"), x)
def hp(x, fc, o=2): return sosfilt(butter(o, fc, "high", fs=SR, output="sos"), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)


def make(path, dur, seed=1, bpm=124):
    rng = np.random.default_rng(seed)
    n = int(dur * SR); beat = 60 / bpm; step = beat / 4
    L = np.zeros(n); R = np.zeros(n); side = np.ones(n)
    key = 57                                                     # A minor: Am – F – C – G
    prog = [[0, 3, 7, 12], [-4, 0, 3, 8], [3, 7, 10, 15], [-2, 2, 5, 10]]

    def put(buf, x, at, g=1.0):
        s = int(at * SR)
        if s >= n: return
        e = min(n, s + len(x)); buf[s:e] += x[:e - s] * g

    # kick: pitch drop + click
    kl = int(0.32 * SR); t = np.arange(kl) / SR
    kick = np.sin(2 * np.pi * np.cumsum(48 + 160 * np.exp(-t * 38)) / SR) * np.exp(-t * 7.5)
    kick[:int(0.004 * SR)] += rng.standard_normal(int(0.004 * SR)) * 0.6
    kick = np.tanh(kick * 1.6)
    # clap: three quick noise bursts + short tail
    cl = int(0.25 * SR); t = np.arange(cl) / SR; clap = np.zeros(cl)
    for off in (0, 0.011, 0.022):
        o = int(off * SR); clap[o:] += rng.standard_normal(cl - o) * np.exp(-t[:cl - o] * 40)
    clap += rng.standard_normal(cl) * np.exp(-t * 11) * 0.25
    clap = bp(clap, 900, 6000) * 0.55
    # hats
    hl = int(0.045 * SR); t = np.arange(hl) / SR; chat = hp(rng.standard_normal(hl), 7000) * np.exp(-t * 90) * 0.35
    ol = int(0.2 * SR); t = np.arange(ol) / SR; ohat = hp(rng.standard_normal(ol), 6000) * np.exp(-t * 16) * 0.3

    nsteps = int(dur / step) + 1
    for s in range(nsteps):
        at = s * step; bar = s // 16; pos = s % 16
        if pos % 4 == 0:
            put(L, kick, at); put(R, kick, at)
            ks = int(at * SR); kn = min(n - ks, int(beat * SR))
            if kn > 0: side[ks:ks + kn] = np.minimum(side[ks:ks + kn], 0.25 + 0.75 * np.minimum(1, np.arange(kn) / (0.6 * beat * SR)))
        if pos in (4, 12): put(L, clap, at, 0.9); put(R, clap, at, 1.0)
        if pos % 4 == 2: put(L, ohat, at, 0.7); put(R, ohat, at, 1.0)
        elif pos % 2 == 1: put(L, chat, at, 1.0 if pos % 4 == 1 else 0.6); put(R, chat, at, 0.6 if pos % 4 == 1 else 1.0)

    # sub bass on the offbeats, follows the chord root
    bass = np.zeros(n)
    for s in range(nsteps):
        bar = s // 16; pos = s % 16
        if pos % 4 != 2: continue
        f = mtof(key - 24 + prog[bar % 4][0]); bl = int(step * 1.7 * SR); t = np.arange(bl) / SR
        x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
        put(bass, x * np.minimum(1, t * 300) * np.exp(-t * 4), s * step)
    bass = np.tanh(bass * 1.3) * 0.55

    # supersaw stabs: syncopated pattern, 7 detuned voices, filter opens over the first 4 bars
    stab = np.zeros(n); pattern = (0, 3, 6, 10, 12)
    for s in range(nsteps):
        bar = s // 16; pos = s % 16
        if pos not in pattern: continue
        chord = prog[bar % 4]; sl = int(step * 1.4 * SR); t = np.arange(sl) / SR; x = np.zeros(sl)
        for c in chord:
            f = mtof(key + c)
            for d in (-0.012, -0.007, -0.003, 0, 0.003, 0.007, 0.012):
                x += 2 * ((t * f * (1 + d) + rng.random()) % 1) - 1
        x *= np.minimum(1, t * 400) * np.exp(-t * 7)
        put(stab, x / 20, s * step)
    t_all = np.arange(n) / SR; opening = np.clip(t_all / (4 * 4 * beat), 0, 1)
    stab_dark = lp(stab, 900); stab_bright = lp(stab, 6500)
    stab = stab_dark * (1 - opening) + stab_bright * opening

    # pad underneath
    pad = np.zeros(n)
    for bar in range(int(dur / (16 * step)) + 1):
        chord = prog[bar % 4]; pl = int(16 * step * SR); t = np.arange(pl) / SR
        x = sum(np.sin(2 * np.pi * mtof(key + 12 + c) * t * (1 + 0.0015 * k)) for k, c in enumerate(chord))
        put(pad, x * np.minimum(1, t * 2) * 0.05, bar * 16 * step)

    mus_l = (bass + stab * 0.9 + pad) * side
    mus_r = (bass + np.roll(stab, int(0.011 * SR)) * 0.9 + pad) * side
    L += mus_l; R += mus_r
    # glue: soft clip + normalise
    st = np.stack([L, R], 1); st = np.tanh(st * 0.9)
    st = st / (np.max(np.abs(st)) + 1e-9) * 0.9
    f = int(0.01 * SR); st[:f] *= np.linspace(0, 1, f)[:, None]
    data = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())


if __name__ == "__main__":
    make(sys.argv[1], float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1)
