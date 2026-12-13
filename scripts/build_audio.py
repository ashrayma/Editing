#!/usr/bin/env python3
"""Original ambience (re-cut to match the edit) + synthesized comedic SFX -> mix.wav"""
import sys, wave
import numpy as np
W = sys.argv[1]; SR = 48000
orig = np.fromfile(f"{W}/orig.f32", dtype=np.float32).reshape(-1, 2).mean(1)

# edit timeline (must match build_reel.py): (dur, src_audio_start)
cuts = [(2.2, 4.5), (0.3, None), (2.6, 0.0), (4.0, 6.7), (3.0, 13.4), (2.4, 15.2)]
TOTAL = sum(c[0] for c in cuts); N = int(TOTAL * SR)
bed = np.zeros(N, np.float32); t0 = 0
for dur, ss in cuts:
    n = int(dur * SR); a = int(t0 * SR)
    if ss is not None:
        chunk = orig[int(ss * SR): int(ss * SR) + n].copy()
        f = min(len(chunk), int(.02 * SR)); ramp = np.linspace(0, 1, f)
        chunk[:f] *= ramp; chunk[-f:] *= ramp[::-1]
        bed[a:a + len(chunk)] += chunk
    t0 += dur
bed *= 2.0  # ~ +6 dB, ambience stays under the SFX

rng = np.random.default_rng(1)
def tt(d): return np.arange(int(d * SR)) / SR
def env(n, a=.005, r=.1):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def lowpass(x, k):  # simple moving-average smoothing
    return np.convolve(x, np.ones(k) / k, mode="same")

def gulp():
    t = tt(.13); f = np.linspace(260, 90, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return .5 * np.sin(ph) * np.exp(-t * 22)
def scratch():
    t = tt(.38); n = rng.standard_normal(len(t))
    mod = np.sin(2 * np.pi * 9 * t) ** 2
    x = lowpass(n, 6) * (0.3 + mod); f = 300 + 900 * mod
    x += .4 * np.sin(2 * np.pi * np.cumsum(f) / SR) * mod
    return .45 * x * env(len(t), .003, .08)
def whoosh(d=.45):
    t = tt(d); n = lowpass(rng.standard_normal(len(t)), 14)
    e = np.sin(np.pi * t / d) ** 2
    return .55 * n * e
def boom():  # deep 'vine-boom' style hit
    t = tt(1.0); f = 70 * np.exp(-t * 1.5) + 40
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    x = np.tanh(3.0 * x) + .25 * lowpass(rng.standard_normal(len(t)), 30) * np.exp(-t * 25)
    return .7 * x
def boing():
    t = tt(.45); f = 220 + 180 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 5) + 200 * t
    return .4 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
def pop():
    t = tt(.08); f = np.linspace(900, 300, len(t))
    return .35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 50)
def sad_trombone():
    notes = [(293.7, .34), (277.2, .34), (261.6, .34), (246.9, 1.0)]
    out = []
    for i, (f0, d) in enumerate(notes):
        t = tt(d); vib = 1 + (.03 * np.sin(2 * np.pi * 6 * t) * np.clip(t * 3, 0, 1) if i == 3 else 0)
        ph = 2 * np.pi * np.cumsum(f0 * vib * np.ones(len(t))) / SR
        x = sum(np.sin(k * ph) / k for k in range(1, 9))   # saw-ish brass
        x = lowpass(x, 5) * env(len(t), .03, .08 if i < 3 else .45)
        out.append(x)
    return .22 * np.concatenate(out)

S = {"hook": 0, "freeze": 2.2, "reveal": 2.5, "drink": 5.1, "family": 9.1, "payoff": 12.1}
sfx = [(0.05, pop()), (0.25, gulp()), (0.65, gulp()), (1.05, gulp()), (1.5, gulp()),
       (S["freeze"], scratch()), (S["reveal"] + .15, pop()),
       (S["reveal"] + .7, whoosh(.6)), (S["reveal"] + 1.6, boom()),
       (S["drink"] - .2, whoosh(.35)), (S["drink"], pop()), (S["drink"] + 2.0, boing()),
       (S["family"] - .2, whoosh(.35)), (S["family"] + .8, boing()), (S["family"] + .95, pop()),
       (S["payoff"], pop()), (S["payoff"] + .15, sad_trombone())]
fx = np.zeros(N, np.float32)
for at, x in sfx:
    a = int(at * SR); x = x[: max(0, N - a)]; fx[a:a + len(x)] += x
mix = bed + fx
mix = mix / max(1e-6, np.abs(mix).max()) * 0.89          # peak normalize ~ -1 dBFS
st = np.stack([mix, mix], 1)
with wave.open(f"{W}/mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())
print("audio", TOTAL, "s")
