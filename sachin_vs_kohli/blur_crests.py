"""Blur team crests (BCCI) and tournament logos on the Indian cut-outs (channel rule: no BCCI/IPL marks)."""
from PIL import Image, ImageDraw, ImageFilter
SPOTS = {  # name: [(cx, cy, r), ...] in cut-out pixels
    "sachin": [(1342, 1008, 100)],
    "kohli": [(939, 1156, 92), (678, 1183, 82)],
    "ganguly": [(360, 203, 18), (333, 328, 17)],
}
for n, spots in SPOTS.items():
    p = f"reel_assets/{n}.png"
    im = Image.open(p).convert("RGBA")
    for cx, cy, r in spots:
        box = (cx - 2 * r, cy - 2 * r, cx + 2 * r, cy + 2 * r)
        patch = im.crop(box)
        bl = patch.filter(ImageFilter.GaussianBlur(r * 0.45))
        m = Image.new("L", patch.size, 0)
        ImageDraw.Draw(m).ellipse((r * 0.8, r * 0.8, r * 3.2, r * 3.2), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(r * 0.15))
        patch.paste(bl, (0, 0), m)
        im.paste(patch, box[:2])
    im.save(p)
    print("blurred", n, len(spots))
