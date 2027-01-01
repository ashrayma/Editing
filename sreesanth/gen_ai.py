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
    "ai_ipl_night": "an empty T20 cricket stadium at night with floodlights blazing and pink and blue seats, haze in the light beams, no people",
    "ai_tv_studio": "a dark television newsroom with a wall of glowing red screens, blurred, no readable text, no people",
    "ai_handcuffs": "a pair of steel handcuffs lying on a cricket ball on a dark table, single hard spotlight, close-up",
    "ai_bcci_files": "a thick stack of legal files tied with red tape on a polished boardroom table, dim window light, no readable text",
    "ai_red_stamp": "a red rubber stamp and ink pad on an official document on a desk, dramatic shadows, no readable text",
    "ai_patiala_corridor": "a long corridor of an old Indian district court building with arches, ceiling fans and wooden benches, morning light, no people",
    "ai_kerala_court": "a heritage colonial high court building in Kerala with tiled roof and palm trees under monsoon clouds, no people",
    "ai_scales": "brass scales of justice on a dark wooden desk, one pan lower, dramatic rim light, close-up",
    "ai_dome_court": "a grand domed sandstone court building in New Delhi with lawns at golden hour, wide shot, no people",
    "ai_gavel_light": "a judge's wooden gavel resting on its block with a beam of golden light falling on it, dark background",
    "ai_ombudsman_desk": "an official's desk with a fountain pen resting on a signed letter and an open file, warm lamp light, no readable text",
    "ai_calendar": "old paper wall calendar pages torn and scattered on a floor, the years passing, moody light, no readable text",
    "ai_hourglass": "an hourglass with red sand running out on a dark table beside an old leather cricket ball, close-up",
    "ai_kerala_ground": "a lush green cricket ground in Kerala surrounded by coconut palms at sunrise, light mist, no people",
    "ai_empty_dressing": "an empty cricket dressing room with a single India-blue jersey hanging on a hook, soft window light, no readable text",
    "ai_spikes": "a pair of worn fast-bowling spikes and a red ball on a wooden dressing-room bench, close-up, soft light",
    "ai_crossroads": "a lone cricket pitch in an empty stadium at dusk with long shadows, melancholic, wide shot, no people",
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
