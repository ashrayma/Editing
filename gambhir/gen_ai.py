#!/usr/bin/env python3
"""AI-generated B-roll stills for the Sreesanth documentary, made locally with SD-Turbo (CPU) -> assets/ai/<name>.jpg (1920x1080).

    python3 gen_ai.py            (skips images that already exist)

No real person's likeness is generated: scenes, objects and figures seen from behind only.
Every one of these is tagged "AI-generated" on screen by gen.py.
"""
import os

import torch
from diffusers import AutoPipelineForText2Image
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "ai")
os.makedirs(OUT, exist_ok=True)

STYLE = ", cinematic documentary photograph, 35mm film grain, dramatic natural light, high detail, no text"
PROMPTS = {
    "ai_comm_box": "an empty television cricket commentary box with headsets and microphones on the desk, stadium seen through the glass, evening light, no people",
    "ai_record_book": "an old leather cricket record book open on a wooden desk with handwritten score tables, warm lamp light, close-up, no readable text",
    "ai_rain_covers": "heavy rain falling on white covers over a cricket pitch in an empty stadium, grey sky, puddles, no people",
}

MODEL = os.environ.get("AI_MODEL", "stabilityai/sd-turbo")
pipe = AutoPipelineForText2Image.from_pretrained(MODEL, torch_dtype=getattr(torch, os.environ.get("AI_DTYPE", "float32")), variant=os.environ.get("AI_VARIANT") or None, use_safetensors=True)
pipe.set_progress_bar_config(disable=True)
torch.set_num_threads(4)
for k, (name, p) in enumerate(PROMPTS.items()):
    dst = os.path.join(OUT, name + ".jpg")
    if os.path.exists(dst):
        continue
    g = torch.Generator().manual_seed(36 + k)
    img = pipe(p + STYLE, num_inference_steps=int(os.environ.get("AI_STEPS", "2")), guidance_scale=0.0, width=int(os.environ.get("AI_W", "896")), height=int(os.environ.get("AI_H", "512")), generator=g).images[0]
    # upscale to 1080p (lanczos + light sharpen); it plays with a slow push-in and grain, so this holds up
    img = img.resize((1920, 1097), Image.LANCZOS).crop((0, 8, 1920, 1088))
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    img.save(dst, quality=94)
    print("made", name, flush=True)
