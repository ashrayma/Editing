import json, sys
W = []
for l in open("src/vo1_en.jsonl"): W += json.loads(l)["words"]
W.sort()
for a, b in zip(sys.argv[1::2], sys.argv[2::2]):
    a, b = float(a), float(b)
    print(f"--- {a}-{b}: " + " ".join(f"{w}@{s:.2f}" for s, e, w in W if a <= s <= b))
