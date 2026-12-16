#!/usr/bin/env python3
"""Clean voiceover from the user's take (incoming/vo_raw.m4a): keep only the good take of each line, drop the
fumbles and restarts, join with short pauses. Writes out/vo.wav (48 kHz mono) and out/beats.json (line timings).

Cut list from a word-level transcription of every pause-separated chunk (16 Dec 2026). Dropped:
19.6-21.2 "sabse mehenga anp-", 24.2-25.4 "pichla record sirf jo-", 28.7-29.8 "left handed top bit",
41.0-42.0 "aisi hi auction-", 46.2-47.8 "June... June mein", 48.4-53.3 "...Delhi bhej kar di, June mein ale-",
57.2-58.8 "wahi Pant jinho ne jin-".
"""
import json, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
LEAD, GAP, FADE = 0.15, 0.22, 0.012

# (line id, start, end) in the raw take
KEEP = [
    ("who",     2.30,  3.56),   # Kaun hai Siddharth Joon?
    ("salary",  3.80,  7.92),   # Woh ladka jise IPL mein Rohit aur Jasprit Bumrah dono se zyada salary milegi
    ("hook",    8.22, 14.30),   # 20 saal ka ladka ... 19 crore 75 lakh mein
    ("base",   14.62, 19.10),   # Base price sirf 30 lakh tha, yaani apni keemat se 65 guna zyada
    ("record", 21.80, 24.18),   # IPL history ka sabse mehenga uncapped player
    ("prev",   25.88, 28.38),   # Pichla record 14 crore aur 20 lakh ka tha
    ("profile",31.95, 34.66),   # Left-handed batter, top order, wicket keeper
    ("dpl",    35.38, 40.92),   # DPL 2026 mein 34 chhakke ... strike rate 200 se upar
    ("pant",   53.98, 57.02),   # June mein LSG ne Rishabh Pant ko wapas Delhi bhej diya
    ("pant27", 59.10, 61.90),   # Wahi Pant jise unhone 27 crore mein khareeda tha
    ("gone",   61.90, 63.82),   # Delhi ka left-handed keeper gaya
    ("mirror", 63.92, 67.90),   # toh LSG ne Delhi ka hi ek aur left-handed batter keeper dhoondh liya
    ("rival",  68.05, 70.66),   # Aur bidding mein saamne kaun tha? Delhi Capitals
    ("test",   70.72, 72.66),   # Ek ne India ko Test match jitaaye hain
    ("noball", 72.88, 75.58),   # Doosre ne abhi tak IPL ki gend tak nahi kheli hai
    ("vote",   75.86, 78.10),   # Steal ya gamble? Ek word mein comment karo
    ("follow", 79.30, 81.88),   # And if you are a true cricket fan, you must follow this page
]
CONTIGUOUS = {"gone"}  # follows the previous piece with no cut

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "incoming", "vo_raw.m4a"), "-ac", "1", "-ar", str(SR),
                      "-f", "f32le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32)
f = int(FADE * SR)
out = [np.zeros(int(LEAD * SR), np.float32)]
t, lines = LEAD, {}
for lid, s, e in KEEP:
    seg = a[int(s * SR):int(e * SR)].copy()
    if lid not in CONTIGUOUS:
        out.append(np.zeros(int(GAP * SR), np.float32)); t += GAP
        seg[:f] *= np.linspace(0, 1, f)
    seg[-f:] *= np.linspace(1, 0, f)
    lines[lid] = [round(t, 3), round(t + len(seg) / SR, 3)]
    out.append(seg); t += len(seg) / SR
out[1:2] = []  # no gap before the first line
t0 = lines["who"][0]
for k in lines: lines[k] = [round(v - GAP, 3) for v in lines[k]]
y = np.concatenate(out)
y = y / max(1e-6, np.abs(y).max()) * 0.89
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                "-af", "highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5",
                "-ar", "44100", "-c:a", "pcm_s16le", os.path.join(HERE, "out", "vo.wav")], input=y.tobytes(), check=True)
raw = {lid: s for lid, s, e in KEEP}
json.dump({"lines": lines, "raw": raw, "vo_end": round(len(y) / SR, 3), "no_vo": []}, open(os.path.join(HERE, "out", "beats.json"), "w"), indent=1)
print(f"vo {len(y)/SR:.2f}s"); print(json.dumps(lines))
