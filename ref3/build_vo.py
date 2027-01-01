#!/usr/bin/env python3
"""Narine reel VO: clean both takes, keep best pieces -> out/vo_reel.wav + out/beats.json.
Source timeline: take 1 (Voice_184818) at 0 s, take 2 (Voice_184937) at +100 s."""
import json, os, sys, subprocess
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "gambhir_roast"))
from build_vo import fade, tighten, CLEAN  # noqa: E402
SR, LEAD, GAP, SPEED, SNAP = 44100, 0.10, 0.07, 1.06, 0.06
T2 = 100.0
LINES = [
    ("hook",     [(1.9, 4.72, .04), (5.80, 9.5, .04)]),     # "12 different leagues" dropped (fact: 11)
    ("changes",  [(9.4, 22.15, .03)]),                       # runs to "…cross karne lage"
    ("never",    [(23.18, 29.45, .03)]),                    # "But in 15…" restart dropped
    ("start",    [(29.3, 32.09, .02), (34.12, 41.45, .03)]),# repeated "West Indian spinner" dropped
    ("twist",    [(41.55, 52.4)]),
    ("ball",     [(52.5, 54.84, .0), (56.6, 57.95, .03), (58.05, 60.45)]),   # first "wahi ball…" dropped, second kept
    ("notdo",    [(T2 + 5.2, T2 + 7.75)]),
    ("follow",   [(T2 + 8.3, T2 + 14.75)]),
    ("comeback", [(T2 + 19.05, T2 + 35.35, .04)]),          # "Narine ne / Narine ne" restart dropped
    ("still",    [(T2 + 35.4, T2 + 39.89, .0)]),            # ends "…8 ke neeche hi" (slip after it dropped)
    ("end",      [(T2 + 41.7, T2 + 46.75, .04), (T2 + 48.45, T2 + 52.7, .04)]),  # "toh aap batao tu…" restart dropped
]
def snap(x, t, r):
    if r <= 0: return t
    i0, i1 = max(0, int((t - r) * SR)), int((t + r) * SR); seg = x[i0:i1]; hop = int(.01 * SR)
    e = [np.sqrt(np.mean(seg[k:k + hop] ** 2)) for k in range(0, len(seg) - hop, hop)]
    return (i0 + int(np.argmin(e)) * hop + hop // 2) / SR
def load(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-af",
                        CLEAN.replace("src/sh.rnnn", os.path.join(HERE, "..", "gambhir_roast", "src", "sh.rnnn")),
                        "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()
def main():
    a, b = load(os.path.join(HERE, "src", "t1.m4a")), load(os.path.join(HERE, "src", "t2.m4a"))
    x = np.zeros(int((T2 + 60) * SR), np.float32); x[:len(a)] = a; x[int(T2 * SR):int(T2 * SR) + len(b)] = b
    sf.write(os.path.join(HERE, "src", "vo_clean.wav"), x, SR)
    parts, t, beats, cuts = [np.zeros(int(LEAD * SR), np.float32)], LEAD, {}, {}
    for lid, rng in LINES:
        s0 = t
        for r in rng:
            p, q, sn = (r + (SNAP,))[:3]
            p, q = snap(x, p, sn), snap(x, q, sn)
            cuts.setdefault(lid, []).append((round(p, 2), round(q, 2)))
            y, _ = tighten(x[int(p * SR):int(q * SR)], p, max_gap=0.24, keep=0.14)
            lv = 20 * np.log10(np.sqrt(np.mean(y[np.abs(y) > 0.02] ** 2)) + 1e-9)   # level of the speech only
            y = np.tanh(y * min(3.2, 10 ** ((-14.5 - lv) / 20)) * 1.1) / np.tanh(1.1)   # even out takes, soft-limit
            parts.append(fade(y, 10)); t += len(y) / SR
        beats[lid] = [s0, t]
        parts.append(np.zeros(int(GAP * SR), np.float32)); t += GAP
    raw = os.path.join(HERE, "out", "vo_reel_1x.wav")
    sf.write(raw, np.concatenate(parts), SR, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-af", f"atempo={SPEED}", "-ar", str(SR),
                    "-c:a", "pcm_s16le", os.path.join(HERE, "out", "vo_reel.wav")], check=True)
    beats = {k: [round(v[0] / SPEED, 3), round(v[1] / SPEED, 3)] for k, v in beats.items()}
    end = (t - GAP) / SPEED
    json.dump({"lines": beats, "vo_end": round(end, 3), "cuts": cuts}, open(os.path.join(HERE, "out", "beats.json"), "w"), indent=1)
    for k, v in beats.items(): print(f"{k:9} {v[0]:6.2f}-{v[1]:6.2f} src {cuts[k]}")
    print("total", round(end, 2))
if __name__ == "__main__": main()
