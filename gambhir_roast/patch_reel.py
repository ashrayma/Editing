#!/usr/bin/env python3
"""Build reel.py from the Gambhir-replies engine (components + CSS) and this reel's scenes/audio."""
import re
src = open("../gambhir_replies/reel.py").read()
head, rest = src.split("def build_scenes():", 1)
css_part = "FONTS =" + rest.split("FONTS =", 1)[1]
css_part, tail = css_part.split("# ----------------------------------------------------------------------------- audio", 1)
page_part = "def build_page():" + tail.split("def build_page():", 1)[1]

head = head.replace('"""TheCricketLounge reel: Gambhir fired', '"""TheCricketLounge reel: CEAT Awards turned into a Gambhir roast (1080x1920). Engine from gambhir_replies.\nOld header: Gambhir fired', 1)
head = re.sub(r"LINES = \[.*?\n\]\n", "LINES = []\n", head, flags=re.S)
new_times = '''def load_times():
    b = json.load(open(os.path.join(HERE, "out", "beats.json")))
    return b, round(b["vo_end"] + END_HOLD, 2)


BEATS, TOTAL = load_times()
SEG = {s["id"]: s for s in BEATS["segs"]}
ORDER = [s["id"] for s in BEATS["segs"]]
WORDS = {}
for _w in BEATS["words"]:
    WORDS.setdefault(_w["seg"], []).append(_w)
T = {k: (v["start"], v["end"]) for k, v in SEG.items()}
HAS_VO = True
'''
head = re.sub(r"def load_times\(\):.*?T, TOTAL, HAS_VO = load_times\(\)\n", new_times, head, flags=re.S)
head = head.replace("LEAD, GAP, END_HOLD = 0.25, 0.3, 1.8", "LEAD, GAP, END_HOLD = 0.15, 0.3, 2.2")

extra_css = open("extra_css.txt").read()
css_part = css_part.replace('"""\n', extra_css + '"""\n', 1) if False else css_part
# append extra CSS right before the closing of the CSS f-string (last triple quote in css_part)
k = css_part.rfind('"""')
css_part = css_part[:k] + extra_css + css_part[k:]
out = head + open("scenes_part.py").read() + "\n\n" + css_part + "\n" + open("audio_part.py").read() + "\n\n" + page_part
open("reel.py", "w").write(out)
print("reel.py", out.count("\n"), "lines")
