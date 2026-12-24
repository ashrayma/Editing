import sys;sys.path.insert(0,'.')
from transcribe import decode
import sherpa_onnx
a=decode(sys.argv[1],16000)
M='models/ws'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M+'/small-encoder.int8.onnx',decoder=M+'/small-decoder.int8.onnx',tokens=M+'/small-tokens.txt',language='hi',task='transcribe')
for x in sys.argv[2:]:
  s,e=map(float,x.split(':'))
  st=r.create_stream();st.accept_waveform(16000,a[int(s*16000):int(e*16000)]);r.decode_stream(st);print(f'{s:7.2f}-{e:7.2f}',st.result.text)
