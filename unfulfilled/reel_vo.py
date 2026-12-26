#!/usr/bin/env python3
"""Voice for the Adhoori XI reel: the creator's take (vo_raw/take_a.m4a) with Gambhir's own press-conference soundbites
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
EDL = [   # tight ~90 s cut: number + name + sting per player
    ("hook", "U", 1.85, 6.93, S),                       # Socho ek aisi Playing XI… talent, records, trophies
    ("hook2", "U", (G, 11.98, 12.07), 14.33, M),       # kisi ko apna potential dikhane ka mauka hi nahi mila
    ("hook3", "U", 14.85, 20.48, P),                    # Welcome to the Adhoori XI… har player ka ek number
    ("chand", "U", 22.85, 30.05, S),                    # 111 not out… ek bhi international match nahi
    ("+", "U", 30.23, (G, 30.95, 31.1), P),             # Unmukt Chand
    ("shaw", "U", 34.40, (G, 37.42, 37.5), S),          # opening partner: 18 saal mein Test century
    ("+", "U", 42.93, 44.32, S),                        # naam tha Prithvi Shaw
    ("+", "U", (G, 47.3, 47.47), 49.97, P),             # uska aakhri Test sirf 21 mein
    ("kambli", "U", 57.22, (G, 60.95, 61.08), S),       # agla number 54.20 Test average, Sachin ke bachpan ke dost
    ("+", "U", 64.32, 65.41, S),                        # Vinod Kambli
    ("+", "U", (G, 69.75, 69.88), 72.69, P),            # Test career sirf 23 mein khatam
    ("karun", "U", (G, 82.1, 82.24), 83.68, S),         # 303 not out
    ("+", "U", 83.97, 91.76, P),                        # teesre Test mein triple century… 8 saal
    ("rayudu", "U", 93.19, 96.72, S),                   # next number is 47 ODI average, Ambati Rayudu
    ("+", "U", 103.62, 107.97, P),                      # aur phir wo legendary 3D tweet
    ("capt", "U", (G, 110.85, 111.0), 113.05, S),       # lekin ab baari hai hamare captain ki
    ("follow", "U", 116.75, 121.51, P),                 # true cricket fan… follow
    ("kaif", "U", 129.73, 132.51, S),                   # Mohammad Kaif, U19 WC winning captain
    ("+", "U", 140.78, 145.01, P),                      # NatWest final ka hero… aakhri match 25 mein
    ("parthiv", "U", 145.59, (G, 146.3, 146.45), S),    # Wicket keeper:
    ("+", "U", 156.81, (G, 161.5, 161.68), S),          # itni chhoti umar mein Test debut… Parthiv Patel
    ("+", "U", 169.27, 174.13, P),                      # pehle Karthik, phir Dhoni…
    ("irfan", "U", 174.50, 180.53, S),                  # first over hat-trick… Irfan Pathan
    ("+", "U", (G, 182.78, 182.9), 185.73, P),          # lekin aakhri Test sirf 23 mein
    ("siva", "U", 185.97, 186.79, S),                   # Spinner:
    ("+", "U", 197.01, 200.45, S),                      # 17 saal mein Test debut, L Sivaramakrishnan
    ("+", "U", (G, 203.85, 203.95), 206.68, P),         # lekin Test career sirf 20 tak
    ("sree", "U", 211.79, 214.90, S),                   # pehla naam, 2007 WC winning catch, Sreesanth
    ("+", "U", (G, 217.15, 217.33), 220.69, P),         # lekin phir spot-fixing, 2013 mein ban
    ("aaron", "U", 228.65, (G, 230.95, 231.1), S),      # aur final naam, 150 km/h…
    ("+", "U", (G, 244.66, 244.78), 245.48, S),         # Varun Aaron
    ("+", "U", 245.68, 250.99, P),                      # stress fractures… 9 Test
    ("twist", "U", 267.47, 274.25, S),                  # teen U19 WC winning captains: Kaif, Unmukt, Shaw
    ("+", "U", 280.12, (G, 282.47, 282.58), P),         # lekin teeno ki senior India story adhoori reh gayi
    ("end", "U", 288.27, 291.57, S),                    # sabse bada what-if kaun?
    ("+", "U", 291.76, (G, 293.1, 293.26), 0.0),        # sirf ek naam comment karo
]
LEAD = 0.1
TEMPO = 1.15   # narration only; Gambhir's bites stay at natural speed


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
