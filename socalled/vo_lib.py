#!/usr/bin/env python3
"""Assemble the clean voiceover from the raw takes: best take per line, fumbles and retakes cut out.

    python3 build_vo.py           ->  out/vo_clean.wav (48 kHz mono) + out/vo_timeline.json
    python3 build_vo.py --check   ->  also re-transcribe every piece cut mid-phrase (sanity check)

EDL entries: (beat_id, take, start, end, pause_after). `start`/`end` may be ("gap", t0, t1): the cut lands
on the quietest 30 ms inside that window, i.e. the breath between two words. Every join gets 12 ms fades.
One take (vo_raw/take_a.m4a). Last clean take wins.
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TAKES = {"A": "take_a"}
S, M, PARA, CH, SL = 0.04, 0.10, 0.30, 1.2, 0.65   # SL: the slow court stretch (KHC reversal -> Supreme Court)
G = "gap"
J = "+"   # continuation: this piece belongs to the previous beat

EDL = [
    # --- HOOK
    ("h_wc", "A", 2.54, 12.12, M),
    ("h_custody", "A", 13.13, 17.28, M),
    ("h_ban", "A", 17.43, (G, 19.52, 19.72), S),
    ("h_court", "A", 24.20, 28.12, S),               # retake of the court line
    ("h_never", "A", 28.24, 31.26, M),
    ("h_what", "A", 35.69, 40.82, M),               # 2nd take
    ("h_sc", "A", 48.71, 51.99, S),                 # 3rd (complete) take
    ("h_why", "A", 52.09, (G, 55.1, 55.6), PARA),
    ("h_title", "A", (G, 55.1, 55.6), 58.44, CH),
    # --- CH1 THE HERO
    ("c1_date", "A", 60.22, (G, 65.25, 65.6), M),    # minus the false start "last over"
    ("c1_lastover", "A", 68.62, (G, 73.75, 73.95), S),
    ("c1_ball", "A", (G, 73.75, 73.95), (G, 75.04, 75.22), S),
    ("c1_fielder", "A", 77.01, 81.03, S),
    ("c1_takes", "A", 82.78, 84.29, S),              # the clean "takes the catch"
    ("c1_champs", "A", 84.53, 86.38, PARA),
    ("c1_history", "A", 88.53, (G, 93.3, 93.45), M),
    ("c1_personality", "A", 94.85, 98.88, M),
    ("c1_hero", "A", 99.12, 104.38, M),
    ("c1_famous", "A", 104.76, 111.56, CH),
    # --- CH2 THE FIRE INSIDE HIM
    ("c2_2006", "A", 117.26, 120.76, S),
    ("c2_nel", "A", 120.86, 124.84, S),
    ("c2_six", "A", 124.91, 126.29, M),
    ("c2_dance", "A", 126.54, 132.47, M),
    ("c2_2008", "A", 132.80, 137.42, M),
    ("c2_after", "A", 137.56, 139.57, S),
    ("c2_slap", "A", 140.13, 144.00, M),
    ("c2_emotion", "A", 144.26, 149.44, M),
    ("c2_forward", "A", 149.54, 153.78, M),
    ("c2_tease", "A", 154.38, 166.05, CH),
    # --- CH3 TWO WORLD CUPS
    ("c3_date", "A", 167.09, 171.12, S),
    ("c3_xi", "A", 171.18, 174.56, M),
    ("c3_28", "A", 175.04, 177.97, M),
    ("c3_two", "A", 178.09, 181.33, M),
    ("c3_think", "A", 183.57, 188.43, M),
    ("c3_talent", "A", 206.68, 211.28, M),          # last, complete take
    ("c3_felt", "A", 216.90, 220.99, M),
    ("c3_nobody", "A", 221.21, 223.97, S),
    ("c3_because", "A", 224.34, 230.67, CH),
    # --- CH4 THE NIGHT EVERYTHING CHANGED
    ("c4_ipl", "A", 231.45, 236.89, M),
    ("c4_police", "A", 237.34, (G, 243.8, 244.05), S),
    ("c4_names", "A", 246.62, 250.02, M),
    ("c4_imagine", "A", 250.46, 259.12, M),
    ("c4_worse", "A", 259.17, 262.11, M),
    ("c4_ban", "A", 262.15, 266.97, M),
    ("c4_hold", "A", 274.99, 282.18, M),            # retake
    ("c4_comparison", "A", 282.40, 284.87, M),
    ("c4_amir", "A", 290.41, 297.36, M),            # retake
    ("c4_back", "A", 298.27, 303.66, CH),
    # --- CH5 THE COMPARISON
    ("c5_2010", "A", 304.88, 314.87, M),
    ("c5_life", "A", 315.65, 321.54, M),
    ("c5_icc", "A", 321.62, (G, 324.98, 325.22), M),
    ("c5_question", "A", 328.09, (G, 331.25, 331.5), S),
    (J, "A", 333.43, 334.87, S),
    (J, "A", 335.20, 336.92, PARA),
    ("mid_cta", "A", 339.10, 344.60, S),
    ("mid_stories", "A", 344.97, 350.02, PARA),
    ("c5_back", "A", 350.03, (G, 356.4, 357.3), M),
    ("c5_2015", "A", 366.66, 372.59, S),            # retake
    ("c5_simple", "A", 372.80, 375.07, CH),
    # --- CH6 THE FIRST BIG TWIST
    ("c6_date", "A", 375.91, 379.72, S),
    (J, "A", 379.78, (G, 381.0, 381.45), M),
    ("c6_court", "A", 384.25, 389.05, M),
    ("c6_huge", "A", 389.34, 391.86, S),
    ("c6_relief", "A", 392.01, 394.98, M),
    ("c6_problem", "A", 395.46, 402.52, M),
    ("c6_discharge", "A", 408.80, 415.38, M),       # retake
    ("c6_far", "A", 415.59, 419.05, M),
    ("c6_fight", "A", 419.35, 421.76, S),
    ("c6_bcci", "A", 422.10, 426.40, M),
    ("c6_challenge", "A", 431.84, 434.75, S),
    (J, "A", 434.85, 437.62, M),
    ("c6_last", "A", 437.81, 439.81, CH),
    # --- CH7 THE SEVEN-YEAR BATTLE (slow)
    ("c7_aug", "A", 447.15, (G, 453.12, 453.3), M),
    ("c7_quash", "A", 464.47, (G, 468.12, 468.42), SL),  # 3rd take
    ("c7_hope", "A", (G, 468.12, 468.42), 471.82, SL),
    ("c7_unfort", "A", 471.89, 474.89, SL),
    ("c7_oct", "A", 480.04, 484.89, S),
    ("c7_reverse", "A", 485.12, 490.19, SL + 0.4),
    ("c7_still", "A", 490.75, 491.92, S),
    (J, "A", 492.01, 494.05, SL),
    ("c7_sc", "A", 494.44, (G, 496.4, 496.62), S),      # "15 March 2019 ko Supreme Court…"
    (J, "A", (G, 502.1, 502.17), 504.44, SL),           # "…pahunchta" from the retake (which says the wrong month)
    ("c7_setaside", "A", 504.94, 512.09, SL + 0.4),
    ("c7_notyet", "A", 514.55, 520.79, SL),
    ("c7_ombud", "A", 526.74, 537.19, M),
    ("c7_2020", "A", 537.40, 541.39, M),
    ("c7_seven", "A", 542.91, 543.98, M),
    ("c7_37", "A", 544.18, (G, 550.5, 551.0), M),
    ("c7_question", "A", 565.95, 573.40, CH),       # 5th, complete take
    # --- CH8 THE COMEBACK
    ("c8_2021", "A", 574.49, 580.50, M),
    ("c8_smat", "A", 581.05, 588.56, S),
    ("c8_restart", "A", 590.70, 595.24, S),
    (J, "A", 595.45, (G, 598.3, 598.5), M),
    ("c8_ranji", "A", 599.76, 606.71, M),
    ("c8_retire", "A", 611.84, 620.39, PARA),       # 2nd, full take
    ("c8_heart", "A", 624.88, 630.41, S),
    (J, "A", 630.47, 633.52, CH),
    # --- CH9 THE FINAL VERDICT
    ("f_story", "A", 635.83, 643.69, M),
    ("f_arrest", "A", 643.85, (G, 646.3, 646.58), S),
    ("f_relief", "A", 649.53, 657.64, M),
    ("f_loss", "A", 657.78, (G, 661.7, 662.6), PARA),   # the "27 se 34" line is left out (should be 30-37)
    ("f_seven", "A", 677.98, (G, 680.8, 680.95), S),
    (J, "A", 682.81, 684.99, M),
    ("f_catch", "A", 685.19, (G, 688.6, 688.77), S),
    (J, "A", 696.06, 701.65, M),
    ("f_question", "A", 702.08, 705.13, S),
    (J, "A", 705.40, 707.65, M),
    ("f_honest", "A", 707.81, 710.10, M),
    ("f_comment", "A", 710.34, 719.61, M),
    ("f_follow", "A", 720.95, (G, 722.8, 722.97), S),
    (J, "A", 724.64, 727.78, 0.0),
]

def load(take):
    path = os.path.join(HERE, "vo_raw", TAKES[take] + ".m4a")
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768


def quietest(a, t0, t1, win=0.03):
    s, e = int(t0 * SR), int(t1 * SR)
    w = int(win * SR)
    seg = a[s:e]
    n = (len(seg) - w) // (w // 3)
    best, bt = 1e9, t0
    for k in range(n):
        i = k * (w // 3)
        r = float(np.mean(seg[i:i + w] ** 2))
        if r < best:
            best, bt = r, t0 + (i + w / 2) / SR
    return bt


def squeeze(seg, max_gap=0.40, keep=0.26):
    """Shorten any pause inside a piece longer than max_gap to `keep` seconds (crossfaded), so lines flow."""
    hop = SR // 100
    n = len(seg) // hop
    if n < 10:
        return seg
    db = 20 * np.log10(np.sqrt(np.mean(seg[: n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9)
    quiet = db < max(np.percentile(db, 10) + 12, np.percentile(db, 70) - 26)
    out, i, last = [], 0, 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) / 100 > max_gap and i > 0 and j < n:      # interior pause only
                cut0 = (i * hop) + int(keep / 2 * SR)
                cut1 = (j * hop) - int(keep / 2 * SR)
                out.append(seg[last:cut0])
                last = cut1
            i = j
        else:
            i += 1
    out.append(seg[last:])
    if len(out) == 1:
        return seg
    f = int(0.01 * SR)
    res = out[0]
    for p in out[1:]:
        if len(res) > f and len(p) > f:
            x = np.linspace(0, 1, f, dtype=np.float32)
            res = np.concatenate([res[:-f], res[-f:] * (1 - x) + p[:f] * x, p[f:]])
        else:
            res = np.concatenate([res, p])
    return res


def resolve(a, t):
    return quietest(a, t[1], t[2]) if isinstance(t, tuple) else t


def main():
    audio = {k: load(k) for k in TAKES}
    fade = int(0.012 * SR)
    out, timeline, t = [], [], 0.0
    pieces = []
    for bid, take, s, e, pause in EDL:
        a = audio[take]
        s2, e2 = resolve(a, s), resolve(a, e)
        seg = squeeze(a[int(s2 * SR): int(e2 * SR)].copy())
        ramp = np.linspace(0, 1, fade, dtype=np.float32)
        seg[:fade] *= ramp
        seg[-fade:] *= ramp[::-1]
        out.append(seg)
        dur = len(seg) / SR
        if bid == J:
            timeline[-1]["end"] = round(t + dur, 3)
            timeline[-1]["src"].append([round(s2, 3), round(e2, 3)])
        else:
            timeline.append({"id": bid, "start": round(t, 3), "end": round(t + dur, 3), "take": take,
                             "src": [round(s2, 3), round(e2, 3)]})
        pieces.append((bid, seg, isinstance(s, tuple) or isinstance(e, tuple)))
        t += dur
        if pause:
            out.append(np.zeros(int(pause * SR), np.float32))
            t += pause
    vo = np.concatenate(out)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    raw = os.path.join(HERE, "out", "vo_raw_concat.wav")
    import wave
    with wave.open(raw, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(vo, -1, 1) * 32767).astype(np.int16).tobytes())
    # voice chain: rumble cut, gentle presence, steady compression, broadcast loudness
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    "highpass=f=75,lowpass=f=15000,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=250:t=q:w=1:g=-2,"
                    "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,"
                    "loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", str(SR), "-ac", "1",
                    os.path.join(HERE, "out", "vo_clean.wav")], check=True)
    json.dump({"duration": round(t, 3), "beats": timeline}, open(os.path.join(HERE, "out", "vo_timeline.json"), "w"),
              indent=1)
    print(f"VO {t:.1f}s, {len(EDL)} pieces")

    if "--check" in sys.argv:
        from faster_whisper import WhisperModel
        m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
        for bid, seg, cut in pieces:
            if not cut:
                continue
            x = seg[::3]  # 48k -> 16k
            r, _ = m.transcribe(x, language="en", beam_size=2, without_timestamps=True,
                                initial_prompt="Hinglish, Roman script: Sreesanth, Supreme Court, Kerala High Court, BCCI.")
            print(bid, "->", " ".join(z.text.strip() for z in r))


if __name__ == "__main__":
    main()
