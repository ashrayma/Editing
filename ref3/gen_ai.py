#!/usr/bin/env python3
"""Portrait AI B-roll for the Narine reel (objects only, no faces, no logos), local SD-Turbo -> assets/ai/*.jpg 1080x1920."""
import os, torch
from diffusers import AutoPipelineForText2Image
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets", "ai")
STYLE = ", cinematic sports photograph, night floodlights, shallow depth of field, film grain, high detail, no text, no logos"
P = {
 "grip": "extreme close-up of a hand holding a red leather cricket ball with fingers spread across the seam, dark background",
 "spin": "a red cricket ball spinning in mid-air with motion blur, stadium lights bokeh behind",
 "bat": "a thick heavy cricket bat lying on green grass, close-up of the thick edge",
 "rope": "low angle of a white boundary rope curving across green outfield grass in a stadium at night",
 "lights": "looking up at a bank of blazing stadium floodlights in the night sky with haze",
 "pitch": "top-down view of a dry cricket pitch with a red ball and dust, worn footmarks",
 "crowd": "a huge cheering cricket crowd at night as blurred lights and silhouettes, confetti",
 "stumps": "a red cricket ball smashing into wooden stumps, bails flying, motion blur, dark background",
}
pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sd-turbo", torch_dtype=torch.float32, variant="fp16", use_safetensors=True)
pipe.set_progress_bar_config(disable=True); torch.set_num_threads(4)
for k, (n, p) in enumerate(P.items()):
    dst = os.path.join(OUT, n + ".jpg")
    if os.path.exists(dst): continue
    img = pipe(p + STYLE, num_inference_steps=2, guidance_scale=0.0, width=512, height=896, generator=torch.Generator().manual_seed(70 + k)).images[0]
    img = img.resize((1097, 1920), Image.LANCZOS).crop((8, 0, 1088, 1920)).filter(ImageFilter.UnsharpMask(2, 60, 2))
    img.save(dst, quality=94); print("made", n, flush=True)
