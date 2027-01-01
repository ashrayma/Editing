# Upscale a photo with Real-ESRGAN and restore the face with GFPGAN (eyes aligned to the FFHQ template).
# usage: enhance.py in out scale [crop x,y,w,h]
import sys, os, cv2, numpy as np, onnxruntime as ort
src, dst, scale = sys.argv[1], sys.argv[2], int(sys.argv[3])
img = cv2.imread(src)
if len(sys.argv) > 4:
    x, y, w, h = map(int, sys.argv[4].split(',')); img = img[y:y+h, x:x+w]
rs = ort.InferenceSession('/root/models/resr_x2.onnx')
def x2(im):
    t = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2, 0, 1)[None]/255.
    o = rs.run(None, {'input': t})[0][0].transpose(1, 2, 0)
    return cv2.cvtColor(np.clip(o*255, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
up = img
for _ in range({1: 0, 2: 1, 4: 2}[scale]): up = x2(up)
# face + eyes on the upscaled image
g = cv2.cvtColor(up, cv2.COLOR_BGR2GRAY)
fc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
ec = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
faces = [] if os.environ.get('EYES') else sorted(fc.detectMultiScale(g, 1.1, 5, minSize=(120, 120)), key=lambda f: -f[2]*f[3])
if os.environ.get('EYES'):
    e = [float(v)*{1: 1, 2: 2, 4: 4}[scale] for v in os.environ['EYES'].split(',')]
    pts = [(e[0], e[1]), (e[2], e[3])]; faces = [None]
elif not len(faces): print('no face'); cv2.imwrite(dst, up); sys.exit()
if not os.environ.get('EYES'):
  fx, fy, fw, fh = faces[0]
  roi = g[fy:fy+fh//2+fh//8, fx:fx+fw]
  eyes = sorted(ec.detectMultiScale(roi, 1.05, 4, minSize=(fw//10, fw//10)), key=lambda e: -e[2]*e[3])[:2]
  if len(eyes) == 2:
    pts = sorted([(fx+ex+ew/2, fy+ey+eh/2) for ex, ey, ew, eh in eyes])
  else:  # fall back to face box proportions
    pts = [(fx+fw*0.32, fy+fh*0.40), (fx+fw*0.68, fy+fh*0.40)]
print('face', faces[0], 'eyes', pts)
L, R = np.array(pts[0]), np.array(pts[1])
tL, tR = np.array([192.98, 239.95]), np.array([318.9, 240.19])
# similarity transform mapping eyes to template
v, tv = R-L, tR-tL
s = np.linalg.norm(tv)/np.linalg.norm(v); a = np.arctan2(tv[1], tv[0]) - np.arctan2(v[1], v[0])
M = np.array([[s*np.cos(a), -s*np.sin(a), 0], [s*np.sin(a), s*np.cos(a), 0]])
M[:, 2] = tL - M[:, :2] @ L
crop = cv2.warpAffine(up, M, (512, 512), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
x = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB).astype(np.float32)/255.
x = ((x-0.5)/0.5).transpose(2, 0, 1)[None]
sess = ort.InferenceSession('/root/models/gfpgan_1.4.onnx')
y = sess.run(None, {'input': x})[0][0].transpose(1, 2, 0)
y = np.clip((y*0.5+0.5)*255, 0, 255).astype(np.uint8)
y = cv2.cvtColor(y, cv2.COLOR_RGB2BGR)
cv2.imwrite(dst.replace('.png', '_face.png'), y)
# blend back with a soft mask
Mi = cv2.invertAffineTransform(M)
H, W = up.shape[:2]
back = cv2.warpAffine(y, Mi, (W, H), flags=cv2.INTER_CUBIC)
mask = np.zeros((512, 512), np.float32); cv2.ellipse(mask, (256, 270), (190, 215), 0, 0, 360, 1, -1)
mask = cv2.GaussianBlur(mask, (0, 0), 22)
valid = cv2.warpAffine(np.ones(up.shape[:2], np.float32), M, (512, 512), borderValue=0)
valid = cv2.erode(valid, np.ones((9, 9), np.uint8))
mask = mask*cv2.GaussianBlur(valid, (0, 0), 6)
mb = cv2.warpAffine(mask, Mi, (W, H))[..., None]
blend = float(sys.argv[5]) if len(sys.argv) > 5 else 0.85  # keep some original texture
out = (up*(1-mb*blend) + back*(mb*blend)).astype(np.uint8)
cv2.imwrite(dst, out); print('wrote', dst, out.shape)
