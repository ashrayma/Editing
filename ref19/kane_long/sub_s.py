import sys,subprocess,numpy as np,sherpa_onnx
M="/home/user/Editing/records_reel/models/sherpa-onnx-whisper-small"
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f"{M}/small-encoder.int8.onnx",decoder=f"{M}/small-decoder.int8.onnx",tokens=f"{M}/small-tokens.txt",language="en",task="transcribe",num_threads=4)
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","vo_raw/short_vo.m4a","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
def tr(x0,x1):
    st=rec.create_stream();st.accept_waveform(16000,a[int(x0*16000):int(x1*16000)]);rec.decode_stream(st);return st.result.text
for arg in sys.argv[1:]:
    s0,s1=map(float,arg.split("-"))
    seg=a[int(s0*16000):int(s1*16000)]
    f=np.array([np.sqrt(np.mean(seg[i:i+160]**2))+1e-9 for i in range(0,len(seg)-160,160)])
    db=20*np.log10(f); thr=max(db.max()-30, np.percentile(db,15)+6)
    q=db<thr
    # pauses >=0.12s
    cuts=[];k=0
    while k<len(q):
        if q[k]:
            j=k
            while j<len(q) and q[j]: j+=1
            if j-k>=12: cuts.append((s0+k/100,s0+j/100))
            k=j
        else: k+=1
    pts=[s0]+[ (c0+c1)/2 for c0,c1 in cuts if c0>s0+0.05 and c1<s1-0.05]+[s1]
    print("==",arg,"pauses",[(round(c0,2),round(c1,2)) for c0,c1 in cuts])
    for x0,x1 in zip(pts,pts[1:]):
        if x1-x0<0.25: continue
        print(f"  [{x0:.2f}-{x1:.2f}] {tr(x0,x1)}",flush=True)
