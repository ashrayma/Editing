import json, sys
a, b = float(sys.argv[1]), float(sys.argv[2])
W = []
for l in open("src/vo1_en.jsonl"):
    W += json.loads(l)["words"]
W.sort()
line, t0, prev = [], None, None
for s, e, w in W:
    if s < a or s > b: continue
    if prev is not None and (s - prev > 0.45 or len(line) > 22):
        print(f"[{t0:7.2f}-{prev:7.2f}] {' '.join(line)}"); line = []
    if not line: t0 = s
    line.append(w); prev = e
if line: print(f"[{t0:7.2f}-{prev:7.2f}] {' '.join(line)}")
