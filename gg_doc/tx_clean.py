import json
mp = json.load(open("out/vo_map.json"))["map"]
def N(t):
    for s, e, n in mp:
        if s <= t <= e: return n + t - s
    return None
W = []
for l in open("src/vo1_en.jsonl"): W += json.loads(l)["words"]
W.sort()
out, line, t0, prev = [], [], None, None
for s, e, w in W:
    n = N(s)
    if n is None: continue
    if prev is not None and (n - prev > 0.4 or len(line) > 16):
        out.append(f"{t0:7.1f} {' '.join(line)}"); line = []
    if not line: t0 = n
    line.append(w); prev = n + (e - s)
out.append(f"{t0:7.1f} {' '.join(line)}")
open("out/tx_clean.txt", "w").write("\n".join(out))
