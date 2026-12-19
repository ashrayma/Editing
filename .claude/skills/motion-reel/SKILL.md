---
name: motion-reel
description: Make a short, high-energy motion-design video (channel intro, sting, promo, showreel, title sequence) in code with HyperFrames + GSAP, cut to a BPM grid with a technical HUD, kinetic type, shape grids, op-art and glitch frames, and a clean final lockup. Use for "channel intro", "intro sting", "promo", "motion graphics", "make it feel like a showreel", or any 5–30 s branded motion piece. Palette and type are tokens, so the same system can be re-skinned for any brand (YouTube, the channel's own brand, a sponsor).
---

# Motion reel

A method for short motion pieces that feel designed and expensive rather than templated. It was distilled from a
15 s reference showreel (dark HUD, red accent, 128 BPM, 7 numbered sections, 60 fps), then rebuilt as a reusable
kit (`reel_kit.py` next to this file). Everything is code: HTML/CSS layers, one paused GSAP timeline, a synthesised
soundtrack, rendered with HyperFrames.

## Why the reference works (the analysis)

1. **One clock for picture and sound.** Everything sits on a beat grid (128 BPM = 0.469 s a beat, 8 bars = 15 s).
   Cuts, slams, colour flips and section changes land on beats; small things (letters, dots, glitch slices) land on
   half or quarter beats. The ear confirms what the eye sees, which is most of the "energy".
2. **Acceleration.** Shot length shrinks as the piece goes on: about 2 s per idea at the start, 1 beat in the middle,
   a quarter of a second (half a beat) in the climax, then one long held lockup. Fast-fast-fast-STOP is what makes the
   ending land.
3. **Hard contrast between neighbours.** Every cut changes at least two of: background value (black ↔ off-white ↔
   saturated colour), scale (one word ↔ a wall of words ↔ a field of shapes), and dimension (flat type ↔ grid ↔
   particles ↔ 3D). Nothing that follows looks like what came before it.
4. **One accent colour, used sparingly.** Mostly black, off-white and white, with one hot accent (red in the
   reference). The accent marks the single thing to look at: the dot, the italic word, the selected box, the brand
   full stop. Full-frame accent is saved for the climax.
5. **Every frame type is a "principle" made visible.** The sections are named after motion-design principles
   (squash & stretch, kinetic type, shape language, particles, look-dev, easing, op-art, glitch, isometric, symmetry).
   Each one shows a craft idea instead of decorating, so the piece reads as intentional.
6. **Continuity objects carry you through cuts.** A dot falls → hits a line → the line becomes a laser; a word
   breaks into dots → the dots become a grid; particles condense into a ring → the ring becomes a torus. Match-cuts
   on shape and position make fast cuts feel smooth instead of jumpy.
7. **The HUD frame.** Corner brackets, a tiny monospaced header (`NAME / MOTION REEL`, `1920×1080 · 60P · 128 BPM`), a
   running timecode, a progress ruler, and a numbered section label (`03 — SHAPE LANGUAGE`). It makes the whole
   thing feel like a precise instrument, tells the viewer where they are, and stays constant while everything else
   changes. The HUD flips ink colour on light sections.
8. **Typography with two voices.** A heavy grotesk in caps for statements, set tight (tracking -2 to -4 %),
   against a light italic (often serif or the accent colour) for the small connecting word ("is a"). Monospaced
   caps, widely tracked, for every bit of metadata.
9. **Texture keeps it filmic.** A faint dot grid on dark frames, a light grain, a soft glow on white type, a touch
   of chromatic split, motion blur on fast moves. It never looks flat vector.
10. **Ease is everything.** Entrances are `expo.out` (fast in, long settle), exits `power3.in`, holds have a slow
    linear drift (scale 1.00 → 1.04) so no frame is still. Overshoot (`back.out`) only on small UI pieces.
11. **The lockup is calm.** After the noise frame: black, one wordmark with a glow and the accent dot, a hairline
    rule, two lines of tracked mono metadata, one quiet tagline. It's held long enough to read (about 2 s).
12. **Sound design is half the edit.** Four-on-the-floor at the BPM, a hit or whoosh on each cut, risers into
    section changes, a glitch burst on the noise frame, everything drops out for the lockup except one impact
    and a tail.

## Frame-type catalogue (pick 6–8, never two similar ones in a row)

| Type | What it is | Good for |
|---|---|---|
| Bounce dot | An accent dot falls, squashes on a line, bounces with data readouts, then the line ignites | Cold open, 1–2 s |
| Kinetic word | One huge word per beat, letters rising out of a mask, a selection box with handles, an italic accent word | The message |
| Word wall | The key word repeated in outlined rows, rows sliding opposite ways, one row filled with the accent, then invert | Emphasis, transition |
| Dots → grid | A word collapses into a row of dots that multiply into a full-frame grid | Match-cut into shapes |
| Shape grid | A field of brand shapes with a ripple from centre: scale, rotate, colour sweep, morph to a second shape | Shape language, rhythm |
| Particles | Canvas particles explode, swirl, condense into a ring or logo | Mid-piece texture |
| UI / product | The brand's own interface rebuilt in CSS (cards, players, buttons) in perspective, scrolling, zooming into one | Showing the real thing |
| Easing graph | A cubic-bezier curve plotted with a dot riding it, trailing ghosts | Craft moment, 1 beat |
| Op-art | Diagonal stripes + concentric striped target, rotating | Climax, half beat |
| Glitch word | One word on a full-accent field, RGB split, slice bars jittering on frames | Climax, CTA word |
| Kaleidoscope | Mirrored ring of shapes rotating | Climax, half beat |
| Noise | Full-frame RGB static for 3–6 frames | Last cut before the lockup |
| Lockup | Wordmark + accent dot + rule + mono metadata + tagline (+ a button for a channel) | Ending, 2 s |

## Workflow

1. **Brief → tokens.** Fill a `Tokens` (palette: `bg`, `ink`, `paper`, `accent`, `accent2`, `mute`; fonts: `display`,
   `ui`, `mono`, `italic`) from the brand. Research the brand's real colours and type; use its real assets (logo,
   thumbnails, product UI) as B-roll. Never fake third-party logos you're not allowed to use; rebuild UI in CSS.
