#!/usr/bin/env python3
"""Soundtrack: edited VO + a soft underscore (moods follow the story) + SFX, VO-ducked.  -> out/soundtrack.wav"""
import json, os, sys
import numpy as np
R = "/home/user/Editing/rohit_doc"
sys.path.insert(0, R)
import score as S  # rohit_doc/score.py: music(), build_sfx(), read_wav(), write_wav()

HERE = os.path.dirname(os.path.abspath(__file__))
S.SECTIONS = [(0.0, "tense", False), (36.3, "rise", False), (40.7, "warm", False), (74.1, "tense", False), (84.6, "warm", False),
              (113.3, "rise", True), (146.4, "tense", False), (152.9, "sad", False), (172.5, "rise", True), (188.8, "warm", False),
              (217.2, "tense", False), (245.1, "sad", False), (252.8, "warm", False), (273.2, "tense", False), (300.9, "sad", False),
              (314.7, "warm", False), (330.3, "rise", False)]


def main():
    ev = json.load(open(os.path.join(HERE, "out", "events.json")))
    total = ev["total"]
    n = int(S.SR * total)
    vo = S.read_wav(os.path.join(HERE, "out", "vo.wav"))
    v = np.zeros(n, np.float32)
    v[: min(n, len(vo))] = vo[:n]
    m = S.music(total)[:n]
    fx = S.build_sfx(total, ev["events"])[:n]
    hop = 441
    env = np.abs(v[: n // hop * hop]).reshape(-1, hop).max(1)
    on = np.convolve(env > 0.03, np.ones(30), "same") > 0
    duck = np.convolve(np.repeat(np.where(on, 0.42, 1.0), hop), np.ones(4410) / 4410, "same")
    m[: len(duck)] *= duck
    mix = v / (np.abs(v).max() + 1e-9) * 0.9 + m * 0.2 + fx * 0.28
    S.write_wav(os.path.join(HERE, "out", "soundtrack.wav"), mix / (np.abs(mix).max() + 1e-9) * 0.92)
    print(f"soundtrack {total:.1f}s, {len(ev['events'])} sfx")


if __name__ == "__main__":
    main()
