#!/usr/bin/env python3
"""Edit the raw hook take (vo_raw/hook.m4a) -> vo_raw/hook_edit.wav (see KEEP for the two retakes removed):
drop lead-in silence, tighten the 1.8 s mid-line pause ("unhone Rohit ko | phone kiya"), drop the false start of the
"Toh phir aisa kya hua" line (30.40-40.55 s, re-said cleanly after), light denoise, level-matched to the body VO."""
import subprocess, numpy as np, soundfile as sf
SR = 44100
KEEP = [(1.85, 23.82), (26.40, 30.40), (40.55, 51.73)]  # cuts: false start "unhone Rohit ko" (re-said), false start of line 8
f = "highpass=f=70,afftdn=nf=-42:nr=10"
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "vo_raw/hook.m4a", "-af", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                 capture_output=True).stdout, np.float32)
fade = int(0.02 * SR)
parts = []
for x, y in KEEP:
    p = a[int(x * SR): int(y * SR)].copy()
    p[:fade] *= np.linspace(0, 1, fade); p[-fade:] *= np.linspace(1, 0, fade)
    parts.append(p)
h = np.concatenate(parts)
def act_rms(x):
    hop = 882; r = np.sqrt((x[: len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1)); return np.sqrt((r[r > r.max() * 0.1] ** 2).mean())
body = sf.read("out/vo.wav", dtype="float32")[0][int(60 * SR): int(240 * SR)]
h *= act_rms(body) / act_rms(h)
sf.write("vo_raw/hook_edit.wav", np.clip(h, -1, 1), SR)
print(f"hook_edit {len(h) / SR:.2f}s")
