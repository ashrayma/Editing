import json,sys
"""Print the Hindi word transcript of vo1 (original seconds), marking words already cut (x) and long gaps."""
M=json.load(open("out/vo_map.json"))["map"]
def kept(t): return any(a-0.05<=t<=b+0.05 for a,b,n in M)
a0,a1=float(sys.argv[1]),float(sys.argv[2])
for l in open("src/vo1_hiwords.jsonl"):
    d=json.loads(l)
    if d["e"]<a0 or d["s"]>a1: continue
    out=[]; prev=None
    for s,e,w,p in d["w"]:
        if prev is not None and s-prev>0.7: out.append(f"‖{s-prev:.1f}")
        out.append(("" if kept(s) else "x")+f"{w}@{s:.1f}")
        prev=e
    print(f"[{d['s']:7.2f}] "+" ".join(out))
