#!/usr/bin/env python3
"""Hook line times for vo_raw/hook_edit.wav, checked against a whisper transcript (the auto DP in hook_align.py merged
lines 3-4, said in one breath). Writes out/hook.wav (copy of the edit) and out/hook_timeline.json."""
import json, re, shutil, soundfile as sf
TIMES = [(0.21, 4.51), (4.99, 7.91), (8.41, 11.55), (11.66, 14.49), (15.49, 17.57), (17.93, 24.71), (25.03, 27.09), (27.44, 33.56), (34.36, 37.16)]
HOOK = eval(re.search(r"HOOK = (\[.*?\n\])", open("doc2.py").read(), re.S).group(1))
shutil.copy("vo_raw/hook_edit.wav", "out/hook.wav")
dur = round(sf.info("out/hook.wav").duration, 3)
json.dump({"duration": dur, "sents": [{"i": f"h{k}", "text": t, "start": a, "end": b} for k, (t, (a, b)) in enumerate(zip(HOOK, TIMES))]},
          open("out/hook_timeline.json", "w"), indent=0, ensure_ascii=False)
print("hook", dur)
