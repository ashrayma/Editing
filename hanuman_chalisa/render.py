"""Hanuman Chalisa reel. python render.py START END OUT.mp4  |  python render.py still T OUT.jpg"""
import sys,subprocess,os,math,cv2,numpy as np
D=os.path.dirname(os.path.abspath(__file__));A=D+"/assets/"
W,H,FPS,DUR=1080,1920,30,178.9
U=3.887;T0=-0.2                      # one verse, measured from the recording
cv2.setNumThreads(1)
Y,X=np.mgrid[0:H,0:W].astype("f4")
def sm(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def noise(seed,cells,n=1024):
    r=np.random.default_rng(seed);o=np.zeros((n,n),"f4");a=1
    for k in range(5):
        c=cells*2**k;g=r.random((c,c)).astype("f4");g=np.pad(g,2,"wrap")
        s=n//c;o+=a*cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)[2*s:2*s+n,2*s:2*s+n];a*=.5
    o-=o.min();return o/o.max()
N1,N2,N3=noise(1,4),noise(2,4),noise(3,8)
class Scene: pass
def load(n,crown,tail,smoke,flame):
    s=Scene();s.img=cv2.imread(A+f"hi{n}.png");m=cv2.imread(A+f"m{n}.png",0)
    s.mask=m;s.crown=crown;s.smoke=smoke;s.flame=flame
    ms=cv2.resize(m,(W,H)).astype("f4")/255
    soft=cv2.GaussianBlur(ms,(0,0),28)
    base=sm(1480,1000,Y)                       # chest and head rise, legs stay put
    s.br=soft*base
    s.tail=np.exp(-(((X-tail[0])/80)**2+((Y-tail[1])/150)**2)).astype("f4")
    return s
SC=dict(A=load("A",(500,858),(775,1190),(100,1500),None),
        B=load("B",(570,820),(905,1100),(758,1640),[(664,1688),(716,1684)]))
SHOTS=[("A",1,1.10),("B",1,1.10),("A",1.42,1.28),("B",1.12,1.28),("A",1.0,1.14),("B",1.42,1.26),
       ("A",1.2,1.38),("B",1.0,1.12),("A",1.34,1.16),("B",1.3,1.42),("A",1.12,1.0),("B",1.12,1.0)]
SW=4*U;TR=.62
def view(s,z):
    cx,cy=s.crown
    ax=cx+(540-cx)*min(1,(z-1)/.3)
    ax=min(max(ax,(cx-W)*z+W),cx*z)
    return ax,cy
def scene(i,t):
    n,z0,z1=SHOTS[i];s=SC[n];st=i*SW+T0
    p=float(np.clip((t-st+TR)/(SW+2*TR),0,1));z=z0+(z1-z0)*(p*p*(3-2*p)*.5+p*.5)
    ax,ay=view(s,z);cx,cy=s.crown
    px=(X-ax)/z+cx;py=(Y-ay)/z+cy
    M=np.float32([[1/z,0,cx-ax/z],[0,1/z,cy-ay/z]])
    warp=lambda im:cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    b=math.sin(2*math.pi*t/(U*1.0))
    br=warp(s.br);tl=warp(s.tail)
    dy=(3.2+3.2*b)*br;dx=tl*7*math.sin(2*math.pi*t/2.9)+br*1.2*math.sin(2*math.pi*t/6.1)
    mx=(px+dx)*1.5;my=(py+dy)*1.5
    im=cv2.remap(s.img,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype("f4")
    mk=cv2.remap(s.mask,mx,my,cv2.INTER_LINEAR).astype("f4")/255
    # soft layers are computed at half size, then scaled up
    px=px[::2,::2];py=py[::2,::2];full=mk;mk=cv2.resize(mk,(W//2,H//2),interpolation=cv2.INTER_AREA)
    # drifting cloud, behind the figure
    wm=cv2.INTER_LINEAR
    k=.62/z
    c1=cv2.warpAffine(N1,np.float32([[2*k,0,t*17],[0,2*k*1.3,t*3]]),(W//2,H//2),flags=wm|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_WRAP)
    c2=cv2.warpAffine(N2,np.float32([[2*k*1.4,0,-t*11+300],[0,2*k*1.8,t*5]]),(W//2,H//2),flags=wm|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_WRAP)
    c=sm(.42,.85,c1*.6+c2*.4+.05)
    env=sm(120,520,py)*(1-.55*sm(1050,1500,py))*(1-sm(1500,1750,py))
    sh=sm(.45,.85,cv2.flip(c2,1))
    bg=1-full;up=lambda a:cv2.resize(a.astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR)
    c2=up(np.dstack([sh*env*.24,c*env*.40]))*bg[...,None]
    cl=c2[...,1:];im*=(1-c2[...,:1])*(1-cl);im+=cl*np.float32([176,208,228])
    # sunlight breathing from above
    ray=.5+.5*np.sin(px*.006+py*.0022+t*.35)*np.sin(px*.011-t*.22+1)
    li=(1-sm(0,1000,py))*(.02+.11*ray)*(1+.25*math.sin(t*.9))
    ad=(li[...,None]*np.float32([90,190,255]))
    # halo behind the crown, lifting with the beat
    ph=((t-T0)%(U/2))/(U/2);pu=math.exp(-3*ph)
    g=np.exp(-(((px-cx-10)/215)**2+((py-cy-95)/215)**2))*(1-.72*mk)*(.24+.13*pu)
    ad=ad+g[...,None]*np.float32([70,170,255])
    # incense
    sx,sy=s.smoke;h=(sy-py)/330
    wob=22*np.sin(py*.017+t*1.7)*np.clip(h,0,1)
    w=9+38*np.clip(h,0,1);n3=cv2.warpAffine(N3,np.float32([[3.2,0,0],[0,1.6,t*95]]),(W//2,H//2),flags=wm|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_WRAP)
    sk=np.exp(-((px-sx-wob)/w)**2)*(h>0)*np.clip(1-h,0,1)*sm(0,.08,h)*sm(.25,.8,n3)*.6
    ad=ad+(sk[...,None]*(np.float32([215,215,215])))
    if s.flame:
        for q,(fx,fy) in enumerate(s.flame):
            f=.75+.2*math.sin(t*11+q*2)+.15*math.sin(t*17.3+q)
            r2=(px-fx)**2+(py-fy)**2
            ad=ad+((np.exp(-r2/70**2)*.28+np.exp(-r2/13**2)*.35)*f)[...,None]*np.float32([40,140,255])
    im+=up(ad)
    return im
R=np.random.default_rng(9);EM=R.random((34,6))
def embers(im,t):
    lay=np.zeros((H//2,W//2,3),"f4")
    for a,b,c,d,e,f in EM:
        y=(b-t*(.02+.035*c))%1;x=(a+.03*math.sin(t*(.4+d)+e*6))%1
        al=math.sin(math.pi*y)*(.35+.65*abs(math.sin(t*(1+d)+f*6)))
        cv2.circle(lay,(int(x*W*8),int(y*H*8)),int((1.0+1.9*e)*16),(70*al,165*al,255*al),-1,cv2.LINE_AA,4)
    lay=cv2.GaussianBlur(lay,(0,0),1.1)*1.0+cv2.GaussianBlur(lay,(0,0),6)*.9
    im+=cv2.resize(lay,(W,H))
BT=[(9,-1,640,1.0),(33,1,420,.8),(56,-1,560,1.1),(80,1,480,.9),(103,-1,430,.8),(127,1,600,1.1),(150,-1,470,.9),(171,1,520,1.0)]
def birds(im,t):
    for st,dr,y0,sc in BT:
        q=(t-st)/6
        if not 0<q<1: continue
        for j,(ox,oy) in enumerate([(0,0),(-95,45),(-160,-25)]):
            x=-60+(W+330)*q+ox*sc; y=y0-250*q+oy*sc+14*math.sin(t*1.3+j)
            if dr<0:x=W-x
            f=math.sin(t*13+j*1.9);r=17*sc
            P=lambda a,b:(int((x+dr*a*r)*8),int((y+b*r)*8))
            for poly in([P(1,0),P(0,-.22),P(-1.1,.1),P(0,.25)],[P(.35,0),P(-.15,-1.45*f),P(-.55,-1.1*f),P(-.4,.05)],[P(.3,0),P(.25,-1.1*f),P(-.2,-.9*f),P(-.3,.05)]):
                cv2.fillPoly(im,[np.array(poly,np.int32)],(228,240,246),cv2.LINE_AA,3)
def png(n):
    p=cv2.imread(A+f"lyrics/{n}.png",-1);return p[...,3].astype("f4")/255
PC={}
def put(im,n,yc,al):
    if al<=.004:return
    if n not in PC:
        if len(PC)>8:PC.clear()
        a=png(n);sh=np.zeros((260,W),"f4");sh[60:200]=a
        PC[n]=(sh,np.clip(cv2.GaussianBlur(np.roll(sh,3,0),(0,0),5)*.75+cv2.GaussianBlur(sh,(0,0),20)*.55,0,.8))
    a,s=PC[n];y=int(yc-130);r=im[y:y+260]
    r*=(1-s*al)[...,None];k=(a*al)[...,None];r*=1-k;r+=k*np.float32([248,253,255])
def frame(t):
    i=int(np.clip((t-T0)//SW,0,len(SHOTS)-1));st=i*SW+T0;nx=st+SW
    if i+1<len(SHOTS) and nx-t<TR/2: a,b,p=i,i+1,(t-nx)/TR+.5
    elif i>0 and t-st<TR/2: a,b,p=i-1,i,(t-st)/TR+.5
    else: a=None
    if a is None: im=scene(i,t)
    else:
        o=scene(a,t);n=scene(b,t)
        rag=cv2.resize(np.random.default_rng(b).random((1,14)).astype("f4"),(W,1),interpolation=cv2.INTER_CUBIC)[0]
        e=(1-p*p*(3-2*p))*(H+500)-250+rag*330-165     # rising edge, drawn upward in streaks
        src=np.maximum(Y,e[None,:]).astype("f4")
        sk=cv2.remap(n,X,np.minimum(src,H-1),cv2.INTER_LINEAR)
        ab=(Y<e[None,:])[...,None];sk=np.where(ab,cv2.GaussianBlur(sk,(0,0),sigmaX=7,sigmaY=.1),sk)
        al=sm(-560,0,Y-e[None,:])*min(1,p*5)
        im=o*(1-al[...,None])+sk*al[...,None]
    birds(im,t);embers(im,t)
    k=int(np.clip((t-T0)//U,0,45));lt=t-T0-k*U
    for j in(0,1):
        l0,l1=(0 if j==0 else U*.49),(U*.49 if j==0 else U)
        if k==45 and j==1:l1+=9
        al=float(sm(l0-.02,l0+.2,lt)*(1-sm(l1-.16,l1,lt)))
        if k==0 and j==0:al=float(1-sm(l1-.16,l1,lt))
        put(im,f"{k}_{j}",712,al)
    put(im,"title",330,float(1-sm(14.2,15,t)))
    put(im,"credit",1788,.8)
    im*=float(sm(-.5,.45,t))*float(1-sm(DUR-.7,DUR-.03,t))
    return np.clip(im,0,255).astype("u1")
if __name__=="__main__":
    if sys.argv[1]=="still":cv2.imwrite(sys.argv[3],frame(float(sys.argv[2])));sys.exit()
    f0,f1=int(sys.argv[1]),int(sys.argv[2])
    p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -threads 1 -crf 20 -maxrate 6M -bufsize 12M -g 60 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 {sys.argv[3]}".split(),stdin=subprocess.PIPE)
    for f in range(f0,f1):p.stdin.write(frame(f/FPS).tobytes())
    p.stdin.close();sys.exit(p.wait())
