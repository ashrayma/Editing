#!/usr/bin/env python3
"""Cut the creator's VO into lines (best takes only), tighten pauses -> out/vo_reel.wav + out/beats.json."""
import json
import os
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "gambhir_roast"))
from build_vo import fade, mapper, tighten  # noqa: E402
import subprocess  # noqa: E402

SR = 44100
LEAD, GAP, SPEED = 0.12, 0.06, 1.07
# (line id, [(src_start, src_end), ...]) in src/vo_clean.wav seconds
LINES = [
    ("hook", [(1.0, 5.95)]),
    ("proof", [(6.1, 17.8)]),
    ("why", [(17.95, 22.6)]),
    ("foot", [(22.6, 25.45), (29.0, 31.3)]),   # first "zameen dhakka deti hai" take dropped
    ("research", [(31.3, 36.05)]),
    ("gforce", [(37.6, 45.95)]),
    ("perball", [(46.2, 53.52), (54.44, 58.0)]),  # drawn-out "pe" hesitation cut
    ("follow", [(58.7, 66.4)]),
    ("balls", [(66.6, 73.0)]),
    ("total", [(73.3, 79.6)]),
    ("corolla", [(79.7, 87.85)]),
    ("result", [(87.85, 90.7)]),
    ("maza", [(91.5, 95.45), (98.15, 100.3)]),     # "55 Corolla jaada jaada" fumble cut
    ("park", [(100.35, 104.3)]),
    ("injury", [(104.3, 109.94), (122.02, 126.7)]),  # take 1 up to "...ki wajah se", take 2 from "lamba bahar raha"
    ("ask", [(126.9, 130.2)]),
    ("outro", [(131.9, 134.9)]),
]


def main():
    x, sr = sf.read(os.path.join(HERE, "src", "vo_clean.wav"), dtype="float32")
    assert sr == SR
    words = json.load(open(os.path.join(HERE, "src", "vo_words.json")))
    parts, t, beats, wmap = [np.zeros(int(LEAD * SR), np.float32)], LEAD, {}, []
    for lid, rng in LINES:
        s0 = t
        for a, b in rng:
            y, anchors = tighten(x[int(a * SR):int(b * SR)], a, max_gap=0.26, keep=0.14)
            f = mapper(anchors)
            for w in words:
                if a <= w["s"] < b:
                    wmap.append({"line": lid, "w": w["w"], "t": round((t + f(w["s"])) / SPEED, 3)})
            parts.append(fade(y, 8))
            t += len(y) / SR
        beats[lid] = [round(s0, 3), round(t, 3)]
        parts.append(np.zeros(int(GAP * SR), np.float32))
        t += GAP
    out = np.concatenate(parts)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    raw = os.path.join(HERE, "out", "vo_reel_1x.wav")
    sf.write(raw, out, SR, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-af", f"atempo={SPEED}", "-ar", str(SR), "-c:a", "pcm_s16le",
                    os.path.join(HERE, "out", "vo_reel.wav")], check=True)
    beats = {k: [round(v[0] / SPEED, 3), round(v[1] / SPEED, 3)] for k, v in beats.items()}
    t = (t - GAP) / SPEED + GAP
    json.dump({"lines": beats, "vo_end": round(t - GAP, 3), "words": wmap}, open(os.path.join(HERE, "out", "beats.json"), "w"), indent=1, ensure_ascii=False)
    for k, v in beats.items():
        print(f"{k:9} {v[0]:6.2f}-{v[1]:6.2f}")
    print("total", round(t - GAP, 2))


if __name__ == "__main__":
    main()
