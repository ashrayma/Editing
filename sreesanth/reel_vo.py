#!/usr/bin/env python3
"""Voice for the 60-second Sreesanth reel, cut from the same recording as the doc (vo_raw/take_a.m4a).

    python3 reel_vo.py [--check]  ->  out/reel_vo_clean.wav, out/beats.json, out/vo_reel.wav (1.08x, pitch kept)
Order (TheCricketLounge playbook): action first frame + boldest claim by ~0:04, one legend pairing (Amir),
one shareable number (5 years vs life), the court flip-flop, 37, then a one-word question.
"""
import json, os, subprocess, sys, wave
import numpy as np
import build_vo as V

HERE = os.path.dirname(os.path.abspath(__file__))
SR, G = V.SR, V.G
S, M, P = 0.03, 0.08, 0.2
EDL = [
    ("catch", 82.78, 84.29, S),                          # "And he takes the catch!"
    ("custody", (G, 13.72, 13.96), 17.28, P),            # "6 years later, the same cricketer was in police custody"
    ("names", 246.62, 250.02, M),
    ("ban", 262.15, 266.97, P),
    ("amir", 304.88, 314.87, M),
    ("life", 315.65, (G, 318.95, 319.4), P),
    ("khc", 447.15, (G, 449.72, 450.1), S),              # "7th August 2017, Kerala High Court."
    ("quash", 464.47, (G, 468.12, 468.42), M),
    ("reverse", 485.12, 490.19, P),
    ("sc", 494.44, (G, 496.4, 496.62), S),               # "15 March 2019 ko Supreme Court…"
    ("+", (G, 502.1, 502.17), (G, 502.78, 502.86), S),   # "…pahunchta hai"
    ("setaside", 504.94, 512.09, P),
    ("seven", 542.91, 543.98, S),
    ("age37", 544.18, (G, 550.5, 551.0), P),
    ("question", 702.08, 705.13, S),
    ("+", 705.40, 707.65, M),
    ("comment", 710.34, (G, 712.35, 712.40), 0.0),       # "Comment mein yes or no zaroor likhna"
]
LEAD, TEMPO = 0.15, 1.08


def main():
    a = V.load("A")
    fade = int(0.012 * SR)
    out, tl, t, pieces = [], [], 0.0, []
    for bid, s, e, pause in EDL:
        s2, e2 = V.resolve(a, s), V.resolve(a, e)
        seg = V.squeeze(a[int(s2 * SR): int(e2 * SR)].copy(), max_gap=0.3, keep=0.2)
        r = np.linspace(0, 1, fade, dtype=np.float32)
        seg[:fade] *= r
        seg[-fade:] *= r[::-1]
        out.append(seg)
        d = len(seg) / SR
        if bid == "+":
            tl[-1]["end"] = round(t + d, 3)
        else:
            tl.append({"id": bid, "start": round(t, 3), "end": round(t + d, 3)})
        pieces.append((bid, seg, isinstance(s, tuple) or isinstance(e, tuple)))
        t += d
        if pause:
            out.append(np.zeros(int(pause * SR), np.float32))
            t += pause
    vo = np.concatenate(out)
    raw = os.path.join(HERE, "out", "reel_vo_raw.wav")
    with wave.open(raw, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(vo, -1, 1) * 32767).astype(np.int16).tobytes())
    clean = os.path.join(HERE, "out", "reel_vo_clean.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    "highpass=f=75,lowpass=f=15000,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=250:t=q:w=1:g=-2,"
                    "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,loudnorm=I=-16:TP=-1.5:LRA=7",
                    "-ar", str(SR), "-ac", "1", clean], check=True)
    beats = {"lines": {b["id"]: [round(b["start"] / TEMPO + LEAD, 3), round(b["end"] / TEMPO + LEAD, 3)] for b in tl},
             "vo_end": round(t / TEMPO + LEAD, 3), "no_vo": []}
    json.dump(beats, open(os.path.join(HERE, "out", "beats.json"), "w"), indent=1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clean, "-af", f"atempo={TEMPO},adelay={int(LEAD * 1000)}",
                    "-ar", "44100", "-ac", "1", os.path.join(HERE, "out", "vo_reel.wav")], check=True)
    print(f"reel VO {t / TEMPO + LEAD:.1f}s")
    if "--check" in sys.argv:
        from faster_whisper import WhisperModel
        m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
        for bid, seg, cut in pieces:
            if cut:
                r, _ = m.transcribe(seg[::3], language="en", beam_size=2, without_timestamps=True,
                                    initial_prompt="Hinglish, Roman script: Sreesanth, Supreme Court, Kerala High Court.")
                print(bid, "->", " ".join(z.text.strip() for z in r))


if __name__ == "__main__":
    main()
