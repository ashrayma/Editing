"""Edit decision list for 'The Workshop Supervisor' (15 s, 9:16).

Each video segment: (out_start, out_end, kind, src_start, zoom_from, zoom_to, ease)
  kind 'play'   -> source advances 1:1 from src_start
  kind 'freeze' -> source held on src_start
The source is a 478x850 handheld clip; 7.0-9.3 s of it is a blurry camera
swing and other blurry moments are skipped; cuts land on the sharpest dog frames.
"""

SEGMENTS = [
    # (out_start, out_end, kind, src_start, zoom_from, zoom_to, ease, speed)
    # 0-2 s  hook: dog in frame, quick punch-in, then freeze-frame (record scratch)
    (0.00, 0.60, 'play',   1.25, 1.00, 1.55, 'punch', 1.0),
    (0.60, 1.80, 'freeze', 1.85, 1.55, 1.65, 'linear', 0),
    # 2-4 s  arrow + WHO HIRED HIM?  (cartoon pop)
    (1.80, 3.95, 'play',   2.55, 1.35, 1.45, 'linear', 1.0),
    # 4-7 s  slow zoom towards the dog (0.75x slow-mo), corporate music in
    (3.95, 7.00, 'play',   4.70, 1.35, 2.00, 'smooth', 0.75),
    # 7-10 s machine + dog together, wide
    (7.00, 10.00, 'play',  9.80, 1.00, 1.10, 'linear', 1.0),
    # 10-12 s quick zoom on the dog, suspense roll (0.8x)
    (10.00, 12.00, 'play', 12.80, 1.05, 1.85, 'punch', 0.8),
    # 12-15 s freeze-frame: Supervisor of the month + salary punchline
    (12.00, 15.00, 'freeze', 14.35, 1.85, 2.05, 'smooth', 0),
]

# (out_start, out_end, src_start) for the original workshop audio bed
AUDIO_SEGMENTS = [
    (0.00, 0.60, 1.25),
    (0.60, 1.80, 1.85),
    (1.80, 3.95, 2.55),
    (3.95, 7.00, 4.70),
    (7.00, 10.00, 9.80),
    (10.00, 12.00, 12.40),
    (12.00, 15.00, 6.70),   # room tone under the final freeze
]
