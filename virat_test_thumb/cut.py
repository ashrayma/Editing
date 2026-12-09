from rembg import remove, new_session
from PIL import Image
import sys
s = new_session("isnet-general-use")
for n in ["roar","arms_spread","wave","salute"]:
    im = Image.open(f"assets/{n}.jpg").convert("RGB")
    remove(im, session=s, alpha_matting=True).save(f"cutouts/{n}.png")
    print(n)
