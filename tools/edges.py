"""Gives the pictures of things in the hand clean edges. The game makes a thing as thick as its picture is wide there, so an edge that is half see-through becomes a see-through side.
Glass and other things that are see-through inside stay so.   usage: edges.py <folder>... [check=sheet.png]"""
import glob, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
def clean(p):
    a = p[..., 3].astype(int); n = max(3, p.shape[1] // 42) | 1; out = np.zeros(a.shape, int)
    for top in range(0, a.shape[0], p.shape[1]):  # the pictures of an animation lie below each other
        s = np.s_[top:top + p.shape[1]]; b = a[s]; near = nd.maximum_filter(b, 2 * n + 1); edge = nd.binary_dilation(b < 8, iterations=n) & (b < 250)
        c = np.where(edge, np.where(b >= near * .45, near, 0), b)
        # What is thinner than a pixel, like a string, may not get holes
        lost = (b >= 60) & (c == 0); held = nd.binary_dilation(c > 0, iterations=2); c[lost & ~held] = near[lost & ~held]
        out[s] = c
    q = p.copy(); q[..., 3] = out; return q
if __name__ == '__main__':
    files = sorted(f for d in sys.argv[1:] if '=' not in d for f in glob.glob(d + '/*.png')); changed = 0
    for f in files:
        i = Image.open(f); p = np.array(i.convert('RGBA')); q = clean(p)
        if (p != q).any(): Image.fromarray(q).save(f, optimize=True); changed += 1
    print(changed, 'of', len(files), 'changed')
