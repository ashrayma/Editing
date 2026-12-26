# Word-timed transcript of vo1 (language='en' gives romanised Hinglish with word times), resumable in 120 s chunks.
import os, sys, json, subprocess, numpy as np
os.environ['HF_HUB_OFFLINE'] = '1'
from faster_whisper import WhisperModel
SRC, OUT, STEP = "src/vo1.m4a", "src/vo1_en.jsonl", 120
done = set()
if os.path.exists(OUT):
    for l in open(OUT): done.add(json.loads(l)["chunk"])
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32); N = len(a) / 16000
t = 0
while t < N:
    if t not in done:
        seg = a[int(t * 16000): int(min(N, t + STEP + 3) * 16000)]
        segs, _ = m.transcribe(seg, language='en', beam_size=1, vad_filter=True, word_timestamps=True,
                               condition_on_previous_text=False, initial_prompt="Gambhir, Kohli, Rohit, Dhoni, BCCI, Hinglish cricket documentary.")
        words = []
        for s in segs:
            for w in s.words:
                if w.start < STEP:
                    words.append([round(w.start + t, 2), round(w.end + t, 2), w.word.strip()])
        with open(OUT, "a") as f: f.write(json.dumps({"chunk": t, "words": words}) + "\n")
        print(t, len(words), " ".join(x[2] for x in words[:12]), flush=True)
    t += STEP
print("EXIT 0")
