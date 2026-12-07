import soundfile as sf, numpy as np, json
W=json.load(open('words.json')); x,sr=sf.read('enh.wav')
f=int(sr*.01); e=10*np.log10(np.convolve(x**2,np.ones(f)/f,'same')+1e-12)
def snap(t,lo,hi):
    i0,i1=int(max(lo,t-.08)*sr),int(min(hi,t+.08)*sr)
    return t if i1-i0<2 else (i0+int(np.argmin(e[i0:i1])))/sr
R=[(10,38),(53,57),(68,75),(76,91),(99,124),(146,165),(211,240),(251,263),(299,314),(315,366),(367,379)]
out=[];gap=np.zeros(int(sr*.16))
OV={68:25.90,99:41.86,146:65.50}
for a,b in R:
    s0=W[a][1]; pe=W[a-1][2] if a>0 else 0
    st=snap(s0-.04,min(pe,s0-.12),s0)
    if a in OV: st=OV[a]
    nxt=W[b+1][1] if b+1<len(W) else len(x)/sr
    en=snap(min(W[b][2]+.1,nxt-.02),W[b][2],max(nxt,W[b][2]+.12))
    seg=x[int(st*sr):int(en*sr)].copy(); fd=int(sr*.01)
    seg[:fd]*=np.linspace(0,1,fd); seg[-fd:]*=np.linspace(1,0,fd)
    out+=[seg,gap]; print(W[a][0],round(st,2),'->',W[b][0],round(en,2))
y=np.concatenate(out)
ey=10*np.log10(np.convolve(y**2,np.ones(f)/f,'same')+1e-12)
thr=np.percentile(ey,12)+6; q=ey<thr
keep=np.ones(len(y),bool); i=0; n=len(y)
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]: j+=1
        L=(j-i)/sr
        if L>0.32:
            cut=int((L-0.2)*sr); m=i+(j-i)//2; keep[m-cut//2:m-cut//2+cut]=False
        i=j
    else: i+=1
z=y[keep]; print('before',round(len(y)/sr,1),'after',round(len(z)/sr,1))
sf.write('short.wav',z,sr)
