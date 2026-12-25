#!/usr/bin/env python3
"""Kohli thumbnails D1-D3 (user's photo, full frame): '100 CENTURIES' huge across the top behind him,
'IMPOSSIBLE?' across the bottom in front. Text auto-fits the width. Three colour/font looks.
   python3 thumb4.py -> thumb_D1/D2/D3 .png/.jpg"""
import base64, os, subprocess
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
def b64(p):
    ext = os.path.splitext(p)[1].lstrip(".").lower().replace("jpg", "jpeg")
    return f"data:{ {'woff2': 'font/woff2'}.get(ext, 'image/' + ext)};base64," + base64.b64encode(open(p, "rb").read()).decode()
FD = lambda n: b64(os.path.join(HERE, "fonts", n))
FONTS = f"""@font-face{{font-family:BSD;src:url({FD('big-shoulders-display-latin-900-normal.woff2')})}}
@font-face{{font-family:LG;src:url({FD('league-gothic-latin-400-normal.woff2')})}}
@font-face{{font-family:MB;src:url({FD('montserrat-latin-900-normal.woff2')})}}
@font-face{{font-family:AF;src:url({FD('abril-fatface-latin-400-normal.woff2')})}}
@font-face{{font-family:KS;src:url({FD('kaushan-script-latin-400-normal.woff2')})}}
@font-face{{font-family:PM;src:url({FD('permanent-marker-latin-400-normal.woff2')})}}
@font-face{{font-family:CZ;src:url({FD('cinzel-latin-900-normal.woff2')})}}
@font-face{{font-family:BN;src:url({FD('bebas-neue-latin-400-normal.woff2')})}}"""
BG, FG = b64(os.path.join(HERE, "bg_user.jpg")), b64(os.path.join(HERE, "fg_user.png"))
D1 = ("LG", "linear-gradient(180deg,#FFF3C4 0%,#F4D27A 45%,#C9963A 100%)", None,
      "linear-gradient(180deg,rgba(14,36,92,.72),rgba(8,18,48,.85))", "MB", "#ffffff", "#F4C95D")
