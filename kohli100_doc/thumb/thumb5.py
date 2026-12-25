#!/usr/bin/env python3
"""D1c layout (gold 100, pearl CENTURIES, stadium blue) with 10 font + colour options for 'IMPOSSIBLE?'.
   python3 thumb5.py -> thumb_F1..F10 .png/.jpg + F_sheet.jpg"""
import base64, os, subprocess
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
def b64(p):
    ext = os.path.splitext(p)[1].lstrip(".").lower().replace("jpg", "jpeg")
    return f"data:{ {'woff2': 'font/woff2'}.get(ext, 'image/' + ext)};base64," + base64.b64encode(open(p, "rb").read()).decode()
def face(name, file, style="normal"):
    return f"@font-face{{font-family:{name};font-style:{style};src:url({b64(os.path.join(HERE, 'fonts', file))})}}"
FONTS = "".join([face("LG", "league-gothic-latin-400-normal.woff2"), face("AF", "abril-fatface-latin-400-normal.woff2"),
    face("KS", "kaushan-script-latin-400-normal.woff2"), face("LB", "lobster-latin-400-normal.woff2"), face("AS", "alfa-slab-one-latin-400-normal.woff2"),
    face("RT", "righteous-latin-400-normal.woff2"), face("BG", "bungee-latin-400-normal.woff2"), face("DS", "dancing-script-latin-700-normal.woff2"),
    face("BO", "black-ops-one-latin-400-normal.woff2"), face("RO", "russo-one-latin-400-normal.woff2"), face("PF", "playfair-display-latin-900-italic.woff2", "italic")])
