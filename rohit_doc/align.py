#!/usr/bin/env python3
"""Pin every script sentence to the VO: monotonic DP over the pause regions, per recorded part.
    python3 align.py  ->  out/timeline.json  {"duration", "sents": [{"i","text","start","end","part"}]}
"""
import json, re
import numpy as np
R = json.load(open("out/regions.json"))
txt = open("SCRIPT_FINAL.txt").read().strip()
p1_end = "Woh Test cricket mein bhi apni jagah bana sakte hain."
a, rest = txt.split(p1_end, 1); a += p1_end
cut = "T20 World Cup, Champions Trophy."
b, c = rest.split(cut, 1); b = b.strip() + " T20 World Cup,"; c = "Champions Trophy." + c
def sents(t):
    out = re.split(r'(?:(?<=[.?!])|(?<=[.?!]"))\s+(?=[A-Z0-9"“])', t.strip())
    return [s.strip() for s in out if s.strip()]
parts = [sents(a), sents(b), sents(c)]
bounds = R["parts"] + [R["duration"]]
regs = R["regions"]
def weight(s):  # spoken length proxy: letters + extra for digits (numbers are said long)
    w = len(re.sub(r"[^A-Za-z]", "", s)) + 2.6 * len(re.findall(r"\d", s)) + 3
    return w
timeline = []
for pi, S in enumerate(parts):
    rg = [r for r in regs if bounds[pi] - 0.05 <= r[0] < bounds[pi + 1]]
    n, m = len(S), len(rg)
    W = np.array([weight(s) for s in S])
    rate = sum(r[1] - r[0] for r in rg) / W.sum()
    exp = W * rate
    gaps = [rg[k + 1][0] - rg[k][1] for k in range(m - 1)] + [1.0]
    INF = 1e18
    D = np.full((n + 1, m + 1), INF); D[0][0] = 0; B = np.zeros((n + 1, m + 1), int)
    for i in range(1, n + 1):
        for j in range(i, m - (n - i) + 1):
            best, arg = INF, -1
            for k in range(max(i - 1, j - 40), j):
                if D[i - 1][k] >= INF: continue
                dur = sum(r[1] - r[0] for r in rg[k:j])
                cst = (dur - exp[i - 1]) ** 2 / (exp[i - 1] + 0.5) - 2.0 * min(gaps[j - 1], 0.8)
                if D[i - 1][k] + cst < best: best, arg = D[i - 1][k] + cst, k
            D[i][j], B[i][j] = best, arg
    j, spans = m, []
    for i in range(n, 0, -1):
        k = B[i][j]; spans.append((k, j)); j = k
    spans.reverse()
    for s, (k, j) in zip(S, spans):
        timeline.append({"text": s, "start": rg[k][0], "end": rg[j - 1][1], "part": pi + 1})
for i, t in enumerate(timeline): t["i"] = i
json.dump({"duration": R["duration"], "sents": timeline}, open("out/timeline.json", "w"), indent=0, ensure_ascii=False)
print(len(timeline), "sentences")
