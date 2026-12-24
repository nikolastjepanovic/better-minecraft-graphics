"""Real bodies as faces of blocks: seen straight from the front, saved as color, relief and shine (LabPBR).

usage: faces.py <client jar> <blocks zip or folder with our photos> <out folder> <regex> [part=i/n] [sheet.png]
"""
import glob, importlib, io, os, re, sys, time, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import moderngl, book, render
FACES = []; PLANTS = []; F = 'assets/minecraft/textures/block/'
def face(rx, **o):
    def put(f): FACES.append((re.compile(f'(?:{rx})\\Z'), f, o)); return f
    return put
SHOT = '''
in vec2 uv; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;
vec3 nrm(vec3 p){ vec2 e=vec2(1,-1)*.0016; return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx)); }
void main(){ vec3 p=vec3(uv,1.0); bool ok=false; o0=o1=o2=vec4(0); for(int i=0;i<150;i++){ float h=map(p); if(h<.0006){ ok=true; break; } p.z-=h*.85; if(p.z<-1.2) break; }
  if(!ok) return; map(p); int id=ID; vec3 l=LOCAL; if(id==99||id==91) return; vec3 n=nrm(p); map(p); Mat m=matter(id,p,n,l); vec3 g=dot(m.n,m.n)>.1?normalize(m.n):n;
  float ao=0.,b0=map(p),sc=clamp((map(p+n*.012)-b0)/.012,.15,1.); for(int k=1;k<6;k++){ float t=.014*float(k*k); ao+=max(t-(map(p+n*t)-b0)/sc,0.)/t*.26; } ao=clamp(1.-ao,.22,1.);
  float e=max(m.glow.x,max(m.glow.y,m.glow.z)); vec3 c=m.c+m.glow; c=mix(c,c/(1.+max(e-.6,0.)),step(.6,e)); o0=vec4(c,1); o1=vec4(g.xy,p.z,ao); o2=vec4(m.rough,m.metal,clamp(e*.8,0.,1.),m.soft); }
'''
QUAD = render.QUAD; jar = pack = None
def src(name):
    """one of our own photos as light, to use as the matter of a design"""
    f = F + name + '.png'; b = pack.read(f) if isinstance(pack, zipfile.ZipFile) else open(f'{pack}/{f}', 'rb').read(); a = np.asarray(Image.open(io.BytesIO(b)).convert('RGBA'), 'float32') / 255; a = a[:a.shape[1]].copy(); a[..., :3] **= 2.2; return a
def shoot(code, size=256, over=3, base=None, params=()):
    ctx = render.start(); n = size * over; text = '#version 430\n' + render.LIB + '\n\n' + code + '\n' + SHOT
    try: prog = ctx.program(vertex_shader=QUAD, fragment_shader=text)
    except moderngl.Error as e: m = re.search(r'0\((\d+)\)', str(e)); raise RuntimeError(str(e)[:600] + ' >> ' + (text.split('\n')[int(m[1]) - 1][:600] if m else ''))
    a = np.full((2, 2, 4), .5, 'float32') if base is None else np.ascontiguousarray(src(base)[::-1]); t = ctx.texture((a.shape[1], a.shape[0]), 4, a.tobytes(), dtype='f4'); t.build_mipmaps(); t.repeat_x = t.repeat_y = True; t.use(1)
    for k, v in (("art1", 1), ("pixel", .002)):
        if k in prog: prog[k] = v
    for k, v in params:
        if k in prog: prog[k] = v
    tex = [ctx.texture((n, n), 4, dtype='f4') for _ in range(3)]; fbo = ctx.framebuffer(tex); fbo.use(); fbo.clear(); ctx.disable(moderngl.BLEND); v = ctx.vertex_array(prog, []); v.render(moderngl.TRIANGLES, vertices=3); out = []
    for i in range(3): out.append(np.frombuffer(fbo.read(components=4, attachment=i, dtype='f4'), 'float32').reshape(n, n, 4)[::-1].copy())
    for x in tex + [t, fbo, v, prog]: x.release()
    w = out[0][..., 3:]; k = lambda q: (q * w).reshape(size, over, size, over, -1).mean((1, 3)); al = w.reshape(size, over, size, over, 1).mean((1, 3)); return [k(q) / np.maximum(al, 1e-4) for q in out] + [al[..., 0]]
def fill(a, al):
    from scipy.ndimage import distance_transform_edt as E
    if (al > .5).all() or not (al > .5).any(): return a
    at = E(al < .5, return_distances=False, return_indices=True); return np.where((al > .5)[..., None], a, a[at[0], at[1]])
