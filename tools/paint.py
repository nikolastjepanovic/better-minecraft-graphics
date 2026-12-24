"""Paints every creature on its real shape. Colors and markings come from the game, all detail from photos of fur, skin, cloth, bone ...
usage: paint.py <scratch> <jar> <out assets> <regex or part/n>"""
import io, json, os, re, sys, zipfile, zlib
import numpy as np
from PIL import Image
S, JAR, OUT = sys.argv[1:4]
sys.path.insert(0, S + '/anim'); old = sys.argv; sys.argv = ['x', S + '/tex/new/photo', JAR, OUT]
import animals as A, shapes
sys.argv = old
jar = zipfile.ZipFile(JAR); L = shapes.load(S + '/live/models.txt'); M = json.load(open(S + '/anim/match.json')); E = shapes.E
for n, q in {'armor': 'player#helmet player#chestplate player#boots', 'armor_legs': 'player#leggings', 'armor_baby': 'zombie_baby#helmet zombie_baby#chestplate zombie_baby#leggings zombie_baby#boots'}.items(): L[n] = [c for l in q.split() for c in L[l]]
up = lambda a, h, w, f=Image.BICUBIC: np.asarray(Image.fromarray(a.astype('float32')).resize((w, h), f), float)

# ---- photos of materials, made even so that they repeat. The second number: pixels of the photo for one unit of the creature
TILES = {}
def cache(name, make):
    if name not in TILES:
        f = f'{S}/anim/tiles/{name}.npy'
        if not os.path.exists(f): os.makedirs(os.path.dirname(f), exist_ok=True); np.save(f + f'.{os.getpid()}.npy', make().astype('float32')); os.replace(f + f'.{os.getpid()}.npy', f)
        TILES[name] = np.load(f)
    return TILES[name]
def material(zipname, size=768):
    d = f'{S}/tex/zips/{zipname}'; n = [x for x in os.listdir(d) if 'Color' in x or 'color' in x][0]; a = np.asarray(Image.open(f'{d}/{n}').convert('RGB').resize((size, size), Image.LANCZOS), float) / 255
    a = a / np.maximum(A.small_gauss(np.tile(a.mean(2), (3, 3)), size / 6)[size:2 * size, size:2 * size], .05)[..., None]; return a / a.mean((0, 1))
def scales():
    n = 512; y, x = np.mgrid[0:n, 0:n] / 32.0; best = np.full((n, n), -1.0); r = np.random.default_rng(5); tone = r.uniform(.8, 1.15, (32, 16))
    for row in range(-1, 34):
        cy = row * .5; cx = np.floor(x + .5 * (row % 2)) + .5 - .5 * (row % 2); d = np.hypot(x - cx, (y - cy - .15) * .95); inside = (d < .60) & (y > cy - .1)
        v = (tone[row % 32, np.floor(cx).astype(int) % 16]) * (1.12 - .75 * (d / .60) ** 5 - .25 * np.clip(.35 - (y - cy), 0, 1)); best = np.where(inside & (best < 0), v, best)
    a = np.where(best < 0, .5, best); return np.dstack([a / a.mean()] * 3)
def feathers():
    n = 512; y, x = np.mgrid[0:n, 0:n] / 64.0; out = np.full((n, n), -1.0); r = np.random.default_rng(8); t = r.uniform(.86, 1.12, (32, 16))
    for row in range(20, -3, -1):
        cy = row * .5; off = .5 * (row % 2); cx = np.floor(x + off) + .5 - off; dx = x - cx; dy = y - cy; edge = .95 - 1.5 * dx * dx - dy; inside = (dy > -.2) & (edge > 0) & (np.abs(dx) < .56)
        rib = np.exp(-(dx / .02) ** 2) * .14; barb = .07 * np.sin((dy * 1.1 + np.abs(dx) * 1.6) * 95); v = t[row % 32, np.floor(cx).astype(int) % 16] * (.84 + .30 * np.clip(edge * 2.4, 0, 1)) + rib + barb; out = np.where(inside, v, out)
    a = np.where(out < 0, .8, out); return np.dstack([a / a.mean()] * 3)
