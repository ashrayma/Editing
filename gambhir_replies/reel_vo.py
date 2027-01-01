#!/usr/bin/env python3
"""Voice for the Gambhir-replies reel (Part 2): the creator's take (vo_raw/take_a.m4a) with Gambhir's own press-conference soundbites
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
    ("hook", "U", 1.98, 13.36, P),                      # Bhai… 24 ghante… teeno ka style alag. Pehla jawab Shastri… full savage
    ("s_hats", "U", 14.06, 17.60, S),                   # raat ko X pe likha, Hats off to Head Coach India!
    ("s_noname", "U", 17.94, 21.03, M),                 # naam bhi nahi liya…
    ("s_trans", "U", 21.26, 25.73, S),                  # aisi team… hamesha transition mein
    ("+", "U", 25.90, 27.01, M),                        # kya achievement hai!
    ("s_last", "U", 29.63, 31.58, S),                   # aur last line toh bhai aag hai (retake)
    ("s_exp", "U", 31.62, (G, 34.46, 34.54), S),        # Experience optional, transition permanent. Well done.
    ("s_excuse", "U", 39.70, 42.87, P),                 # matlab seedha bolo, har baar haar ka ek hi bahana… transition (3rd take)
    ("b_intro", "U", 43.23, 48.37, S),                  # Doosra jawab Harsha Bhogle… bat nahi pakda
    ("b_lang", "U", 48.55, 56.24, S),                   # batting ki language mein… off stump ke bahar
    ("+", "U", 56.41, 58.45, M),                        # bowler ka aggression waste
    ("b_long", "U", 58.60, 63.71, S),                   # maine bahut lambi innings… guard le raha hoon
    ("b_leave", "U", 64.07, 66.38, M),                  # bina bat pakde, ekdum perfect leave!
    ("b_goenka", "U", 69.51, 72.72, P),                 # Harsh Goenka… what a classy answer
    ("g_intro", "U", 72.98, 77.46, P),                 # Aur teesra… Sunil Gavaskar… sabse zyada joda gaya (1st take ends clean)
    ("follow", "U", 116.28, 118.81, P),                 # And if you are a true cricket fan… (moved here: before the reveal)
    ("g_what", "U", 84.07, 89.90, S),                   # Aur unhone kya kiya? Kuch nahi! … halla ho
    ("g_quote", "U", 90.08, 94.23, S),                  # main jo bhi hoon… ek hint bhi de diya
    ("g_season", "U", 94.26, 96.42, P),                 # shayad season khatam hone ke baad bolunga
    ("styles", "U", 96.63, 101.27, P),                  # savage, classy, silent… Gambhir abhi tak chup
    ("end", "U", 104.94, 108.55, S),                    # sabse best jawab kiska tha? Shastri, Harsha ya Gavaskar
    ("+", "U", 108.68, 111.92, S),                      # bas number likho comment mein, ek, do ya teen
    ("part3", "U", 112.41, 115.69, 0.0),                # part 3 ke liye follow… Gambhir chup rehne walon mein se nahi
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
    src = {"U": V.load("A")}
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
