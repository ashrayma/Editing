import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, "/home/user/Editing/kohli_countdown")
from voiceover import SR, voiced_regions
M = "/home/user/Editing/records_reel/models/sherpa-onnx-whisper-small"
import sherpa_onnx
def dec(p, sr):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32)
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f"{M}/small-encoder.int8.onnx", decoder=f"{M}/small-decoder.int8.onnx",
      tokens=f"{M}/small-tokens.txt", language="en", task="transcribe", num_threads=4)
a = dec(sys.argv[1], SR); a16 = dec(sys.argv[1], 16000)
out = []
for s0, s1 in voiced_regions(a / max(1e-6, np.abs(a).max())):
    seg = a16[int(max(0, s0-0.1)*16000): int((s1+0.1)*16000)]
    if len(seg) > 16000*29: seg = seg[:16000*29]
    st = rec.create_stream(); st.accept_waveform(16000, seg); rec.decode_stream(st)
    out.append({"start": round(s0,2), "end": round(s1,2), "text": st.result.text.strip()})
    print(f"[{s0:6.2f}-{s1:6.2f}] {out[-1]['text']}", flush=True)
json.dump(out, open(sys.argv[2] if len(sys.argv)>2 else "out/transcript.json","w"), indent=1)