GOLD = "linear-gradient(180deg,#FFF3C4 0%,#F4D27A 45%,#C9963A 100%)"
PEARL = "linear-gradient(180deg,#FFFFFF 0%,#FBE7B0 55%,#E9C46A 100%)"
# (font, text, fill, '?' colour, outline)
OPTS = {
 "F1": ("AF", "IMPOSSIBLE", GOLD, "#ffffff", ""),
 "F2": ("KS", "Impossible", "linear-gradient(180deg,#FFD08A,#FF9A3C 55%,#F06A1E)", "#ffffff", ""),
 "F3": ("LB", "Impossible", "linear-gradient(180deg,#FFF2A8,#FEDE5C 60%,#F2C230)", "#ffffff", ""),
 "F4": ("AS", "IMPOSSIBLE", "linear-gradient(180deg,#FF9A7A,#FF4D3D 55%,#C81E2B)", "#F4C95D", ""),
 "F5": ("RT", "IMPOSSIBLE", "linear-gradient(180deg,#E9FBFF,#8FE3FF 55%,#38B8F0)", "#F4C95D", ""),
 "F6": ("BG", "IMPOSSIBLE", "linear-gradient(180deg,#ffffff,#ffffff)", "#F4C95D", "-webkit-text-stroke:3px #E9C46A;"),
 "F7": ("DS", "Impossible", PEARL, "#ffffff", ""),
 "F8": ("BO", "IMPOSSIBLE", "linear-gradient(180deg,#FF9933 0%,#FF9933 33%,#ffffff 33%,#ffffff 66%,#2DBE4E 66%,#138808 100%)", "#ffffff", ""),
 "F9": ("RO", "IMPOSSIBLE", "linear-gradient(180deg,#FFE27A,#FFB23C 55%,#FF7A1A)", "#ffffff", ""),
 "F10": ("PF", "Impossible", "linear-gradient(180deg,#ffffff,#FBE7B0 60%,#E9C46A)", "#ffffff", "font-style:italic;"),
}
BG, FG = b64(os.path.join(HERE, "bg_user.jpg")), b64(os.path.join(HERE, "fg_user.png"))
outs = []
import sys
ONLY = sys.argv[1:]
LOWW = 720 if ONLY else 860
for name, (bf, txt, fill, qc, extra) in OPTS.items():
    if ONLY and name not in ONLY:
        continue
    html = f"""<html><head><meta charset="utf-8"><style>{FONTS}
body{{margin:0;width:1280px;height:720px;overflow:hidden;position:relative;background:#0b0c10}}
.a{{position:absolute}}
.bg{{inset:0;background:url({BG}) center/cover}}
.tint{{inset:0;background:linear-gradient(180deg,rgba(14,36,92,.72),rgba(8,18,48,.85))}}
.lights{{inset:0;background:radial-gradient(circle at 8% 58%,rgba(255,236,190,.28) 0 10px,transparent 36px),radial-gradient(circle at 18% 66%,rgba(255,236,190,.18) 0 7px,transparent 26px),
  radial-gradient(circle at 90% 60%,rgba(255,236,190,.26) 0 11px,transparent 38px),radial-gradient(circle at 80% 68%,rgba(255,236,190,.16) 0 7px,transparent 26px)}}
.halo{{left:330px;top:90px;width:640px;height:520px;background:radial-gradient(ellipse at center,rgba(255,240,200,.30),rgba(255,240,200,0) 68%)}}
.top{{left:168px;top:-4px;white-space:nowrap;font-family:LG;line-height:.86;filter:drop-shadow(0 12px 30px rgba(0,0,0,.5))}}
.g{{display:inline-block;-webkit-background-clip:text;background-clip:text;color:transparent}}
.fg{{left:0;top:0;width:1280px;height:720px;filter:drop-shadow(0 0 30px rgba(0,0,0,.55))}}
.shade{{left:0;right:0;bottom:0;height:240px;background:linear-gradient(0deg,rgba(6,8,14,.8) 15%,rgba(6,8,14,0))}}
.low{{left:50%;transform:translateX(-50%);bottom:18px;white-space:nowrap;font-family:{bf};line-height:1.05;filter:drop-shadow(0 8px 22px rgba(0,0,0,.65))}}
.low .g{{background-image:{fill};{extra}padding:0 .06em}}
.low b{{font-weight:inherit;color:{qc}}}
</style></head><body>
<div class="a bg"></div><div class="a tint"></div><div class="a lights"></div><div class="a halo"></div>
<div class="a top" id=t><span class=g style="background-image:{GOLD}">100</span>&nbsp;<span class=g style="background-image:{PEARL}">CENTURIES</span></div>
<img class="a fg" src="{FG}"><div class="a shade"></div>
<div class="a low" id=l>{f'<span class=g>{txt}?</span>' if ONLY else f'<span class=g>{txt}</span><b>?</b>'}</div>
<script>
document.fonts.ready.then(()=>{{
 for (const [id,w,max] of [['t',1095,420],['l',{LOWW},200]]) {{
   const e=document.getElementById(id); let s=60; e.style.fontSize=s+'px';
   while(e.scrollWidth<w && s<max){{s+=2;e.style.fontSize=s+'px'}}
 }}
 document.body.dataset.ok=1}});
</script></body></html>"""
    page, out = os.path.join(HERE, f"_{name}.html"), os.path.join(HERE, f"thumb_{name}{'_final' if ONLY else ''}.png")
    open(page, "w").write(html)
    subprocess.run(["node", "-e", "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720}});"
                    f"await p.goto('file://{page}');await p.waitForSelector('body[data-ok]');await p.waitForTimeout(300);await p.screenshot({{path:'{out}'}});await b.close()}})()"], check=True)
    os.remove(page)
    im = Image.open(out).convert("RGB"); im.save(out.replace(".png", ".jpg"), quality=93); outs.append((name, im))
# comparison sheet: bottom half of each, labelled
from PIL import ImageDraw
sheet = Image.new("RGB", (1280 * 2 // 2, 5 * 220), "#111")
for i, (n, im) in enumerate(outs):
    crop = im.crop((0, 460, 1280, 720)).resize((640, 130))
    x, y = (i % 2) * 640, (i // 2) * 220
    sheet.paste(im.resize((640, 360)).crop((0, 140, 640, 360)), (x, y))
    ImageDraw.Draw(sheet).text((x + 8, y + 4), n, fill="#FEDE5C")
ONLY or sheet.save(os.path.join(HERE, "F_sheet.jpg"), quality=90); print("ok")
