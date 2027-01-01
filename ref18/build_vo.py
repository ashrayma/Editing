#!/usr/bin/env python3
"""2014 final reel: creator's Hinglish VO (112.5 s raw) -> out/vo_reel.wav + out/beats.json.
Kept the cleanest take of each line; dropped the Hindi false start of the follow line (19.1-20), the "aur phir last over" slip
(34-35.9), two earlier "ab dekho kaun kya kar raha tha / Yuvraj 21 balls" takes (40-54.9), "lekin chaar" (76.55-77.3), the
first "jo aadmi aag laga raha tha" (80.95-86.15) and the first "Sri Lanka ka master-" (89.45-96.5).
Follow line ("before we get into it… follow this page") moved from 0:19 to just before the Kohli reveal (CLAUDE.md)."""
import json, os, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SR, SPEED, GAP, FRAME = 44100, 1.1, 0.08, 0.02
PIECES = [
    ("vo", 1.4, 18.45), ("vo", 24.75, 33.95), ("vo", 35.95, 40.2), ("vo", 54.9, 70.8), ("vo", 21.25, 24.65),
    ("vo", 72.6, 76.55), ("vo", 77.3, 80.95), ("vo", 86.15, 89.45), ("vo", 96.5, 111.35),
]


def load(p, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR)] + (["-af", af] if af else []) + ["-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


vo = load(os.path.join(HERE, "src", "vo_raw.m4a"), "highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=5:release=80")
h = int(SR * FRAME)
rms = np.array([np.sqrt(np.mean(vo[i:i + h] ** 2)) for i in range(0, len(vo) - h, h)])


def quietest(t, w=0.1):
    a, b = int(max(0, t - w) / FRAME), int((t + w) / FRAME)
    return (a + int(np.argmin(rms[a:b]))) * FRAME + FRAME / 2


def fades(p):
    f = min(len(p) // 2, int(0.01 * SR))
    if f:
        p[:f] *= np.linspace(0, 1, f); p[-f:] *= np.linspace(1, 0, f)
    return p


def tempo(y, s):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={s}", "-f", "f32le", "-"],
                       input=y.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


out, vmap, bites, n = [np.zeros(int(SR * 0.1), np.float32)], [], [], 0.1
for pc in PIECES:
    if pc[0] == "bite":
        a, b, tag = pc[1], pc[2], pc[3]
        y = fades(bite[int(a * SR): int(b * SR)].copy())
        out.append(y); bites.append([a, b, round(n, 3), tag]); n += len(y) / SR
    else:
        a, b = quietest(pc[1]), quietest(pc[2])
        fa, fb = int(a / FRAME), int(b / FRAME)
        quiet = rms[fa:fb] < 0.01
        subs, cur, k = [], a, 0
        while k < len(quiet):
            if quiet[k]:
                j = k
                while j < len(quiet) and quiet[j]:
                    j += 1
                s0, s1 = (fa + k) * FRAME, (fa + j) * FRAME
                if s1 - s0 > 0.25 and s0 > a + 0.02 and s1 < b - 0.02:
                    subs.append((cur, s0 + 0.06)); cur = s1 - 0.06
                k = j
            else:
                k += 1
        subs.append((cur, b))
        for sa, sb in subs:
            y = tempo(fades(vo[int(sa * SR): int(sb * SR)].copy()), SPEED)
            out.append(y); vmap.append([round(sa, 3), round(sb, 3), round(n, 3)]); n += len(y) / SR
    out.append(np.zeros(int(SR * GAP), np.float32)); n += GAP
y = np.concatenate(out)
y = y / max(1e-6, np.abs(y).max()) * 0.95
with wave.open(os.path.join(HERE, "out", "vo_reel.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
json.dump({"map": vmap, "speed": SPEED, "bites": bites, "vo_end": round(len(y) / SR, 2)}, open(os.path.join(HERE, "out", "beats.json"), "w"), indent=1)
print(f"{len(vmap)} VO segments, {len(bites)} bites, length {len(y) / SR:.2f}s")
for b in bites:
    print("bite", b)
