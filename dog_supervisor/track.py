import cv2, json, sys, numpy as np
src, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS)
frames=[]
while True:
    ok,f=cap.read()
    if not ok: break
    frames.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY))
n=len(frames)
def tmpl_at(t,box): 
    x0,y0,x1,y1=box; return frames[int(round(t*fps))][y0:y1,x0:x1]
anchors=[tmpl_at(2.0,(240,232,365,315)), tmpl_at(5.5,(300,228,425,310)), tmpl_at(10.5,(255,215,345,295)), tmpl_at(13.0,(265,130,355,210))]
X=[];Y=[];S=[]
for g in frames:
    best=(-1,0,0)
    for a in anchors:
        for s in (0.85,1.0,1.15,1.3):
            t=cv2.resize(a,None,fx=s,fy=s)
            r=cv2.matchTemplate(g[0:500],t,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(r)
            if mv>best[0]: best=(mv,ml[0]+t.shape[1]/2,ml[1]+t.shape[0]/2)
    S.append(best[0]);X.append(best[1]);Y.append(best[2])
X=np.array(X);Y=np.array(Y);S=np.array(S)
good=S>0.65; idx=np.arange(n)
X=np.interp(idx,idx[good],X[good]); Y=np.interp(idx,idx[good],Y[good])
k=np.ones(11)/11
sm=lambda a: np.convolve(np.pad(a,5,mode='edge'),k,'valid')
json.dump({"fps":fps,"n":n,"x":sm(X).tolist(),"y":sm(Y).tolist()},open(out,'w'))
for i in range(0,n,15): print(f"{i/fps:5.2f} {X[i]:6.1f} {Y[i]:6.1f} {S[i]:.2f} {'*' if good[i] else ''}")
