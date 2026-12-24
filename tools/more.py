"""Cow, chicken and all other creatures. usage: more.py <photo folder> <client jar> <pack assets folder> [part of n]"""
import re, sys
from animals import *
from animals import tile, tone, fill, big, faces, Skin, shade, blend, spot, vanilla, K, E, jar

def eye(h, w, iris=(.10, .06, .04)):
    y, x = np.mgrid[0:h, 0:w]; d = np.hypot((y - h / 2) / (h * .40), (x - w / 2) / (w * .46)); m = np.clip((1.12 - d) / .14, 0, 1)
    c = np.array(iris) * (.5 + .9 * np.clip(d, 0, 1))[..., None]; pupil = np.clip((.5 - np.hypot((y - h / 2) / (h * .40), (x - w / 2) / (w * .60))) / .1, 0, 1); c = c * (1 - .85 * pupil[..., None])
    c = c + (spot(h, w, h * .34, w * .40, h * .13, w * .10, .5) * .9)[..., None] + (spot(h, w, h * .62, w * .62, h * .12, w * .12, .9) * .12)[..., None]
    lid = np.clip((d - .86) / .12, 0, 1); return c * (1 - lid[..., None] * .8), m

def cow(name, coat, patch, baby=False):
    r = np.random.default_rng(5); hair = tile('pig', (2130, 640, 2510, 1020), 512) * .5 + tile('pig2', (1180, 480, 1580, 880), 512) * .5
    v = vanilla('cow/' + name); s = Skin(64, 64); wob = [tile('cowhide', (640, 540, 960, 860), 512, .15).mean(2)]
    def one(f, kind='coat'):
        x, y, w0, h0 = f; h, w = h0 * K, w0 * K; b = big(v[y:y + h0, x:x + w0], K, 5); lum = b[..., :3].mean(2)
        ragged = gauss(fill(wob[0][..., None], h, w, r)[..., 0], 4); white = np.clip((lum + (ragged - 1) * .10 - .33) / .10, 0, 1); pink = np.clip((b[..., 0] - b[..., 1] - .18) / .1, 0, 1)
        a = blend(tone(fill(hair, h, w, r), coat, .3, 1.3), tone(fill(hair, h, w, r), patch, .3, 1.0), white); a = blend(a, tone(fill(hair, h, w, r), (.80, .55, .50), .4, .4), pink); return a * shade(h, w, .22, .10)
    B = [(18, 4, 12, 18, 10), (0, 0, 8, 8, 6), (0, 16, 4, 12, 4)]
    for box in B:
        for n, f in faces(*box).items():
            a = one(f)
            if box[1] == 16 and n not in ('top', 'bottom'):
                h, w = a.shape[:2]; y = np.arange(h)[:, None] / K * np.ones((1, w)); c = np.exp(-((np.arange(w) - w / 2) / 3.5) ** 2)[None] if n == 'front' else 0
                a = blend(a, np.array([.14, .11, .09]) * (1 - .7 * c * np.ones((h, w)))[..., None], np.clip((y - 10.6) * 6, 0, 1))
            s.put(f, a)
    f = faces(0, 0, 8, 8, 6)['front']; a = s.get(f).copy(); q, m = eye(int(1.7 * K), int(1.7 * K))
    for cx in (1.15, 6.85): y0, x0 = int(3.5 * K - q.shape[0] / 2), int(cx * K - q.shape[1] / 2); a[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = blend(a[y0:y0 + q.shape[0], x0:x0 + q.shape[1]], q, m)
    s.put(f, a)
    N = faces(1, 33, 6, 3, 1); wet = tile('pig2', (1500, 1500, 1800, 1800), 300, .15)
    for n, f in N.items():
        h, w = f[3] * K, f[2] * K; a = tone(fill(wet, h, w, r), (.62, .47, .43), .4, .55) * shade(h, w, .3, .15)
        if n == 'front':
            for cx in (1.35, 4.65): a = blend(a, a * .10, spot(h, w, 1.05 * K, cx * K, .48 * K, .62 * K, .5))
            y, x = np.mgrid[0:h, 0:w] / K; a = a * (1 - .55 * np.exp(-((y - 2.25 - .10 * np.cos((x - 3) * 1.1)) / .07) ** 2))[..., None]
        s.put(f, a)
    for box, c in (((52, 0, 4, 6, 1), (.80, .55, .50)), ((22, 0, 1, 3, 1), (.62, .56, .46))):
        for n, f in faces(*box).items(): h, w = f[3] * K, f[2] * K; s.put(f, tone(fill(hair, h, w, r), c, .3, .35) * shade(h, w, .3, .2))
    s.save('cow/' + name)

def feathers(h, w, size, r, long=1.5):
    """rows of feathers that lie over each other. gives light and shade"""
    out = np.ones((h, w)); y, x = np.mgrid[0:h, 0:w].astype(float); top = np.full((h, w), -1e9)
    rows = int(h / (size * .62)) + 3
    for j in range(-2, rows):
        for i in range(-1, int(w / size) + 2):
            cx = (i + .5 * (j % 2)) * size + r.normal(0, size * .06); cy = j * size * .62 + r.normal(0, size * .05); a = r.normal(0, .10)
            y0, y1, x0, x1 = max(0, int(cy - size * .4)), min(h, int(cy + size * long + 3)), max(0, int(cx - size)), min(w, int(cx + size))
            if y0 >= y1 or x0 >= x1: continue
            X = (x[y0:y1, x0:x1] - cx) * np.cos(a) - (y[y0:y1, x0:x1] - cy) * np.sin(a); Y = (y[y0:y1, x0:x1] - cy) * np.cos(a) + (x[y0:y1, x0:x1] - cx) * np.sin(a)
            t = Y / (size * long); half = size * .62 * np.sqrt(np.clip(1 - np.clip((t - .45) / .55, 0, 1) ** 2, 0, 1)); d = np.abs(X) / np.maximum(half, 1e-3); inside = np.clip((1 - d) * half, 0, 1) * (t > -.3) * (t < 1)
            barbs = .5 + .5 * np.sin((Y - np.abs(X) * 1.3) * 2.2 + r.uniform(0, 6)); v = .80 + .26 * np.clip(t, 0, 1) - .10 * barbs - .12 * np.exp(-(X / 1.1) ** 2) + r.normal(0, .025); v = v * (1 - .28 * np.clip((d - .75) / .25, 0, 1))
            p = out[y0:y1, x0:x1]; sh = np.clip((1.25 - d) * half / 5, 0, 1) * (t > -.3) * (t < 1.08) * .22; p[:] = p * (1 - sh * (1 - inside)) * (1 - inside) + v * inside
    return out

def chicken(name, base, tips, leg=(.80, .56, .20)):
    r = np.random.default_rng(9); s = Skin(64, 32); wet = tile('pig2', (1500, 1500, 1800, 1800), 300, .15)
    for box, size, long in (((0, 9, 6, 8, 6), 1.15, 1.7), ((24, 13, 1, 4, 6), .95, 2.4), ((0, 0, 4, 6, 3), .55, 1.5)):
        for n, f in faces(*box).items():
            h, w = f[3] * K, f[2] * K; q = feathers(h, w, size * K, r, long)[..., None]; low = gauss(r.random((h // 16 + 2, w // 16 + 2)), 1.0); low = np.asarray(Image.fromarray(low.astype('float32')).resize((w, h), Image.BICUBIC))[..., None]
            t = np.clip((low - .5) * 5 + .4, 0, 1); s.put(f, q * (np.array(base) * (1 - t) + np.array(tips) * t) * shade(h, w, .16, .08))
    H = faces(0, 0, 4, 6, 3)
    for n in ('left', 'right'):
        a = s.get(H[n]).copy(); q, m = eye(int(.95 * K), int(.95 * K), (.55, .26, .06)); y0 = int(1.9 * K); x0 = int((1.45 if n == 'right' else .60) * K); a = blend(a, tone(fill(wet, a.shape[0], a.shape[1], r), (.70, .13, .10), .3, .5), spot(a.shape[0], a.shape[1], 2.4 * K, x0 + .47 * K, 1.1 * K, .95 * K, .3)); a[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = blend(a[y0:y0 + q.shape[0], x0:x0 + q.shape[1]], q, m); s.put(H[n], a)
    a = s.get(H['top']).copy(); h, w = a.shape[:2]; s.put(H['top'], blend(a, tone(fill(wet, h, w, r), (.72, .10, .08), .3, .7), spot(h, w, h / 2, w / 2, h * .7, w * .24, .3)))
    a = s.get(H['front']).copy(); h, w = a.shape[:2]; s.put(H['front'], blend(a, tone(fill(wet, h, w, r), (.72, .10, .08), .3, .7), spot(h, w, 0, w / 2, 1.6 * K, .8 * K, .3)))
    for n, f in faces(14, 0, 4, 2, 2).items():
        h, w = f[3] * K, f[2] * K; a = tone(fill(wet, h, w, r), (.78, .58, .26), .2, .3) * shade(h, w, .3, .2)
        if n in ('front', 'left', 'right'): a = a * (1 - .7 * np.exp(-((np.arange(h) / K - 1.15) / .07) ** 2))[:, None, None]
        s.put(f, a)
    for n, f in faces(14, 4, 2, 2, 2).items(): h, w = f[3] * K, f[2] * K; s.put(f, tone(fill(wet, h, w, r), (.70, .08, .07), .3, .8) * shade(h, w, .3, .2))
    x, y, w0, h0 = 26, 0, 12, 8; h, w = h0 * K, w0 * K; a = tone(fill(wet, h, w, r), leg, .2, .8) * (.86 + .14 * np.cos(np.arange(h) / K * 6.283 * 2.2))[:, None, None]; al = big(vanilla('chicken/' + name)[y:y + h0, x:x + w0], K, 0)[..., 3]; s.put((x, y, w0, h0), a); s.a[y * K:(y + h0) * K, x * K:(x + w0) * K, 3] = al > .5
    s.save('chicken/' + name)

FUR = r'^(cat|fox|horse|rabbit|llama|goat|bear|panda|wolf|camel|sheep|cow|armadillo|ocelot|hoglin|zoglin|sniffer|frog|dolphin|bat|equipment/(wolf|llama|horse|pig|camel|happy)|ravager|parrot|bee|spider|chicken|pig)/?'
SKIP = r'(player/|/lightmap|trims/|enchanted_glint|shulker/spark|portal|beacon|end_crystal|guardian_beam|experience|fishing|lead|_overlay|decorated_pot|banner|shield|bell|conduit|sign|chest|bed/|boat|elytra)'
def generic(i, n):
    M = [('fur', tile('pig2', (1180, 480, 1580, 880), 384), .85), ('skin', tile('pig2', (1500, 1500, 1800, 1800), 384, .15), .32), ('cloth', tile('sheep', (1505, 1130, 1625, 1250), 384, .2), .55)]
    names = sorted(x[len(E):-4] for x in jar.namelist() if x.startswith(E) and x.endswith('.png')); done = 0
    for name in names[i::n]:
        if re.search(SKIP, name) or (name + '.png.mcmeta') in jar.namelist() or os.path.exists(f'{OUT}/minecraft/textures/entity/{name}.png'): continue
        a = np.asarray(Image.open(io.BytesIO(jar.read(E + name + '.png'))).convert('RGBA'), float) / 255; h0, w0 = a.shape[:2]
        if max(h0, w0) > 256 or min(h0, w0) < 16: continue
        k = 8 if max(h0, w0) <= 128 else 4; kind = 0 if re.search(FUR, name) else 2 if re.search(r'(profession|type/|illager|wandering|witch|humanoid)', name) else 1; al = a[..., 3]
        # Colors spread into empty places first, so that no dark lines appear at the borders
        c, m = a[..., :3] * (al > 0)[..., None], (al > 0) * 1.0
        for _ in range(3): p = np.pad(m, 1); q = np.pad(c, ((1, 1), (1, 1), (0, 0))); sm = sum(np.roll(p, s, (0, 1)) for s in ((0, 1), (0, -1), (1, 0), (-1, 0)))[1:-1, 1:-1]; sc = sum(np.roll(q, s, (0, 1)) for s in ((0, 1), (0, -1), (1, 0), (-1, 0)))[1:-1, 1:-1]; c = np.where((m > 0)[..., None], c, sc / np.maximum(sm, 1)[..., None]); m = np.maximum(m, sm > 0)
        r = np.random.default_rng(len(name)); b = c
        while b.shape[0] < h0 * k: b = scale2(b)
        b = gauss(b, 1.3); t = fill(M[kind][1], h0 * k, w0 * k, r).mean(2, keepdims=True); lum = b.mean(2, keepdims=True); glow = np.clip((lum - .85) * 6, 0, 1) if kind != 2 else 0
        b = np.clip(b * (1 + (t - 1) * M[kind][2] * (1 - .6 * glow)), 0, 1); aa = np.repeat(np.repeat(al, k, 0), k, 1)
        f = f'{OUT}/minecraft/textures/entity/{name}.png'; os.makedirs(os.path.dirname(f), exist_ok=True); Image.fromarray((np.dstack([b, aa]) * 255 + .5).astype('uint8')).save(f, compress_level=4); done += 1
    print(i, done)
if __name__ == '__main__':
    if len(sys.argv) > 5: generic(int(sys.argv[4]), int(sys.argv[5]))
    else:
        cow('cow_temperate', (.27, .155, .095), (.82, .77, .69)); cow('cow_warm', (.42, .19, .08), (.80, .70, .55)); cow('cow_cold', (.20, .15, .125), (.62, .56, .50))
        chicken('chicken_temperate', (.93, .91, .87), (.80, .75, .68)); chicken('chicken_warm', (.62, .30, .10), (.30, .14, .06)); chicken('chicken_cold', (.40, .40, .42), (.22, .22, .25))
