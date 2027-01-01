"""Round face crops (from the cut-outs) for the run-bar chart."""
from PIL import Image
BOX = {"sachin": (420, 40, 1220, 840), "ganguly": (295, 165, 425, 295), "ponting": (316, 250, 536, 470),
       "gilchrist": (270, 170, 520, 420), "gibbs": (160, 20, 400, 260), "kohli": (580, 610, 1060, 1090)}
for n, b in BOX.items():
    im = Image.open(f"reel_assets/{n}.png").convert("RGBA").crop(b).resize((240, 240), Image.LANCZOS)
    bg = Image.new("RGBA", im.size, (42, 42, 48, 255)); bg.alpha_composite(im)
    bg.convert("RGB").save(f"reel_assets/face_{n}.jpg", quality=92)
