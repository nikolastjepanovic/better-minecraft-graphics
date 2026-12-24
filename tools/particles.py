"""Small things in the air: smoke, flames, drops, sparks, leaves. usage: particles.py <scratch> <jar> <assets>"""
import io, os, re, sys, zipfile
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, zoom
S, JAR, OUT = sys.argv[1:4]; jar = zipfile.ZipFile(JAR); P = 'assets/minecraft/textures/particle/'; N = 64
Y, X = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1; R = np.hypot(X, Y); names = {i[len(P):-4] for i in jar.namelist() if i.startswith(P) and i.endswith('.png')}; moving = {i[len(P):-11] for i in jar.namelist() if i.startswith(P) and i.endswith('.png.mcmeta')}
def save(n, c, a):
    c = np.broadcast_to(np.asarray(c, float), (*a.shape, 3)); os.makedirs(f'{OUT}/minecraft/textures/particle', exist_ok=True)
    Image.fromarray((np.clip(np.dstack([c, a]), 0, 1) * 255 + .5).astype('uint8')).save(f'{OUT}/minecraft/textures/particle/{n}.png'); names.discard(n)
def fbm(seed, first=3, n=N):
    r = np.random.default_rng(seed); o = 0; s = 0
    for k, a in ((first, 1), (first * 2, .55), (first * 4, .3), (first * 8, .16)): g = r.random((k + 3, k + 3)); o = o + a * zoom(g, n / k, order=3)[:n, :n]; s += a
    return o / s
def puff(seed, size, thick=1.0):
    """a small cloud: lit from above, thin at its edge"""
    r = np.random.default_rng(seed); d = np.full((N, N), -9.0); h = np.zeros((N, N))
    for _ in range(9): a, q = r.uniform(0, 6.28), r.uniform(0, .5) * size; w = r.uniform(.30, .55) * size; e = 1 - np.hypot(X - np.cos(a) * q, Y - np.sin(a) * q * .8) / w; d = np.maximum(d, e); h = np.maximum(h, np.sqrt(np.clip(e, 0, 1)))
    f = fbm(seed); a = np.clip((d * .9 + (f - .5) * 1.5) * 1.6, 0, 1) ** 1.2 * thick; gy = G(h + f * .7, 1.5); light = np.clip(.80 + (np.roll(gy, -2, 0) - np.roll(gy, 2, 0)) * 1.7 + (f - .5) * .3, .45, 1); return np.dstack([light] * 3), a * np.clip((1 - R) * 5, 0, 1)
