#!/usr/bin/env python3
"""Voice for the So-called captain movie reel (Gambhir saga Part 3): the creator's take (vo_raw/take_a.m4a) with Gambhir's own press-conference soundbites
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
    ("g_open", "G", 179.22, 182.98, P),                 # Gambhir: "So-called great captains have come here and have lost the series."
    ("hook", "U", 2.99, (G, 4.05, 4.32), S),            # So-called captain?
    ("+", "U", 9.89, 15.50, P),                         # Gambhir bhai, ek baar numbers chhodo… Kohli ne actually kya kiya (retake)
    ("past", "U", 15.79, (G, 21.2, 21.45), S),          # Ek waqt tha… conditions tough hogi,
    ("+", "U", 25.28, 28.79, P),                        # opposition strong hogi, series almost impossible
    ("mind", "U", 30.75, 36.51, M),                     # Lekin Kohli ne ye mindset hi badal diya… jeetne jayegi
    ("+", "U", 39.44, 41.47, M),                        # aur sabse pehle badla team ka attitude (retake)
    ("fit", "U", 49.44, 53.17, M),                      # Fitness became non-negotiable, fast bowling became a weapon (3rd take)
    ("pace", "U", 61.04, 65.72, M),                     # support bowlers nahi rahe, they became match winners (retake)
    ("aus", "U", 65.76, 73.20, S),                      # Remember 2018… Bumrah, Shami, Ishant
    ("+", "U", 73.54, 78.69, P),                        # first Asian team to win Test series in Australia
    ("rev", "U", 79.40, (G, 82.42, 82.66), S),          # Lekin revolution sirf victories tak limited nahi raha
    ("rank", "U", 85.77, 91.96, S),                     # 42 consecutive months No.1 (retake)
    ("mace", "U", 97.33, 99.97, P),                     # teen consecutive years Test mace apne naam ki (3rd take)
    ("passion", "U", 100.12, 104.30, S),                # yahi format… sabse zyada passionate
    ("+", "U", 104.70, (G, 107.06, 107.26), S),         # unke liye Test cricket survival game nahi tha
    ("+", "U", 110.83, 113.00, P),                      # It was about dominating for 5 days (retake)
    ("fans", "U", (G, 118.45, 118.62), 120.97, S),     # isi aggression ne saath fans ko bhi badal diya (2nd take only)
    ("+", "U", 121.09, 128.24, S),                      # subah uthke Test dekhna exciting…
    ("+", "U", 128.66, 132.68, P),                      # result nahi, battle witness karne
    ("fair", "U", 132.71, 136.41, S),                   # Kohli perfect nahi the, failures bhi the
    ("+", "U", 137.11, 139.22, P),                      # But before we judge him, one question
    ("follow", "U", 142.14, 145.95, S),                 # agar aapko bhi lagta hai… nayi identity di (retake)
    ("+", "U", 146.06, 148.09, P),                      # toh Cricket Lounge ko follow zaroor karna
    ("proof", "U", (G, 157.6, 158.0), 169.59, P),      # (second) Because 40 wins in 68 Tests… Gambhir bhai, so-called… lekin
    ("legacy", "U", 170.66, (G, 173.99, 174.05), S),   # jis team ko duniya overseas lightly leti thi (stop before the repeated "usse")
    ("+", "U", 177.86, 183.95, P),                      # usse most feared Test sides mein ek banane mein contribution
    ("end", "U", 184.06, 191.42, 0.0),                  # He didn't just change India's result, he changed India's belief… so-called?
]
LEAD = 0.1
TEMPO = 1.08   # narration only; Gambhir's bites stay at natural speed


def stretch(seg):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={TEMPO}",
                        "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"], input=seg.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def load_g():
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "..", "gambhir", "footage", "presser.mp4"), "-af",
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
