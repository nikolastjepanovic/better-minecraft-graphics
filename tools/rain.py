"""The rain picture: red and green say where the glass of a drop looks, blue stays empty."""
import sys, numpy as np
from PIL import Image
W, H, Q = 256, 1024, 2
r = np.random.default_rng(5); a = np.zeros((H*Q, W*Q)); nx = a.copy(); ny = a.copy()
def drop(x, y, w, l):
    # round below, thin above: the shape a falling drop has in a picture with a short exposure
    x0, x1, y0, y1 = int(x-w-2), int(x+w+3), int(y-l), int(y+w+3)
    Y, X = np.mgrid[y0:y1, x0:x1]; t = np.clip((y - Y) / l, 0, 1); half = np.where(Y > y, np.sqrt(np.clip(w*w - (Y-y)**2, 0, None)), w * (1 - t) ** .6) + 1e-3
    d = (X - x) / half; m = np.clip((1 - np.abs(d)) * half, 0, 1) * np.clip(1.15 - t, 0, 1)
    yy, xx = Y % (H*Q), X % (W*Q); o = m > a[yy, xx]
    a[yy[o], xx[o]] = m[o]; nx[yy[o], xx[o]] = np.clip(d, -1, 1)[o]; ny[yy[o], xx[o]] = np.where(Y > y, -(Y - y) / w, .55 * (1 - t))[o]
for n, w, l in ((46, (1.0, 1.7), (70, 190)), (20, (1.8, 2.9), (60, 150)), (6, (3.2, 4.6), (34, 70))):
    for _ in range(n): drop(r.uniform(0, W*Q), r.uniform(0, H*Q), r.uniform(*w)*Q/1.6, r.uniform(*l)*Q/1.6)
o = np.dstack([(nx*.5+.5)*a, (ny*.5+.5)*a, a*0, a]).reshape(H, Q, W, Q, 4).mean((1, 3)); al = np.maximum(o[..., 3:], 1e-4)
o[..., :3] = np.where(o[..., 3:] > .004, o[..., :3] / al, 0)
Image.fromarray((np.clip(o, 0, 1)*255+.5).astype('uint8')).save(sys.argv[1])
