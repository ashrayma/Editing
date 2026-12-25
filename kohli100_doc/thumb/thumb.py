#!/usr/bin/env python3
"""Kohli 88->100 long-form thumbnail (1280x720). Flat 2D: Sachin (100) left, Kohli (88) right, the chase in the middle.
    python3 thumb.py  ->  thumb_kohli100.png / .jpg / _small.png
"""
import base64, os
import subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "..", "hf", "media")
def b64(p):
    ext = os.path.splitext(p)[1].lstrip(".").replace("jpg", "jpeg")
    kind = "font/woff2" if ext == "woff2" else "font/otf" if ext == "otf" else "image/" + ext
    return f"data:{kind};base64," + base64.b64encode(open(p, "rb").read()).decode()
K, S, LOGO = b64(os.path.join(HERE, "cut_kohli.png")), b64(os.path.join(HERE, "cut_sachin_top.png")), b64(os.path.join(HERE, "..", "..", "kohli_countdown", "assets", "logo.png"))
html = f"""<html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url({b64(os.path.join(M, 'anton.woff2'))})}}
@font-face{{font-family:Inter;src:url({b64(os.path.join(M, 'InterDisplay-ExtraBold.otf'))})}}
body{{margin:0;width:1280px;height:720px;overflow:hidden;background:#141518;position:relative;font-family:Anton}}
.glow{{position:absolute;inset:0;background:radial-gradient(ellipse 55% 70% at 78% 38%,rgba(254,222,92,.30),rgba(254,222,92,0) 70%),
  radial-gradient(ellipse 40% 60% at 12% 30%,rgba(120,160,255,.16),rgba(0,0,0,0) 70%)}}
.rays{{position:absolute;inset:0;background:repeating-conic-gradient(from 0deg at 78% 36%,rgba(255,255,255,.035) 0 6deg,rgba(0,0,0,0) 6deg 14deg)}}
.sachin{{position:absolute;left:10px;top:10px;height:640px;filter:grayscale(.85) brightness(.75) contrast(1.05)}}
.sfade{{position:absolute;left:0;bottom:0;width:420px;height:300px;background:linear-gradient(0deg,#141518 25%,rgba(20,21,24,0))}}
.kohli{{position:absolute;right:-290px;bottom:-90px;height:740px;filter:drop-shadow(0 0 30px rgba(0,0,0,.6)) saturate(1.1) contrast(1.05)}}
.nums{{position:absolute;left:34px;bottom:26px;display:flex;align-items:flex-end;gap:14px;line-height:.8}}
.n88{{font-size:215px;color:#FEDE5C;text-shadow:0 8px 0 rgba(0,0,0,.5)}}
.arrow{{font-size:110px;color:#fff;margin-bottom:46px;font-family:Inter}}
.n100{{font-size:215px;color:#fff;text-shadow:0 8px 0 rgba(0,0,0,.5)}}
.q{{font-size:215px;color:#FEDE5C}}
.tag{{position:absolute;left:40px;bottom:232px;background:#FEDE5C;color:#141518;font-size:46px;padding:6px 18px 4px;transform:rotate(-2deg)}}
.lab{{position:absolute;font-family:Inter;font-size:20px;letter-spacing:.2em;color:rgba(255,255,255,.75)}}
.logo{{position:absolute;right:22px;top:20px;height:34px}}
</style></head><body>
<div class=glow></div><div class=rays></div>
<img class=sachin src="{S}"><div class=sfade></div>
<img class=kohli src="{K}">
<div class=tag>IMPOSSIBLE?</div>
<div class=nums><span class=n88>88</span><span class=arrow>→</span><span class=n100>100</span><span class=q>?</span></div>
<img class=logo src="{LOGO}">
</body></html>"""
out = os.path.join(HERE, "thumb_kohli100.png")
open(os.path.join(HERE, "thumb.html"), "w").write(html)
subprocess.run(["node", "-e", "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720}});"
                f"await p.goto('file://{HERE}/thumb.html');await p.waitForTimeout(600);await p.screenshot({{path:'{out}'}});await b.close()}})()"], check=True)
os.remove(os.path.join(HERE, "thumb.html"))
from PIL import Image
im = Image.open(out).convert("RGB"); im.save(out.replace(".png", ".jpg"), quality=92)
im.resize((320, 180), Image.LANCZOS).save(out.replace(".png", "_small.png"))
print(out)
