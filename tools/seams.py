"""Closes the thin transparent gaps between the painted faces of a picture, through which the sky was seen as a dashed line.
python seams.py <game jar> <textures/entity folder>      Only where the picture of the game is solid."""
import glob, io, os, sys, zipfile
import numpy as np
from PIL import Image

# Things made of boards and metal: they have no holes, not even at the edge of a face
SOLID = ('chest', 'boat', 'chest_boat', 'chest_raft', 'minecart', 'armorstand', 'shield', 'banner', 'copper_golem', 'bell', 'shulker', 'bed', 'signs')
LEFT_OUT = ('experience', 'enderdragon', 'end_crystal')
game = zipfile.ZipFile(sys.argv[1]); known = set(game.namelist()); root = sys.argv[2]

def shifted(a, by, axis):
    """Without coming back in on the other side."""
    out = np.zeros_like(a); n = a.shape[axis]; to = [slice(None)] * a.ndim; of = [slice(None)] * a.ndim
    to[axis] = slice(max(0, by), n + min(0, by)); of[axis] = slice(max(0, -by), n - max(0, by)); out[tuple(to)] = a[tuple(of)]
    return out

def gaps(solid, wanted, everywhere):
    found = solid.copy()
    for _ in range(2):
        step = np.zeros_like(found)
        for axis in (0, 1):
            for a in (1, 2, 3):
                for b in range(1, 5 - a):
                    step |= shifted(found, a, axis) & shifted(found, -b, axis)
            if everywhere:
                step |= shifted(found, 1, axis) | shifted(found, -1, axis)
        found |= step & wanted
    return found & ~solid

changed = 0
for path in sorted(glob.glob(root + '/**/*.png', recursive=True)):
    name = os.path.relpath(path, root).replace('\\', '/'); inside = 'assets/minecraft/textures/entity/' + name
    if inside not in known or name.split('/')[0] in LEFT_OUT or name.endswith('_eyes.png'):
        continue
    image = Image.open(path)
    if image.mode != 'RGBA':
        continue
    own = np.array(image); first = np.asarray(Image.open(io.BytesIO(game.read(inside))).convert('RGBA'))[..., 3]; k = own.shape[1] // first.shape[1]
    if (first.shape[0] * k, first.shape[1] * k) != own.shape[:2]:
        continue
    solid = own[..., 3] > 25; hole = gaps(solid, first.repeat(k, 0).repeat(k, 1) > 25, name.split('/')[0] in SOLID)
    if hole.sum() < 20:
        continue
    layers = [(path, own)] + [(p, np.array(Image.open(p))) for p in (path[:-4] + '_n.png', path[:-4] + '_s.png') if os.path.exists(p)]
    layers = [(p, a) for p, a in layers if a.shape[:2] == own.shape[:2]]; left = hole.copy(); have = solid.copy()
    while left.any():
        before = left.sum()
        for axis, by in ((0, 1), (1, 1), (0, -1), (1, -1)):
            take = left & shifted(have, by, axis)
            for _, a in layers:
                a[take] = shifted(a, by, axis)[take]
            left &= ~take; have |= take
        if left.sum() == before:
            break
    for p, a in layers:
        Image.fromarray(a).save(p, optimize=False)
    changed += 1; print(name, int(hole.sum()))
print(changed, 'pictures')
