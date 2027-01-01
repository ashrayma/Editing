#!/usr/bin/env python3
"""Build reel.py from the gambhir_replies engine (components, CSS, audio, page) + this reel's lines and scenes."""
import re
src = open("../gambhir_replies/reel.py").read()
head, rest = src.split("def build_scenes():", 1)
tail = "FONTS =" + rest.split("FONTS =", 1)[1]
head = head.replace('"""TheCricketLounge reel: Gambhir fired', '"""TheCricketLounge reel: Kohli x Gambhir, the BCCI gag order and WC 2027. Engine from gambhir_replies.\nOld header: Gambhir fired', 1)
head = re.sub(r"LINES = \[.*?\n\]\n", open("lines_part.py").read(), head, count=1, flags=re.S)
head = head.replace("LEAD, GAP, END_HOLD = 0.25, 0.3, 1.8", "LEAD, GAP, END_HOLD = 0.25, 0.3, 4.4")
css_end = tail.index('"""\n', tail.index("CSS = f\"\"\"") + 10)
tail = tail[:css_end] + open("extra_css.txt").read() + tail[css_end:]
tail = tail.replace('t0, t1 = at("s_hats"), at("end")', 't0, t1 = at("board"), at("end")')
head = head.replace("Part 3 coming soon", "Follow for more")
open("reel.py", "w").write(head + open("scenes_part.py").read() + "\n\n" + tail)
print("ok")
