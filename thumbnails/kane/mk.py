# builds thumb_v4.html (looking up) and thumb_v5.html (eye contact)
T='''<!doctype html><meta charset=utf8><style>
@font-face{font-family:I;src:url(assets/Inter.ttf);font-weight:100 900}
*{margin:0;box-sizing:border-box}
#t{position:relative;width:1280px;height:720px;overflow:hidden;font-family:I;line-height:1;background:#07090c}
#t>*{position:absolute}.full{inset:0}
</style><div id=t>
<div class=full style="background:radial-gradient(circle at 20% 34%,#c8001d 0,#5c0210 27%,transparent 58%),radial-gradient(circle at 88% 26%,#3a3110 0,transparent 42%)"></div>
<img src=assets/PHOTO style="PST;filter:contrast(1.05) saturate(1.08)">
<div class=full style="background:linear-gradient(0deg,#07090c 1%,#07090cbb 17%,transparent 42%)"></div>
<img src=assets/mail3d.png style="MST;filter:drop-shadow(0 0 46px #ff2638aa) drop-shadow(0 22px 26px #000a)">
<div style="left:40px;bottom:24px;font-size:204px;font-weight:900;letter-spacing:-11px;color:#ffde59;text-shadow:0 8px 30px #000,0 2px 6px #000">SPAM?</div>
<img src=assets/logo.png style="LST;opacity:.95;filter:drop-shadow(0 2px 5px #000)">
</div>'''
for v,p,ps,ms,ls in (('4','kane_up_g.png','height:745px;left:166px;top:-3px','height:476px;left:70px;top:22px','height:40px;left:850px;bottom:30px'),
                  ('5','kane_front_g.png','height:1010px;left:366px;top:-6px;-webkit-mask:linear-gradient(90deg,transparent 2%,#000 22%)','height:476px;left:70px;top:22px','height:40px;left:850px;bottom:30px')):
  open(f'thumb_v{v}.html','w').write(T.replace('PHOTO',p).replace('PST',ps).replace('MST',ms).replace('LST',ls))
