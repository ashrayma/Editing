# Hinglish VO for the Trott reel with Meta MMS Hindi TTS (facebook/mms-tts-hin, runs locally). Each line is fitted
# into its scene slot: synthesize at a brisk rate, then atempo (max 1.35x) if it still overruns.
import json, subprocess, torch, soundfile as sf, numpy as np
from transformers import VitsModel, AutoTokenizer
LINES = [  # (scene start, slot end, text)  -- read together these are the flowing script in script.md
 (0.10, 4.5, "लॉर्ड्स के पवेलियन के ऊपर से सिर्फ़ एक आदमी ने बॉल मारी... और मिले सिर्फ़ चार रन!"),
 (4.65, 7.35, "नाम: एल्बर्ट ट्रॉट. क्रिकेट का सबसे बदकिस्मत जीनियस."),
 (7.45, 12.5, "टेस्ट डेब्यू पे नंबर दस पे आकर, अड़तीस और बहत्तर नॉट आउट... और फिर बॉल से आठ विकेट!"),
 (12.65, 18.1, "फिर भी इंग्लैंड टूर के लिए नहीं चुने गए. और कप्तान कौन था? उनका अपना भाई, हैरी!"),
 (18.25, 22.5, "तो एल्बर्ट खुद इंग्लैंड चले गए, और लॉर्ड्स के ग्राउंड स्टाफ में नौकरी कर ली."),
 (22.65, 28.1, "और वहाँ लगातार दो सीज़न, हज़ार रन और दो सौ विकेट. ऐसा पहली बार हुआ था."),
 (28.25, 30.9, "सच्चे क्रिकेट फैन हो तो फॉलो करो!"),
 (31.05, 36.1, "इकत्तीस जुलाई, अठारह सौ निन्यानवे. लॉर्ड्स. बॉलर थे मॉन्टी नोबल."),
 (36.25, 39.95, "ट्रॉट ने बॉल पवेलियन के ऊपर से उड़ा दी! चिमनी से टकराई, और पीछे गिर गई."),
 (40.05, 45.3, "पर उस ज़माने में सिक्स तभी मिलता था जब बॉल ग्राउंड से बाहर जाए. बॉल अंदर थी... तो मिले सिर्फ़ चार."),
 (45.45, 49.95, "असली ट्विस्ट अब है. उन्नीस सौ सात, उनका बेनिफिट मैच, यानी उनकी कमाई."),
 (50.05, 55.3, "ट्रॉट ने चार बॉल में चार विकेट ले लिए... और उसी इनिंग्स में हैट्रिक भी!"),
 (55.45, 57.95, "मैच जल्दी खत्म, और सारी कमाई गई."),
 (58.1, 60.95, "मज़ाक में कहा था, कि खुद को गरीबी तक बॉल कर गए."),
 (61.1, 63.95, "और सिर्फ़ इकतालीस साल की उम्र में, वो दुनिया छोड़ गए."),
 (64.1, 67.6, "तो आप बताओ, क्या लॉर्ड्स को उन्हें वो सिक्स दे देना चाहिए? हाँ या ना?"),
]
m = VitsModel.from_pretrained("facebook/mms-tts-hin"); tk = AutoTokenizer.from_pretrained("facebook/mms-tts-hin")
m.speaking_rate = 1.25; m.noise_scale = 0.6
torch.manual_seed(3)
SR = 44100
out = np.zeros(int(SR * 68.0), np.float32); report = []
for k, (s, e, txt) in enumerate(LINES):
    with torch.no_grad():
        w = m(**tk(txt, return_tensors="pt")).waveform[0].numpy()
    sf.write(f"raw{k}.wav", w, 16000)
    d = len(w) / 16000; tempo = min(1.35, max(1.0, d / (e - s)))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"raw{k}.wav", "-af",
        f"atempo={tempo:.3f},silenceremove=start_periods=1:start_threshold=-45dB,aresample=44100", f"l{k}.wav"], check=True)
    x, _ = sf.read(f"l{k}.wav", dtype="float32")
    i = int(s * SR); x = x[: len(out) - i]; out[i:i + len(x)] += x
    report.append((k, s, e, round(d, 2), round(tempo, 2), round(len(x) / SR, 2), round(s + len(x) / SR - e, 2)))
sf.write("vo_raw.wav", out, SR)
for r in report: print(r, "OVER" if r[-1] > 0.05 else "")
