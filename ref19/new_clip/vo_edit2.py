"""v2: cleaner takes + tighter pacing (pauses > 0.2 s cut to 0.1 s, atempo 1.05) -> out/vo.wav, out/map.json
map.json: [[raw_a, raw_b, new_a, new_b], ...] after atempo; wc.py maps v1 edit times through it."""
import json, subprocess, numpy as np
SR = 48000; TEMPO = 1.05
KEEP = [(8.85, 11.7), (22.9, 26.55), (26.85, 30.8), (31.0, 35.15), (35.45, 40.0), (43.1, 52.3), (52.55, 59.1), (61.7, 64.1),
        (68.8, 72.25), (72.6, 80.2), (84.3, 87.19), (89.35, 91.5), (91.6, 97.3), (97.6, 102.45), (106.65, 110.5),
        (117.8, 122.05), (124.1, 127.2), (130.85, 135.7), (136.3, 137.15), (137.35, 141.7)]
raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "vo_raw/vo.m4a", "-af", "highpass=f=70,afftdn=nf=-25",
                                    "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
hop = int(0.01 * SR)
db = 20 * np.log10(np.sqrt(np.mean(raw[: len(raw) // hop * hop].reshape(-1, hop) ** 2, 1)) + 1e-9)
thr = np.percentile(db, 97) - 30
sub = []
for a, b in KEEP:   # split each kept piece at its internal pauses
    i0, i1 = int(a * 100), int(b * 100); q = db[i0:i1] < thr; cur = a; k = 0
    while k < len(q):
        if q[k]:
            j = k
            while j < len(q) and q[j]: j += 1
            s0, s1 = a + k / 100, a + j / 100
            if j - k >= 20 and s0 > a + 0.05 and s1 < b - 0.05:
                sub.append((cur, s0 + 0.05)); cur = s1 - 0.05
            k = j
        else: k += 1
    sub.append((cur, b)); sub.append(None)   # None = gap between kept pieces
f = int(0.008 * SR); out = [np.zeros(int(0.06 * SR), np.float32)]; t = 0.06; m = []
for p in sub:
    if p is None:
        out.append(np.zeros(int(0.06 * SR), np.float32)); t += 0.06; continue
    a, b = p; x = raw[int(a * SR):int(b * SR)].copy(); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    m.append((a, b, t / TEMPO, (t + b - a) / TEMPO)); out.append(x); t += b - a
y = np.concatenate(out)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
                f"atempo={TEMPO},acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5", "-ar", str(SR), "out/vo.wav"],
               input=y.tobytes(), check=True)
json.dump(m, open("out/map.json", "w"))
print(round(len(y) / SR / TEMPO, 2), len(m), "sub-pieces")
