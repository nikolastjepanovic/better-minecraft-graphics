"""Shapes of all creatures as the game sees them, and which texture belongs to which shape"""
import collections, io, json, re, sys, zipfile
import numpy as np
from PIL import Image
E = 'assets/minecraft/textures/entity/'
def load(path):
    L = collections.OrderedDict()
    for l in open(path):
        p = l.split()
        if p[0] == 'cube': c = dict(part=p[2], size=tuple(map(float, p[3:6])), sides=[]); L.setdefault(p[1].replace('minecraft:', ''), []).append(c)
        else:
            q = np.array(list(map(float, p[1:]))); v = q[6:].reshape(4, 5); c['sides'].append(dict(own=q[:3], n=q[3:6], uv=v[:, :2], xyz=v[:, 2:]))
    return L
def rects(cubes, w, h):
    for c in cubes:
        for s in c['sides']:
            a, b = s['uv'].min(0) * (w, h), s['uv'].max(0) * (w, h); yield a, b, c, s
def words(s): return set(re.split(r'[^a-z]+', s.lower())) - {'', 'main', 'temperate', 'default'}
def match(L, jar):
    """texture -> list of layers"""
    out = {}; box = {}
    for l, cs in L.items():
        q = [(s['uv'].min(0), s['uv'].max(0)) for c in cs for s in c['sides']]; q = [(a, b) for a, b in q if np.isfinite(a).all() and np.isfinite(b).all()]
        if q: box[l] = (np.array([a for a, b in q]), np.array([b for a, b in q]))
    for n in sorted(x[len(E):-4] for x in jar.namelist() if x.startswith(E) and x.endswith('.png')):
        im = Image.open(io.BytesIO(jar.read(E + n + '.png'))).convert('RGBA'); w, h = im.size; al = np.asarray(im)[..., 3] > 0; best = []
        some = [l for l in box if words(n) & words(l)] or list(box)
        for l in some:
            a, b = box[l][0] * (w, h), box[l][1] * (w, h); keep = (b - a).min(1) > .01; a, b = a[keep], b[keep]
            if not len(a) or np.abs(a - np.round(a)).max() > .02 or (b > (w + .01, h + .01)).any(): continue
            m = np.zeros((h, w), bool)
            for p, q in zip(np.round(a).astype(int), np.round(b).astype(int)): m[p[1]:q[1], p[0]:q[0]] = True
            hit = (m & al).sum(); iou = hit / max((m | al).sum(), 1); cover = hit / max(al.sum(), 1); name = len(words(n) & words(l)); best.append((iou + .5 * cover + .45 * name - .25 * ('baby' in n) * ('baby' not in l) - .25 * ('baby' in l) * ('baby' not in n), l, round(iou, 2), round(cover, 2), name))
        best.sort(key=lambda b: -b[0]); out[n] = best[:3]
    return out
if __name__ == '__main__':
    L = load(sys.argv[1]); jar = zipfile.ZipFile(sys.argv[2]); m = match(L, jar); json.dump(m, open(sys.argv[3], 'w'))
    for n, b in m.items(): print(n, b[0][1:] if b else None)
