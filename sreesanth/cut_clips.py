#!/usr/bin/env python3
"""Cut the user's source clips into one-use 1280x720 clips -> footage/clips/<name>.mp4.
Sources that are not 16:9 (vertical reels, letterboxed reposts) are cropped to their picture and placed over a
blurred, darkened copy of themselves, so nothing is stretched and the reposter's caption bars are gone.
    python3 cut_clips.py
"""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(HERE, "footage"), os.path.join(HERE, "footage", "clips")
os.makedirs(OUT, exist_ok=True)
CROP = {"t20wc2007": None, "nel_six": "720:516:0:0", "slap_a": "720:380:0:450", "slap_b": "720:470:0:405"}
# nel_six: bottom 66 px is the broadcaster's score strip -> cropped off
CLIPS = {  # name: (source, start, dur[, slow])
    "t20_scoop":   ("t20wc2007", 0.0, 2.0, 1.4),
    "t20_catch":   ("t20wc2007", 4.0, 4.4, 1.6),
    "t20_run":     ("t20wc2007", 8.4, 3.4, 1.3),
    "t20_hug":     ("t20wc2007", 14.0, 4.6),
    "t20_misbah":  ("t20wc2007", 18.8, 2.4, 1.5),
    "t20_crowd":   ("t20wc2007", 25.6, 5.8),
    "t20_flags":   ("t20wc2007", 33.5, 6.0),
    "t20_dhoni":   ("t20wc2007", 41.0, 4.0),
    "t20_lap":     ("t20wc2007", 47.0, 5.0),
    "nel_sledge":  ("nel_six", 0.1, 4.3),
    "nel_stare":   ("nel_six", 8.4, 4.0),
    "nel_grin":    ("nel_six", 20.0, 4.0),
    "nel_six":     ("nel_six", 40.9, 4.4),
    "nel_signal":  ("nel_six", 49.0, 2.6),
    "nel_dance":   ("nel_six", 79.4, 5.4, 1.25),
    "slap_cry":    ("slap_b", 0.2, 3.4, 1.3),
    "slap_moment": ("slap_b", 4.4, 5.0),
    "slap_angle":  ("slap_a", 0.5, 6.0),
    "slap_melee":  ("slap_a", 12.0, 6.0),
}
for name, (src, s, d, *slow) in CLIPS.items():
    k = slow[0] if slow else 1.0
    c = CROP[src]
    fg = (f"crop={c}," if c else "") + "setsar=1"
    vf = (f"[0:v]{fg},split[a][b];[a]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,boxblur=30:2,eq=brightness=-0.18[bg];"
          f"[b]scale=-2:720:flags=lanczos[f];[bg][f]overlay=(W-w)/2:0,setpts={k}*(PTS-STARTPTS),fps=30,format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", str(d), "-i", os.path.join(SRC, src + ".mp4"),
                    "-filter_complex", vf, "-an", "-c:v", "libx264", "-crf", "17", "-preset", "fast",
                    os.path.join(OUT, name + ".mp4")], check=True)
    print(name, round(d * k, 2))
