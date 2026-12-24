"""usage: make.py <client jar> <out folder> <regex> [quick] [sheet.png]"""
import io, os, re, sys, time, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import book, render, importlib, glob
for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/*_.py')): importlib.import_module(os.path.basename(f)[:-3])
JAR, OUT, WANT = sys.argv[1:4]; quick = 'quick' in sys.argv; sheet = next((a for a in sys.argv[4:] if a.endswith('.png')), None)
jar = zipfile.ZipFile(JAR); F = 'assets/minecraft/textures/item/'; names = sorted(n[len(F):-4] for n in jar.namelist() if n.startswith(F) and n.endswith('.png'))
def art(n): a = Image.open(io.BytesIO(jar.read(F + n + '.png'))).convert('RGBA'); return a.crop((0, 0, a.width, min(a.width, a.height)))
FIXED = r'potion.*|.*_overlay|leather_.*|firework_star|.*_open_.*|clock_.*|.*compass_.*|.*_in_hand|spyglass_model|tipped_arrow.*|(cross)?bow.*|fishing_rod.*|wolf_armor'  # pictures that lie on each other or in a hand keep their place
if __name__ == '__main__':
    import re; os.makedirs(OUT, exist_ok=True); done = []; none = []; t = time.time(); part = next((a[5:].split('/') for a in sys.argv if a.startswith('part=')), None); want = [n for n in names if re.fullmatch(WANT, n)]
    if part: want = want[int(part[0])::int(part[1])]
    for n in want:
        f = next((f for p, f in book.THINGS if p.match(n)), None); r = f and f(n)
        if not r: none.append(n); continue
        opt = dict(r[2]) if len(r) > 2 else {}; size = opt.pop('size', 128); opt.setdefault('fit', not re.fullmatch(FIXED, n)); im = r[0] if not isinstance(r[0], str) else None
        if im is None:
            a = render.smooth_art(art(n)); print(n, end=' ', flush=True) if quick else 0
            try: im = render.render(book.MORE + 'float map(vec3 p){ ID=0; LOCAL=p; ' + r[0] + '}\n' + r[1], size, 3 if quick else 4, 24 if quick else 128, art=a, **opt)
            except Exception as e: print('\nFAILED', n, str(e)[-500:].replace(chr(10), ' '), flush=True); continue
        im = render.bleed(im); Image.fromarray((im * 255 + .5).astype('uint8')).save(f'{OUT}/{n}.png'); done.append(n)
    print('\n', len(done), 'made in', round(time.time() - t), 's; nothing for', len(none), none[:200])
    if sheet:
        c = 10; o = Image.new('RGB', (c * 200, -(-len(done) // c) * 214), (43, 45, 51)); d = ImageDraw.Draw(o)
        for i, n in enumerate(done): m = Image.open(f'{OUT}/{n}.png').resize((192, 192), Image.LANCZOS); o.paste(m, (i % c * 200, i // c * 214), m); d.text((i % c * 200 + 4, i // c * 214 + 198), n, fill='white')
        o.save(sheet)
