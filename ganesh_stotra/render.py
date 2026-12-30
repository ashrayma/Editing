"""Ganesh stotra reel. python render.py START END OUT.mp4 | python render.py still T OUT.jpg"""
import sys,subprocess,os,math,cv2,numpy as np
D=os.path.dirname(os.path.abspath(__file__))+"/";A=D+"assets/";W,H,FPS,DUR=1080,1920,30,32.1
cv2.setNumThreads(1)
Y,X=np.mgrid[0:H,0:W].astype("f4")
def sm(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
paper=cv2.imread(A+"paper.png").astype("f4");art=cv2.imread(A+"art.png")
alpha=cv2.imread(A+"art_alpha.png",0);gm=cv2.imread(A+"ganesh_mask.png",0)
soft=cv2.GaussianBlur(cv2.resize(gm,(W,H)).astype("f4")/255,(0,0),16)
body=soft*sm(1290,980,Y);tail=np.exp(-(((X-235)/75)**2+((Y-1285)/120)**2)).astype("f4")
ears=np.exp(-(((X-470)/38)**2+((Y-880)/70)**2)).astype("f4")
def noise(seed,c0):
    r=np.random.default_rng(seed);o=np.zeros((H//2,W//2),"f4");a=1
    for k in range(5):
        c=c0*2**k;o+=a*cv2.resize(r.random((c*2,c)).astype("f4"),(W//2,H//2),interpolation=cv2.INTER_CUBIC);a*=.55
    o-=o.min();return o/o.max()
NZ=cv2.resize(noise(3,5),(W,H));HZ=[noise(5,3),noise(6,3)]
L=[l.split("|") for l in open(D+"timing.txt",encoding="utf8").read().strip().split("\n")];L=[(float(a),float(b)) for a,b,_ in L]
def txt(n):
    a=cv2.imread(A+f"text/{n}.png",-1)[...,3].astype("f4")/255;p=np.zeros((280,W),"f4");p[60:220]=a
    return p,np.clip(cv2.GaussianBlur(np.roll(p,4,0),(0,0),5)*.8+cv2.GaussianBlur(p,(0,0),20)*.7,0,.85)
T=[txt(i) for i in range(len(L))]+[txt("title")]
def put(im,n,yc,al,rev=1.):
    if al<=.004:return
    a,s=T[n];r=im[yc-140:yc+140];m=al*(sm(0,1,(rev*(W+400)-X[0]-0)/300) if rev<1 else np.ones(W,"f4"))
    r*=(1-s*m)[...,None];k=(a*m)[...,None];r*=1-k;r+=k*np.float32([236,248,255])
R=np.random.default_rng(4);FL=R.random((46,8))
def flecks(im,t):
    lay=np.zeros((H,W),"f4")
    for a,b,c,d,e,f,g,h in FL:
        life=2.2+3*c;u=(t/life+d);cyc=math.floor(u);u-=cyc
        x=((a+cyc*.37)%1)*W+(120*u-60)*(1 if e>.4 else -1)+18*math.sin(t*2+f*6);y=((b+cyc*.61)%1)*H-(90+160*g)*u
        al=math.sin(math.pi*u)**.7*(.35+.65*g);s=1.3+(5.5*h**3 if h>.45 else 1.2*h)
        an=t*(60+120*f)+360*e
        cv2.ellipse(lay,(int(x*8),int(y*8)),(int(s*8*1.7),int(s*8*(.35+.5*abs(math.sin(t*3+f*9))))),an,0,360,al,-1,cv2.LINE_AA,3)
    lay=np.maximum(lay,cv2.GaussianBlur(lay,(0,0),4)*.8)[...,None]
    im*=1-lay*.9;im+=lay*.9*np.float32([222,240,250])
AX,AY,OY=540,1490,1425
def frame(t):
    p=t/DUR;z=1.0+.15*(p*.7+.3*p*p*(3-2*p))
    M=np.float32([[1/z,0,AX-540/z],[0,1/z,AY-OY/z]])
    wp=lambda a:cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    b=math.sin(2*math.pi*t/4.2);bd=wp(body)
    px=(X-540)/z+AX;py=(Y-OY)/z+AY
    dx=bd*2.2*math.sin(2*math.pi*t/5.7)+wp(tail)*9*math.sin(2*math.pi*t/2.6)+wp(ears)*4*math.sin(2*math.pi*t/1.9)
    dy=bd*(3+3.5*b)+wp(tail)*4*math.cos(2*math.pi*t/2.6)
    mx=((px+dx)*1.5).astype("f4");my=((py+dy)*1.5).astype("f4")
    ar=cv2.remap(art,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype("f4")
    al=cv2.remap(alpha,mx,my,cv2.INTER_LINEAR).astype("f4")/255;g=cv2.remap(gm,mx,my,cv2.INTER_LINEAR).astype("f4")/255
    # ink soaks into the paper: gold first, stone after
    q=t/4.0;ink=.22+.78*sm(0,.45,q*1.45-NZ*.9*(1-.35*g)+.12*g)
    al=al*ink
    # light passing over the gold, once per sung line
    on=max([math.exp(-max(0,t-a)*1.1)*float(sm(a-.25,a+.25,t)) for a,_ in L]+[0])
    sw=0
    for a,_ in L:
        if 0<t-a+.2<1.9:
            c=-300+(t-a+.2)/1.9*2100;sw=sw+np.exp(-((px+.45*(py-1000)-c)/95)**2)
    lum=ar.mean(2)/255
    ar*=(1+.10*g*(1+.6*on)*sm(3,6,t))[...,None]
    if not np.isscalar(sw):ar+=(sw*g*(.15+lum)*75)[...,None]*np.float32([.45,.85,1])
    im=paper*(1-al[...,None])+ar*al[...,None]
    h2=(slice(None,None,2),)*2
    hx,hy=px[h2],py[h2]
    halo=np.exp(-(((hx-500)/300)**2+((hy-860)/300)**2))*(.10+.17*on)*float(sm(1.5,5,t))
    dr=lambda n,v:cv2.warpAffine(n,np.float32([[1,0,v],[0,1,0]]),(W//2,H//2),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT);k1=dr(HZ[0],t*22);k2=dr(HZ[1],-t*15);hz=sm(.45,.95,k1*.55+k2*.45+.08)*.17
    lk=np.exp(-(((X[h2]-1000-120*math.sin(t*.5))/420)**2+((Y[h2]-140)/620)**2))*(.10+.04*math.sin(t*1.3))
    ad=halo[...,None]*np.float32([50,140,225])+hz[...,None]*np.float32([95,125,150])+lk[...,None]*np.float32([50,130,220])
    im+=cv2.resize(ad.astype("f4"),(W,H))
    im*=1+.012*math.sin(t*19)*math.sin(t*7.3)
    flecks(im,t)
    if t<4.8:put(im,-1,1010,float(sm(-.3,.35,t)*(1-sm(4.1,4.7,t))))
    for i,(a,e) in enumerate(L):
        if a-.1<t<e+.4:put(im,i,1540,float(1-sm(e-.05,e+.35,t)),float(np.clip((t-a+.1)/.6,0,1)))
    im*=float(1-sm(DUR-.45,DUR-.03,t))
    return np.clip(im,0,255).astype("u1")
if __name__=="__main__":
    if sys.argv[1]=="still":cv2.imwrite(sys.argv[3],frame(float(sys.argv[2])));sys.exit()
    p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -threads 1 -crf 18 -maxrate 12M -bufsize 24M -g 60 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 {sys.argv[3]}".split(),stdin=subprocess.PIPE)
    for f in range(int(sys.argv[1]),int(sys.argv[2])):p.stdin.write(frame(f/FPS).tobytes())
    p.stdin.close();sys.exit(p.wait())