def tileable(a, w=.10):
    """melts the edges into each other, for faces without a frame"""
    n = len(a); r = np.roll(a, n // 2, 0); 
    for ax in (0, 1):
        i = (np.arange(n) + .5) / n; e = np.clip((np.minimum(i, 1 - i)) / w, 0, 1); e = e * e * (3 - 2 * e); e = .5 + .5 * e; f = np.flip(a, ax); s = [1, 1, 1]; s[ax] = n; e = e.reshape(s); a = a * e + f * (1 - e)
    return a
def save(out, name, g, relief=.25, dim=.45, keep=None, wrap=False, frames=None):
    """g: list of frames, each color, relief, matter, shape"""
    rows = [[], [], []]
    for c, r, m, al in g:
        c, r, m = (np.nan_to_num(q) for q in (c, r, m))
        if keep is not None: al = np.repeat(np.repeat(keep, len(al) // len(keep), 0), len(al) // len(keep), 1)
        cut = al.min() < .5; c, r, m = (fill(q, al) for q in (c, r, m))
        if wrap: c, r, m = (tileable(q) for q in (c, r, m))
        h = r[..., 2]; lo, hi = np.percentile(h, .5), np.percentile(h, 99.5); h = np.clip((h - lo) / max(hi - lo, .02), 0, 1); depth = min(relief, max(hi - lo, 0) * 1.2)
        glow = m[..., 2]; ao = r[..., 3]; col = np.clip(c[..., :3] * (1 - dim * (1 - ao) * (1 - glow))[..., None], 0, 1) ** (1 / 2.2)
        rows[0].append(np.dstack([col] + ([(al > .5) * 1.0] if cut else []))); rows[1].append(np.dstack([r[..., 0] * .5 + .5, .5 - r[..., 1] * .5, ao, 1 - depth * (1 - h)]))
        rows[2].append(np.dstack([np.clip(1 - m[..., 0], 0, .97), np.where(m[..., 1] > .5, 1.0, 10 / 255), np.clip(m[..., 3], 0, 1) * .55 + .0, np.where(glow > .02, glow * .99, 1.0)]))
    os.makedirs(f'{out}/{F}', exist_ok=True)
    for s, q in zip(('', '_n', '_s'), rows): a = np.concatenate(q); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).save(f'{out}/{F}{name}{s}.png', compress_level=6)
    if F + name + '.png.mcmeta' in jar.namelist(): open(f'{out}/{F}{name}.png.mcmeta', 'wb').write(jar.read(F + name + '.png.mcmeta'))
def first(name): return np.asarray(Image.open(io.BytesIO(jar.read(F + name + '.png'))).convert('RGBA'))
def main():
    global jar, pack
    J, P, OUT, WANT = sys.argv[1:5]; jar = zipfile.ZipFile(J); pack = zipfile.ZipFile(P) if P.endswith('.zip') else P
    for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/*_.py') + glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/face_*.py')): importlib.import_module(os.path.basename(f)[:-3])
    names = sorted(n[len(F):-4] for n in jar.namelist() if n.startswith(F) and n.endswith('.png')); want = [n for n in names if re.fullmatch(WANT, n) and any(p.match(n) for p, _, _ in FACES)]; part = next((a[5:].split('/') for a in sys.argv if a.startswith('part=')), None); t = time.time(); done = []
    if part: want = want[int(part[0])::int(part[1])]
    for n in want:
        f, o = next((f, dict(o)) for p, f, o in FACES if p.match(n)); r = f(n)
        if r is None: continue
        if len(r) > 2: o.update(r[2])
        a = first(n); k = a.shape[0] // a.shape[1]; more = r[1].startswith('@@'); own = r[1][2:] if more else r[1]; cut = own.index('Mat matter('); code = book.MORE + own[:cut] + '\nfloat map(vec3 p){ ID=0; LOCAL=p; ' + r[0] + '}\n' + own[cut:]; base = o.pop('base', None); mask = o.pop('mask', False); size = o.pop('size', 256); tex = o.pop('trace', False)
        try:
            if tex and 'noplants' in sys.argv: continue
            if tex:  # a plant: light and shadow of the studio, seen from the front
                g = []
                for i in range(k):
                    im = render.bleed(render.render(code, size, 3, 48, fit=False, params=(('turn', i / k),))); al = im[..., 3]; nn = np.zeros((size, size, 4)); nn[..., 3] = 1; mm = np.zeros((size, size, 4)); mm[..., 0] = .7; mm[..., 3] = .5; g.append((im[..., :3] ** 2.2, nn, mm, al))
            else: g = [shoot(code, size, base=base, params=(('turn', i / k),)) for i in range(k)]
        except Exception as e: print('FAILED', n, str(e).replace('\n', ' ')[:900], flush=True); continue
        save(OUT, n, g, keep=(a[:a.shape[1], :, 3] > 99) * 1.0 if mask else None, **o); done.append(n)
    print(len(done), 'faces in', round(time.time() - t), 's')
    sheet = next((a for a in sys.argv[5:] if a.endswith('.png')), None)
    if sheet and done:
        c = 10; im = Image.new('RGB', (c * 200, -(-len(done) // c) * 212), (43, 45, 51)); d = ImageDraw.Draw(im); L = np.array([-.45, .55, .70])
        for i, n in enumerate(done):
            a = np.asarray(Image.open(f'{OUT}/{F}{n}.png').convert('RGBA'), float) / 255; s = a.shape[1]; a = a[:s]; b = np.asarray(Image.open(f'{OUT}/{F}{n}_n.png'), float)[:s] / 255; x, y = b[..., 0] * 2 - 1, 1 - b[..., 1] * 2; z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1)); q = np.clip(.35 + .85 * (x * L[0] + y * L[1] + z * L[2]), 0, 1.6)
            e = np.asarray(Image.open(f'{OUT}/{F}{n}_s.png'), float)[:s, :, 3] / 255; q = np.where((e < .995) & (e > .3), 1.05, q); v = Image.fromarray((np.dstack([np.clip(a[..., :3] * q[..., None], 0, 1), a[..., 3]]) * 255).astype('uint8')).resize((192, 192), Image.LANCZOS); im.paste(v, (i % c * 200, i // c * 212), v); d.text((i % c * 200 + 4, i // c * 212 + 196), n, fill='white')
        im.save(sheet)
if __name__ == '__main__': sys.modules['faces'] = sys.modules['__main__']; main()
