#!/usr/bin/env python3
"""Player cut-outs (RGBA) from the crest-blurred stills in reel_assets: reel_assets/cut_<name>.png.
Same SegFormer body-parsing method as sachin_vs_kohli/cutout.py."""
import os, sys
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np, torch
from PIL import Image, ImageFilter
from scipy import ndimage
from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "reel_assets")
MODEL = "mattmdjaga/segformer_b2_clothes"
proc = SegformerImageProcessor.from_pretrained(MODEL)
model = SegformerForSemanticSegmentation.from_pretrained(MODEL).eval()
torch.set_num_threads(4)
for name in sys.argv[1:]:
    im = Image.open(os.path.join(A, name + ".jpg")).convert("RGB")
    with torch.no_grad():
        logits = model(**proc(images=im, return_tensors="pt")).logits
    up = torch.nn.functional.interpolate(logits, size=im.size[::-1], mode="bilinear", align_corners=False)
    prob = np.clip(1 - up.softmax(1)[0, 0].numpy(), 0, 1)
    solid = prob > 0.35
    lab, n = ndimage.label(solid)
    sizes = ndimage.sum(solid, lab, range(1, n + 1))
    keep = lab == (1 + int(np.argmax(sizes)))
    near = ndimage.binary_dilation(keep, iterations=int(0.06 * max(im.size)))
    for k, sz in enumerate(sizes):
        part = lab == k + 1
        if sz > 0.003 * solid.size and (part & near).any():
            keep |= part
    keep = ndimage.binary_fill_holes(ndimage.binary_closing(keep, iterations=4))
    inner = ndimage.binary_erosion(keep, iterations=3)
    zone = ndimage.binary_dilation(keep, iterations=3)
    alpha = np.where(inner, 1.0, np.where(zone, np.clip((prob - 0.2) / 0.4, 0, 1), 0.0))
    rgba = im.copy()
    rgba.putalpha(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)))
    rgba.save(os.path.join(A, "cut_" + name + ".png"))
    print("cut", name, im.size, f"kept {keep.mean():.0%}", flush=True)
