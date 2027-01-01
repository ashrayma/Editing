#!/usr/bin/env python3
"""Voice for the Gambhir reel: the creator's take (vo_raw/take_a.m4a) with Gambhir's own press-conference soundbites
(footage/presser.mp4) cut in at each jibe.

    python3 reel_vo.py [--check]  ->  out/vo_reel.wav + out/beats.json
EDL: (id, source, start, end, pause). source "U" = creator, "G" = Gambhir. ("gap", t0, t1) = cut at the quietest
point inside the window. Last clean take wins; the fumbled "teesra taana", follow ask and "humne socha" are dropped.
"""
import json, os, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vo_lib as V   # noqa: E402  (load / quietest / squeeze / resolve from the Sreesanth doc)

SR, G = V.SR, V.G
S, M, P = 0.03, 0.08, 0.18
EDL = [
    ("g_captains", "G", 179.22, 182.98, P),            # "So-called great captains have come here and have lost the series."
    ("hook", "U", 0.95, (G, 20.9, 21.5), P),           # Bhai… bomb phod diya … wo hain kaun?
    ("nri_ask", "U", 21.71, (G, 22.68, 22.78), S),     # Pehle aaya NRI…
    ("g_nri", "G", 12.50, 14.78, S),                   # "jo NRI status maintain karne aate hain yahan par"
    ("nri_who", "U", (G, 25.54, 25.66), 28.55, M),     # Ab ye sunte hi … Sunil Gavaskar!
    ("spk_ask", "U", 28.40, (G, 29.25, 29.45), S),     # Phir aaya…
    ("+", "U", 31.64, 32.84, S),                       # …kisi ka spokesperson
    ("g_spk", "G", 20.22, 22.62, S),                   # "aur aap yahan par spokesperson banke"
    ("spk_who", "U", 33.06, 38.40, M),                 # ungli seedha Ravi Shastri…
    ("bat_ask", "U", 40.98, 42.67, S),                 # Aur teesra taana toh full savage!
    ("g_bat", "G", 23.45, 25.95, S),                   # "commentators jo kabhi cricket bat ko haath nahi lagaya hai"
    ("bat_who", "U", (G, 47.98, 48.14), 52.85, P),     # Ab socho… Harsha Bhogle… kheli hi nahi
    ("cap", "U", 53.15, 63.30, P),                     # Lekin ruko… so-called great captains… Virat Kohli!
    ("follow", "U", 68.99, 73.33, P),                  # retake
    ("check", "U", 76.16, 79.20, S),                   # Humne socha…
    ("ledger", "U", 79.36, 85.25, S),                  # Record book kholi… 11 test…
    ("won", "U", 86.11, 90.40, S),                     # Jeeti kitni? Sirf do… Pataudi 1968… Dhoni 2009
    ("lost", "U", (G, 90.3, 90.6), 97.45, S),          # Bus khatam. Haare kaun? … Kohli 2020 mein 0-2
    ("gill", "U", 97.70, 99.82, S),                    # Aur Shubman Gill? 0-0. Haar nahi.
    ("+", "U", 102.15, 106.85, M),                     # 2009 ke baad pehli baar…
    ("dum", "U", 106.98, 109.56, M),                   # Gambhir ki baat mein dum toh hai, par ek minute!
    ("rain", "U", 109.94, (G, 114.85, 115.2), M),      # dono Test draw… barish le gayi
    ("y2024", "U", 115.29, (G, 121.62, 121.9), P),     # 2024 bhool gaye… 3-0 se dho diya tha
    ("end", "U", 121.88, (G, 125.62, 125.78), 0.0),    # Gambhir sahi ya galat? … comment mein
]
LEAD = 0.1
TEMPO = 1.10   # narration only; Gambhir's bites stay at natural speed


def stretch(seg):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={TEMPO}",
                        "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"], input=seg.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def load_g():
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "footage", "presser.mp4"), "-af",
                          "highpass=f=90,loudnorm=I=-17:TP=-2:LRA=6", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768


def main():
    V.TAKES = {"A": "take_a"}
    src = {"U": V.load("A"), "G": load_g()}
    fade = int(0.015 * SR)
    out_u, out_g, tl, t, pieces = [], [], [], 0.0, []
    for bid, so, s, e, pause in EDL:
        a = src[so]
        s2, e2 = V.resolve(a, s), V.resolve(a, e)
        seg = a[int(s2 * SR): int(e2 * SR)].copy()
        if so == "U" and len(seg) > 5 * SR:
            sq = V.squeeze(seg.copy(), max_gap=0.28, keep=0.16)
            if len(sq) > 0.7 * len(seg):      # never let the squeezer eat speech (noisy phone take)
                seg = sq
        if so == "U":
            seg = stretch(seg)
        r = np.linspace(0, 1, fade, dtype=np.float32)
        seg[:fade] *= r
        seg[-fade:] *= r[::-1]
        z = np.zeros_like(seg)
        out_u.append(seg if so == "U" else z)
        out_g.append(seg if so == "G" else z)
        d = len(seg) / SR
        if bid == "+":
            tl[-1]["end"] = round(t + d, 3)
        else:
            tl.append({"id": bid, "start": round(t, 3), "end": round(t + d, 3), "src": so, "from": round(s2, 2)})
        pieces.append((bid, seg, isinstance(s, tuple) or isinstance(e, tuple)))
        t += d
        if pause:
            gap = np.zeros(int(pause * SR), np.float32)
            out_u.append(gap); out_g.append(gap)
            t += pause

    def write(x, name, chain):
        raw = os.path.join(HERE, "out", name + "_raw.wav")
        with wave.open(raw, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", chain, "-ar", str(SR), "-ac", "1",
                        os.path.join(HERE, "out", name + ".wav")], check=True)

    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    write(np.concatenate(out_u), "vo_user", "highpass=f=80,afftdn=nf=-30,lowpass=f=14000,equalizer=f=3200:t=q:w=1.2:g=2.5,"
          "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,loudnorm=I=-16:TP=-1.5:LRA=7")
    write(np.concatenate(out_g), "vo_gambhir", "acompressor=threshold=-22dB:ratio=3:makeup=2,volume=1.0")
    # mix: user + Gambhir bites (bites sit ~1 dB under the narration, as "his voice")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, "out", "vo_user.wav"), "-i", os.path.join(HERE, "out", "vo_gambhir.wav"),
                    "-filter_complex", f"[1]volume=0.9[g];[0][g]amix=inputs=2:normalize=0,adelay={int(LEAD * 1000)}",
                    "-ar", "44100", "-ac", "1", os.path.join(HERE, "out", "vo_reel.wav")], check=True)
    beats = {"lines": {b["id"]: [round(b["start"] + LEAD, 3), round(b["end"] + LEAD, 3)] for b in tl},
             "vo_end": round(t + LEAD, 3), "no_vo": [], "src": {b["id"]: [b["src"], b["from"]] for b in tl}}
    json.dump(beats, open(os.path.join(HERE, "out", "beats.json"), "w"), indent=1)
    print(f"reel VO {t + LEAD:.1f}s")
    if "--check" in sys.argv:
        from faster_whisper import WhisperModel
        m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
        for bid, seg, cut in pieces:
            if cut:
                r, _ = m.transcribe(seg[::3], language="hi", beam_size=2, without_timestamps=True)
                print(bid, "->", " ".join(z.text.strip() for z in r))


if __name__ == "__main__":
    main()
