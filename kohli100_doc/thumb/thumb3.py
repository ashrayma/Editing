#!/usr/bin/env python3
"""Kohli thumbnail C (user's photo): '100 CENTURIES' behind him at the top, 'IMPOSSIBLE?' across the bottom over him.
   python3 thumb3.py -> thumb_C.png/jpg/_small.png"""
import base64, os, subprocess
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "..", "hf", "media")
def b64(p):
    ext = os.path.splitext(p)[1].lstrip(".").lower().replace("jpg", "jpeg")
    return f"data:{ {'woff2': 'font/woff2', 'otf': 'font/otf'}.get(ext, 'image/' + ext)};base64," + base64.b64encode(open(p, "rb").read()).decode()
H = lambda n: b64(os.path.join(HERE, n))
html = f"""<html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url({b64(os.path.join(M, 'anton.woff2'))})}}
body{{margin:0;width:1280px;height:720px;overflow:hidden;position:relative;background:#141518}}
.a{{position:absolute}}
.bg{{inset:0;background:url({H('bg_user.jpg')}) center/cover}}
.vig{{inset:0;background:radial-gradient(ellipse 70% 75% at 52% 55%,rgba(20,30,60,0) 30%,rgba(10,12,18,.75) 100%),linear-gradient(180deg,rgba(10,14,28,.35),rgba(10,14,28,0) 40%)}}
.glow{{left:250px;top:120px;width:800px;height:560px;background:radial-gradient(ellipse at center,rgba(254,222,92,.28),rgba(254,222,92,0) 70%)}}
.top{{left:190px;top:4px;text-align:left;font-family:Anton;font-size:178px;line-height:1;letter-spacing:4px;word-spacing:10px;white-space:nowrap;
  color:#fff;text-shadow:0 10px 40px rgba(0,0,0,.45)}}
.top b{{font-weight:400;color:#FEDE5C}}
.fg{{left:0;top:0;width:1280px;height:720px;filter:drop-shadow(0 0 28px rgba(0,0,0,.5))}}
.shade{{left:0;right:0;bottom:0;height:230px;background:linear-gradient(0deg,rgba(10,12,18,.85) 10%,rgba(10,12,18,0))}}
.low{{left:0;right:0;bottom:4px;text-align:center;font-family:Anton;font-size:170px;line-height:1;color:#fff;letter-spacing:4px;
  text-shadow:0 8px 30px rgba(0,0,0,.55)}}
.low b{{font-weight:400;color:#FEDE5C}}
.logo{{left:26px;bottom:22px;height:34px}}
</style></head><body>
<div class="a bg"></div><div class="a vig"></div><div class="a glow"></div>
<div class="a top"><b>100</b> CENTURIES</div>
<img class="a fg" src="{H('fg_user.png')}"><div class="a shade"></div>
<div class="a low">IMPOSSIBLE<b>?</b></div>
<!--logo removed--><img style="display:none" class="a logo" src="{b64(os.path.join(HERE, '..', '..', 'kohli_countdown', 'assets', 'logo.png'))}">
</body></html>"""
page, out = os.path.join(HERE, "_tC.html"), os.path.join(HERE, "thumb_C.png")
open(page, "w").write(html)
subprocess.run(["node", "-e", "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720}});"
                f"await p.goto('file://{page}');await p.waitForTimeout(700);await p.screenshot({{path:'{out}'}});await b.close()}})()"], check=True)
os.remove(page)
im = Image.open(out).convert("RGB"); im.save(out.replace(".png", ".jpg"), quality=93); im.resize((320, 180), Image.LANCZOS).save(out.replace(".png", "_small.png")); print(out)
