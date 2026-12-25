#!/usr/bin/env python3
"""Kohli 88->100 thumbnails in the 'player in front of a giant word' style, flat 2D, our colours.
   A: giant yellow 88 behind Kohli (arms up, Wankhede 2023), '12 MORE?' across the bottom.
   B: grungy white 100 behind, yellow bars '88 NOW' / 'IMPOSSIBLE?', faded Sachin behind, Kohli fists.
   python3 thumb2.py -> thumb_A.png/jpg, thumb_B.png/jpg (+ _small)
"""
import base64, os, subprocess
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "..", "hf", "media")
def b64(p):
    ext = os.path.splitext(p)[1].lstrip(".").lower().replace("jpg", "jpeg")
    kind = {"woff2": "font/woff2", "otf": "font/otf"}.get(ext, "image/" + ext)
    return f"data:{kind};base64," + base64.b64encode(open(p, "rb").read()).decode()
F = lambda n: b64(os.path.join(M, n))
LOGO = b64(os.path.join(HERE, "..", "..", "kohli_countdown", "assets", "logo.png"))
HEAD = f"""<meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url({F('anton.woff2')})}}
@font-face{{font-family:Inter;src:url({F('InterDisplay-ExtraBold.otf')})}}
@font-face{{font-family:PF;src:url({F('playfair-display-latin-700-italic.woff2')})}}
body{{margin:0;width:1280px;height:720px;overflow:hidden;position:relative;background:#141518}}
.abs{{position:absolute}}
.logo{{position:absolute;left:26px;top:22px;height:36px}}
</style>"""

A = HEAD + f"""<style>
.bg{{inset:0;background:radial-gradient(ellipse 70% 80% at 50% 45%,#1f2a44 0%,#11141c 60%,#0b0c10 100%)}}
.bok{{inset:0;background:radial-gradient(circle at 12% 62%,rgba(255,240,200,.22) 0 14px,transparent 40px),radial-gradient(circle at 22% 70%,rgba(255,240,200,.14) 0 10px,transparent 30px),
 radial-gradient(circle at 86% 64%,rgba(255,240,200,.2) 0 16px,transparent 44px),radial-gradient(circle at 76% 72%,rgba(255,240,200,.12) 0 9px,transparent 28px),
 radial-gradient(circle at 94% 56%,rgba(255,240,200,.14) 0 8px,transparent 26px),radial-gradient(circle at 5% 55%,rgba(255,240,200,.14) 0 9px,transparent 30px)}}
.big{{top:-30px;width:340px;text-align:center;font-family:Anton;font-size:600px;line-height:1;
 background:linear-gradient(180deg,#FFE680 0%,#FEDE5C 45%,#E0B53A 100%);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 10px 30px rgba(0,0,0,.5))}}
.k{{left:50%;bottom:-40px;height:780px;transform:translateX(-50%);filter:drop-shadow(0 0 40px rgba(0,0,0,.55))}}
.shade{{left:0;right:0;bottom:0;height:260px;background:linear-gradient(0deg,rgba(11,12,16,.92) 20%,rgba(11,12,16,0))}}
.low{{left:0;right:0;bottom:10px;text-align:center;font-family:Anton;font-size:128px;line-height:1;color:#fff;letter-spacing:4px;text-shadow:0 6px 24px rgba(0,0,0,.6)}}
.low b{{color:#FEDE5C;font-weight:400}}
</style><div class="abs bg"></div><div class="abs bok"></div><div class="abs big" style="left:120px">8</div><div class="abs big" style="left:820px">8</div>
<img class="abs k" src="{b64(os.path.join(HERE, 'cut_arms.png'))}"><div class="abs shade"></div>
<div class="abs low">12 MORE<b>?</b></div><img class=logo style="top:auto;bottom:24px" src="{LOGO}">"""

B = HEAD + f"""<style>
.bg{{inset:0;background:url({b64(os.path.join(HERE, 'bg_crowd.jpg'))}) center/cover;filter:grayscale(1) brightness(.55)}}
.tint{{inset:0;background:radial-gradient(ellipse 50% 60% at 50% 55%,rgba(254,222,92,.55),rgba(254,222,92,.08) 70%),linear-gradient(180deg,rgba(20,21,24,.35),rgba(20,21,24,.75));mix-blend-mode:normal}}
.word{{left:0;right:0;top:-40px;text-align:center;font-family:Anton;font-size:470px;line-height:1;color:#f4f1ea;letter-spacing:10px;
 -webkit-mask:url({b64(os.path.join(HERE, 'grunge.png'))}) center/1280px 720px;mask:url({b64(os.path.join(HERE, 'grunge.png'))}) center/1280px 720px;mask-mode:luminance}}
.s{{right:-20px;bottom:-40px;height:540px;filter:grayscale(1) brightness(.6) contrast(1.1);opacity:.75}}
.k{{left:50%;bottom:-6px;height:600px;transform:translateX(-46%);filter:drop-shadow(0 0 36px rgba(0,0,0,.55))}}
.bar{{background:#FEDE5C;color:#141518;font-family:Anton;font-size:84px;line-height:1;padding:10px 26px 8px;box-shadow:0 10px 30px rgba(0,0,0,.45)}}
.b1{{left:70px;top:300px;transform:rotate(-2deg)}}
.b2{{right:60px;top:250px;transform:rotate(2deg)}}
.name{{left:40px;bottom:34px;font-family:PF;font-size:70px;color:#fff;transform:rotate(-6deg);text-shadow:0 4px 18px rgba(0,0,0,.7)}}
.name i{{display:block;height:8px;margin-top:-6px;background:linear-gradient(90deg,#FEDE5C,rgba(254,222,92,0));border-radius:4px}}
.cr{{right:20px;bottom:12px;font-family:Inter;font-size:14px;letter-spacing:.18em;color:rgba(255,255,255,.5)}}
</style><div class="abs bg"></div><div class="abs tint"></div><div class="abs word">100</div>
<img class="abs s" src="{b64(os.path.join(HERE, 'cut_sachin_top.png'))}">
<img class="abs k" src="{b64(os.path.join(HERE, 'cut_fists.png'))}">
<div class="abs bar b1">88 NOW</div><div class="abs bar b2">IMPOSSIBLE?</div>
<div class="abs name">Virat Kohli<i></i></div><img class=logo src="{LOGO}">"""

for tag, html in (("A", A), ("B", B)):
    page = os.path.join(HERE, f"_t{tag}.html"); out = os.path.join(HERE, f"thumb_{tag}.png")
    open(page, "w").write("<html><head>" + html.replace("<style>", "<style>", 1) + "</head></html>")
    subprocess.run(["node", "-e", "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720}});"
                    f"await p.goto('file://{page}');await p.waitForTimeout(700);await p.screenshot({{path:'{out}'}});await b.close()}})()"], check=True)
    os.remove(page)
    im = Image.open(out).convert("RGB"); im.save(out.replace(".png", ".jpg"), quality=92)
    im.resize((320, 180), Image.LANCZOS).save(out.replace(".png", "_small.png")); print(out)
