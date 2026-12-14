#!/usr/bin/env python3
"""Cut the user's match clips into short muted 1920x1080 moments -> footage/clips/<name>.mp4.
crop = w:h:x:y of the picture with every broadcast bug / watermark / scorebar outside it
(ICC + Star + JioHotstar + Sky + KineMaster), so nothing needs blurring. slow = slow-motion factor
(motion-interpolated, 30 fps out). Grade, grain and vignette are added in the composition, the same for every source."""
import os, subprocess, sys
S = "src/user/"
W11 = "1040:585:120:0"      # 2011 final: scorebar (ICC logo) below y=600
W11H = "906:510:187:0"      # 2011 shots with a name super (it carries an ICC logo) at y=520-600
W07 = "574:323:{x}:115"     # 2007: pillarbox, KineMaster + Star bug top-right, scorebar/airtel below y=438
OV = "520:292:0:40"          # Oval: top panel only, Sky logo starts at x=536
V = "720:405:0:{y}"         # vertical 720x1280 sources (CT 2025, T20 WC 2026): logos sit above y=210
CLIPS = {
    # 2011 World Cup final, Gambhir 97
    "w11_close":   ("v_wc2011_97", 12.0, 5.0, W11H, 1),
    "w11_wide":    ("v_wc2011_97", 19.5, 3.5, W11, 1),
    "w11_back5":   ("v_wc2011_97", 24.0, 3.5, W11, 1),
    "w11_dhoni":   ("v_wc2011_97", 29.0, 3.0, W11, 2),
    "w11_bat":     ("v_wc2011_97", 36.0, 3.5, W11, 1),
    "w11_stance":  ("v_wc2011_97", 40.5, 3.0, W11, 1),
    "w11_bowled":  ("v_wc2011_97", 49.0, 3.0, W11, 2),
    "w11_sanga":   ("v_wc2011_97", 56.0, 3.0, W11, 1),
    "w11_fan":     ("v_wc2011_97", 60.0, 3.0, W11, 1),
    "w11_slcele":  ("v_wc2011_97", 64.5, 3.5, W11, 1),
    "w11_replay":  ("v_wc2011_97", 79.0, 2.5, W11, 2),
    "w11_walk":    ("v_wc2011_97", 84.0, 3.5, W11H, 2),
    "w11_walk2":   ("v_wc2011_97", 88.0, 3.5, W11H, 1),
    "w11_ovation": ("v_wc2011_97", 92.0, 4.0, W11, 1),
    "w11_dress":   ("v_wc2011_97", 95.5, 4.0, W11, 1),
    "w11_msd_in":  ("v_wc2011_97", 99.5, 3.5, W11, 1),
    # 2007 T20 World Cup final, Gambhir 75
    "w07_open":    ("v_wc2007_75", 0.5, 4.0, W07.format(x=150), 1),
    "w07_crowd":   ("v_wc2007_75", 40.0, 4.0, W07.format(x=120), 1),
    "w07_drive":   ("v_wc2007_75", 56.0, 4.0, W07.format(x=150), 1),
    "w07_flags":   ("v_wc2007_75", 96.0, 3.5, W07.format(x=100), 1),
    "w07_yuvi":    ("v_wc2007_75", 112.0, 4.0, W07.format(x=150), 1),
    "w07_fifty":   ("v_wc2007_75", 128.0, 4.5, W07.format(x=150), 1),
    "w07_helmet":  ("v_wc2007_75", 151.0, 2.5, W07.format(x=150), 2),
    "w07_six":     ("v_wc2007_75", 191.0, 2.5, W07.format(x=110), 2),
    "w07_crowd6":  ("v_wc2007_75", 184.0, 4.0, W07.format(x=120), 1),
    "w07_walk":    ("v_wc2007_75", 215.0, 4.0, W07.format(x=150), 1),
    "w07_75":      ("v_wc2007_75", 223.0, 5.0, "436:245:219:115", 1),  # tighter: drops the 75 (54) name super
    # Champions Trophy 2025
    "ct_hand":     ("v_ct2025", 15.5, 4.5, V.format(y=230), 1),
    "ct_jump":     ("v_ct2025", 24.5, 2.5, V.format(y=560), 2),
    "ct_trophy":   ("v_ct2025", 30.0, 3.0, V.format(y=300), 1),
    "ct_smoke":    ("v_ct2025", 36.0, 4.0, V.format(y=560), 1),
    "ct_gill":     ("v_ct2025", 45.0, 2.0, V.format(y=180), 2),
    "ct_fire":     ("v_ct2025", 48.5, 4.0, V.format(y=220), 1),
    "ct_lift":     ("v_ct2025", 54.0, 2.5, V.format(y=160), 2),
    # T20 World Cup 2026
    "t26_lift":    ("v_t20wc2026", 4.2, 2.0, V.format(y=300), 2),
    "t26_team":    ("v_t20wc2026", 6.2, 2.5, V.format(y=420), 1),
    "t26_photo":   ("v_t20wc2026", 10.0, 3.5, V.format(y=560), 1),
    "t26_fire":    ("v_t20wc2026", 14.8, 1.5, V.format(y=300), 2),
    "t26_hardik":  ("v_t20wc2026", 16.3, 1.6, V.format(y=230), 2),
    "t26_final":   ("v_t20wc2026", 19.2, 3.5, V.format(y=520), 1),
    # The Oval 2025: Gambhir and the groundsman (top panel)
    "ov_point":    ("v_oval", 0.0, 3.0, OV, 2),
    "ov_point2":   ("v_oval", 5.5, 4.5, OV, 1),
    "ov_arms":     ("v_oval", 11.5, 4.5, OV, 1),
    # second pass (Dec 2026): more b-roll for Ch11, Ch12 and the ending, from moments not used above
    "w07_a":       ("v_wc2007_75", 8.0, 4.0, W07.format(x=150), 1),
    "w07_b":       ("v_wc2007_75", 20.0, 4.0, W07.format(x=150), 1),
    "w07_c":       ("v_wc2007_75", 30.0, 4.0, W07.format(x=120), 1),
    "w07_d":       ("v_wc2007_75", 70.0, 4.0, W07.format(x=150), 1),
    "w07_e":       ("v_wc2007_75", 80.0, 4.0, W07.format(x=150), 1),
    "w07_f":       ("v_wc2007_75", 140.0, 4.0, W07.format(x=150), 1),
    "w07_g":       ("v_wc2007_75", 160.0, 4.0, W07.format(x=150), 1),
    "w07_h":       ("v_wc2007_75", 170.0, 2.0, W07.format(x=150), 2),
    "w07_i":       ("v_wc2007_75", 200.0, 4.0, W07.format(x=150), 1),
    "w07_j":       ("v_wc2007_75", 208.0, 3.0, W07.format(x=150), 1),
    "w11_a":       ("v_wc2011_97", 1.5, 4.0, "874:491:203:0", 1),  # tighter: drops Thisara PERERA name super
    "w11_b":       ("v_wc2011_97", 6.5, 4.0, W11, 1),
    "w11_c":       ("v_wc2011_97", 44.5, 4.0, W11, 1),
    "w11_d":       ("v_wc2011_97", 52.5, 3.0, W11, 1),
    "w11_e":       ("v_wc2011_97", 68.0, 2.0, W11, 2),
    "w11_f":       ("v_wc2011_97", 73.0, 2.1, W11, 1.905),  # clean 2.1s slowed to 4s: scorebar slides in after
    "ct_a":        ("v_ct2025", 2.0, 4.0, V.format(y=400), 1),
    "ct_b":        ("v_ct2025", 7.0, 4.0, V.format(y=400), 1),
    "ct_c":        ("v_ct2025", 11.0, 4.0, V.format(y=400), 1),
    "ct_d":        ("v_ct2025", 20.0, 4.0, V.format(y=400), 1),
}


def cut(name, src, ss, dur, crop, slow):
    out = f"footage/clips/{name}.mp4"
    if os.path.exists(out) and "-f" not in sys.argv:
        return
    vf = f"crop={crop},scale=1920:1080:flags=lanczos,unsharp=5:5:0.6:5:5:0.0"
    if slow > 1:
        vf = f"crop={crop},minterpolate=fps={30 * slow}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,setpts={slow}*PTS,fps=30," \
             f"scale=1920:1080:flags=lanczos,unsharp=5:5:0.6:5:5:0.0"
    else:
        vf = "fps=30," + vf
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", S + src + ".mp4", "-an",
                    "-vf", vf, "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", out], check=True)
    print(name, "x%d" % slow if slow > 1 else "", flush=True)


if __name__ == "__main__":
    os.makedirs("footage/clips", exist_ok=True)
    for n, (src, ss, d, cr, sl) in CLIPS.items():
        cut(n, src, ss, d, cr, sl)
    print("CUT_DONE")
