"""Render 'The Workshop Supervisor' reel: 1080x1920, 30 fps, 15 s.

python3 render.py SRC.mp4 track.json out/silent.mp4
"""
import json, math, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from edit_map import SEGMENTS

W, H, FPS, DUR = 1080, 1920, 30, 15.0
HERE = __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'
FONT = f'{HERE}/assets/Anton.ttf'
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
WHITE, YELLOW, BLACK = (255, 255, 255), (255, 214, 0), (0, 0, 0)

src, track_path, dst = sys.argv[1:4]

# ------------------------------------------------------------------ source
cap = cv2.VideoCapture(src)
SFPS = cap.get(cv2.CAP_PROP_FPS)
frames = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    frames.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
SH, SW = frames[0].shape[:2]
tr = json.load(open(track_path))
# extra smoothing of the dog track so slow zooms glide
def smooth(a, k=15):
    a = np.asarray(a)
    return np.convolve(np.pad(a, k // 2, mode='edge'), np.ones(k) / k, 'valid')
TX, TY = smooth(tr['x']), smooth(tr['y'])


def src_index(t):
    return int(np.clip(round(t * SFPS), 0, len(frames) - 1))


# ------------------------------------------------------------------ easing
def ease(kind, p):
    p = min(max(p, 0.0), 1.0)
    if kind == 'linear':
        return p
    if kind == 'smooth':
        return p * p * (3 - 2 * p)
    if kind == 'punch':  # fast snap in, then gentle drift
        return 0.9 * (1 - (1 - min(p / 0.35, 1)) ** 3) + 0.1 * p
    return p


def camera(t):
    for (o0, o1, kind, s0, z0, z1, ek, sp) in SEGMENTS:
        if o0 <= t < o1 or (t >= o1 and o1 == SEGMENTS[-1][1]):
            p = (t - o0) / (o1 - o0)
            st = s0 + (t - o0) * sp if kind == 'play' else s0
            return src_index(st), z0 + (z1 - z0) * ease(ek, p)
    raise ValueError(t)


def crop_box(i, z):
    cw, ch = SW / z, SH / z
    cx = np.clip(TX[i], cw / 2, SW - cw / 2)
    # keep the dog a touch above centre (text sits in the lower half)
    cy = np.clip(TY[i] + ch * 0.06, ch / 2, SH - ch / 2)
    return cx - cw / 2, cy - ch / 2, cw, ch


def render_bg(i, z, shake=(0, 0)):
    x0, y0, cw, ch = crop_box(i, z)
    s = W / cw
    M = np.float32([[s, 0, -x0 * s + shake[0]], [0, s, -y0 * s + shake[1]]])
    img = cv2.warpAffine(frames[i], M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    blur = cv2.GaussianBlur(img, (0, 0), 2.0)
    img = cv2.addWeighted(img, 1.6, blur, -0.6, 0)  # unsharp: source is only 478 px wide
    return img, (x0, y0, s)


def dog_on_screen(i, view):
    x0, y0, s = view
    return (TX[i] - x0) * s, (TY[i] - y0) * s


# ------------------------------------------------------------------ text
_fonts = {}
def font(sz):
    if sz not in _fonts:
        _fonts[sz] = ImageFont.truetype(FONT, sz)
    return _fonts[sz]

_emoji_cache = {}
def emoji_img(ch, h):
    key = (ch, h)
    if key not in _emoji_cache:
        ef = ImageFont.truetype(EMOJI, 109)
        im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((8, 8), ch, font=ef, embedded_color=True)
        im = im.crop(im.getbbox())
        _emoji_cache[key] = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return _emoji_cache[key]


def text_line(parts, size, stroke=None):
    """parts: list of (text, colour) or ('EMOJI:x', None). Returns RGBA image."""
    f = font(size)
    stroke = stroke or max(6, size // 11)
    gap = int(size * 0.22)
    items, widths = [], []
    for txt, col in parts:
        if txt.startswith('EMOJI:'):
            im = emoji_img(txt[6:], int(size * 0.95))
            items.append(('img', im)); widths.append(im.width)
        else:
            bb = f.getbbox(txt, stroke_width=stroke)
            items.append(('txt', txt, col, bb)); widths.append(bb[2] - bb[0])
    tw = sum(widths) + gap * (len(items) - 1)
    th = int(size * 1.35)
    pad = stroke * 2 + 20
    im = Image.new('RGBA', (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = pad
    for it, w in zip(items, widths):
        if it[0] == 'img':
            e = it[1]
            im.alpha_composite(e, (x, pad + (th - e.height) // 2))
        else:
            _, txt, col, bb = it
            d.text((x - bb[0], pad + int(size * 0.05)), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=BLACK)
        x += w + gap
    # soft drop shadow for legibility on busy footage
    a = im.split()[3]
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55)))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 8))
    out.alpha_composite(im)
    return out


def pop_scale(dt, dur=0.28):
    """0 -> overshoot -> 1 pop-in."""
    if dt < 0:
        return 0.0
    if dt >= dur:
        return 1.0
    p = dt / dur
    c = 2.2
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def paste_center(canvas, im, cx, cy, scale=1.0, alpha=1.0, angle=0.0):
    if scale <= 0.01 or alpha <= 0:
        return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.split()[3].point(lambda v: int(v * alpha))
        im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


# lines ------------------------------------------------------------------
L_WHO = text_line([('WHO', WHITE), ('HIRED', YELLOW), ('HIM?', WHITE)], 150)
L_INS1 = text_line([('WORKSHOP', WHITE), ('INSPECTION', YELLOW)], 112)
L_INS2 = {n: text_line([('IN PROGRESS' + '.' * n, WHITE)], 112) for n in range(4)}
L_SUP1 = text_line([('SUPERVISOR', YELLOW)], 150)
L_SUP2 = text_line([('OF THE MONTH!', WHITE), ('EMOJI:😂', None)], 118)
L_SAL = text_line([('SALARY:', WHITE), ('2 BISCUITS', YELLOW), ('PER DAY', WHITE), ('EMOJI:🐶', None)], 84)


def arrow_img(length=300, shaft=54, head=130):
    pad = 20
    im = Image.new('RGBA', (length + pad * 2, head + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cy = pad + head / 2
    hl = int(head * 0.85)
    pts = [(pad, cy - shaft / 2), (pad + length - hl, cy - shaft / 2), (pad + length - hl, pad),
           (pad + length, cy), (pad + length - hl, pad + head), (pad + length - hl, cy + shaft / 2),
           (pad, cy + shaft / 2)]
    d.polygon(pts, fill=YELLOW, outline=BLACK, width=12)
    d.line(pts + [pts[0]], fill=BLACK, width=12, joint='curve')
    return im

ARROW = arrow_img()


def draw_arrow(canvas, tip, t_local):
    # arrow comes from lower-right, points up-left at the dog, bobbing
    ang = math.radians(-135)  # direction the arrow points (screen coords, y down)
    bob = 22 * math.sin(t_local * 2 * math.pi * 2.2)
    s = pop_scale(t_local, 0.25)
    dx, dy = math.cos(ang), math.sin(ang)
    tip_x, tip_y = tip[0] - dx * (40 + bob), tip[1] - dy * (40 + bob)
    L = ARROW.width - 40
    cx, cy = tip_x - dx * (L / 2) * s, tip_y - dy * (L / 2) * s
    paste_center(canvas, ARROW, cx, cy, s, 1.0, angle=-math.degrees(ang))


def vignette():
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return np.clip(1 - 0.55 * np.clip(r - 0.55, 0, 1) ** 1.5, 0, 1)[..., None].astype(np.float32)

VIG = vignette()


# ------------------------------------------------------------------ frame loop
def frame(t):
    i, z = camera(t)
    shake = (0, 0)
    # impact shakes on the freezes
    for t0 in (0.60, 12.0):
        if 0 <= t - t0 < 0.22:
            k = 1 - (t - t0) / 0.22
            shake = (18 * k * math.sin((t - t0) * 90), 14 * k * math.cos((t - t0) * 70))
    bg, view = render_bg(i, z, shake)
    img = bg.astype(np.float32)

    frozen = 0.60 <= t < 1.80 or t >= 12.0
    if frozen:
        g = img.mean(axis=2, keepdims=True)
        sat = 1.18
        img = np.clip(g + (img - g) * sat, 0, 255) * VIG
        img = img * 1.04
    # white flash into each freeze
    for t0 in (0.60, 12.0):
        if 0 <= t - t0 < 0.18:
            a = 0.85 * (1 - (t - t0) / 0.18)
            img = img * (1 - a) + 255 * a
    canvas = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')

    dog = dog_on_screen(i, view)

    # 2-4 s: arrow + WHO HIRED HIM?
    if 1.80 <= t < 3.95:
        tl = t - 1.80
        draw_arrow(canvas, (dog[0] + 40, dog[1] + 70), tl)
        paste_center(canvas, L_WHO, W / 2, 1300, pop_scale(t - 2.05))

    # 7-10 s: Workshop inspection in progress...
    if 7.0 <= t < 10.0:
        paste_center(canvas, L_INS1, W / 2, 1220, pop_scale(t - 7.0))
        dots = int(((t - 7.0) * 3) % 4)
        paste_center(canvas, L_INS2[dots], W / 2 + 0, 1365, pop_scale(t - 7.15))

    # 12-15 s: Supervisor of the month + salary
    if t >= 12.0:
        paste_center(canvas, L_SUP1, W / 2, 1150, pop_scale(t - 12.12), angle=-3)
        paste_center(canvas, L_SUP2, W / 2, 1310, pop_scale(t - 12.32), angle=-3)
        if t >= 13.15:
            paste_center(canvas, L_SAL, W / 2, 1480, pop_scale(t - 13.15))

    return np.asarray(canvas.convert('RGB'))


if __name__ == '__main__':
    stills = sys.argv[4:]  # optional: times to dump as PNG for review
    if stills:
        for s in stills:
            Image.fromarray(frame(float(s))).save(f'{dst}_{s}.png')
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                          '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for k in range(n):
        p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    print('rendered', n, 'frames')
