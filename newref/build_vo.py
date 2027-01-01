#!/usr/bin/env python3
"""Best takes from src/vo_clean.wav -> out/vo_reel.wav + out/beats.json (Kohli x Gambhir gag-order reel)."""
import json, os, sys, subprocess
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "gambhir_roast"))
from build_vo import fade, tighten  # noqa: E402

SR = 44100
LEAD, GAP, SPEED = 0.12, 0.06, 1.07
SNAP = 0.12
# (line id, [(src_start, src_end), ...]) in src/vo_clean.wav seconds
LINES = [
    # take 4 "Last press conference mein Gautam Gambhir" + take 1 "ne ishaaron-ishaaron mein Virat ko" + take 4 "so-called great captain bol diya"
    ("hook", [(10.0, 11.97, .02), (3.70, 5.06, .02), (13.04, 14.98, .04)]),
    ("board", [(15.0, 22.72)]),
    ("problem", [(22.7, 25.85), (29.7, 41.98, .05), (46.38, 49.3, .05)]),  # "mic ke saamne… aawaz" fumble + "ye do shabd… controversy" restart cut
    ("history", [(50.2, 58.0)]),
    ("follow", [(62.0, 69.3)]),
    ("apology", [(91.3, 103.7, .04)]),                     # take 2 (scripted "yaad karo… reports ke hisaab se"); take 1 flat claim + false starts dropped
    ("why", [(103.76, 104.06, .03), (106.2, 108.9, .05), (117.0, 118.5)]),  # "Kyun?" + take 1 "kyunki… aane wala hai" + take 2 "2027 World Cup"
    ("wc", [(119.3, 142.45), (143.25, 146.0)]),       # "aur is…" restart cut
    ("end", [(153.0, 159.3)]),
]


def snap(x, t, r=SNAP):
    """Move a cut to the quietest 10 ms frame within ±r s."""
    i0, i1 = int((t - r) * SR), int((t + r) * SR)
    i0 = max(i0, 0); seg = x[i0:i1]
    hop = int(0.01 * SR)
    e = [np.sqrt(np.mean(seg[k:k + hop] ** 2)) for k in range(0, len(seg) - hop, hop)]
    return (i0 + int(np.argmin(e)) * hop + hop // 2) / SR


def main():
    x, sr = sf.read(os.path.join(HERE, "src", "vo_clean.wav"), dtype="float32")
    assert sr == SR
    parts, t, beats, cuts = [np.zeros(int(LEAD * SR), np.float32)], LEAD, {}, {}
    for lid, rng in LINES:
        s0 = t
        for r in rng:
            a, b, sn = (r + (SNAP,))[:3]
            a, b = snap(x, a, sn), snap(x, b, sn)
            cuts.setdefault(lid, []).append((round(a, 2), round(b, 2)))
            y, _ = tighten(x[int(a * SR):int(b * SR)], a, max_gap=0.26, keep=0.14)
            parts.append(fade(y, 8)); t += len(y) / SR
        beats[lid] = [round(s0, 3), round(t, 3)]
        parts.append(np.zeros(int(GAP * SR), np.float32)); t += GAP
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    raw = os.path.join(HERE, "out", "vo_reel_1x.wav")
    sf.write(raw, np.concatenate(parts), SR, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-af", f"atempo={SPEED}", "-ar", str(SR),
                    "-c:a", "pcm_s16le", os.path.join(HERE, "out", "vo_reel.wav")], check=True)
    beats = {k: [round(v[0] / SPEED, 3), round(v[1] / SPEED, 3)] for k, v in beats.items()}
    end = (t - GAP) / SPEED
    json.dump({"lines": beats, "vo_end": round(end, 3), "cuts": cuts}, open(os.path.join(HERE, "out", "beats.json"), "w"), indent=1)
    for k, v in beats.items():
        print(f"{k:8} {v[0]:6.2f}-{v[1]:6.2f}  src {cuts[k]}")
    print("total", round(end, 2))


if __name__ == "__main__":
    main()