LOOKS = {
 "D1a": D1[:2] + ("linear-gradient(180deg,#FFC27A 0%,#FF9A3C 50%,#F06A1E 100%)",) + D1[3:],   # saffron
 "D1b": D1[:2] + ("linear-gradient(180deg,#E9FBFF 0%,#8FE3FF 50%,#38B8F0 100%)",) + D1[3:],   # ice blue
 "D1c": D1[:2] + ("linear-gradient(180deg,#FFFFFF 0%,#FBE7B0 55%,#E9C46A 100%)",) + D1[3:],   # pearl to gold
}
PEARL = "linear-gradient(180deg,#FFFFFF 0%,#FBE7B0 55%,#E9C46A 100%)"
LOOKS = {f"E{i}": (D1[0], D1[1], PEARL, D1[3], f, "#ffffff", "#F4C95D") for i, f in enumerate(["AF", "KS", "PM", "CZ"], 1)}
OLD = {
 # name: (top font, 100 fill, CENTURIES fill, bg tint, bottom font, bottom fill, ? colour)
 "D1": ("LG", "linear-gradient(180deg,#FFF3C4 0%,#F4D27A 45%,#C9963A 100%)", "linear-gradient(180deg,#ffffff,#e9edf5)",
        "linear-gradient(180deg,rgba(14,36,92,.72),rgba(8,18,48,.85))", "MB", "#ffffff", "#F4C95D"),
 "D2": ("BSD", "linear-gradient(180deg,#FFC46B 0%,#FF8A1F 50%,#E2531B 100%)", "linear-gradient(180deg,#ffffff,#f3efe8)",
        "linear-gradient(180deg,rgba(20,14,10,.65),rgba(10,8,8,.88))", "BSD", "#ffffff", "#FF8A1F"),
 "D3": ("BN", "linear-gradient(180deg,#FFE98A,#FEDE5C 55%,#F2C230)", "linear-gradient(180deg,#ffffff,#eceae4)",
        "linear-gradient(180deg,rgba(20,21,24,.6),rgba(12,12,14,.9))", "BN", "#ffffff", "#FEDE5C"),
}
for name, (tf, c100, cc, tint, bf, bc, qc) in LOOKS.items():
    html = f"""<html><head><meta charset="utf-8"><style>{FONTS}
body{{margin:0;width:1280px;height:720px;overflow:hidden;position:relative;background:#0b0c10}}
.a{{position:absolute}}
.bg{{inset:0;background:url({BG}) center/cover}}
.tint{{inset:0;background:{tint}}}
.lights{{inset:0;background:radial-gradient(circle at 8% 58%,rgba(255,236,190,.28) 0 10px,transparent 36px),radial-gradient(circle at 18% 66%,rgba(255,236,190,.18) 0 7px,transparent 26px),
  radial-gradient(circle at 90% 60%,rgba(255,236,190,.26) 0 11px,transparent 38px),radial-gradient(circle at 80% 68%,rgba(255,236,190,.16) 0 7px,transparent 26px)}}
.halo{{left:330px;top:90px;width:640px;height:520px;background:radial-gradient(ellipse at center,rgba(255,240,200,.30),rgba(255,240,200,0) 68%)}}
.top{{left:168px;top:-4px;white-space:nowrap;font-family:{tf};line-height:.86;filter:drop-shadow(0 12px 30px rgba(0,0,0,.5))}}
.top span{{display:inline-block;-webkit-background-clip:text;background-clip:text;color:transparent}}
.n{{background-image:{c100}}} .c{{background-image:{cc}}}
.fg{{left:0;top:0;width:1280px;height:720px;filter:drop-shadow(0 0 30px rgba(0,0,0,.55))}}
.shade{{left:0;right:0;bottom:0;height:240px;background:linear-gradient(0deg,rgba(6,8,14,.8) 15%,rgba(6,8,14,0))}}
.low{{left:50%;transform:translateX(-50%);bottom:18px;white-space:nowrap;font-family:{bf};line-height:.9;color:{bc};text-shadow:0 8px 30px rgba(0,0,0,.6)}}
.low b{{font-weight:inherit;color:{qc}}}
</style></head><body>
<div class="a bg"></div><div class="a tint"></div><div class="a lights"></div><div class="a halo"></div>
<div class="a top" id=t><span class=n>100</span>&nbsp;<span class=c>CENTURIES</span></div>
<img class="a fg" src="{FG}"><div class="a shade"></div>
<div class="a low" id=l>{"Impossible" if bf == "KS" else "IMPOSSIBLE"}<b>?</b></div>
<script>
document.fonts.ready.then(()=>{{
 for (const [id,w,max] of [['t',1095,420],['l',860,240]]) {{
   const e=document.getElementById(id); let s=60; e.style.fontSize=s+'px';
   while(e.scrollWidth<w && s<max){{s+=2;e.style.fontSize=s+'px'}}
   const r=document.createRange(); r.selectNodeContents(e); const wd=r.getBoundingClientRect().width;
   while(wd>w && s>40){{break}}
 }}
 document.body.dataset.ok=1}});
</script></body></html>"""
    page, out = os.path.join(HERE, f"_{name}.html"), os.path.join(HERE, f"thumb_{name}.png")
    open(page, "w").write(html)
    subprocess.run(["node", "-e", "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720}});"
                    f"await p.goto('file://{page}');await p.waitForSelector('body[data-ok]');await p.waitForTimeout(300);await p.screenshot({{path:'{out}'}});await b.close()}})()"], check=True)
    os.remove(page)
    im = Image.open(out).convert("RGB"); im.save(out.replace(".png", ".jpg"), quality=93); print(out)
