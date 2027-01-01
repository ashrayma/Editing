#!/usr/bin/env python3
"""Paint out the BCCI crest (mic windshield) and 'India Cricket' blazer text on the Gavaskar photo."""
from PIL import Image, ImageDraw, ImageFilter
im = Image.open("../gambhir_replies/reel_assets/s_gavaskar.jpg").convert("RGB")
for box in ((915, 650, 1020, 750), (935, 548, 1030, 602)):
    region = im.crop(box).filter(ImageFilter.GaussianBlur(14)).filter(ImageFilter.GaussianBlur(14))
    m = Image.new("L", region.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, *region.size), fill=255)
    im.paste(region, box[:2], m.filter(ImageFilter.GaussianBlur(6)))
im.save("reel_assets/gavaskar.jpg", quality=95)
im.crop((825, 495, 1170, 840)).save("work/gcrop2.jpg")
