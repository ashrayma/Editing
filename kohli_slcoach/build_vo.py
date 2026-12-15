#!/usr/bin/env python3
"""ElevenLabs VO -> out/vo_reel.wav + out/beats.json. Pauses over 0.28 s shrink to 0.14 s, speed x1.08.
beats.json maps original VO time -> reel time (reel.py: R())."""
import json, os, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SR, LEAD, SPEED, FRAME = 44100, 0.10, 1.08, 0.02
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "src", "vo.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
vo = np.frombuffer(raw, np.float32).copy()
dur = len(vo) / SR
h = int(SR * FRAME)
rms = np.array([np.sqrt(np.mean(vo[i:i + h] ** 2)) for i in range(0, len(vo) - h, h)])
quiet = rms < 0.012
segs, cur, k = [], 0.0, 0
while k < len(quiet):
    if quiet[k]:
        j = k
        while j < len(quiet) and quiet[j]:
            j += 1
        s0, s1 = k * FRAME, j * FRAME
        if s1 - s0 > 0.28 and s0 > 0.05:
            segs.append((cur, s0 + 0.07)); cur = s1 - 0.07
        k = j
    else:
        k += 1
segs.append((cur, dur))
out, amap, n = [], [], 0.0
for a, b in segs:
    p = vo[int(a * SR): int(b * SR)].copy()
    f = min(len(p) // 2, int(0.008 * SR))
    if f:
        p[:f] *= np.linspace(0, 1, f); p[-f:] *= np.linspace(1, 0, f)
    out.append(p); amap.append([round(a, 3), round(b, 3), round(n, 3)]); n += len(p) / SR
y = np.concatenate(out)
tmp = os.path.join(HERE, "out", "vo_tmp.wav")
with wave.open(tmp, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                f"atempo={SPEED},adelay={int(LEAD * 1000)},highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,alimiter=limit=0.95",
                "-ar", str(SR), "-ac", "1", os.path.join(HERE, "out", "vo_reel.wav")], check=True)
end = wave.open(os.path.join(HERE, "out", "vo_reel.wav")).getnframes() / SR
json.dump({"map": amap, "speed": SPEED, "lead": LEAD, "vo_end": round(end, 2)}, open(os.path.join(HERE, "out", "beats.json"), "w"))
print(f"{len(segs)} segments, length {end:.2f}s")
