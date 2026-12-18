#!/usr/bin/env python3
"""AI backgrounds for the '90 minutes' thumbnail (SD-Turbo, CPU) -> ai/<name>.jpg. No people, no logos, no text.
The thumbnail carries a small 'AI-generated background' tag."""
import os, torch
from diffusers import AutoPipelineForText2Image
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "ai")
STYLE = ", cinematic photograph, dramatic low-key light, high detail, no text, no logo, no people"
PROMPTS = {
    "boardroom": "empty dark conference room, long polished wooden meeting table with leather chairs and microphones, blank name plates, single cold overhead light, moody shadows",
    "stadium": "empty cricket stadium at night seen from the stands, floodlights glowing through haze, dark blue sky, green outfield, moody cinematic",
}
pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sd-turbo", torch_dtype=torch.float32, use_safetensors=True)
pipe.set_progress_bar_config(disable=True); torch.set_num_threads(4)
for k, (name, p) in enumerate(PROMPTS.items()):
    for s in range(3):
        dst = os.path.join(OUT, f"{name}_{s}.jpg")
        if os.path.exists(dst): continue
        img = pipe(p + STYLE, num_inference_steps=2, guidance_scale=0.0, width=896, height=512, generator=torch.Generator().manual_seed(90 + 10 * k + s)).images[0]
        img.resize((1280, 731), Image.LANCZOS).crop((0, 5, 1280, 725)).filter(ImageFilter.UnsharpMask(2, 50, 2)).save(dst, quality=94)
        print("made", dst, flush=True)
