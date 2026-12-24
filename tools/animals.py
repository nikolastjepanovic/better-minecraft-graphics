"""Animals from photos. usage: animals.py <photo folder> <client jar> <pack assets folder>"""
import io, os, sys, zipfile
import numpy as np
from PIL import Image, ImageFilter
P, JAR, OUT = sys.argv[1:4]
jar = zipfile.ZipFile(JAR); E = 'assets/minecraft/textures/entity/'
K = 32
PH = {}
def photo(n):
    if n not in PH: PH[n] = Image.open(f'{P}/{n}.jpg').convert('RGB')
    return PH[n]
def cut(n, box, w, h):
    return np.asarray(photo(n).crop(tuple(int(b) for b in box)).resize((int(w), int(h)), Image.LANCZOS), float) / 255
def gauss(a, r, wrap=False):
    if a.ndim == 3: return np.dstack([gauss(a[..., i], r, wrap) for i in range(a.shape[2])])
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(a.astype(float), r, mode='wrap' if wrap else 'reflect', truncate=3)
def small_gauss(a, r):
    """a wide blur, done on a small copy"""
    f = max(1, int(r / 4)); h, w = a.shape[:2]
    def one(c): return np.asarray(Image.fromarray(c.astype('float32')).resize((max(1, w // f), max(1, h // f)), Image.BOX).filter(ImageFilter.GaussianBlur(0)) if False else Image.fromarray(gauss(np.asarray(Image.fromarray(c.astype('float32')).resize((max(1, w // f), max(1, h // f)), Image.BOX), float), r / f).astype('float32')).resize((w, h), Image.BICUBIC), float)
    return np.dstack([one(a[..., i]) for i in range(a.shape[2])]) if a.ndim == 3 else one(a)
def seam(m, size, over):
    left, right = m[:, :over], m[:, size:size + over]; cost = gauss(((left - right) ** 2).sum(2), 1.5); t = cost.copy()
    for y in range(1, len(t)):
        p = np.pad(t[y - 1], 1, constant_values=1e9); t[y] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    x = int(t[-1].argmin()); mask = np.zeros(t.shape)
    for y in range(len(t) - 1, -1, -1):
        mask[y, :x] = 1
        if y: lo = max(0, x - 1); x = lo + int(t[y - 1, lo:x + 2].argmin())
    mask = gauss(mask, 2)[..., None]; out = m[:, :size].copy(); out[:, :over] = right * mask + left * (1 - mask); return out
def tile(n, box, size, over=.18):
    """a patch of a photo that repeats, with its big bright and dark places evened out"""
    o = int(size * over); a = cut(n, box, size + o, size + o)
    a = a / np.maximum(small_gauss(a.mean(2), size / 7), .04)[..., None]
    a = seam(a, size, o); a = seam(a.swapaxes(0, 1), size, o).swapaxes(0, 1)
    return a / a.mean((0, 1))
def fill(t, h, w, r, flip=False):
    """a piece of a tile, from a random place"""
    y, x = r.integers(0, t.shape[0]), r.integers(0, t.shape[1]); s = -1 if flip else 1
    return t[(y + s * np.arange(h)) % t.shape[0]][:, (x + np.arange(w)) % t.shape[1]]
def scale2(a):
    """makes pixel art twice as big and rounds its corners"""
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode='edge'); U, D, L, R, C = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:], a
    eq = lambda x, y: (np.abs(x - y).sum(2, keepdims=True) < .06)
    ok = ~eq(U, D) & ~eq(L, R); o = np.zeros((a.shape[0] * 2, a.shape[1] * 2, a.shape[2]))
    o[::2, ::2] = np.where(ok & eq(L, U), L, C); o[::2, 1::2] = np.where(ok & eq(U, R), R, C); o[1::2, ::2] = np.where(ok & eq(L, D), L, C); o[1::2, 1::2] = np.where(ok & eq(D, R), R, C)
    return o
def vanilla(name):
    return np.asarray(Image.open(io.BytesIO(jar.read(E + name + '.png'))).convert('RGBA'), float) / 255
def big(a, k, soft):
    """vanilla colors at k times the size, with round shapes. a: one face"""
    b = a
    while b.shape[0] < a.shape[0] * k: b = scale2(b)
    return np.clip(gauss(b, soft), 0, 1) if soft else b
def faces(u, v, w, h, d):
    return dict(top=(u + d, v, w, d), bottom=(u + d + w, v, w, d), right=(u, v + d, d, h), front=(u + d, v + d, w, h), left=(u + d + w, v + d, d, h), back=(u + 2 * d + w, v + d, w, h))
class Skin:
    def __init__(s, w, h, k=K): s.k, s.a = k, np.zeros((h * k, w * k, 4))
    def put(s, f, rgb, alpha=1.0):
        x, y, w, h = (int(round(i * s.k)) for i in f); s.a[y:y + h, x:x + w, :3] = np.clip(rgb[:h, :w], 0, 1); s.a[y:y + h, x:x + w, 3] = alpha
    def get(s, f): x, y, w, h = (int(round(i * s.k)) for i in f); return s.a[y:y + h, x:x + w, :3]
    def save(s, name):
        f = f'{OUT}/minecraft/textures/entity/{name}.png'; os.makedirs(os.path.dirname(f), exist_ok=True)
        a = s.a.copy(); empty = a[..., 3] < .01
        Image.fromarray((a * 255 + .5).astype('uint8')).save(f, compress_level=5)
def shade(h, w, dark=.30, at=.10):
    """hides the edges of a box: hair is darker where it turns away"""
    y, x = np.mgrid[0:h, 0:w]; d = np.minimum(np.minimum(x + .5, w - x - .5), np.minimum(y + .5, h - y - .5)) / (min(h, w) * at + 1)
    return (1 - dark * np.exp(-d * 1.4))[..., None]
def blend(base, over, mask): return base * (1 - mask[..., None]) + over * mask[..., None]
def spot(h, w, cy, cx, ry, rx, soft=.35):
    y, x = np.mgrid[0:h, 0:w]; return np.clip((1 - np.hypot((y - cy) / ry, (x - cx) / rx)) / soft, 0, 1)
def tone(a, goal, keep=.5, contrast=1.0):
    m = a.mean((0, 1)); r = (a / m - 1) * contrast + 1; g = r.mean(2, keepdims=True); return np.clip(g * (1 - keep) + r * keep, 0, 9) * np.asarray(goal)

def sheep():
    r = np.random.default_rng(3); wool = tile('sheep', (985, 1470, 1385, 1870), 640); short = tile('sheep', (1505, 1130, 1625, 1250), 420, .2) * .5 + tile('pig2', (1180, 520, 1560, 900), 420) * .5
    # wool, white because the game colors it
    s = Skin(64, 32); white = np.array([.76, .735, .69])
    for box in ((0, 0, 6, 6, 6), (28, 8, 8, 16, 6), (0, 16, 4, 6, 4)):
        for n, f in faces(*box).items():
            h, w = f[3] * K, f[2] * K; a = tone(fill(wool, h, w, r), white, .55, .95); s.put(f, a * shade(h, w, .22, .12))
    s.save('sheep/sheep_wool')
    s = Skin(64, 32); fur = np.array([.90, .85, .79]); H = faces(0, 0, 6, 6, 8)
    for n, f in H.items(): h, w = f[3] * K, f[2] * K; s.put(f, tone(fill(short, h, w, r), fur, .5, .8) * shade(h, w, .12))
    # The face looks a little to the side, so its better half is mirrored
    h = w = 6 * K; im = np.asarray(photo('sheep').crop((380, 1440, 640, 1790)), float) / 255; y, x = np.mgrid[0:h, 0:w]; t = y / h
    axis = 548 + 27 * t; half = np.abs((x + .5) / w - .5) * 2; sx = axis - half * (150 - 6 * t) - 380; sy = 1466 + 302 * t - 1440
    x0, y0 = np.clip(sx.astype(int), 0, 258), np.clip(sy.astype(int), 0, 348); fx, fy = (sx - x0)[..., None], (sy - y0)[..., None]
    face = im[y0, x0] * (1 - fx) * (1 - fy) + im[y0, x0 + 1] * fx * (1 - fy) + im[y0 + 1, x0] * (1 - fx) * fy + im[y0 + 1, x0 + 1] * fx * fy
    grain = fill(short, h, w, r).mean(2, keepdims=True); face = np.clip(face * (.75 + .25 * grain), 0, 1); s.put(H['front'], face)
    for n, side in (('right', 1), ('left', -1)):
        f = H[n]; h, w = f[3] * K, f[2] * K; a = s.get(f).copy(); near = np.linspace(0, 1, w)[None] if side == 1 else np.linspace(1, 0, w)[None]
        edge = face[:, :6].mean(1) if side == 1 else face[:, -6:].mean(1); s.put(f, blend(a, a / a.mean((0, 1)) * gauss(edge[:, None].repeat(3, 1), 6)[:, 1:2], np.clip((near - .75) * 4, 0, 1).repeat(h, 0)))
    for n, f in faces(28, 8, 8, 16, 6).items(): h, w = f[3] * K, f[2] * K; s.put(f, tone(fill(wool, h, w, r), (.84, .70, .62), .5, .55) * (fill(short, h, w, r) * .4 + .6) * shade(h, w, .15))
    for n, f in faces(0, 16, 4, 12, 4).items():
        h, w = f[3] * K, f[2] * K; a = tone(fill(short, h, w, r), fur * .93, .5, .9) * shade(h, w, .2, .2)
        if n == 'bottom': a = a * .3
        elif n != 'top':
            y = np.arange(h)[:, None] / K; hoof = np.clip((y - 10.9 + .12 * np.sin(np.arange(w) / w * 6.3)[None]) * 6, 0, 1); split = np.exp(-((np.arange(w) - w / 2) / 3.0) ** 2)[None] if n == 'front' else 0
            a = blend(a * np.clip(1.05 - .25 * (y / 12) ** 2, 0, 1)[..., None], np.array([.17, .14, .12]) * (.7 + .5 * fill(short, h, w, r).mean(2, keepdims=True)) * (1 - .6 * split * np.ones((h, w)))[..., None], hoof * np.ones((h, w)))
        s.put(f, a)
    s.save('sheep/sheep')
    v = vanilla('sheep/sheep_wool_undercoat'); s = Skin(64, 32); al = big(v[..., 3:], K, 4)[..., 0]; t = fill(wool, 32 * K, 64 * K, r)
    s.a[..., :3] = np.clip(tone(t, white, .4, .8), 0, 1); s.a[..., 3] = (al > .5) * 1.0; s.save('sheep/sheep_wool_undercoat')

def pig(name, goal, spots):
    r = np.random.default_rng(8); bristle = tile('pig', (2130, 640, 2510, 1020), 512); white = tile('pig2', (1180, 480, 1580, 880), 512); t = bristle * .6 + white * .4
    s = Skin(64, 64); goal = np.array(goal); patches = tile('cowhide', (640, 540, 960, 860), 512, .15).mean(2) if spots else None
    def hair(h, w, f=1.0):
        a = tone(fill(t, h, w, r), goal * f, .45, 1.05)
        if spots: m = np.clip(1.6 - gauss(fill(patches[..., None], h, w, r)[..., 0], 9) * 1.5, 0, .9); a = blend(a, a * np.array(spots), m)
        return a
    for box in ((28, 8, 10, 16, 8), (0, 0, 8, 8, 8)):
        for n, f in faces(*box).items():
            h, w = f[3] * K, f[2] * K; y, x = np.mgrid[0:h, 0:w] / K; a = hair(h, w)
            if box[0] == 28:
                back = {'back': 0 * x, 'front': 0 * x + 1, 'right': x / 8, 'left': 1 - x / 8}.get(n, .4 + 0 * x); a = a * (1.06 - .22 * back ** 2)[..., None] * np.stack([1 + 0 * back, 1 - .06 * back, 1 - .04 * back], 2)
            s.put(f, a * shade(h, w, .20, .10))
    H = faces(0, 0, 8, 8, 8); h = w = 8 * K; face = cut('pig2', (690, 520, 2310, 2140), w, h); low = small_gauss(face, 26); face = face / np.maximum(low, .06) * (low.mean(2, keepdims=True) * .35 + .42) * goal / goal.mean() * .98
    # under the snout there is hair, not a second snout
    y, x = np.mgrid[0:h, 0:w] / K; a = s.get(H['front']).copy(); rim = spot(h, w, 2.4 * K, 4 * K, 3.6 * K, 4.4 * K, .45); face = blend(a, np.clip(face, 0, 1), rim)
    e = cut('pig', (1475, 640, 1640, 770), 2.1 * K, 1.65 * K); e = e / e.mean((0, 1)) * goal * .92 * .5 + e * .5; eh, ew = e.shape[:2]; m = spot(eh, ew, eh * .52, ew * .5, eh * .50, ew * .50, .5)
    for cx, flip in ((1.55, 1), (6.45, 0)):
        q, mm = (e[:, ::-1], m[:, ::-1]) if flip else (e, m); y0, x0 = int(3.15 * K - eh / 2), int(cx * K - ew / 2); x1 = max(x0, 0); face[y0:y0 + eh, x1:x0 + ew] = blend(face[y0:y0 + eh, x1:x0 + ew], q[:, x1 - x0:], mm[:, x1 - x0:])
    s.put(H['front'], face * shade(h, w, .10, .05))
    N = faces(16, 16, 4, 3, 1); sn = cut('pig2', (960, 1240, 2090, 2180), 4 * K, 3 * K); low = small_gauss(sn, 30); sn = sn / np.maximum(low.mean(2, keepdims=True), .05) * (.45 * low.mean(2, keepdims=True) + .27) * np.array([1.12, .84, .82]); s.put(N['front'], np.clip(sn, 0, 1) * shade(3 * K, 4 * K, .2, .1))
    for n in ('top', 'bottom', 'left', 'right', 'back'): f = N[n]; h, w = f[3] * K, f[2] * K; s.put(f, tone(fill(t, h, w, r), np.array([.74, .50, .45]), .4, .7) * shade(h, w, .15))
    for n, f in faces(0, 16, 4, 6, 4).items():
        h, w = f[3] * K, f[2] * K; a = hair(h, w, .97) * shade(h, w, .2, .2); y = np.arange(h)[:, None] / K * np.ones((1, w))
        if n == 'bottom': a = a * .35
        elif n != 'top':
            c = np.exp(-((np.arange(w) - w / 2) / 3.5) ** 2)[None] if n == 'front' else 0; a = blend(a, np.array([.30, .22, .19]) * (.75 + .4 * fill(t, h, w, r).mean(2, keepdims=True)) * (1 - .6 * c * np.ones((h, w)))[..., None], np.clip((y - 4.95) * 6, 0, 1))
        s.put(f, a)
    s.save('pig/' + name)

def wolf():
    r = np.random.default_rng(4); back = tile('wolf', (420, 2010, 1180, 2770), 512, .2); pale = tile('wolf', (1560, 3000, 2060, 3500), 512, .2); head = tile('wolf', (1780, 1330, 2230, 1700), 420, .2)
    s = Skin(64, 32); grey = np.array([.47, .44, .41]); cream = np.array([.72, .66, .56])
    def hair(h, w, m, c=1.1): return blend(tone(fill(back, h, w, r), grey, .6, c), tone(fill(pale, h, w, r), cream, .7, c), np.clip(m, 0, 1))
    for box, D in (((18, 14, 6, 9, 6), 6), ((21, 0, 8, 6, 7), 7), ((0, 18, 2, 8, 2), 0), ((9, 18, 2, 8, 2), 0), ((0, 0, 6, 6, 4), -1)):
        for n, f in faces(*box).items():
            h, w = f[3] * K, f[2] * K; y, x = np.mgrid[0:h, 0:w] / K
            if D > 0: m = {'back': 0 * x, 'front': 1 + 0 * x, 'right': (x / D - .45) * 2, 'left': (.55 - x / D) * 2}.get(n, .3 + 0 * x)
            elif D == 0: m = np.clip(y / 5 - .1, 0, 1) if box[0] == 0 else .25 + 0 * x
            else: m = np.clip(y / 6 - .45, 0, 1) * 1.5 if n in ('left', 'right') else 0 * x
            a = hair(h, w, m) * shade(h, w, .18, .12)
            if box[0] == 9 and n not in ('top', 'bottom'): a = a * (1 - .75 * np.clip((y - 6) / 1.5, 0, 1))[..., None]
            s.put(f, a)
    s.put((4, 4, 6, 6), cut('wolf', (1375, 1270, 2655, 2550), 6 * K, 6 * K))
    s.put((4, 14, 3, 3), cut('wolf', (1700, 2330, 2240, 2870), 3 * K, 3 * K)); top = cut('wolf', (1760, 1830, 2230, 2456), 3 * K, 4 * K); s.put((4, 10, 3, 4), top)
    f = faces(0, 10, 3, 3, 4); side = cut('wolf', (2130, 2280, 2660, 2690), 4 * K, 3 * K); s.put(f['left'], side); s.put(f['right'], side[:, ::-1]); s.put(f['bottom'], tone(fill(pale, 4 * K, 3 * K, r), cream, .7)); s.put(f['back'], tone(fill(pale, 3 * K, 3 * K, r), cream, .7))
    f = faces(16, 14, 2, 2, 1); s.put(f['front'], cut('wolf', (1310, 720, 1790, 1200), 2 * K, 2 * K))
    for n in ('back', 'top', 'left', 'right', 'bottom'): h, w = f[n][3] * K, f[n][2] * K; s.put(f[n], tone(fill(head, h, w, r), grey * .85, .6))
    s.save('wolf/wolf')

if __name__ == '__main__':
    sheep(); pig('pig_temperate', (.87, .64, .55), None); pig('pig_warm', (.72, .45, .30), None); pig('pig_cold', (.80, .66, .55), (.30, .27, .26)); wolf()
