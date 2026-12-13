#!/usr/bin/env python3
"""ElevenLabs VO -> fast cut (out/vo_reel.wav + out/beats.json).

v2 (creator: "make it fast paced, trim the NZ part, just say Gambhir press conference"):
  - keeps only "press conference mein Gautam Gambhir" + the quote from the NZ stretch
    (drops "story shuru hui NZ…", "Gill ki captaincy defend…", "isi beech unhone kaha", and the 2020 0-2 line),
  - drops "Ab asli moment ka intezaar tha" (the follow pickup already says it),
  - drops "lekin jo hua wo sirf century nahi thi" and "lekin ek baat samajhna zaroori hai",
  - shrinks every pause over 0.22 s to 0.10 s, inserts the follow pickup before "Ab asli moment…", speeds up 10%.
beats.json carries the piecewise map original-VO-time -> reel time (reel.py: R())."""
import json
import os
import subprocess
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR, LEAD, SPEED = 44100, 0.10, 1.10
KEEP = [(0.0, 24.45), (29.2, 31.38), (35.5, 45.1), (51.2, 76.35), (79.4, 89.74), (91.75, 111.75), (114.2, 147.0)]
FOLLOW_AT = 89.74   # quiet point before "Ab asli moment…"
FRAME = 0.02


def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


vo = load(os.path.join(HERE, "src", "vo.mp3"))
fol = load(os.path.join(HERE, "src", "vo_follow.mp3"))
idx = np.where(np.abs(fol) > 0.01)[0]
fol = fol[max(0, idx[0] - int(.03 * SR)): idx[-1] + int(.08 * SR)]
lv = lambda y: 20 * np.log10(np.sqrt(np.mean(y[np.abs(y) > 0.02] ** 2)) + 1e-9)  # noqa: E731
fol = fol * 10 ** ((lv(vo) - lv(fol)) / 20)
dur = len(vo) / SR
h = int(SR * FRAME)
rms = np.array([np.sqrt(np.mean(vo[i:i + h] ** 2)) for i in range(0, len(vo) - h, h)])


def quietest(t, w=0.3):
    a, b = int(max(0, t - w) / FRAME), int(min(dur, t + w) / FRAME)
    return (a + int(np.argmin(rms[a:b]))) * FRAME + FRAME / 2


# 1) snap piece edges to quiet points, split the follow point out
pieces = []
for a, b in KEEP:
    a, b = (0.0 if a == 0 else quietest(a)), min(dur, quietest(b) if b < dur else dur)
    if abs(b - 89.74) < 0.01:
        b = FOLLOW_AT
    pieces.append((a, b))

# 2) inside each piece, shrink long pauses
thr = 0.012
segs = []
for a, b in pieces:
    fa, fb = int(a / FRAME), int(b / FRAME)
    quiet = rms[fa:fb] < thr
    cur = a
    k = 0
    while k < len(quiet):
        if quiet[k]:
            j = k
            while j < len(quiet) and quiet[j]:
                j += 1
            s0, s1 = (fa + k) * FRAME, (fa + j) * FRAME
            if s1 - s0 > 0.22 and s0 > a + 0.01 and s1 < b - 0.01:
                segs.append((cur, s0 + 0.05))
                cur = s1 - 0.05
            k = j
        else:
            k += 1
    segs.append((cur, b))

# 3) assemble, with the follow pickup at FOLLOW_AT
out, amap, n = [], [], 0.0
gap = np.zeros(int(SR * 0.12), np.float32)
fol_n = None
for a, b in segs:
    if a >= FOLLOW_AT - 1e-6 and fol_n is None:
        out += [gap, fol, gap]
        fol_n = (n + 0.12, n + 0.12 + len(fol) / SR)
        n += 0.24 + len(fol) / SR
    piece = vo[int(a * SR): int(b * SR)].copy()
    f = min(len(piece) // 2, int(0.008 * SR))
    if f:
        piece[:f] *= np.linspace(0, 1, f)
        piece[-f:] *= np.linspace(1, 0, f)
    out.append(piece)
    amap.append([round(a, 3), round(b, 3), round(n, 3)])
    n += len(piece) / SR
y = np.concatenate(out)
tmp = os.path.join(HERE, "out", "vo_tmp.wav")
with wave.open(tmp, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                f"atempo={SPEED},adelay={int(LEAD * 1000)},highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,alimiter=limit=0.95",
                "-ar", str(SR), "-ac", "1", os.path.join(HERE, "out", "vo_reel.wav")], check=True)
end = wave.open(os.path.join(HERE, "out", "vo_reel.wav")).getnframes() / SR
json.dump({"map": amap, "speed": SPEED, "lead": LEAD, "follow": [round(fol_n[0] / SPEED + LEAD, 2), round(fol_n[1] / SPEED + LEAD, 2)],
           "vo_end": round(end, 2)}, open(os.path.join(HERE, "out", "beats.json"), "w"))
print(f"{len(segs)} segments, follow at {fol_n[0] / SPEED + LEAD:.2f}s, length {end:.2f}s")
