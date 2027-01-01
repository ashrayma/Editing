#!/usr/bin/env python3
"""Press-conference photos: keep the people sharp, blur + darken the backdrop so no BCCI logo is readable.
    python3 bgblur.py name ...   (rewrites assets/photos/<name>.jpg; the original stays in the uploads)"""
import os, sys
import numpy as np, torch
from PIL import Image, ImageFilter
from scipy import ndimage
from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor
HERE = os.path.dirname(os.path.abspath(__file__))
proc = SegformerImageProcessor.from_pretrained("mattmdjaga/segformer_b2_clothes")
model = SegformerForSemanticSegmentation.from_pretrained("mattmdjaga/segformer_b2_clothes").eval()
for name in sys.argv[1:]:
    p = os.path.join(HERE, "assets", "photos", name + ".jpg")
    im = Image.open(p).convert("RGB")
    with torch.no_grad():
        lg = model(**proc(images=im, return_tensors="pt")).logits
    lab = torch.nn.functional.interpolate(lg, size=im.size[::-1], mode="bilinear").argmax(1)[0].numpy()
    m = ndimage.binary_fill_holes(ndimage.binary_closing(lab > 0, iterations=6))
    m = ndimage.binary_dilation(m, iterations=4)
    a = Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(4))
    bg = im.filter(ImageFilter.GaussianBlur(max(im.size) // 30)).point(lambda v: int(v * 0.55))
    Image.composite(im, bg, a).save(p, quality=94)
    print("bg blurred", name)
