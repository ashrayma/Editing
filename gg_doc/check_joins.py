import os, json, wave, numpy as np
os.environ['HF_HUB_OFFLINE'] = '1'
from faster_whisper import WhisperModel
import importlib.util
spec = importlib.util.spec_from_file_location("bv", "build_vo.py")
CUTS = [l for l in open("build_vo.py").read().split("CUTS = [")[1].split("]\n")[0].splitlines() if l.strip().startswith("(")]
CUTS = [eval(l.split("#")[0].strip().rstrip(",")) for l in CUTS]
mp = json.load(open("out/vo_map.json"))["map"]
def N(t):
    for s, e, n in mp:
        if t <= e: return n + max(0, t - s)
    return mp[-1][2]
w = wave.open("out/vo_clean.wav"); sr = w.getframerate()
y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
y16 = y[::3]
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
for s, e in CUTS:
    t = N(e)
    seg = y16[int((t - 5) * 16000): int((t + 4) * 16000)]
    r, _ = m.transcribe(seg, language='en', beam_size=1, condition_on_previous_text=False)
    print(f"{s:7.1f} -> new {t:7.1f}: " + " ".join(x.text.strip() for x in r), flush=True)
