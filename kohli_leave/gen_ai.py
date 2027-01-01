#!/usr/bin/env python3
"""AI-generated B-roll stills for the Kohli documentary, made locally with SD-Turbo (CPU) -> assets/ai/<name>.jpg (1920x1080).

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
    "ai_typewriter": "close-up of an old black typewriter with a blank sheet of paper in it, dark room, single warm lamp",
    "ai_press_room": "an empty press conference room with one chair behind a table of microphones, cold blue light, no logos, no people",
    "ai_clock": "a large analog wall clock in a dark corridor, the second hand blurred, cold light",
    "ai_mumbai_night": "Mumbai Marine Drive skyline at night after rain, wet road reflections, wide shot",
    "ai_adelaide": "an oval cricket ground with church spires and a city skyline behind under a bright blue sky, no people",
    "ai_two_chairs": "two empty chairs facing away from each other in a dim cricket dressing room, wooden lockers",
    "ai_resign_letter": "a handwritten letter and a fountain pen on a hotel room desk at night, lamp light, no readable text",
    "ai_gym": "dumbbells and a kettlebell on the floor of a dark gym, hard rim light, sweat towel",
    "ai_stumps": "a red cricket ball smashing into wooden stumps, bails flying, night floodlights, motion blur",
    "ai_nz_ground": "a green cricket ground with rolling hills under grey storm clouds in New Zealand, no people",
    "ai_bat_stumps": "a cricket bat leaning against stumps on an empty pitch at dusk, long shadows",
    "ai_press_release": "a printed press release lying on a dark desk with the last line underlined in yellow highlighter, no readable text",
    "ai_tv_wall": "a dark television newsroom with a wall of glowing red screens, blurred, no readable text, no people",
    "ai_newspapers": "a stack of folded newspapers on a doorstep in early morning light, no readable text",
    "ai_highveld": "a cricket stadium on the South African highveld under huge thunderclouds, golden light, no people",
    "ai_table_mountain": "a flat-topped mountain behind a cricket ground in Cape Town, wide shot, clear evening light, no people",
    "ai_hidden_cam": "a tiny hidden camera lens peering through a gap in a curtain, green night-vision tint, grainy",
    "ai_syringe": "a medical syringe and small glass vials on a steel tray, cold clinical light, close-up",
    "ai_empty_office": "an empty office chair turned away from a desk, rain on the window, dim light",
    "ai_ipl_night": "an empty T20 cricket stadium at night with floodlights blazing and haze in the light beams, no people",
    "ai_crossed_bats": "two cricket bats crossed on a dark floor, dramatic red side light",
    "ai_clipboard": "a coach's clipboard and stopwatch on a dressing-room bench, soft window light, no readable text",
    "ai_empty_stands": "empty stadium stands in harsh afternoon heat in India, deserted, hazy",
    "ai_cracked_pitch": "close-up of a hard cracked cricket pitch under harsh Australian sun",
    "ai_slips": "a slips cordon of fielders seen from behind, crouched, blurred, Test whites, no faces",
    "ai_phone": "a smartphone lying face up on a dark wooden table glowing softly, no readable text",
    "ai_empty_test": "an empty Test cricket stadium at dusk with white sight screens, no people",
    "ai_chess_king": "a chess board with a fallen white king, dramatic light, close-up",
    "ai_boardroom": "a long boardroom table with empty leather chairs, dim overhead light, no logos",
    "ai_two_kings": "two chess kings facing each other on a board, dark background, rim light",
    "ai_locker": "a white cricket shirt hanging alone in an empty dressing-room locker, soft light, no text",
    "ai_mcg_night": "a huge oval cricket stadium at night with floodlights, crowd as blurred lights, wide aerial",
    "ai_dubai": "a cricket stadium in the desert at night with floodlights and palm trees, no people",
    "ai_caribbean": "a Caribbean cricket ground beside the sea with palm trees, bright sun, no people",
    "ai_seaside_stadium": "a seaside city cricket stadium at night with floodlights and the sea behind, no people",
    "ai_storm": "dark storm clouds and lightning over an empty cricket stadium at night",
    "ai_spotlight_trophy": "a silver cup on a plinth under a single spotlight in darkness",
    "ai_mic": "a single microphone on a stand in a dark room, a beam of light on it",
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
