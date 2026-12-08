# One-off: turn the copied SvK engine into the Trott reel (no VO, music-led). Run once.
import re
src = open("reel.py").read()
scenes = open("trott_scenes.py").read()
a = src.index('EXTRA_CSS = f"""')
b = src.index("build_scenes()\n\nFONTS")
src = src[:a] + scenes + "\n\n" + src[b:]
# header: no VO, one timeline span
src = re.sub(r'LINES = \[.*?\n\]\n', 'LINES = [("reel", "")]   # no voiceover: the story is on-screen text (see script.md)\n', src, count=1, flags=re.S)
src = src.replace("LEAD, GAP, END_HOLD = 0.25, 0.3, 3.6", "LEAD, GAP, END_HOLD = 0.0, 0.0, 0.0")
open("reel.py", "w").write(src)
