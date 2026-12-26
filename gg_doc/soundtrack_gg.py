#!/usr/bin/env python3
"""Score + sound design for "Was Gautam Gambhir Right?" (all synthesised, royalty-free) -> out/soundtrack.wav

    python3 soundtrack_gg.py      (after gen.py has written out/events.json)

The voice track out/vo_full.wav already holds the narration, CTA pickups and the real soundbites. Music follows the
chapters and ducks under every voice; the clips stay muted.
"""
import json
import os
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kohli_countdown"))
sys.path.insert(0, os.path.join(HERE, "..", "doc_video"))
import music  # noqa: E402
import sfx  # noqa: E402
from music import add  # noqa: E402
from soundtrack import A_MINOR, D_MINOR, WARM, arps, norm, pad, pulse, reverb, section, ticker  # noqa: E402

SR = sfx.SR


def load_wav(path):
    with wave.open(path) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if ch == 2:
        x = x.reshape(-1, 2).mean(1)
    if sr != SR:
        n = int(len(x) * SR / sr)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x


def main():
    ev = json.load(open(os.path.join(HERE, "out", "events.json")))
    tl = json.load(open(os.path.join(HERE, "out", "timeline.json")))
    total, lead = ev["total"], ev["lead"]
    ch = {k: v + lead for k, v in tl["chapters"].items()}
    N = int(SR * total)
    m = np.zeros(N)

    def bed(x, t0, t1, fi=1.5, fo=1.5, g=1.0):
        m[:] += section(norm(x[: int((t1 - t0 + 2) * SR)]) * g, t0, total, fi, fo)

    def groove(t0, t1, g=0.58, fi=0.8, fo=1.5):
        bed(norm(music.track(t1 - t0 + 2)) * 0.85 + norm(reverb(arps(WARM, t1 - t0 + 2), 1.5, 0.3)) * 0.25, t0, t1, fi, fo, g)

    def drone(t0, t1, key=D_MINOR, bpm=70, g=0.55, fi=1.0, fo=1.2):
        bed(reverb(pad(key, t1 - t0 + 2, 6.0, 650), 3.0, 0.5) * 0.7 + norm(pulse(t1 - t0 + 2, bpm, lambda t: min(1, t / 20))) * 0.45,
            t0, t1, fi, fo, g)

    def tension(t0, t1, bpm=96, tk=120, g=0.5, fi=1.0, fo=1.0):
        bed(pulse(t1 - t0 + 2, bpm, lambda t: 0.55) * 0.6 + norm(ticker(t1 - t0 + 2, tk)) * 0.35 +
            norm(reverb(pad(A_MINOR, t1 - t0 + 2, 4.0, 900), 2.0, 0.3)) * 0.4, t0, t1, fi, fo, g)

    def warm(t0, t1, g=0.5, fi=1.5, fo=1.5):
        bed(reverb(pad(WARM, t1 - t0 + 2, 4.0, 1600), 2.5, 0.4) * 0.6 + norm(reverb(arps(WARM, t1 - t0 + 2), 1.5, 0.3)) * 0.5,
            t0, t1, fi, fo, g)

    def restless(t0, t1, g=0.5):
        bed(reverb(pad(A_MINOR, t1 - t0 + 2, 5.0, 700), 2.5, 0.45) * 0.7 + norm(pulse(t1 - t0 + 2, 84, lambda t: 0.45)) * 0.4, t0, t1, 1.5, 1.5, g)

    def clean(c):   # clean narration time -> final (same rule as film_gg.T)
        return c + sum(x[1] for x in tl["ins"] if x[0] < c - 1e-6 or abs(x[0] - c) < 1e-6) + lead

    cut = clean(5.0)
    warm(0.0, cut, 0.7, 0.3, 0.1)                              # cold open: swell that dies on the hard cut
    tension(cut, ch["1"], 100, 132, 0.55, 0.05, 1.0)            # hook
    groove(ch["1"], clean(174.9), 0.6)                          # 01 the 2007 / 2011 glory
    tension(clean(174.9), ch["2"], 92, 116, 0.5)                #    the fights
    restless(ch["2"], ch["3"])                                  # 02 superstar culture
    drone(ch["3"], ch["4"], A_MINOR, 76, 0.5)                   # 03 contradiction
    warm(ch["4"], ch["5"], 0.5)                                 # 04 the new coach
    drone(ch["5"], ch["6"], D_MINOR, 66, 0.55)                  # 05 0-3
    tension(ch["6"], ch["7"] - 6.4 - 2.6, 96, 120, 0.5)         # 06 Australia (until the follow CTA)
    warm(ch["7"] - 6.4 - 2.6, ch["7"], 0.55, 0.6, 0.6)          #    CTA 2
    bed(reverb(pad(D_MINOR, 140, 7.0, 600), 3.5, 0.55) * 0.8 + norm(ticker(140, 150)) * 0.25, ch["7"], ch["8"], 1.5, 1.5, 0.52)  # 07 Kohli
    drone(ch["8"], ch["9"], A_MINOR, 70, 0.5)                   # 08 Rohit
    tension(ch["9"], ch["10"], 88, 110, 0.48)                   # 09 business
    tension(ch["10"], ch["11"], 104, 140, 0.5)                  # 10 controversy
    groove(ch["11"], ch["12"], 0.64)                            # 11 trophies
    restless(ch["12"], ch["end"], 0.48)                         # 12 verdict
    warm(ch["end"], total, 0.52, 2.0, 3.0)                      # ending + end screen
    m[int((cut - 0.05) * SR):int((cut + 0.35) * SR)] = 0.0

    vo = np.zeros(N)
    v = load_wav(os.path.join(HERE, "out", "vo_full.wav"))
    i = int(lead * SR)
    vo[i:i + len(v)] = v[: N - i]

    hop = SR // 100
    env = np.abs(vo[: N // hop * hop]).reshape(-1, hop).max(1)
    env = np.convolve(env > 0.03, np.ones(25), "same") > 0
    duck = np.repeat(np.where(env, 0.30, 1.0), hop)
    duck = np.convolve(duck, np.ones(SR // 8) / (SR // 8), "same")
    m[: len(duck)] *= duck
    up = np.ones(N)
    for k, t in ch.items():                                      # chapter breathers: music comes up
        up[int(t * SR):int((t + 1.75) * SR)] = 1.4   # v2: smaller swell, back down before the voice returns
    end_t = tl["ins"][-1][4] + lead
    up[int(end_t * SR):] = 1.5
    up = np.convolve(up, np.ones(SR // 2) / (SR // 2), "same")
    m *= up

    fx = np.zeros(N)
    cache = {}

    def put(name, t, g):
        if name not in cache:
            cache[name] = getattr(sfx, name)()
        add(fx, cache[name], max(0, t), g)

    last = {}
    # v2 sound policy: plain cuts are silent; one soft whoosh at most every 8 s (cards/reveals only); pops/ticks low.
    G = {"whoosh": [("whoosh", -0.12, 0.065)], "tick": [("tick", 0, 0.06)],
         "slam": [("impact", 0, 0.14)], "pop": [("pop", 0, 0.05)], "stamp": [("impact", 0, 0.14)],
         "boom": [("riser", -1.8, 0.12), ("impact", 0, 0.24)], "flip": [("camera_shutter", 0.1, 0.07)],
         "swell": [("riser", -1.5, 0.09), ("impact", 0.05, 0.12)], "click": [("tick", 0, 0.12)], "ding": [("ding", 0, 0.12)]}
    GAP = {"whoosh": 8.0, "pop": 2.0, "tick": 1.0, "slam": 6.0, "stamp": 6.0, "swell": 10.0, "boom": 20.0}
    for t, kind in ev["events"]:
        if kind not in G or t - last.get(kind, -99) < GAP.get(kind, 1.0):
            continue
        if kind == "whoosh" and t - max(last.get("swell", -99), last.get("boom", -99)) < 3.0:
            continue
        last[kind] = t
        for name, off, g in G[kind]:
            put(name, t + off, g)

    mix = vo * 1.0 + m * 0.2 + fx * 0.5
    mix = np.tanh(mix * 1.05) / np.tanh(1.05)
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
    st = np.stack([mix, mix], 1)
    with wave.open(os.path.join(HERE, "out", "soundtrack.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    print(f"soundtrack {total:.1f}s written")


if __name__ == "__main__":
    main()
