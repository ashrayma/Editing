#!/usr/bin/env python3
"""ElevenLabs VO + follow pickup -> out/vo_reel.wav. Follow line goes in the pause before 'Ab asli moment…'.
Whole read sped up 6% (the 'calm' voice needs punch). map_t() converts original VO times to reel times."""
import subprocess, wave, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SR, LEAD, SPEED, GAP = 44100, 0.12, 1.06, 0.30
def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def quietest(y, a, b, win=0.04):
    h = int(SR * win); s0, s1 = int(SR * a), int(SR * b)
    r = [np.sqrt(np.mean(y[i:i + h] ** 2)) for i in range(s0, s1 - h, h // 2)]
    return (s0 + int(np.argmin(r)) * (h // 2) + h // 2) / SR
def trim(y, th=0.01):
    idx = np.where(np.abs(y) > th)[0]
    return y[max(0, idx[0] - int(.03 * SR)): idx[-1] + int(.08 * SR)]
vo = load(os.path.join(HERE, "src", "vo.mp3"))
fol = trim(load(os.path.join(HERE, "src", "vo_follow.mp3")))
CUT = quietest(vo, 89.2, 90.3)
c = int(SR * CUT)
gap = np.zeros(int(SR * GAP), np.float32)
lv = lambda y: 20 * np.log10(np.sqrt(np.mean(y[np.abs(y) > 0.02] ** 2)) + 1e-9)
fol = fol * 10 ** ((lv(vo) - lv(fol)) / 20)
y = np.concatenate([vo[:c], gap, fol, gap, vo[c:]])
INS = len(gap) * 2 / SR + len(fol) / SR
tmp = os.path.join(HERE, "out", "vo_tmp.wav")
with wave.open(tmp, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                f"atempo={SPEED},adelay={int(LEAD*1000)},highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,alimiter=limit=0.95",
                "-ar", str(SR), "-ac", "1", os.path.join(HERE, "out", "vo_reel.wav")], check=True)
n = wave.open(os.path.join(HERE, "out", "vo_reel.wav")).getnframes() / SR
FOL0 = (CUT + GAP) / SPEED + LEAD
json.dump({"cut": CUT, "ins": INS, "speed": SPEED, "lead": LEAD, "follow": [round(FOL0, 2), round(FOL0 + len(fol) / SR / SPEED, 2)],
           "vo_end": round(n, 2)}, open(os.path.join(HERE, "out", "beats.json"), "w"))
print("cut at", round(CUT, 2), "follow", round(FOL0, 2), "len", round(n, 2))
