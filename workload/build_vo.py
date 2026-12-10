#!/usr/bin/env python3
"""Cut the creator's VO into lines (best takes only), tighten pauses -> out/vo_reel.wav + out/beats.json."""
import json
import os
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "gambhir_roast"))
from build_vo import fade, tighten  # noqa: E402

SR = 44100
LEAD, GAP = 0.15, 0.12
# (line id, [(src_start, src_end), ...]) in src/vo_clean.wav seconds
LINES = [
    ("hook", [(1.0, 5.95)]),
    ("proof", [(6.1, 17.8)]),
    ("why", [(17.95, 22.6)]),
    ("foot", [(22.6, 25.45), (29.0, 31.3)]),   # first "zameen dhakka deti hai" take dropped
    ("research", [(31.3, 36.05)]),
    ("gforce", [(37.6, 45.95)]),
    ("perball", [(46.2, 58.0)]),
    ("follow", [(58.7, 66.4)]),
    ("balls", [(66.6, 73.0)]),
    ("total", [(73.3, 79.6)]),
    ("corolla", [(79.7, 87.85)]),
    ("result", [(87.85, 90.7)]),
    ("maza", [(91.5, 100.3)]),
    ("park", [(100.35, 104.3)]),
    ("injury", [(114.9, 126.7)]),              # aborted first take (104.3-114.9) dropped
    ("ask", [(126.9, 130.2)]),
    ("outro", [(131.9, 134.9)]),
]


def main():
    x, sr = sf.read(os.path.join(HERE, "src", "vo_clean.wav"), dtype="float32")
    assert sr == SR
    parts, t, beats = [np.zeros(int(LEAD * SR), np.float32)], LEAD, {}
    for lid, rng in LINES:
        s0 = t
        for a, b in rng:
            y, _ = tighten(x[int(a * SR):int(b * SR)], a)
            parts.append(fade(y, 8))
            t += len(y) / SR
        beats[lid] = [round(s0, 3), round(t, 3)]
        parts.append(np.zeros(int(GAP * SR), np.float32))
        t += GAP
    out = np.concatenate(parts)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    sf.write(os.path.join(HERE, "out", "vo_reel.wav"), out, SR, subtype="PCM_16")
    json.dump({"lines": beats, "vo_end": round(t - GAP, 3)}, open(os.path.join(HERE, "out", "beats.json"), "w"), indent=1)
    for k, v in beats.items():
        print(f"{k:9} {v[0]:6.2f}-{v[1]:6.2f}")
    print("total", round(t - GAP, 2))


if __name__ == "__main__":
    main()
