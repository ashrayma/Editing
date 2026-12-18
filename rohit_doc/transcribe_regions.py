import json, sys, numpy as np, soundfile as sf, sherpa_onnx
M = "/home/user/Editing/records_reel/models/sherpa-onnx-whisper-small"
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f"{M}/small-encoder.int8.onnx", decoder=f"{M}/small-decoder.int8.onnx",
                                                 tokens=f"{M}/small-tokens.txt", language="en", task="transcribe", num_threads=4)
a, sr = sf.read("out/vo.wav", dtype="float32")
import subprocess
a16 = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "out/vo.wav", "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)
R = json.load(open("out/regions.json"))["regions"]
out = []
for k, (x, y) in enumerate(R):
    s = rec.create_stream(); s.accept_waveform(16000, a16[int(x * 16000): int(y * 16000) + 1600]); rec.decode_stream(s)
    out.append([k, x, y, s.result.text.strip()]); print(k, x, y, s.result.text.strip(), flush=True)
json.dump(out, open("out/regions_text.json", "w"), indent=0)
