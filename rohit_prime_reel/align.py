#!/usr/bin/env python3
"""Snap the on-screen words in out/timeline.json to where they are actually spoken in out/vo.wav.

Runs words.py (zipformer ASR) on the finished narration, matches the recognised words to each line's spoken text,
and gives every caption word the start time of the spoken word(s) it stands for ("2019" <- "twenty nineteen").
"""
import difflib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from script import LINES, SAY  # noqa: E402

norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower()).replace("'", "")


def main():
    subprocess.run([sys.executable, os.path.join(HERE, "words.py"), os.path.join(HERE, "out", "vo.wav")],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    asr = json.load(open(os.path.join(HERE, "out", "words_vo.json")))
    tl = json.load(open(os.path.join(HERE, "out", "timeline.json")))
    spoken = {lid: text for lid, text, _, _ in LINES}
    # one long spoken token list with (line, index)
    toks, owner = [], []
    for ln in tl["lines"]:
        for i, w in enumerate(spoken[ln["id"]].split()):
            toks.append(norm(w)); owner.append((ln["id"], i))
    atoks = [norm(w) for _, w in asr]
    sm = difflib.SequenceMatcher(a=toks, b=atoks, autojunk=False)
    t_of = [None] * len(toks)
    for a0, b0, n in sm.get_matching_blocks():
        for k in range(n):
            t_of[a0 + k] = asr[b0 + k][0]
    hit = sum(x is not None for x in t_of)
    k = 0
    for ln in tl["lines"]:
        sp = spoken[ln["id"]].split()
        ts = t_of[k:k + len(sp)]; k += len(sp)
        # fill gaps: anchor to line start/end and interpolate
        known = [(i, t) for i, t in enumerate(ts) if t is not None and ln["start"] - 0.3 <= t <= ln["end"] + 0.3]
        pts = [(-1, ln["start"])] + known + [(len(sp), ln["end"])]
        full = []
        for i in range(len(sp)):
            if any(j == i for j, _ in known):
                full.append(dict(known)[i]); continue
            lo = max((p for p in pts if p[0] < i), key=lambda p: p[0]); hi = min((p for p in pts if p[0] > i), key=lambda p: p[0])
            full.append(lo[1] + (hi[1] - lo[1]) * (i - lo[0]) / (hi[0] - lo[0]))
        # caption word -> first spoken word it covers
        cap = [w for w, _, _ in ln["words"]]
        si, starts = 0, []
        for cw in cap:
            starts.append(min(si, len(sp) - 1))
            c = norm(cw)
            if si < len(sp) and norm(sp[si]) == c:
                si += 1
            elif c in SAY:
                si += len(SAY[c].split())
            else:
                si += 1
        if si != len(sp):
            print(f"  ! {ln['id']}: caption/spoken word count differs ({si} vs {len(sp)}), check SAY")
        times = [full[s] for s in starts] + [ln["end"]]
        ln["words"] = [[w, round(times[i], 3), round(max(times[i + 1], times[i] + 0.05), 3)] for i, w in enumerate(cap)]
    json.dump(tl, open(os.path.join(HERE, "out", "timeline.json"), "w"), indent=1)
    print(f"aligned: {hit}/{len(toks)} spoken words matched by ASR")


if __name__ == "__main__":
    main()
