#!/usr/bin/env python3
"""Clean the 27-min narration (src/vo1.m4a) -> out/vo_clean.wav + out/vo_map.json.
CUTS = retakes / fumbles / dead air (original seconds), found from the transcript; each edge snaps to the quietest
20 ms frame within +-0.35 s. Pauses inside kept audio longer than 0.75 s shrink to 0.5 s. 15 ms fades on every join.
map = [[o_start, o_end, n_start], ...] to move any original time onto the clean timeline."""
import json, subprocess, numpy as np, wave
SR = 48000
CUTS = [
    (25.45, 29.50),    # "aur December 2026 ... tri-" fumble, restarted
    (35.30, 39.50),    # "unki ce-" fumble, restarted
    (49.07, 52.25, 0.02),  # v3: drops the stray "hain" too ("khatam nahi hoti hain" -> "hoti")
#(49.95, 52.55),    # v2: "CEAT award show mein" said, then retaken as "CEAT awards mein"
    (70.85, 72.30),    # v2: "kya un-" false start before "kya unka team-first approach"
    (90.42, 92.08, 0.03),    # v2: "Should the team be... team... bigger": stumble cut to "be bigger" (v3: end tightened, stray "team" left)
    (54.86, 56.46, 0.1),     # v3: "aur doosre cricket le-" broke off, retaken
    (121.05, 122.72, 0.05),  # v3: "ek young" said twice
    (363.85, 365.84, 0.05),  # v3: "And that is a fair question" said twice
    (531.10, 533.64, 0.03),  # v3: "aur jab aapka decision se li-" and "aur aapke decis-" broke off; third take kept
    (772.48, 774.20, 0.05),  # v3: "senior core mein" said twice
    (833.40, 834.86, 0.04),  # v3 P2: "number extraordinary" said twice
    (1251.20, 1254.08, 0.03),  # v3 P2: "Shreyas has held a bat before" first take broke off; retake kept
    (1256.25, 1259.76, 0.04),  # v3 P2: "Harsh Goenka ne" three takes, last kept
    (1436.28, 1438.33, 0.04),  # v3 P2: "But here is where it-" broke off
    (1494.85, 1496.72, 0.04),  # v3 P2: "dressing room management par" said twice
    (94.20, 105.72, 0.12),   # v2: two incomplete takes; the third, complete take starts 105.84 (v1 cut into it)
    (109.68, 113.10, 0.05),  # v3: tightened so no mumble of the broken take is left
#(109.60, 113.10),  # v2: "unki personality ko sam-" broke off; retaken in full
    (181.90, 183.52),  # v2: "Yeh sirf ek tweet nahi tha" said twice
    (227.50, 232.75),  # v2: Kohli altercation line complete in take 1 (223.1-227.4); the retake broke off, so cut the retake instead
    (130.35, 132.50),  # v2: "India ko 275 r-" broke off, retaken
    (145.40, 148.60),  # v2: "jiske baad India cricket-" false start
    (171.20, 172.90),  # v2: "2011 W-" false start in the tweet read
    (188.30, 192.90),  # v2: muttered aside + dead air
    (199.90, 202.90),  # v2: muttered aside + dead air
    (295.75, 298.90),  # v2: "Gambhir ki test-" false start
    (328.10, 339.45),  # v2: three broken starts of the Asia Cup 2022 line, fourth take kept
    (367.60, 368.95),  # v2: "Cricket ek-" false start
    (428.75, 432.00),  # v2: "jab kisi player ko uske naam ki-" broke off, retaken
    (440.08, 443.45),  # v2: "aur jab criticism ko..." said twice
    (462.98, 466.95),  # v2: "Sachin ko ek match mein rest" said twice
    (538.60, 544.60),  # v2: criticism line, two earlier takes; third kept
    (566.75, 569.90),  # v2: "KKR ke mentor ke roop mein 2024-" broke off, retaken
    (592.90, 600.00),  # v2: "ek aisi team thi jisme kuchh-" broke off + dead air, retaken
    (619.10, 624.00),  # v2: "par unka tenure shuru hote hi-" broke off, retaken
    (660.30, 672.55),  # v2: review-meeting line, three takes; last kept
    (731.35, 736.65),  # v2: batting-problems line twice
    (741.25, 754.65, 0.2),  # v2: off-stump line, three broken takes; fourth kept
    (678.85, 682.40),  # v2: "Chief selector Ajit Agarkar bhi shamil the" said twice
    (819.75, 821.90),  # v2: "Kohli ne Test cricket se-" broke off, retaken
    (1005.30, 1012.95),  # v2: fans' question, first take broke off (v1 cut kept the broken one)
    (1025.35, 1032.05),  # v2: "sirf is wajah se" line twice; keep the second take whole
    (1045.50, 1049.75),  # v2: "ab ek aise angle se" three starts
    (1073.15, 1077.60),  # v2: "unki popularity ka commercial value" false starts + aside
    (1119.90, 1122.45),  # v2: "aur jab dono interests" two false starts
    (1148.00, 1152.50),  # v2: noise + dead air
    (1164.20, 1172.40),  # v2: Oval line, two broken takes
    (1177.85, 1179.98),  # v2: "video mein Gam-" broke off, retaken
    (1231.20, 1240.80),  # v2: widely-seen line twice (first take complete) + "aur phir CEAT" false start
    (1245.30, 1247.10),  # v2: "Harsha Bhogle ne j-" false start
    (1275.50, 1277.25),  # v2: "lekin context sabko-" false start
    (1300.60, 1306.50),  # v2: breaths/noise + dead air
    (1340.95, 1345.05),  # v2: "aur 2026 T20-" false start
    (1388.28, 1390.78),  # v2: "lekin coach ki role / coach ke" stumble
    (1416.80, 1419.55),  # v2: muttered aside + "mere" false start
    (1440.55, 1442.60),  # v2: "Team first cul-" broke off, retaken
    (1472.62, 1478.95),  # controversy-centre line twice (v2: cut the whole first take, keep the lead-in)
    (1534.30, 1536.00),  # v2: "har kisi ka apna ro-" false start
    (1556.85, 1558.30),  # v2: "superstar I-" false start
    (1585.95, 1589.93, 0.1),  # v2: "aur shayad isi liye unki/unka real test" two broken takes; full retake from 1589.96 kept
    (1323.55, 1325.27, 0.12),  # v2 p2: "lekin agar Gautam-" false start, retaken
    (1609.30, 1615.15),  # v2: "This is, that is the question..." stumble; clean retake kept
    (1618.60, 1623.75),  # v2: "And perhaps the most important line..." broke off, retaken
    (1636.90, 1638.25, 0.1),  # v2: "and no coach is-" broke off, retaken
    (250.50, 252.40),  # "jinhe Gambhir ne dispute kiya" twice
    (260.00, 272.90),  # three attempts at the established-fact line, last one kept
    (392.70, 401.80),  # Rohit line false start + dead air
    (407.60, 412.40),  # "commercial ecosystem" twice (v2: whole first take; v1 left its tail)
    (476.30, 481.00),  # rotation line twice
    (503.90, 514.90),  # dead air
    (863.00, 866.90),  # "important factor tha, family" twice
    (872.30, 878.30),  # family-helps line twice
    (959.20, 967.90),  # transition-period line twice
    (1310.40, 1316.90),  # handle-criticism line twice
    (1500.60, 1506.10),  # right-about-the-problem line twice (paused take kept)
    (1511.90, 1517.10),  # Kohli-vs-Gambhir line twice
    (1573.70, 1585.60),  # "real test" fumble + dead air
]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "src/vo1.m4a", "-ac", "1", "-ar", str(SR), "-af",
                      "highpass=f=70,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=8:release=120",
                      "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32).copy()
