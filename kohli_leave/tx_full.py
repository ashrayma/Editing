import subprocess, numpy as np
from faster_whisper import WhisperModel
pcm=subprocess.run(["ffmpeg","-v","error","-i","vo_raw/take_a.mp3","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
a=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
m=WhisperModel("medium",device="cpu",compute_type="int8",cpu_threads=4)
P="Hinglish in Roman script. Virat Kohli, Anil Kumble, Ravi Shastri, Sourav Ganguly, Gautam Gambhir, Chetan Sharma, Rohit Sharma, BCCI, Adelaide."
segs,_=m.transcribe(a,language="hi",beam_size=4,word_timestamps=True,initial_prompt=P)
with open("out/tx_full.txt","w") as f:
    for s in segs:
        f.write(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text.strip()}\n"); f.flush()
