#!/usr/bin/env python3
"""Narine CC BY 3.0 photo (Wikimedia Commons, Kolkata Knight Riders YouTube) -> 2x upscale, sponsor/crest blur,
SegFormer cut-out -> assets/narine_2x.jpg, assets/cut_narine.png"""
import os
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np, torch
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage
from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
im = Image.open(os.path.join(A, "narine_a.jpg")).convert("RGB")
im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))
for cx, cy, rx, ry in [(262, 890, 100, 90), (655, 890, 100, 90), (28, 880, 40, 70), (930, 900, 55, 75)]:   # polo logo, crest, sponsor
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), 255)
    im.paste(im.filter(ImageFilter.GaussianBlur(max(rx, ry) * 0.9)), (0, 0), m.filter(ImageFilter.GaussianBlur(12)))
im.save(os.path.join(A, "narine_2x.jpg"), quality=95)
proc = SegformerImageProcessor.from_pretrained("mattmdjaga/segformer_b2_clothes")
model = SegformerForSemanticSegmentation.from_pretrained("mattmdjaga/segformer_b2_clothes").eval()
with torch.no_grad():
    lg = model(**proc(images=im, return_tensors="pt")).logits
prob = np.clip(1 - torch.nn.functional.interpolate(lg, size=im.size[::-1], mode="bilinear").softmax(1)[0, 0].numpy(), 0, 1)
keep = prob > 0.35
lab, n = ndimage.label(keep); sz = ndimage.sum(keep, lab, range(1, n + 1)); keep = lab == 1 + int(np.argmax(sz))
keep = ndimage.binary_fill_holes(ndimage.binary_closing(keep, iterations=4))
keep = ndimage.binary_erosion(keep, iterations=3)
inner, zone = ndimage.binary_erosion(keep, iterations=3), ndimage.binary_dilation(keep, iterations=2)
alpha = np.where(inner, 1.0, np.where(zone, np.clip((prob - .2) / .4, 0, 1), 0.0))
arr = np.asarray(im).astype(np.float32); edge = ndimage.binary_dilation(keep, iterations=3) & ~ndimage.binary_erosion(keep, iterations=8)
g = arr.mean(2, keepdims=True); sp = np.clip((arr[..., 0:1] + arr[..., 1:2]) / 2 - arr[..., 2:3] - 40, 0, 255) / 120
arr = np.where(edge[..., None], arr * (1 - sp) + g * 0.8 * sp, arr)
out = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); out.putalpha(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)))
out.save(os.path.join(A, "cut_narine.png")); print("ok", im.size, f"{keep.mean():.0%}")
