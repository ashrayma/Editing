#!/usr/bin/env python3
"""v2 soundtrack: hook VO + the original VO from the subscribe line, the same underscore (moods remapped), v2 SFX.

    python3 score2.py  ->  out/vo2.wav, out/soundtrack2.wav
"""
import json, os
import numpy as np
import score
from score import SR, build_sfx, music, read_wav, write_wav

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = json.load(open(os.path.join(HERE, "out", "timeline.json")))["sents"]
HT = json.load(open(os.path.join(HERE, "out", "hook_timeline.json")))
CUT_I, GAP = 15, 0.6
BODY0 = OLD[CUT_I]["start"] - 0.3
SHIFT = HT["duration"] + GAP - BODY0
at = lambda i: OLD[i]["start"] + SHIFT  # noqa: E731
score.SECTIONS = [(0.0, "tense", False), (at(15), "tense", False)] + [(s + SHIFT, m, d) for s, m, d in score.SECTIONS if s + SHIFT > at(15) + 1]


def main():
    hook = read_wav(os.path.join(HERE, "out", "hook.wav"))
    body = read_wav(os.path.join(HERE, "out", "vo.wav"))[int(BODY0 * SR):]
    vo = np.concatenate([hook, np.zeros(int(round((HT["duration"] + GAP) * SR)) - len(hook), np.float32), body])
    ev = json.load(open(os.path.join(HERE, "out", "events2.json")))
    total = ev["total"]
    n = int(SR * total)
    v = np.zeros(n, np.float32)
    v[: min(n, len(vo))] = vo[:n]
    m = music(total)[:n]
    fx = build_sfx(total, ev["events"])[:n]
    hop = 441
    env = np.abs(v[: n // hop * hop]).reshape(-1, hop).max(1)
    on = np.convolve(env > 0.03, np.ones(30), "same") > 0
    duck = np.convolve(np.repeat(np.where(on, 0.45, 1.0), hop), np.ones(4410) / 4410, "same")
    m[: len(duck)] *= duck
    bed = m * 0.22 + fx * 0.3
    mix = v / (np.abs(v).max() + 1e-9) * 0.9 + bed
    write_wav(os.path.join(HERE, "out", "soundtrack2.wav"), mix / (np.abs(mix).max() + 1e-9) * 0.92)
    print(f"soundtrack2 {total:.1f}s, {len(ev['events'])} sfx")


if __name__ == "__main__":
    main()
