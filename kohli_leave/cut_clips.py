#!/usr/bin/env python3
"""Cut short muted 1280x720 moments from the user's clips -> footage/clips/<name>.mp4 (2-6 s each, used once each).
crop = ffmpeg crop (w:h:x:y) of the picture area (letterbox / scorebug removed) before scaling to 16:9 cover."""
import os, subprocess
S = "footage/src/"
CLIPS = {
    # name: (src, start, dur, crop)
    "adl_bat1": ("unknown95", 29.5, 4.0, "976:600:0:0"),
    "adl_close": ("unknown95", 71.6, 3.0, "976:600:0:0"),
    "adl_bat2": ("unknown95", 117.6, 3.0, "976:600:0:0"),
    "adl_bat3": ("unknown95", 144.0, 3.0, "976:600:0:0"),
    "adl_helmet": ("unknown95", 150.5, 4.0, "976:600:0:0"),
    "pace_a": ("pace_battery", 32.8, 3.4, "1280:640:0:0"),
    "pace_b": ("pace_battery", 72.8, 3.4, "1280:640:0:0"),
    "pace_c": ("pace_battery", 85.8, 3.6, "1280:640:0:0"),
    "pace_d": ("pace_battery", 12.8, 3.4, "1280:640:0:0"),
    "edg_bat": ("edgbaston149", 14.0, 4.0, "720:405:0:438"),
    "edg_cele": ("edgbaston149", 36.3, 5.5, "720:405:0:438"),
    "edg_raise": ("edgbaston149", 66.5, 5.0, "720:405:0:438"),
    "edg_drive": ("edgbaston149", 52.3, 4.0, "720:405:0:438"),
    "bgt_cele": ("bgt1819", 5.2, 3.5, "720:405:0:422"),
    "bgt_ishant": ("bgt1819", 15.0, 2.2, "720:405:0:422"),
    "bgt_paine": ("bgt1819", 19.0, 3.8, "720:405:0:422"),
    "bgt_trophy_v": ("bgt1819", 26.4, 2.4, "720:405:0:422"),
    "bgt_team": ("bgt1819", 28.6, 2.3, "720:405:0:422"),
    "wc19_ro": ("wc19_runout", 7.6, 5.0, "720:405:0:430"),
    "wc19_dhoni": ("wc19_runout", 14.9, 5.5, "720:405:0:430"),
    "edge_close": ("bgt_edges", 3.3, 3.6, "720:405:0:110"),
    "edge_ade": ("bgt_edges", 6.9, 3.3, "720:405:0:720"),
    "edge_bri": ("bgt_edges", 17.3, 3.3, "720:405:0:720"),
    "edge_mel": ("bgt_edges", 27.6, 3.3, "720:405:0:720"),
    "edge_syd": ("bgt_edges", 34.5, 3.3, "720:405:0:720"),
    "edge_walk": ("bgt_edges", 44.9, 3.6, "720:405:0:110"),
    "perth_back": ("perth24_100", 0.0, 6.0, "720:405:0:440"),
    "perth_sky": ("perth24_100", 10.6, 4.5, "720:405:0:440"),
    "perth_bat": ("perth24_100", 16.7, 5.5, "720:405:0:440"),
    "nz24_bowler": ("nz24", 12.3, 3.6, "1268:620:0:0"),
    "nz24_cele": ("nz24", 53.8, 4.2, "1268:620:0:0"),
    "nz24_young": ("nz24", 33.2, 3.5, "1268:620:0:0"),
    "gg13": ("vk_gg_fight", 0.2, 4.8, "720:405:0:430"),
    "gg23": ("vk_gg_fight", 7.8, 5.5, "720:405:0:430"),
    "wc23_cele": ("wc23_50th", 5.4, 3.6, "720:405:0:440"),
    "wc23_arms": ("wc23_50th", 19.4, 3.0, "720:405:0:440"),
    "wc23_bow": ("wc23_50th", 30.6, 3.2, "720:405:0:440"),
    "rohit_note": ("rohit_retire", 2.8, 3.0, "1280:718:0:0"),
    "rohit_smile": ("rohit_retire", 33.0, 4.0, "1280:718:0:0"),
    "sting_a": ("sting", 1.0, 5.0, "220:150:55:5"),
    "sting_b": ("sting", 146.0, 4.0, "220:150:55:5"),
    "presser_a": ("presser21", 90.0, 6.2, "200:113:28:5"),
    "presser_b": ("presser21", 600.0, 6.5, "200:113:28:5"),
    "presser_c": ("presser21", 362.0, 10.4, "200:113:28:5"),
    "gambhir_bite": ("../../../gambhir/footage/presser", 179.0, 4.2, "400:225:120:40"),
}
for n, (src, ss, d, crop) in CLIPS.items():
    dst = f"footage/clips/{n}.mp4"
    if os.path.exists(dst):
        continue
    vf = f"crop={crop},scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,fps=30,setsar=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", S + src + ".mp4", "-t", str(d), "-an", "-vf", vf,
                    "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p", dst], check=True)
    print("cut", n)
