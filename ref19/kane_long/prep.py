"""assets/in/* -> assets/ph/<name>.(jpg|png): small photos up to 2x (EDSR x4 then down to 2x), capped at 1800 px."""
import glob, os, cv2
from PIL import Image
sr = cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel("/home/user/Editing/rohit_doc/models/EDSR_x4.pb"); sr.setModel("edsr", 4)
os.makedirs("assets/ph", exist_ok=True)
for f in sorted(glob.glob("assets/in/*")):
    n, ext = os.path.splitext(os.path.basename(f))
    if ext == ".mp4": continue
    png = ext == ".png"
    dst = f"assets/ph/{n}{'.png' if png else '.jpg'}"
    if os.path.exists(dst): continue
    if png:
        im = Image.open(f); w, h = im.size; s = min(1.0, 1400 / max(w, h)); im.resize((int(w*s), int(h*s)), Image.LANCZOS).save(dst); continue
    im = cv2.imread(f) if ext != ".webp" else cv2.cvtColor(__import__("numpy").array(Image.open(f).convert("RGB")), cv2.COLOR_RGB2BGR)
    h, w = im.shape[:2]
    if max(h, w) < 900:
        up = sr.upsample(im)
        im = cv2.resize(up, (w * 2, h * 2), interpolation=cv2.INTER_AREA)
    elif max(h, w) > 1800:
        s = 1800 / max(h, w); im = cv2.resize(im, (int(w*s), int(h*s)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(dst, im, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(n, im.shape[1], im.shape[0], flush=True)
