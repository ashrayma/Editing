#!/usr/bin/env python3
"""Final voice track = clean narration + chapter breathers + CTAs (src/vo3.m4a) + real soundbites, in order.
-> out/vo_full.wav (48 kHz mono) + out/timeline.json:
   ins: [[clean_t, dur, kind, name, final_start], ...]   chapters: {n: final_t}   duration
   F(clean_t) = clean_t + sum(dur of inserts at or before clean_t)."""
import json, subprocess, wave, numpy as np
SR = 48000
CH = 2.2   # breather for a chapter card
BITE_GAP = 0.25


def load(path, a=None, b=None, chain="highpass=f=70"):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(a), "-to", str(b)] if a is not None else []) + ["-i", path, "-ac", "1", "-ar", str(SR),
           "-af", chain + ",loudnorm=I=-18:TP=-2", "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
    f = int(0.02 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    return x


VO3 = "src/vo3.m4a"
PRES = "../gambhir/footage/presser.mp4"
CEAT = "../gambhir_roast/clips/"
cta = lambda a, b: ("cta", VO3, a, b)            # noqa: E731
bite = lambda src, a=None, b=None: ("bite", src, a, b)  # noqa: E731
# (clean_t, label, [pieces]); a piece is ("pause", sec) or (kind, src, a, b)
INS = [
    (83.27, "cta1+ch1", [("pause", 0.4), cta(6.5, 20.2), ("pause", CH)]),
    (246.18, "ch2", [("pause", CH)]),
    (387.32, "ch3", [("pause", CH)]),
    (461.99, "ch4", [("pause", CH)]),
    (537.33, "ch5", [("pause", CH)]),
    (622.73, "ch6", [("pause", CH)]),
    (700.06, "cta2+ch7", [("pause", 0.4), cta(22.4, 28.8), ("pause", CH)]),
    (829.16, "ch8", [("pause", CH)]),
    (893.98, "ch9", [("pause", CH)]),
    (981.35, "ch10", [("pause", CH)]),
    (1053.92, "g_nri", [("pause", BITE_GAP), bite(PRES, 12.40, 14.85), ("pause", BITE_GAP)]),
    (1059.41, "g_bat", [("pause", BITE_GAP), bite(PRES, 23.35, 26.0), ("pause", 0.2), bite(PRES, 41.2, 43.95), ("pause", BITE_GAP)]),
    (1062.66, "g_utna", [("pause", BITE_GAP), bite(PRES, 1.9, 3.4), ("pause", BITE_GAP)]),
    (1088.19, "c_harsha", [("pause", BITE_GAP), bite(CEAT + "clip1_shreyas.mp4"), ("pause", BITE_GAP)]),
    (1095.73, "c_goenka", [("pause", BITE_GAP), bite(CEAT + "clip3_goenka.mp4"), ("pause", BITE_GAP)]),
    (1101.17, "c_gavaskar", [("pause", BITE_GAP), bite(CEAT + "clip4_gavaskar_hd.mp4"), ("pause", BITE_GAP)]),
    (1145.71, "ch11", [("pause", CH)]),
    (1227.38, "ch12", [("pause", CH)]),
    (1316.93, "end", [("pause", CH)]),
    (1422.73, "cta3+cta4", [("pause", 1.2), cta(37.3, 44.0), ("pause", 0.8), cta(47.7, 54.4), ("pause", 6.0)]),
]
# v2: insert points are written in v1 clean seconds; move them onto the current clean track
_M1 = json.load(open("out/vo_map_v1.json"))["map"]; _M2 = json.load(open("out/vo_map.json"))["map"]


def _remap(c):
    for a, b, n in _M1:
        if c <= n + (b - a) + 1e-6:
            o = a + max(0.0, c - n); break
    for a, b, n in _M2:
        if o < a:
            return n
        if o <= b:
            return n + (o - a)
    return _M2[-1][2] + _M2[-1][1] - _M2[-1][0]


INS = [(round(_remap(t), 3), lab, pcs) for t, lab, pcs in INS]
w = wave.open("out/vo_clean.wav"); assert w.getframerate() == SR
vo = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
out, ins, chapters, pos, shift = [], [], {}, 0, 0.0
for t, label, pieces in INS:
    i = int(t * SR); out.append(vo[pos:i]); pos = i
    f0 = t + shift
    for p in pieces:
        if p[0] == "pause":
            x = np.zeros(int(p[1] * SR), np.float32); kind, name, src_a = "pause", label, None
        else:
            kind, src, a, b = p
            x = load(src, a, b, "highpass=f=70,afftdn=nf=-25" if kind == "cta" else "highpass=f=90")
            x *= 0.9 if kind == "bite" else 1.0
            name = label
        ins.append([round(t, 3), round(len(x) / SR, 3), kind, name, round(t + shift, 3)])
        shift += len(x) / SR
        out.append(x)
    if label.startswith("ch") or "+ch" in label or label == "end":
        k = label.split("ch")[-1] if "ch" in label else "end"
        chapters[k] = round(t + shift - CH, 3)
out.append(vo[pos:])
y = np.concatenate(out)
y = y / max(1e-6, np.abs(y).max()) * 0.9
with wave.open("out/vo_full.wav", "wb") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y * 32767).astype(np.int16).tobytes())
json.dump({"ins": ins, "chapters": chapters, "duration": round(len(y) / SR, 3)}, open("out/timeline.json", "w"), indent=0)
print(f"{len(y) / SR:.1f}s", chapters)


# gen.py reads the film length from out/vo_timeline.json: keep it in step with this timeline
json.dump({"duration": round(len(y) / SR, 3), "beats": [{"id": "all", "start": 0.0, "end": round(len(y) / SR, 3), "text": ""}]},
          open("out/vo_timeline.json", "w"))
