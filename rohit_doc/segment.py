#!/usr/bin/env python3
"""Join the 3 ElevenLabs parts into out/vo.wav and split it at pauses -> out/regions.json (start,end per phrase)."""
import json, subprocess, numpy as np, soundfile as sf
SR = 44100
parts = ["vo_raw/p1.mp3", "vo_raw/p2.mp3", "vo_raw/p3.mp3"]
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                        capture_output=True).stdout, np.float32)
def trim(a, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    return a[max(0, idx[0] - 2000): idx[-1] + 4000]
gap = np.zeros(int(0.45 * SR), np.float32)
chunks, bounds, t = [], [], 0.0
for k, p in enumerate(parts):
    a = trim(load(p))
    if k: chunks.append(gap); t += len(gap) / SR
    bounds.append(round(t, 3)); chunks.append(a); t += len(a) / SR
vo = np.concatenate(chunks)
sf.write("out/vo.wav", vo, SR)
# phrase regions: frames of 20 ms, silence < -40 dB for >= 0.22 s splits
hop = int(0.02 * SR)
rms = np.sqrt(np.convolve(vo ** 2, np.ones(hop) / hop, "same"))[::hop]
db = 20 * np.log10(rms + 1e-9)
voiced = db > db.max() - 42
regs, i, n = [], 0, len(voiced)
while i < n:
    if voiced[i]:
        j = i
        while j < n and voiced[j]: j += 1
        regs.append([i * 0.02, j * 0.02]); i = j
    else: i += 1
merged = []
for r in regs:
    if merged and r[0] - merged[-1][1] < 0.22: merged[-1][1] = r[1]
    else: merged.append(r)
merged = [[round(a, 2), round(b, 2)] for a, b in merged if b - a > 0.12]
json.dump({"duration": round(len(vo) / SR, 3), "parts": bounds, "regions": merged}, open("out/regions.json", "w"))
print(len(vo) / SR, bounds, len(merged))
