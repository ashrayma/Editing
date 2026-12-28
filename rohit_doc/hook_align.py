#!/usr/bin/env python3
"""Time the 9 hook lines to the creator's hook VO.

    python3 hook_align.py [vo_raw/hook.m4a]  ->  out/hook.wav (trimmed, 44.1 kHz mono), out/hook_timeline.json
Phrases are split at pauses (< -42 dB for >= 0.22 s), then a monotonic DP gives each script line a run of phrases
whose length best matches its spoken length.
"""
import glob, json, re, subprocess, sys
import numpy as np, soundfile as sf
sys.path.insert(0, ".")
SR = 44100
src = sys.argv[1] if len(sys.argv) > 1 else sorted(glob.glob("vo_raw/hook.*"))[0]
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                 capture_output=True).stdout, np.float32)
idx = np.where(np.abs(a) > 0.02)[0]
a = a[max(0, idx[0] - int(0.15 * SR)): idx[-1] + int(0.35 * SR)]
sf.write("out/hook.wav", a, SR)
hop = int(0.02 * SR)
rms = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, "same"))[::hop]
db = 20 * np.log10(rms + 1e-9)
voiced = db > max(db.max() - 42, np.percentile(db, 10) + 9)
regs, i = [], 0
while i < len(voiced):
    if voiced[i]:
        j = i
        while j < len(voiced) and voiced[j]: j += 1
        regs.append([i * 0.02, j * 0.02]); i = j
    else: i += 1
rg = []
for r in regs:
    if rg and r[0] - rg[-1][1] < 0.22: rg[-1][1] = r[1]
    else: rg.append(r)
rg = [r for r in rg if r[1] - r[0] > 0.12]
src_doc = open("doc2.py").read()
HOOK = eval(re.search(r"HOOK = (\[.*?\n\])", src_doc, re.S).group(1))
W = np.array([len(re.sub(r"[^A-Za-z]", "", s)) + 2.6 * len(re.findall(r"\d", s)) + 3 for s in HOOK])
n, m = len(HOOK), len(rg)
assert m >= n, f"only {m} phrases found for {n} lines"
exp = W * sum(r[1] - r[0] for r in rg) / W.sum()
gaps = [rg[k + 1][0] - rg[k][1] for k in range(m - 1)] + [1.0]
INF = 1e18
D = np.full((n + 1, m + 1), INF); D[0][0] = 0; B = np.zeros((n + 1, m + 1), int)
for i in range(1, n + 1):
    for j in range(i, m - (n - i) + 1):
        for k in range(max(i - 1, j - 40), j):
            if D[i - 1][k] >= INF: continue
            dur = sum(r[1] - r[0] for r in rg[k:j])
            c = D[i - 1][k] + (dur - exp[i - 1]) ** 2 / (exp[i - 1] + 0.5) - 2.0 * min(gaps[j - 1], 0.8)
            if c < D[i][j]: D[i][j], B[i][j] = c, k
j, spans = m, []
for i in range(n, 0, -1):
    k = B[i][j]; spans.append((k, j)); j = k
spans.reverse()
out = [{"i": f"h{q}", "text": HOOK[q], "start": round(rg[k][0], 3), "end": round(rg[j - 1][1], 3)} for q, (k, j) in enumerate(spans)]
dur = round(len(a) / SR, 3)
json.dump({"duration": dur, "sents": out}, open("out/hook_timeline.json", "w"), indent=0, ensure_ascii=False)
for o in out: print(f'{o["start"]:6.2f}-{o["end"]:6.2f}  {o["text"]}')
print(f"hook {dur:.2f}s, {m} phrases")
