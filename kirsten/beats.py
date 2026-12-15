#!/usr/bin/env python3
"""Voiceover -> out/vo_reel.wav (44.1 kHz mono, LEAD seconds of air at the front) and out/beats.json.

Line times come from a faster-whisper (small) pass with word timestamps over incoming/vo.mp3
(the ElevenLabs "Harsh" Hinglish take, 97 s). Re-run whisper and update SEG if the VO is replaced.
"""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
LEAD = 0.1

# line id: (start, end) in the raw VO file
SEG = {
    "hook": (0.00, 3.78),      # Virat Kohli ka pehla coach aaj Sri Lanka ko coach kar raha hai
    "filmy": (4.06, 7.46),     # aur ye kahani itni filmy hai...
    "debut": (8.18, 13.86),    # 2008, 19 saal ka ladka Dambulla mein pehla ODI
    "whom": (14.50, 16.16),    # against kaun? Sri Lanka
    "coach": (16.58, 19.96),   # dressing room mein head coach kaun tha? Gary Kirsten
    "eden": (20.40, 25.22),    # December 2009, Eden Gardens, pehli ODI century
    "r107": (26.16, 29.00),    # ek sau saat run, aur against phir se Sri Lanka
    "gambhir": (29.08, 33.46), # wahi match jahan Gambhir ne 150 not out maare
    "award": (33.72, 37.34),   # man of the match award yuva Kohli ko de diya
    "today": (37.96, 41.64),   # wahi Gambhir jo aaj India ka head coach hai
    "same": (41.98, 47.60),    # dono ek hi aadmi ke neeche bade hue... Gary Kirsten
    "wait": (48.10, 50.24),    # lekin asli kahani abhi baaki hai
    "follow": (50.78, 55.40),  # true cricket fan ho toh follow karo, kyunki ye best part hai
    "final": (56.12, 59.94),   # 2 April 2011, Wankhede, World Cup final
    "score": (60.54, 62.22),   # India 31 pe 2
    "pav": (62.56, 64.66),     # Sachin aur Sehwag dono pavilion mein
    "crease": (65.08, 67.88),  # crease pe kaun? Gambhir aur Kohli
    "stand": (68.40, 73.80),   # Kirsten ke dono students, 83 run jode, match wapas kheench liya
    "six": (74.14, 77.52),     # Dhoni ne chhakka maara, 28 saal ka intezaar khatam
    "lap": (77.96, 82.52),     # lap of honour, Sachin ke saath Kirsten bhi kandhon par
    "now": (83.20, 85.88),     # aur aaj wahi Kirsten Sri Lanka ka coach hai
    "students": (86.84, 91.78),  # saamne uske do purane students, ek ballebaaz aur ek coach
    "vote": (92.28, 96.92),    # toh ab batao, Kohli ke liye best coach kaun? Kirsten ya Gambhir
}

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, "incoming", "vo.mp3"),
                    "-af", f"adelay={int(LEAD * 1000)},apad=pad_dur=3", "-ar", "44100", "-ac", "1",
                    os.path.join(HERE, "out", "vo_reel.wav")], check=True)
    lines = {k: [round(a + LEAD, 2), round(b + LEAD, 2)] for k, (a, b) in SEG.items()}
    json.dump({"lines": lines, "vo_end": lines["vote"][1], "no_vo": []},
              open(os.path.join(HERE, "out", "beats.json"), "w"), indent=1)
    print("beats ok")