def smooth(n, k=None, soft=.45):
    a = np.asarray(Image.open(io.BytesIO(jar.read(P + n + '.png'))).convert('RGBA'), float) / 255; h, w = a.shape[:2]; k = k or max(1, 64 // max(w, 1))
    if k <= 1: return
    b = np.pad(a, ((1, 1), (1, 1), (0, 0))); al = b[..., 3]; big = lambda z: G(np.repeat(np.repeat(z, k, 0), k, 1), k * soft); m = big(al); c = np.dstack([big(b[..., i] * al) / np.maximum(m, 1e-3) for i in range(3)]); m = np.clip((m - .5) * 3.2 + .5, 0, 1) * al.max(); c = c[k:-k, k:-k]; m = m[k:-k, k:-k]; save(n, c, m)
for i in range(8): save(f'generic_{i}', *puff(20 + i, .32 + .085 * i, .42))
for i in range(12):
    if f'big_smoke_{i}' in names: c, a = puff(60 + i, .95 - .03 * i, .8 - .04 * i); save(f'big_smoke_{i}', c * (.52, .49, .46), a)
for n in sorted(names):
    if n.startswith('geyser_') and n not in moving: i = int(re.sub(r'\D', '', n) or 0); c, a = puff(sum(map(ord, n)), .55 + .06 * (i % 8), .85); save(n, c, a)
    elif n.startswith('noxious'): i = int(re.sub(r'\D', '', n) or 0); c, a = puff(sum(map(ord, n)), .95 - .09 * i, .7); save(n, c * (.78, .76, .30), a)
def flame(n, hot, mid, cold):
    y = (Y + 1) / 2; f = fbm(5, 4); w = .62 * np.clip(y * 1.25, 0, 1) ** .8 * np.sqrt(np.clip(1.04 - y, 0, 1) * 1.7) + 1e-3; d = np.abs(X + (f - .5) * .5 * (1 - y)) / w; a = np.clip((1 - d) * 3, 0, 1) * np.clip(y * 5, 0, 1); t = np.clip((1 - d) * 1.3 * (.35 + y), 0, 1)[..., None]; c = np.array(cold) * (1 - t) + np.array(mid) * t; t2 = np.clip(t * 2.2 - 1.1, 0, 1); save(n, c * (1 - t2) + np.array(hot) * t2, a)
flame('flame', (1, .96, .74), (1, .62, .12), (.86, .20, .02)); flame('soul_fire_flame', (.90, 1, 1), (.25, .88, .95), (.03, .38, .55)); flame('copper_fire_flame', (.95, 1, .9), (.45, .95, .50), (.05, .50, .22))
def drop(n, cx, cy, r, tail=0, tint=(.62, .80, 1.0)):
    dy = (Y - cy) / r; dx = (X - cx) / r; dy2 = np.where(dy < 0, dy / (1 + tail), dy); q = np.hypot(dx * np.where(dy < 0, 1 + tail * .5 * np.clip(-dy2, 0, 1), 1), dy2); a = np.clip((1 - q) * r * 14, 0, 1); rim = np.clip(q, 0, 1) ** 4; hl = np.exp(-(((dx + .35) ** 2 + (dy2 + .35) ** 2) / .035)); low = np.clip(dy2, 0, 1) * (1 - rim) * .5; g = (.42 + .30 * rim + low)[..., None]; save(n, np.array(tint) * g * 1.25 + hl[..., None], a * np.clip(.42 + .4 * rim + hl + low * .6, 0, 1))
for i in range(4): drop(f'splash_{i}', .1 * (i - 1.5), .35, .34 - .05 * i, .9 if i % 2 else .2)
W = (1, 1, 1)
drop('drip_hang', 0, -.45, .34, .8, W); drop('drip_fall', 0, -.25, .34, 1.4, W); a = np.clip((1 - np.hypot(X / .75, (Y - .25) / .22)) * 6, 0, 1); save('drip_land', np.dstack([.75 + .25 * np.exp(-((X + .2) ** 2 + (Y - .18) ** 2) / .01)] * 3), a * .85)
def bubble(n, tint):
    q = R / .82; a = np.clip((1 - q) * 14, 0, 1); rim = np.exp(-((q - .90) / .10) ** 2); hl = np.exp(-(((X + .30) ** 2 + (Y + .34) ** 2) / .016)) + .5 * np.exp(-(((X - .30) ** 2 + (Y - .32) ** 2) / .02)); save(n, np.array(tint) * (.6 + .4 * rim)[..., None] + hl[..., None], a * np.clip(.07 + .75 * rim + hl, 0, 1))
bubble('bubble', (.55, .80, 1.0)); bubble('bubble_white', (.9, .95, 1.0))
glow = np.exp(-(R / .30) ** 2) + .35 * np.exp(-(R / .55) ** 2); save('lava', np.dstack([np.clip(glow * 2.2, 0, 1), np.clip(glow * 1.25 - .08, 0, 1), np.clip(glow * 1.0 - .55, 0, 1)]), np.clip(glow * 1.6 - .12, 0, 1))
star = lambda s, l: np.clip(np.exp(-(R / (.16 * s)) ** 2) + np.exp(-np.abs(X * Y) * 260 / s) * np.clip(1 - R / l, 0, 1) ** 1.6, 0, 1)
for i in range(8):
    if f'glitter_{i}' in names: save(f'glitter_{i}', W, star(.5 + .1 * i, .35 + .08 * i))
    if f'spark_{i}' in names: save(f'spark_{i}', W, star(.6 + .08 * i, .35 + .08 * i))
    if f'spell_{i}' in names: save(f'spell_{i}', W, star(.6 + .08 * i, .35 + .08 * i))
save('glow', W, star(1.0, .95)); save('firefly', (1.0, 1.0, .75), np.clip(np.exp(-(R / .22) ** 2) * 1.3 + .4 * np.exp(-(R / .55) ** 2) - .03, 0, 1)); save('critical_hit', W, star(1.2, .9)); save('enchanted_hit', W, star(1.2, .9))
for i in range(6):  # crystals of snow
    if f'freezing_{i}' not in names: continue
    s = 1 - .15 * i; an = np.arctan2(Y, X); t = np.abs((an + np.pi / 6) % (np.pi / 3) - np.pi / 6); u, v = R * np.cos(t) / s, R * np.sin(t) / s; a = np.exp(-(v / .035) ** 2) * (u < .85)
    for q in (.32, .56): a = np.maximum(a, np.exp(-((v - (u - q) * 1.7) / .05) ** 2) * (u > q) * (u < q + .17))
    save(f'freezing_{i}', (.86, .95, 1.0), np.clip(a * 1.2, 0, 1))
def leaf(n, k, color, gray=False):
    """a small leaf with ribs, turned"""
    r = np.random.default_rng(sum(map(ord, n))); an = k * .52 + r.uniform(-.2, .2); u, v = X * np.cos(an) + Y * np.sin(an), -X * np.sin(an) + Y * np.cos(an); w = .40 * np.clip(1 - (u / .86) ** 2, 0, 1) ** .8 * (1 - .28 * u); e = w - np.abs(v) + .02 * np.sin(u * 40); a = np.clip(e * 26, 0, 1); stem = (np.abs(v) < .022) * (np.abs(u) < .97); rib = np.exp(-(v / .025) ** 2) * .28 + .10 * np.clip(np.sin((u * 1.0 - np.abs(v) * 1.1) * 34), .6, 1); f = fbm(k + 3, 4); l = (.70 + .32 * f + rib * .8 - .14 * (v > 0))[..., None]; save(n, np.array(color) * l * 1.12, np.maximum(a, stem * 1.0))
for n in sorted(names):
    m = re.match(r'(leaf|pale_oak|orange_poplar|red_poplar|yellow_poplar)_(\d+)$', n)
    if m: leaf(n, int(m[2]), {'leaf': (.60, .60, .60), 'pale_oak': (.47, .50, .47), 'orange_poplar': (.86, .44, .09), 'red_poplar': (.72, .17, .12), 'yellow_poplar': (.93, .68, .14)}[m[1]])
    m = re.match(r'cherry_(\d+)$', n)
    if m: k = int(m[1]); an = k * .52; u, v = X * np.cos(an) + Y * np.sin(an), -X * np.sin(an) + Y * np.cos(an); q = np.hypot(u / .80, v / .56) + .25 * np.exp(-(v / .10) ** 2) * (u > .5); f = fbm(k, 4); save(n, np.array((.97, .76, .85)) * (.86 + .22 * f + .06 * np.sin(v * 30) - .12 * (1 - np.clip(q, 0, 1)))[..., None], np.clip((1 - q) * 12, 0, 1))
def heart(n, c, s=1.0):
    x, y = X / s * 1.18, -Y / s * 1.18 + .12; q = (x * x + y * y - .62) ** 3 - x * x * y ** 3 * 1.35; a = np.clip(G((q < 0) * 1.0, .9) * 1.6 - .3, 0, 1); d = G((q < 0) * 1.0, 6); gy, gx = np.gradient(d); l = .80 + gy * 7 + gx * 4 + .8 * np.exp(-(((X + .38 * s) ** 2 + (Y + .36 * s) ** 2) / (.02 * s))); save(n, np.array(c) * l[..., None] + .6 * np.exp(-(((X + .38 * s) ** 2 + (Y + .36 * s) ** 2) / (.012 * s)))[..., None], a)
heart('heart', (.86, .08, .10)); heart('damage', (.30, .03, .04))
for i in range(3):
    if f'goldheart_{i}' in names: heart(f'goldheart_{i}', (.95, .66, .16), (.45, .72, 1.0)[i])
for n in sorted(names):
    if n not in moving: smooth(n)
print('left as they were:', sorted(names & moving), len(os.listdir(f'{OUT}/minecraft/textures/particle')))
