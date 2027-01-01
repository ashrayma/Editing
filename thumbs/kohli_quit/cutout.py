# SegFormer person cut-out (same model as the reels): python3 cutout.py src.jpg out.png
import sys, numpy as np, torch
from PIL import Image, ImageFilter
from scipy import ndimage
from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor
M = "mattmdjaga/segformer_b2_clothes"
proc, model = SegformerImageProcessor.from_pretrained(M), SegformerForSemanticSegmentation.from_pretrained(M).eval()
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    im = Image.open(src).convert("RGB")
    with torch.no_grad():
        lg = model(**proc(images=im, return_tensors="pt")).logits
    lab = torch.nn.functional.interpolate(lg, size=im.size[::-1], mode="bilinear").argmax(1)[0].numpy()
    m = lab > 0
    l, n = ndimage.label(m)
    if n: m = l == (np.bincount(l.ravel())[1:].argmax() + 1)
    m = ndimage.binary_fill_holes(m)
    a = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    out = im.convert("RGBA"); out.putalpha(a); out.save(dst); print(dst, im.size)
