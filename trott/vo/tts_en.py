# English VO for the Trott reel: Microsoft SpeechT5 TTS + HiFi-GAN, run locally. Char tokenizer built from
# spm_char.model (no sentencepiece needed); speaker = CMU Arctic x-vector (default "ksp", Indian-English male).
# Each line is fitted into its scene slot (atempo up to 1.3x).   python3 tts_en.py [speaker]
import os, sys, zipfile, subprocess, numpy as np, torch, soundfile as sf
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"
from huggingface_hub import hf_hub_download
from transformers import SpeechT5ForTextToSpeech, SpeechT5HifiGan
from transformers.utils import sentencepiece_model_pb2 as pb
SPK = sys.argv[1] if len(sys.argv) > 1 else "ksp"
LINES = [  # (scene start, slot end, text) -- read together, the flowing script in script.md
 (0.10, 4.5, "Only one man ever hit a ball over the Lord's pavilion... and he got just four runs!"),
 (4.65, 7.35, "His name? Albert Trott. Cricket's unluckiest genius."),
 (7.45, 12.5, "Test debut, batting at number ten: thirty eight not out, seventy two not out. Then eight for forty three!"),
 (12.65, 18.1, "And still, he wasn't picked for the tour of England. The captain? His own brother, Harry!"),
 (18.25, 22.5, "So Albert went to England anyway, and joined the ground staff at Lord's."),
 (22.65, 28.1, "A thousand runs and two hundred wickets, two seasons in a row. Nobody had done that before."),
 (28.25, 30.9, "True cricket fan? Follow now!"),
 (31.05, 36.1, "Now, it's July the thirty first, eighteen ninety nine, at Lord's. And the bowler is Monty Noble."),
 (36.25, 39.95, "Trott smashed it over the pavilion! It hit a chimney, and dropped behind."),
 (40.05, 45.3, "But back then, a six meant out of the ground. The ball was still inside. So, just four."),
 (45.45, 49.95, "And here's the real twist. Nineteen oh seven: his benefit match. His big payday."),
 (50.05, 55.3, "Trott took four wickets in four balls, and a hat trick, in the same innings!"),
 (55.45, 57.95, "The match ended early. And so did the money."),
 (58.1, 60.95, "He joked he'd bowled himself into the workhouse."),
 (61.1, 63.95, "He died in nineteen fourteen, aged just forty one."),
 (64.1, 67.6, "So, should Lord's give him the six? Yes, or no?"),
]
mp = pb.ModelProto(); mp.ParseFromString(open(hf_hub_download("microsoft/speecht5_tts", "spm_char.model"), "rb").read())
vocab = {x.piece: i for i, x in enumerate(mp.pieces)}
def ids(t): return torch.tensor([[vocab.get("▁" if c == " " else c, 3) for c in t] + [2]])
z = hf_hub_download("Matthijs/cmu-arctic-xvectors", "spkrec-xvect.zip", repo_type="dataset")
with zipfile.ZipFile(z) as zf:
    names = sorted(n for n in zf.namelist() if f"_{SPK}_" in n and n.endswith(".npy"))
    import io
    xv = np.mean([np.load(io.BytesIO(zf.read(n))) for n in names[:40]], 0)
emb = torch.tensor(xv / np.linalg.norm(xv) * np.linalg.norm(np.load(io.BytesIO(zipfile.ZipFile(z).read(names[0]))))).float().unsqueeze(0)
m = SpeechT5ForTextToSpeech.from_pretrained("microsoft/speecht5_tts"); voc = SpeechT5HifiGan.from_pretrained("microsoft/speecht5_hifigan")
torch.manual_seed(0)
SR = 44100; out = np.zeros(int(SR * 68.0), np.float32)
for k, (s, e, txt) in enumerate(LINES):
    with torch.no_grad():
        w = m.generate_speech(ids(txt), emb, vocoder=voc).numpy()
    sf.write(f"en_raw{k}.wav", w, 16000)
    d = len(w) / 16000; tempo = min(1.3, max(1.0, d / (e - s)))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"en_raw{k}.wav", "-af",
        f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={tempo:.3f},aresample=44100",
        f"en_l{k}.wav"], check=True)
    x, _ = sf.read(f"en_l{k}.wav", dtype="float32")
    i = int(s * SR); x = x[: len(out) - i]; out[i:i + len(x)] += x
    over = s + len(x) / SR - e
    print(k, round(d, 2), round(tempo, 2), round(len(x) / SR, 2), "OVER %.2f" % over if over > 0.05 else "")
sf.write(f"vo_en_{SPK}.wav", out, SR)