N = len(a) / SR
F = int(0.02 * SR)
rms = np.sqrt(np.convolve(a ** 2, np.ones(F) / F, mode="same"))


def snap(t, r=0.35):
    i0, i1 = int(max(0, t - r) * SR), int(min(N, t + r) * SR)
    return (i0 + int(np.argmin(rms[i0:i1:240])) * 240) / SR


keep, t = [], 0.0
for c in sorted(CUTS):
    s, e, r = (c + (0.35,))[:3]
    keep.append((t, snap(s, r))); t = snap(e, r)
keep.append((t, N))
# split kept pieces at long pauses (> 0.75 s) and shrink them to 0.5 s
quiet = rms < 0.012
pieces = []
for s, e in keep:
    i, i1 = int(s * SR), int(e * SR)
    seg_s = s
    j = i
    while j < i1:
        if quiet[j]:
            k = j
            while k < i1 and quiet[k]:
                k += 240
            if (k - j) / SR > 0.75:
                mid = (j + k) / 2 / SR
                pieces.append((seg_s, mid - 0.25)); seg_s = mid + 0.25
            j = k
        else:
            j += 240
    pieces.append((seg_s, e))
out, mp, n = [], [], 0.0
fade = int(0.015 * SR)
for s, e in pieces:
    seg = a[int(s * SR): int(e * SR)].copy()
    if len(seg) < 2 * fade:
        continue
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    mp.append([round(s, 3), round(e, 3), round(n, 3)])
    out.append(seg); n += len(seg) / SR
y = np.concatenate(out)
y = y / max(1e-6, np.abs(y).max()) * 0.89
import os
os.makedirs("out", exist_ok=True)
with wave.open("out/vo_clean.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y * 32767).astype(np.int16).tobytes())
json.dump({"map": mp, "duration": round(n, 3), "orig": round(N, 3)}, open("out/vo_map.json", "w"))
print(f"{N:.1f}s -> {n:.1f}s ({len(mp)} pieces)")