def jelly():
    n = 512; r = np.random.default_rng(2); a = np.ones((n, n)); y, x = np.mgrid[0:n, 0:n]
    for _ in range(150):
        cy, cx, q = r.integers(0, n), r.integers(0, n), r.uniform(2, 13); dy = (y - cy + n // 2) % n - n // 2; dx = (x - cx + n // 2) % n - n // 2; d = np.hypot(dy, dx) / q
        a += np.where(d < 1, .10 * d ** 4 - .05, 0) + .35 * np.exp(-((dy + q * .4) ** 2 + (dx + q * .4) ** 2) / (q * .22) ** 2) * (d < 1)
    return np.dstack([a / a.mean()] * 3)
T = {  # name: (tile, photo pixels per unit, strength, how far hair bends the borders of colors)
    'short': (lambda: A.tile('pig2', (1180, 480, 1580, 880), 512), 13, .95, .35), 'hide': (lambda: A.tile('cowhide', (300, 300, 1100, 1100), 640), 16, .8, .3),
    'long': (lambda: A.tile('wolf', WOLF, 512, .2), 11, .8, .5), 'wool': (lambda: A.tile('sheep', (985, 1470, 1385, 1870), 512), 12, .8, .3),
    'fox': (lambda: A.tile('fox2', FOX, 640), 20, .5, .35), 'white': (lambda: A.tile('polar0', POLAR, 512), 12, 1.0, .4), 'goat': (lambda: A.tile('goat4', GOAT, 640), 12, 1.0, .5), 'rabbit': (lambda: A.tile('fox2', RABBIT, 512), 12, .95, .4),
    'cat': (lambda: A.tile('fox2', RABBIT, 512), 14, .7, .4), 'horse': (lambda: A.tile('horse0', HORSE, 640), 14, 1.0, .2), 'skin': (lambda: A.tile('pig2', (1500, 1500, 1800, 1800), 512, .15), 16, .40, .10), 'hidebare': (lambda: material('Leather030'), 14, .75, .10),
    'cloth': (lambda: material('Fabric031'), 22, .75, .06), 'coarse': (lambda: material('Fabric085'), 22, .8, .06), 'leather': (lambda: material('Leather033A'), 16, .8, .06), 'bone': (lambda: material('Travertine009'), 10, .75, .12), 'plaster': (lambda: material('Plaster001'), 12, 1.0, .12),
    'iron': (lambda: material('Metal009'), 10, .8, .05), 'rust': (lambda: material('Metal053C'), 8, .8, .15), 'rock': (lambda: material('Rock035'), 10, .9, .2), 'bark': (lambda: material('Bark012'), 10, 1.0, .2), 'plank': (lambda: material('Wood051'), 16, .8, .03),
    'scales': (scales, 24, .75, .1), 'feathers': (feathers, 24, .9, .2), 'jelly': (jelly, 10, .55, .05), 'moss': (lambda: material('Moss001'), 12, 1.0, .4), 'plain': (lambda: np.ones((8, 8, 3)), 8, 0, .03)}
WOLF, FOX, POLAR, GOAT, RABBIT, HORSE = (json.load(open(S + '/anim/crops.json'))[k] for k in ('wolf', 'fox', 'polar', 'goat', 'rabbit', 'horse'))

def look(t, u, v):
    """bilinear, repeating"""
    h, w = t.shape[:2]; u, v = u % w, v % h; x, y = np.floor(u).astype(int), np.floor(v).astype(int); fx, fy = (u - x)[..., None], (v - y)[..., None]; x %= w; y %= h; X, Y = (x + 1) % w, (y + 1) % h
    return (t[y, x] * (1 - fx) + t[y, X] * fx) * (1 - fy) + (t[Y, x] * (1 - fx) + t[Y, X] * fx) * fy
def noise3(p, seed):
    """soft spots, one number for each place"""
    r = np.random.default_rng(seed); o = 0
    for f, a in ((.21, .6), (.5, .4)):
        for _ in range(5): d = r.normal(size=3); d /= np.linalg.norm(d); o = o + a / 5 * np.sin((p @ d) * f * 6.28 * r.uniform(.6, 1.3) + r.uniform(0, 6.28))
    return o
def clean(a, m, s, n=2):
    """takes the scattered pixels out of a face, but keeps its markings"""
    for _ in range(n):
        p = np.pad(a, ((2, 2), (2, 2), (0, 0)), 'edge'); q = np.pad(m, 2); num, den = 0, 1e-9
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                b = p[2 + dy:p.shape[0] - 2 + dy, 2 + dx:p.shape[1] - 2 + dx]; g = np.exp(-(dy * dy + dx * dx) / 3 - ((a - b) ** 2).sum(2) / (2 * s * s)) * q[2 + dy:q.shape[0] - 2 + dy, 2 + dx:q.shape[1] - 2 + dx]; num = num + b * g[..., None]; den = den + g
        a = np.where(m[..., None] > 0, num / den[..., None], a)
    return a
def groups(c, n, seed=1):
    """the few colors a picture is made of"""
    r = np.random.default_rng(seed); u = c[r.integers(0, len(c), 1)]
    for _ in range(n - 1):
        d = ((c[:, None] - u[None]) ** 2).sum(2).min(1)
        if d.max() < .0012: break
        u = np.vstack([u, c[d.argmax()]])
    for _ in range(8): i = ((c[:, None] - u[None]) ** 2).sum(2).argmin(1); u = np.array([c[i == k].mean(0) if (i == k).any() else u[k] for k in range(len(u))])
    return u
def enlarge(a, m, cent, k, move):
    """a: colors of one face. The borders between colors become round, and follow the hair"""
    h, w = a.shape[:2]; H, W = h * k, w * k; P = 2; p = np.pad(a, ((P, P), (P, P), (0, 0)), 'edge'); q = np.pad(m, P, 'edge'); lab = ((p[:, :, None] - cent[None, None]) ** 2).sum(3).argmin(2)
    y, x = np.mgrid[0:H, 0:W]; yy = np.clip((y + P * k + move[0] * k).round().astype(int), 0, H + 2 * P * k - 1); xx = np.clip((x + P * k + move[1] * k).round().astype(int), 0, W + 2 * P * k - 1)
    ws, cs = [], []
    for c in np.unique(lab[q > 0]) if (q > 0).any() else []:
        z = (lab == c) * (q > 0) * 1.0; e = np.maximum(up(z, H + 2 * P * k, W + 2 * P * k), 0); den = np.maximum(up(z, H + 2 * P * k, W + 2 * P * k, Image.BILINEAR), 1e-4); den2 = np.maximum(A.gauss(z, .7), 1e-6); col = np.dstack([A.gauss(p[..., i] * z, .7) / den2 for i in range(3)])
        ws.append(e[yy, xx]); cs.append(np.dstack([up(col[..., i], H + 2 * P * k, W + 2 * P * k, Image.BILINEAR) for i in range(3)])[yy, xx])
    if not ws: return np.zeros((H, W, 3))
    ws = np.maximum(np.array(ws), 1e-3) ** 9; ws /= ws.sum(0); return (ws[..., None] * np.array(cs)).sum(0)

def eye(a, cx, cy, r, iris, pupil='round', white=(.86, .82, .76), rim=.55, lid=.2, open_=.8, glow=0):
    """a real eye. cx, cy, r in pixels of the picture"""
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; dx, dy = (x + .5 - cx) / r, (y + .5 - cy) / r; d = np.hypot(dx, dy); shape = np.hypot(dx, dy / open_); soft = 1.6 / r
    ball = np.array(white) * (1 - .55 * np.clip(d, 0, 1) ** 3)[..., None]; dr = d / .72; ang = np.arctan2(dy, dx); fiber = .82 + .18 * np.sin(ang * 23 + 3 * np.sin(ang * 7)) * np.clip(dr * 1.5, 0, 1)
    ir = np.array(iris) * (fiber * (.65 + .75 * np.clip(.5 + dy * .7, 0, 1)) * (1 - .75 * np.clip((dr - .78) / .22, 0, 1)))[..., None]; e = np.where((dr < 1)[..., None], ir, ball)
    pd = {'round': d / .34, 'slit': np.hypot(dx / .13, dy / .58), 'flat': np.hypot(dx / .52, dy / .17), 'big': d / .52}[pupil]; e = e * np.clip((pd - 1) / (soft * 2.5) + .5, 0, 1)[..., None]
    e = e * (.45 + .55 * np.clip((dy + open_) / .55, 0, 1))[..., None]; hl = np.clip(1 - np.hypot(dx + .26, dy + .30) / .17, 0, 1) ** .7 + .35 * np.clip(1 - np.hypot(dx - .25, dy - .28) / .13, 0, 1); e = e + hl[..., None] * .95
    out = np.clip((shape - 1) / rim, 0, 1); socket = 1 - (1 - lid) * np.exp(-(out * 2.1) ** 2); base = a * socket[..., None]; m = np.clip((1 - shape) / soft + .5, 0, 1)[..., None]; return np.clip(base * (1 - m) + e * m, 0, 1)

R = json.load(open(S + '/anim/rules.json'))
def rule(name):
    o = {}
    for q, v in R:
        if re.search(q, name): o.update({k: ({**o.get(k, {}), **x} if k in ('parts',) else x) for k, x in v.items()})
    return o
def texture(name): return np.asarray(Image.open(io.BytesIO(jar.read(E + name + '.png'))).convert('RGBA'), float) / 255
def folds(p, seed):
    """cloth that hangs: long soft wrinkles, more where it is pulled"""
    a = noise3(p * (1, .3, 1), seed + 3); b = noise3(p * (2.2, .55, 2.2), seed + 4); w = np.sin(a * 5.0 + b * 1.6 + p[..., 0] * .5 + p[..., 2] * .4); return .15 * np.sign(w) * np.abs(w) ** 1.4 + .10 * b
def stains(p, seed): return np.clip(noise3(p * 1.7, seed + 7) + .5 * noise3(p * 4.1, seed + 8) - .22, 0, 1) * 1.6
def hole(a, m, k, deep=.12, color=(.05, .045, .04)):
    """a real opening: dark inside, light on its lower edge"""
    d = np.clip(A.gauss(m * 1.0, k * .28) * 1.35 - .12, 0, 1); lit = np.clip(A.gauss(np.roll(m, -int(k * .35), 0) * 1.0, k * .2) - A.gauss(m * 1.0, k * .2), 0, 1); rim = np.clip(A.gauss(np.roll(m, int(k * .35), 0) * 1.0, k * .2) - A.gauss(m * 1.0, k * .2), 0, 1)
    c = a * (1 - .45 * lit + .35 * rim)[..., None]; t = np.clip((d - .30) / .30, 0, 1)[..., None]; return c * (1 - t) + (np.array(color) + a * deep * (1 - d)[..., None]) * t
def like(name, model, k0):
    """another color of an animal that was made from photos"""
    f = f'{S}/g/src/pack/assets/minecraft/textures/entity/{model}.png'; b = np.asarray(Image.open(f).convert('RGBA'), float) / 255; a, m = texture(name), texture(model); h, w = b.shape[:2]; k = h // a.shape[0]
    def soft(t): z = (t[..., 3] > 0) * 1.0; q = A.gauss(z, .8) + 1e-3; return np.dstack([up(A.gauss(t[..., i] * z, .8) / q, h, w) for i in range(3)])
    g = np.clip((soft(a) + .04) / (soft(m) + .04), .12, 3.2); g = g * .75 + g.mean(2, keepdims=True) * .25; out = b.copy(); out[..., :3] = np.clip(b[..., :3] * g, 0, 1); return out, k
def paint(name, save=True):
    o = rule(name)
    if o.get('skip'): return None
    if 'like' in o:
        out, k = like(name, o['like'], 0); return finish(name, o, out, k, save)
    v = texture(name); h0, w0 = v.shape[:2]; k = o.get('k', 16 if max(h0, w0) <= 64 else 8 if max(h0, w0) <= 128 else 4); al = v[..., 3]; seed = zlib.crc32(name.encode()) % 9999
    lay = o.get('layer') or (M.get(name) or [[0, None]])[0][1]; cubes = L.get(lay, []); rgb = v[..., :3].copy()
    if o.get('gray') is not None: rgb = rgb.mean(2, keepdims=True) * (1 - o['gray']) + rgb * o['gray']
    if 'mul' in o: rgb = rgb * o['mul']
    if 'skinat' in o: o['skin'] = [list(rgb[y, x]) for x, y in o['skinat']]
    if 'skinhead' in o and head(name):
        x, y, w, h = head(name); z = rgb[y:y + h, x:x + w][al[y:y + h, x:x + w] > 0]
        if len(z): g = groups(z, 6); q = ((z[:, None] - g[None]) ** 2).sum(2).argmin(1); o['skin'] = [list(g[np.bincount(q).argmax()])]
    F, taken = [], np.zeros((h0, w0), bool); world = [np.concatenate([s['xyz'] for s in c['sides']]) for c in cubes]; box = [(p.min(0), p.max(0)) for p in world]
    for i, c in enumerate(cubes):
        for s in c['sides']:
            uv = s['uv'] * (w0, h0)
            if not np.isfinite(uv).all() or (np.ptp(uv, 0) < .5).any(): continue
            a, b = np.round(uv.min(0)).astype(int), np.round(uv.max(0)).astype(int)
            if (a < 0).any() or b[0] > w0 or b[1] > h0 or (b <= a).any() or taken[a[1]:b[1], a[0]:b[0]].all(): continue
            taken[a[1]:b[1], a[0]:b[0]] = True; X = np.linalg.lstsq(np.c_[uv, np.ones(4)], s['xyz'], rcond=None)[0]; F.append((a[0], a[1], b[0], b[1], X, s, c['part'], i))
    rest = (al > 0) & ~taken
    if rest.any(): F.insert(0, (0, 0, w0, h0, None, None, 'rest', -1))
    solid = rgb[al > 0]
    if not len(solid): return None
    for f in F:
        if f[4] is not None: y0, y1, x0, x1 = f[1], f[3], f[0], f[2]; rgb[y0:y1, x0:x1] = clean(rgb[y0:y1, x0:x1], al[y0:y1, x0:x1] > 0, o.get('clean', .16))
    cent = groups(rgb[al > 0], o.get('colors', 9)); out = np.zeros((h0 * k, w0 * k, 4)); mats = o.get('parts', {})
    for x0, y0, x1, y1, X, s, part, own in F:
        w, h = x1 - x0, y1 - y0; W, H = w * k, h * k; face, m = rgb[y0:y1, x0:x1], al[y0:y1, x0:x1]
        if not (m > 0).any(): continue
        kind = o.get('mat', 'skin')
        for q, t in mats.items():
            if re.search(q, part): kind = t
        yy, xx = np.mgrid[0:H, 0:W]; U, V = x0 + (xx + .5) / k, y0 + (yy + .5) / k
        if X is None: p = np.dstack([U, V, U * 0]); n = np.array([0, 0, -1.0])
        else: p = np.dstack([U, V, U * 0 + 1]) @ X; n = s['n']
        ax = np.abs(n).argmax()
        if ax == 1: tu, tv = p[..., 0], p[..., 2]
        elif ax == 0: tu, tv = (p[..., 2] * .85 - p[..., 1] * .5, p[..., 1] * .85 + p[..., 2] * .5) if o.get('quad') else (p[..., 2], p[..., 1])
        else: tu, tv = p[..., 0], p[..., 1]
        def detail(kind):
            make, dens, power, bend = T[kind]; t = cache(kind, make); g = look(t, tu * dens * o.get('scale', 1) + 91 * ax, tv * dens * o.get('scale', 1) + own * 37); return g, power, bend
        g, power, bend = detail(kind); lum = np.clip(g.mean(2) - 1, -.6, .6); bend *= o.get('bend', 1)
        base = enlarge(face, m, cent, k, (lum * bend * 1.6, lum * bend * .5))
        if 'skin' in o:  # clothes everywhere except where the color is that of skin
            q = min((((base - np.array(c)) ** 2).sum(2) for c in o['skin']), key=lambda z: z.mean()) if len(o['skin']) == 1 else np.min([((base - np.array(c)) ** 2).sum(2) for c in o['skin']], 0)
            isskin = np.clip((o.get('near', .16) ** 2 - q) / .01 + .5, 0, 1)
            g2, p2, _ = detail(o.get('skinmat', 'skin')); f = isskin[..., None]; d = (1 + (g - 1) * power) * (1 - f) + (1 + (g2 - 1) * p2) * f
        else: d = 1 + (g - 1) * power * o.get('power', 1)
        c = base * np.clip(d, .15, 2.4)
        if X is not None and 'folds' in o:
            cl = 1 - isskin if 'skin' in o else np.ones((H, W)); c = c * (1 + (folds(p, seed) * cl * o['folds']))[..., None]; st = (stains(p, seed) * o.get('dirt', 0))[..., None]; c = c * (1 - st * .55) + c.mean(2, keepdims=True) * np.array([.62, .48, .33]) * st * .55
        if 'rot' in o: q = np.clip(noise3(p * 2.3, seed + 5) + .4 * noise3(p * 6, seed + 6), -1, 1)[..., None] * (isskin[..., None] if 'skin' in o else 1); c = c * (1 + q * np.array(o['rot']))
        if X is not None:
            c = c * (1 + .09 * noise3(p, seed)[..., None]) * A.shade(H, W, o.get('edge', .16), .10)
            occ = np.zeros((H, W)); q = p[2::4, 2::4]
            for j, (lo, hi) in enumerate(box):
                if j == own or cubes[j]['part'].split('|')[0].split('/')[-1] in ('hat', 'jacket', 'left_sleeve', 'right_sleeve', 'left_pants', 'right_pants', 'hat_rim'): continue
                if own >= 0 and (np.abs(lo - box[own][0]).max() < 1.3 and np.abs(hi - box[own][1]).max() < 1.3): continue
                oo = 0
                for dd in (.7, 2.0, 4.0): z = q + n * dd; sd = np.linalg.norm(np.maximum(np.maximum(lo - z, z - hi), 0), axis=2); oo = np.maximum(oo, np.clip(1 - sd / dd, 0, 1) * (.9 if dd < 1 else .6 if dd < 3 else .35))
                if np.max(oo) > 0: occ = np.maximum(occ, up(oo, H, W, Image.BILINEAR))
            c = c * (1 - .5 * occ)[..., None]
            if n[1] > .7 and not o.get('flat'): c = c * .88
        mm = up(np.pad(m, 1, 'edge'), H + 2 * k, W + 2 * k)[k:-k, k:-k] if (m == 0).any() or (m < 1).any() else np.ones((H, W))
        if set(np.unique(m)) <= {0., 1.}: mm = np.clip((mm + lum * bend * .8 - .5) * 6 + .5, 0, 1) if (m == 0).any() else mm; mm = (mm > .5) * 1.0
        if part == 'rest': sel = np.repeat(np.repeat(rest, k, 0), k, 1); out[sel] = np.dstack([c, mm])[sel]
        else:
            reg = np.dstack([np.clip(c, 0, 1), mm]); cur = out[y0 * k:y1 * k, x0 * k:x1 * k]; out[y0 * k:y1 * k, x0 * k:x1 * k] = reg
    return finish(name, o, out, k, save)
HEADS = {n: f for n, p, f in json.load(open(S + '/anim/heads.json'))}
def head(name):
    """the front of the head: x, y, width, height"""
    v = texture(name); h, w = v.shape[:2]; c = [(a, b) for a, b, c, s in shapes.rects(L[rule(name).get('layer') or M[name][0][1]], w, h) if re.search(r'(^|/)(\w+_)?head\|0$', c['part']) and s['own'][2] < -.5]
    if not c: return HEADS.get(name)
    a, b = np.round(c[0][0]).astype(int), np.round(c[0][1]).astype(int); return (*a, *(b - a))
def finish(name, o, out, k, save):
    h0, w0 = out.shape[0] // k, out.shape[1] // k
    for e in o.get('eyes', []):
        x0, y0, w, h = e.get('face') or head(name); reg = out[y0 * k:(y0 + h) * k, x0 * k:(x0 + w) * k, :3]; arg = {q: z for q, z in e.items() if q not in ('face', 'at', 'r', 'iris')}
        for cx, cy in e['at']: reg[:] = eye(reg, cx * k, cy * k, e['r'] * k, e['iris'], **arg)
    for e in o.get('photo', []):
        x0, y0, w, h = e.get('face') or head(name); X = np.linalg.solve(np.c_[np.array(e['to']) * k, np.ones(3)], np.array(e['from'], float)); yy, xx = np.mgrid[0:h * k, 0:w * k]; q = np.dstack([xx + .5, yy + .5, xx * 0 + 1.0]) @ X
        im = A.photo(e['img']); lo = np.maximum(np.floor(q.min((0, 1))) - 2, 0).astype(int); hi = np.minimum(np.ceil(q.max((0, 1))) + 3, im.size).astype(int); st = max(1, int(np.hypot(*(X[0]))) ); c = im.crop((*lo, *hi)); c = c.resize((max(2, c.width // st), max(2, c.height // st)), Image.LANCZOS); t = np.asarray(c, float) / 255
        u, v = np.clip((q[..., 0] - lo[0]) / st, 0, t.shape[1] - 1.01), np.clip((q[..., 1] - lo[1]) / st, 0, t.shape[0] - 1.01); g = look(t, u, v) ** e.get('gamma', 1.0) * np.array(e.get('mul', 1.0)); reg = out[y0 * k:(y0 + h) * k, x0 * k:(x0 + w) * k, :3]
        if 'under' in e: reg[:] = reg.mean(2, keepdims=True) / max(reg.mean(), .05) * 0 + np.array(e['under'])
        d = np.minimum(np.minimum(xx, w * k - 1 - xx), np.minimum(yy, h * k - 1 - yy)) / k; m = np.clip(d / e.get('soft', .6), 0, 1)[..., None]; m = m * m * (3 - 2 * m); reg[:] = np.clip(reg * (1 - m) + g * m, 0, 1)
    for e in o.get('holes', []):
        v = texture(name)[..., :3].mean(2); x0, y0, w, h = e.get('face') or head(name); m = v[y0:y0 + h, x0:x0 + w] < e['under']
        if 'rows' in e: m[:e['rows'][0]] = False; m[e['rows'][1]:] = False
        m = np.clip((up(np.pad(m * 1.0, 1), (h + 2) * k, (w + 2) * k)[k:-k, k:-k] - .5) * 3 + .5, 0, 1); reg = out[y0 * k:(y0 + h) * k, x0 * k:(x0 + w) * k, :3]; reg[:] = np.clip(hole(reg, m, k, color=e.get('color', (.05, .045, .04))), 0, 1)
    # Empty places get the color next to them, so that nothing dark appears at borders
    if (out[..., 3] == 0).any():
        z = (out[..., 3] > 0) * 1.0; f = 8; sm = np.dstack([np.asarray(Image.fromarray((out[..., i] * z).astype('float32')).reduce(f), float) for i in range(3)]); zz = np.asarray(Image.fromarray(z.astype('float32')).reduce(f), float)
        for _ in range(6): sm = A.gauss(sm, 1.0); zz = A.gauss(zz, 1.0)
        far = np.dstack([up(sm[..., i] / np.maximum(zz, 1e-5), h0 * k, w0 * k, Image.BILINEAR) for i in range(3)]); out[..., :3] = np.where(z[..., None] > 0, out[..., :3], np.clip(far, 0, 1))
    im = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype('uint8'))
    if save: f = f'{OUT}/minecraft/textures/entity/{name}.png'; os.makedirs(os.path.dirname(f), exist_ok=True); im.save(f, compress_level=4)
    return im
def view(im, layer, size=360, yaw=35, pitch=12):
    """a picture of the creature, without the game"""
    y, p = np.radians(yaw), np.radians(pitch); Ry = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]]); Rx = np.array([[1, 0, 0], [0, np.cos(p), -np.sin(p)], [0, np.sin(p), np.cos(p)]]); Q = Rx @ Ry; q = []
    for c in L[layer]:
        for s in c['sides']:
            if np.isfinite(s['uv']).all(): q.append((s['xyz'] @ Q.T, Q @ s['n'], s['uv'], s['n']))
    a = np.concatenate([t[0] for t in q]); lo, hi = a.min(0), a.max(0); sc = size * .94 / max(hi[0] - lo[0], hi[1] - lo[1]); mid = (lo + hi) / 2; can = np.zeros((size, size, 3)) + (.36, .40, .45); zb = np.full((size, size), 1e9); t = np.asarray(im, float) / 255; th, tw = t.shape[:2]; light = np.array([.45, -.75, -.5]); light /= np.linalg.norm(light)
    for xyz, n, uv, wn in q:
        if n[2] > -.01 or (np.ptp(uv, 0) <= 0).any(): continue
        s2 = (xyz - mid) * sc + size / 2; G = np.c_[s2[:, :2], np.ones(4)]; UVm = np.linalg.lstsq(G, uv * (tw, th), rcond=None)[0]; Zm = np.linalg.lstsq(G, xyz[:, 2], rcond=None)[0]; x0, y0 = np.maximum(np.floor(s2[:, :2].min(0)), 0).astype(int); x1, y1 = np.minimum(np.ceil(s2[:, :2].max(0)), size).astype(int)
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; P3 = np.dstack([xx + .5, yy + .5, xx * 0 + 1.0]); w = P3 @ UVm; z = P3 @ Zm; a0, b0 = uv.min(0) * (tw, th), uv.max(0) * (tw, th); ins = (w[..., 0] >= a0[0]) & (w[..., 0] < b0[0]) & (w[..., 1] >= a0[1]) & (w[..., 1] < b0[1]); u = np.clip(w[..., 0].astype(int), 0, tw - 1); vv = np.clip(w[..., 1].astype(int), 0, th - 1); c = t[vv, u]; ok = ins & (c[..., 3] > .1) & (z < zb[y0:y1, x0:x1]); l = .55 + .6 * max(0, float(np.array(wn) @ light)); can[y0:y1, x0:x1][ok] = (c[..., :3] * l)[ok]; zb[y0:y1, x0:x1][ok] = z[ok]
    return Image.fromarray((np.clip(can, 0, 1) * 255).astype('uint8'))
if __name__ == '__main__':
    q = sys.argv[4]; p = re.fullmatch(r'(\d+)/(\d+)', q); names = sorted(M)
    if p: names = names[int(p[1])::int(p[2])]
    else: names = [n for n in names if re.search(q, n)]
    shots = []; import time
    for n in names:
        t = time.time()
        try: im = paint(n)
        except Exception as e: import traceback; print('!!', n, repr(e), traceback.format_exc().splitlines()[-3]); continue
        if im is None: continue
        if len(sys.argv) > 5:
            lay = rule(n).get('layer') or M[n][0][1]; s = np.hstack([np.asarray(view(im, lay, 380, 35)), np.asarray(view(im, lay, 380, 0, 0))]); shots.append(Image.fromarray(s)); print(n, lay, round(time.time() - t, 1))
    if shots:
        c = 2; o = Image.new('RGB', (760 * c, 380 * ((len(shots) + c - 1) // c)))
        for i, s in enumerate(shots): o.paste(s, (i % c * 760, i // c * 380))
        o.save(sys.argv[5])
