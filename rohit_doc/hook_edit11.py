#!/usr/bin/env python3
"""ElevenLabs hook (vo_raw/hook_11labs.mp3) -> vo_raw/hook_edit.wav: trimmed, level-matched to the body VO (same voice, no edits)."""
import subprocess, numpy as np, soundfile as sf
SR = 44100
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "vo_raw/hook_11labs.mp3", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                 capture_output=True).stdout, np.float32).copy()
idx = np.where(np.abs(a) > 0.01)[0]
a = a[max(0, idx[0] - int(0.1 * SR)): idx[-1] + int(0.3 * SR)]
def act_rms(x):
    hop = 882; r = np.sqrt((x[: len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1)); return np.sqrt((r[r > r.max() * 0.1] ** 2).mean())
body = sf.read("out/vo.wav", dtype="float32")[0][int(60 * SR): int(240 * SR)]
a *= act_rms(body) / act_rms(a)
sf.write("vo_raw/hook_edit.wav", np.clip(a, -1, 1), SR)
print(f"hook_edit {len(a) / SR:.2f}s")
