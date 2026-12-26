import os, json, subprocess, numpy as np
os.environ['HF_HUB_OFFLINE'] = '1'
from faster_whisper import WhisperModel
WIN = [(15,45),(90,112),(220,234),(244,280),(384,422),(470,490),(500,520),(545,556),(564,582),(592,602),(736,758),(766,780),
       (856,882),(948,975),(996,1040),(1040,1060),(1066,1082),(1156,1185),(1214,1236),(1304,1326),(1466,1488),(1498,1522),(1568,1592),(1606,1622)]
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
raw = subprocess.run(["ffmpeg","-v","error","-i","src/vo1.m4a","-ac","1","-ar","16000","-f","f32le","-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32)
out = open("src/vo1_hiwin.txt", "w")
for s, e in WIN:
    segs, _ = m.transcribe(a[s*16000:e*16000], language='hi', beam_size=3, word_timestamps=True, condition_on_previous_text=False, vad_filter=False)
    ws = [f"{w.word.strip()}@{w.start+s:.2f}" for sg in segs for w in sg.words]
    out.write(f"--- {s}-{e}: " + " ".join(ws) + "\n"); out.flush(); print(s, flush=True)
print("EXIT 0")
