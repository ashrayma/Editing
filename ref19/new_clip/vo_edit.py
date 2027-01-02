"""Cut retakes from the user's WC 2027 VO -> out/vo.wav, pieces -> out/pieces.json"""
import json, subprocess, numpy as np
SR = 48000
KEEP = [(19.2, 26.55), (26.85, 30.8), (31.0, 35.15), (35.45, 40.0), (43.1, 52.3), (52.55, 59.1), (61.7, 64.1),
        (68.8, 72.25), (72.6, 80.2), (84.3, 87.3), (89.35, 91.5), (91.6, 97.3), (97.6, 102.4), (106.65, 110.5),
        (117.8, 122.05), (124.1, 127.2), (130.85, 135.7), (136.3, 137.15), (137.35, 141.7)]
raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "vo_raw/vo.m4a", "-af", "highpass=f=70,afftdn=nf=-25",
                                    "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
f = int(0.015 * SR); out = [np.zeros(int(0.08 * SR), np.float32)]; t = 0.08; pieces = []
for a, b in KEEP:
    x = raw[int(a * SR):int(b * SR)].copy(); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    pieces.append((a, b, round(t, 3))); out += [x, np.zeros(int(0.12 * SR), np.float32)]; t += b - a + 0.12
y = np.concatenate(out)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
                "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5", "-ar", str(SR), "out/vo.wav"], input=y.tobytes(), check=True)
json.dump(pieces, open("out/pieces.json", "w"))
print(round(len(y) / SR, 2)); [print(p) for p in pieces]