2. **Write the beat sheet first.** BPM (120–132 for energy), total beats, then a table of sections with start
   beat, frame type, the on-screen words and the continuity object into the next section. Check the acceleration
   (long → short → shortest → long lockup) and the contrast rule between every pair of neighbours.
3. **Build with the kit.** `from reel_kit import Reel` → `r = Reel(tokens, bpm, beats, fps=60, name=..., tag=...)`;
   add sections with `r.section(beat, "LABEL", light=False)`; place layers with `r.add(html)`, tweens with
   `r.tween(...)` / raw `r.js(...)`; per-frame logic (text counters, canvas, glitch jitter) goes in
   `r.tick(js_body)`, which runs from the timeline's own clock, so seeking is deterministic. Cues for sound with
   `r.cue(beat, kind)`.
4. **Sound.** `r.music(progression, drop_beats=..)` + the cue list → `r.audio(path)` makes an original track
   (kick, hats, bass, stabs, risers, whooshes, impacts, glitch, click, bell) locked to the same grid.
5. **Preview before rendering.** `r.preview(times)` renders a contact sheet; check every section, the HUD ink on light
   frames, that no text sits on a face, and that every cut changes value/scale/dimension.
6. **Render + mux.** `r.render(out_mp4)` (HyperFrames, 60 fps) and mux with the audio; loudness-normalise to
   -14 LUFS for YouTube.

## Rules

- Every element moves: entrances on a beat, a slow drift during holds, nothing static for more than 1 beat.
- Max one accent-coloured element per frame until the climax.
- Text never covers a face in a photo or thumbnail; put words on the other side or on a plain field.
- Real numbers as digits. Real channel/brand facts only (pull them from the source, don't invent stats).
- Credits stay on third-party footage or photos.
- Keep it to 15 s ±1 for an intro; the lockup gets about 2 s; the logo must be on screen at the end.
- Ask before generating any AI image or 3D render; this kit does everything with type, shapes, UI and real assets.
