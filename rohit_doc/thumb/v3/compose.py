import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
P=Image.open('emperor.png').convert('RGB')
W,H=1280,720; SH=130
# canvas: painting shifted down; top filled with mirrored sky
art=Image.new('RGB',(W,H)); art.paste(P,(0,SH))
tc=cv2.cvtColor(np.array(P.crop((0,0,W,SH+40))),cv2.COLOR_RGB2BGR)
im=np.zeros(tc.shape[:2],np.uint8); im[:,850:1080]=255
tc=cv2.inpaint(tc,im,25,cv2.INPAINT_TELEA)
top=Image.fromarray(cv2.cvtColor(tc,cv2.COLOR_BGR2RGB)).crop((0,0,W,SH)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(10))
art.paste(top,(0,0))
seam=art.crop((0,SH-14,W,SH+14)).filter(ImageFilter.GaussianBlur(6)); art.paste(seam,(0,SH-14))
# head: remove cap (above brim) and jersey
hd=Image.open('head.png'); a=np.array(hd); h,w=a.shape[:2]
yy,xx=np.mgrid[0:h,0:w]
jm=Image.new('L',(w,h),0); dj=ImageDraw.Draw(jm)
dj.rectangle([0,190,w,300],fill=255)
dj.polygon([(40,300),(330,300),(305,386),(215,392),(205,440),(115,440),(80,380)],fill=255)
keep=np.array(jm)>0
km=cv2.GaussianBlur(keep.astype(np.float32),(0,0),5)
al0=cv2.erode(a[...,3],np.ones((5,5),np.uint8)); al0=cv2.GaussianBlur(al0,(0,0),2.2)
a[...,3]=(al0*km).astype(np.uint8)
s=0.80
hd=Image.fromarray(a); hd=hd.resize((int(w*s),int(h*s)),Image.LANCZOS)
rgb=np.array(hd.convert('RGB')).astype(np.float32)/255; al=np.array(hd)[...,3]
rgb=rgb*np.array([1.12,0.98,0.82]); rgb=np.clip(rgb,0,1)**1.06
gx=np.linspace(0.86,1.08,rgb.shape[1])[None,:,None]; rgb=np.clip(rgb*gx,0,1)
h8=(rgb*255).astype(np.uint8)
paint=cv2.cvtColor(cv2.xphoto.oilPainting(cv2.cvtColor(h8,cv2.COLOR_RGB2BGR),3,1),cv2.COLOR_BGR2RGB)
h8=cv2.addWeighted(h8,0.6,paint,0.4,0)
hd=Image.fromarray(np.dstack([h8,al]))
chin=240+SH; cx=962
hx=cx-int(205*s); hy=chin-int(405*s)
art=art.convert('RGBA')
nk=Image.new('RGBA',(W,H),(0,0,0,0)); dn=ImageDraw.Draw(nk)
dn.ellipse([cx-70,chin-60,cx+70,chin+40],fill=(45,25,15,235))
nk=nk.filter(ImageFilter.GaussianBlur(9)); art.alpha_composite(nk)
art.alpha_composite(hd,(hx,hy))
# painted collar back on top
cm=Image.new('L',(W,H),0); d=ImageDraw.Draw(cm)
pts=[(0,262),(cx-85,238),(cx-48,256),(cx,262),(cx+48,256),(cx+85,238),(W,262),(W,720),(0,720)]
d.polygon([(x,y+SH) for x,y in pts],fill=255); cm=cm.filter(ImageFilter.GaussianBlur(3))
base=Image.new('RGB',(W,H)); base.paste(P,(0,SH))
art.paste(base,(0,0),cm)
# crown
cr=Image.open('crown.png'); cw=int(272*s); cr=cr.resize((cw,int(cr.height*cw/cr.width)),Image.LANCZOS)
ccx=hx+int(195*s); cb=hy+int(198*s)+14
shd=Image.new('RGBA',cr.size,(20,10,0,0)); shd.putalpha(cr.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v:int(v*.6)))
art.alpha_composite(shd,(ccx-cw//2+2,cb-cr.height+5))
art.alpha_composite(cr,(ccx-cw//2,cb-cr.height))
art=art.convert('RGB'); art.save('art.png')
art.crop((800,0,1180,420)).resize((760,840)).save('art_zoom.png')
print(hx,hy,ccx,cb,cb-cr.height)
