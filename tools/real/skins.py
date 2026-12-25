"""Real bodies as the skins of creatures and things: every point of a model looks straight inwards at a sculpture and keeps what it sees.

usage: skins.py <client jar> <blocks zip with our photos> <models.tsv> <out folder> <regex> [part=i/n] [sheet.png]
models.tsv has the boxes of all models, one per line: layer, path, number, size, and for each side four corners with x y z u v
"""
import glob, importlib, io, os, re, sys, time, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import moderngl, book, render, faces
GLOWS = [('enderdragon/dragon_eyes', 'enderdragon/dragon'), ('phantom/phantom_eyes', 'phantom/phantom'), ('enderman/enderman_eyes', 'enderman/enderman')] + [('copper_golem/copper_golem_eyes' + k, 'copper_golem/copper_golem' + k) for k in ('', '_exposed', '_weathered', '_oxidized')]; GLOWS = dict(GLOWS)  # layers that shine in the dark: only the light of the sculpture
SKINS = []; E = 'assets/minecraft/textures/entity/'
def skin(rx, layer, **o):
    """layer: name of the model, or a list of names. The design returns {regex of a part: code}, matters and maybe more options"""
    def put(f): SKINS.append((re.compile(f'(?:{rx})\\Z'), f, layer if isinstance(layer, list) else [layer], o)); return f
    return put
SHOT = '''
in vec2 uv; layout(location=0) out vec4 o0; uniform vec3 A,B,C,H; uniform float round_; uniform bool limb; uniform float deep; uniform float shine; uniform bool glowing_;
vec3 nrm(vec3 p){ vec2 e=vec2(1,-1)*.0022; return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx)); }
void main(){ vec2 t=uv*.5+.5; vec3 u=clamp((A+(B-A)*t.x+(C-A)*(1.-t.y))/H,-1.,1.); vec3 q=u*u; vec3 b=u*sqrt(max(1.-q.yzx/2.-q.zxy/2.+q.yzx*q.zxy/3.,0.)); vec3 k=vec3(round_); if(limb) k.y*=.25;
  vec3 P=mix(u,b,k)*H; vec3 N=round_>0.?normalize(sign(b)*pow(abs(b),vec3(1.5))/H):normalize(cross(B-A,C-A)); if(dot(N,P)<0.) N=-N;
  vec3 p=P+N*.42; bool ok=false; o0=vec4(0); for(int i=0;i<170;i++){ float h=map(p); if(h<.0008){ ok=true; break; } p-=N*h*.8; if(dot(P-p,N)>deep) break; }
  if(!ok) return; map(p); int id=ID; vec3 l=LOCAL; vec3 n=nrm(p); map(p); Mat m=matter(id,p,n,l); vec3 g=dot(m.n,m.n)>.1?normalize(m.n):n;
  float ao=0.,b0=map(p),sc=clamp((map(p+n*.012)-b0)/.012,.15,1.); for(int j=1;j<6;j++){ float s=.016*float(j*j); ao+=max(s-(map(p+n*s)-b0)/sc,0.)/s*.25; } ao=clamp(1.-ao,.12,1.);
  vec3 L=normalize(vec3(.25,.80,.35)+N*.8); float relief=clamp(1.+.62*(dot(g,L)-dot(N,L)),.45,1.55); float spec=pow(clamp(dot(g,normalize(L+N)),0.,1.),mix(60.,8.,m.rough))*(m.metal>.5?.55:.10*(m.coat+.3))*(1.-m.rough)*shine;
  vec3 c=m.c*relief*mix(.28,1.,ao)+spec*(m.metal>.5?m.c+.15:vec3(1))+m.glow; o0=vec4(c,1); if(glowing_) o0=vec4(m.glow,clamp(dot(m.glow,vec3(1.2)),0.,1.)); }
'''
MODELS = {}
def load(path):
    for line in open(path, encoding='utf8'):
        f = line.rstrip('\n').split('\t'); polys = [np.array(q.split(), float).reshape(4, 5) for q in f[4:] if q.strip()]; MODELS.setdefault(f[0].replace('minecraft:', ''), []).append((f[1], int(f[2]), np.array(f[3].split(), float), polys))
def shape(code, mats, base):
    ctx = render.start(); cut = mats.index('Mat matter('); text = '#version 430\n' + render.LIB + '\n' + book.MORE + EXTRA + mats[:cut] + '\nuniform vec3 size;\nfloat map(vec3 p){ ID=0; LOCAL=p; float d=9.; vec3 S=size; ' + code + ' return d; }\n' + mats[cut:] + SHOT
    try: return ctx.program(vertex_shader=render.QUAD, fragment_shader=text)
    except moderngl.Error as e: m = re.search(r'0\((\d+)\)', str(e)); raise RuntimeError(str(e)[:500] + ' >> ' + (text.split('\n')[int(m[1]) - 1][:900] if m else ''))
def paint(name, jar):
    glow = name in GLOWS; name = GLOWS.get(name, name)
    f, layers, o = next((f, l, dict(o)) for r, f, l, o in SKINS if r.match(name)); d = f(name)
    if d is None: return None
    parts, mats = d[0], d[1]
    if len(d) > 2: o.update(d[2])
    layers = o.get('layer') or layers
    old = np.asarray(Image.open(io.BytesIO(jar.read(E + name + '.png'))).convert('RGBA')); k = o.get('scale', 1024 // max(old.shape[:2]) if max(old.shape[:2]) >= 64 else 16); over = 2; h, w = old.shape[0] * k, old.shape[1] * k; ctx = render.start()
    tex = ctx.texture((w * over, h * over), 4, dtype='f4'); fbo = ctx.framebuffer([tex]); fbo.use(); fbo.clear(); ctx.disable(moderngl.BLEND); base = o.get('base'); a = np.full((2, 2, 4), .5, 'float32') if base is None else np.ascontiguousarray(faces.src(base)[::-1]); t = ctx.texture((a.shape[1], a.shape[0]), 4, a.tobytes(), dtype='f4'); t.build_mipmaps(); t.repeat_x = t.repeat_y = True; t.use(1); progs = {}; done = set()
    for layer in layers:
        up = o.get('up', False)
        for path, i, box, polys in MODELS[layer]:
            rx = next((q for q in parts if re.fullmatch(q, f'{path}:{i}') or re.fullmatch(q, path)), None)
            if rx is None: continue
            if parts[rx] not in progs: progs[parts[rx]] = shape(parts[rx], mats, base)
            prog = progs[parts[rx]]; lo = np.min([q[:, :3].min(0) for q in polys], 0); hi = np.max([q[:, :3].max(0) for q in polys], 0); size = hi - lo; mid = (lo + hi) / 2; flip = np.array([1, 1, 1]) if up else np.array([1, -1, -1]); H = np.maximum(size / 8, .001); r = o.get('round', .66); thin = min(box[3:] - box[:3]); r = 0 if thin < .9 else r * .7 if thin < 1.5 else r
            for g in polys:
                uv = g[:, 3:]; u0, v0 = uv.min(0); u1, v1 = uv.max(0)
                if u1 - u0 < 1e-6 or v1 - v0 < 1e-6: continue
                key = tuple(np.round([u0, v0, u1, v1], 4))
                if key in done: continue
                done.add(key); at = lambda u, v: (g[np.argmin(abs(uv[:, 0] - u) + abs(uv[:, 1] - v)), :3] - mid) / 4 * flip
                for n, v in (('A', at(u0, v0)), ('B', at(u1, v0)), ('C', at(u0, v1)), ('H', H), ('size', H), ('round_', r), ('limb', bool(size[1] > max(size[0], size[2]) * 1.9 and max(size[0], size[2]) <= 5.01)), ('deep', o.get('deep', 1.6)), ('shine', o.get('shine', 1.)), ('art1', 1), ('glowing_', glow), ('pixel', .002)):
                    if n in prog: prog[n] = tuple(v) if isinstance(v, np.ndarray) else v
                x0, x1 = round(u0 * w * over), round(u1 * w * over); y0, y1 = round((1 - v1) * h * over), round((1 - v0) * h * over); ctx.viewport = (x0, y0, x1 - x0, y1 - y0); q = ctx.vertex_array(prog, []); q.render(moderngl.TRIANGLES, vertices=3); q.release()
    a = np.frombuffer(fbo.read(components=4, dtype='f4'), 'float32').reshape(h * over, w * over, 4)[::-1]; al = a[..., 3:]; sm = lambda q: q.reshape(h, over, w, over, -1).mean((1, 3)); al2 = sm(al); c = sm(a * al)[..., :3] / np.maximum(al2, 1e-3)
    for q in list(progs.values()) + [tex, fbo, t]: q.release()
    if glow: return np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), np.clip(al2, 0, 1)]).astype('float32')
    r = np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), al2 > .5]).astype('float32'); return under(name, r) if o.get('over') else r
def under(name, a):
    """where nothing was sculpted, the picture we had before stays"""
    f = '\\\\?\\' + os.path.abspath(f'graphics-mod/src/pack/{E}{name}.png').replace('/', '\\')
    if not os.path.exists(f): return a
    b = np.asarray(Image.open(f).convert('RGBA').resize((a.shape[1], a.shape[0]), Image.LANCZOS), 'float32') / 255; return np.where(a[..., 3:] > .5, a, np.dstack([b[..., :3], b[..., 3] > .5]))
def finish(a):
    c = faces.fill(a[..., :3], a[..., 3]); return Image.fromarray((np.dstack([c, a[..., 3]]).clip(0, 1) * 255 + .5).astype('uint8'))
EXTRA = '''
vec3 ph(vec3 p,vec3 n,float s){ vec3 w=abs(n); return w.y>max(w.x,w.z)?photo(p.xz*s):w.x>w.z?photo(p.zy*s):photo(p.xy*s); }
Mat photo_(vec3 p,vec3 n,float s,vec3 c,float r){ return plain(ph(p,n,s)*c,r,n); }
float folds(vec3 p,float s){ return .030*(fbm3(vec3(p.x*3.2,p.y*1.1,p.z*3.2)*s)-.5)+.012*sin(p.x*9.*s+3.*noise(p*vec3(2.,1.,2.)*s)); }
float weave(vec3 p){ return .0015*(sin(p.x*150.)*sin(p.y*150.)); }
// the head of a person: skin 1, eyes 2, lips and the inside of the mouth 3
float person(vec3 p,float d,float gaunt,float open,float nose){ vec3 q=vec3(abs(p.x),p.yz);
 float s=su(egg(p-vec3(0,.16,-.08),vec3(.97,.90,1.0)),box(p-vec3(0,-.46,.12),vec3(.60-.10*gaunt,.50,.66),.32),.28);
 s=su(s,egg(q-vec3(.34,.30,.84),vec3(.34,.10,.20)),.10); s=su(s,egg(q-vec3(.52,-.12,.74),vec3(.22,.14,.20)),.16);
 s=ss(s,egg(q-vec3(.36,.10,1.06),vec3(.24,.15+.03*gaunt,.26)),.09); s=ss(s,egg(q-vec3(.62,-.46,.95),vec3(.22,.25,.22+.18*gaunt)),.16);
 float lid=ball(q-vec3(.36,.09,.76),.205); float gap=abs(p.y-.085)-.075*sqrt(max(1.-pow((q.x-.36)/.19,2.),0.)); s=su(s,max(lid,-max(gap,.70-p.z)),.025);
 if(nose>0.){ s=su(s,cone(p,vec3(0,.12,.90),vec3(0,-.22,1.10),.055,.125*nose),.07); s=su(s,egg(q-vec3(.10,-.24,.99),vec3(.075,.06,.09)),.04); s=ss(s,ball(q-vec3(.055,-.31,1.06),.035),.02); }
 float my=p.y+.53+.05*p.x*p.x; s=su(s,egg(p-vec3(0,-.46,.86),vec3(.27,.045,.10)),.05); s=su(s,egg(p-vec3(0,-.61,.84),vec3(.24,.055,.10)),.05); s=ss(s,max(egg(vec3(p.x,my,p.z-.95),vec3(.27,.02+.10*open,.30)),-9.),.03);
 s=su(s,egg(p-vec3(0,-.84,.66),vec3(.22,.14,.16)),.12); float ear=max(egg(q-vec3(.99,.02,-.05),vec3(.10,.24,.15)),-egg(q-vec3(1.07,.03,.0),vec3(.06,.16,.08))); s=su(s,ear,.05);
 d=part(d,s*.8,1,p); d=part(d,ball(q-vec3(.36,.09,.76),.180),2,vec3((q.x-.36),p.y-.09,p.z)); if(open>.2) for(int i=0;i<2;i++){ float sy=float(i)*2.-1.; float tx=mod(p.x+.045,.09)-.045; d=part(d,max(box(vec3(tx,p.y+.53+sy*(.052*open+.03),p.z-.80),vec3(.036,.05,.05),.02),abs(p.x)-.24),4,p); } return d; }
Mat eye(vec3 l,vec3 n,vec3 iris,float dead){ float r=length(l.xy); vec3 c=mix(vec3(.72,.68,.62),vec3(.42,.10,.06),.35*smoothstep(.10,.18,r)*noise(l*60.)); c=mix(c,iris*(.5+noise(vec3(atan(l.y,l.x)*8.,r*20.,1.))),smoothstep(.088,.080,r)); c=mix(c,vec3(.005),smoothstep(.040,.034,r)*(1.-dead)); c=mix(c,vec3(.55,.56,.50),dead*.6); c+=.75*smoothstep(.028,.016,length(l.xy-vec2(-.035,.04))); Mat m=plain(c,.08,n); m.coat=1.; return m; }
Mat rot_(vec3 p,vec3 n,vec3 c,float bad){ float f=fbm(p*3.2),g=fbm(p*9.+3.); vec3 k=c*(.55+.8*g); k=mix(k,vec3(.18,.035,.02),bad*smoothstep(.56,.70,f)); k=mix(k,c*.35,.6*smoothstep(.60,.75,fbm(p*5.+9.))); vec2 z=cells(p*34.); return plain(k*(.8+.3*smoothstep(0.,.3,z.y-z.x)),.62,rough3(n,p,26.,.28)); }
Mat bone_(vec3 p,vec3 n,vec3 c){ float cr=smoothstep(.030,.0,abs(fbm(p*2.6+4.)-.5))*.5; float pit=smoothstep(.62,.75,noise(p*26.)); vec3 k=c*(.62+.55*fbm(p*4.))*(1.-.40*cr)*(1.-.22*pit); k=mix(k,c*vec3(.55,.42,.28),.55*smoothstep(.45,.75,fbm(p*2.+1.))); return plain(k,.60,rough3(n,p,18.,.16)); }
Mat rag(vec3 p,vec3 n,vec3 c,float dirt){ float w=.80+.25*sin(p.x*120.+sin(p.y*7.))*sin(p.y*120.+sin(p.x*9.)); vec3 k=c*w*(.70+.55*fbm(p*3.)); k=mix(k,vec3(.10,.075,.045)*(.5+fbm(p*8.)),dirt*smoothstep(.42,.72,fbm(p*2.2+7.))); return plain(k,.92,rough3(n,p,40.,.20)); }
float hands(vec3 p,vec3 S,float d,int id){ vec3 q=p+vec3(0,S.y-.16,0); float s=box(q,vec3(S.x*.92,.20,S.z*.92),.14); for(int i=0;i<3;i++){ float x=(float(i)-1.)*S.z*.46; s=ss(s,length(vec2(p.z-x,(p.y+S.y-.02)*.5))-.022,.03); } return part(d,s,id,p); }
'''
def main():
    J, P, M, OUT, WANT = sys.argv[1:6]; jar = zipfile.ZipFile(J); faces.pack = zipfile.ZipFile(P); load(M)
    for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/skin_*.py')): importlib.import_module(os.path.basename(f)[:-3])
    want = [n for n in sorted(x[len(E):-4] for x in jar.namelist() if x.startswith(E) and x.endswith('.png')) if re.fullmatch(WANT, n) and any(r.match(GLOWS.get(n, n)) for r, _, _, _ in SKINS)]; part = next((a[5:].split('/') for a in sys.argv if a.startswith('part=')), None); t = time.time(); made = []
    if part: want = want[int(part[0])::int(part[1])]
    for n in want:
        try: a = paint(n, jar)
        except Exception as e: print('FAILED', n, type(e).__name__, str(e).replace('\n', ' ')[:900], flush=True); continue
        if a is None: continue
        im = finish(a); f = '\\\\?\\' + os.path.abspath(f'{OUT}/{E}{n}.png'); os.makedirs(os.path.dirname(f), exist_ok=True); im.save(f.replace('/', '\\'), compress_level=6); made.append((n, im))
        if E + n + '.png.mcmeta' in jar.namelist(): open(f.replace('/', '\\') + '.mcmeta', 'wb').write(b'{"villager": {"hat": "none"}}\n' if re.match('villager/(type|profession)/', n) else jar.read(E + n + '.png.mcmeta'))  # with a hat, the game would leave out the face of the land
    print(len(made), 'skins in', round(time.time() - t), 's')
    sheet = next((a for a in sys.argv[6:] if a.endswith('.png')), None)
    if sheet and made:
        c = min(4, len(made)); o = Image.new('RGB', (c * 480, -(-len(made) // c) * 492), (70, 110, 70)); d = ImageDraw.Draw(o)
        for i, (n, im) in enumerate(made): q = im.copy(); q.thumbnail((472, 472), Image.LANCZOS); o.paste(q, (i % c * 480, i // c * 492), q); d.text((i % c * 480 + 4, i // c * 492 + 476), n, fill='white')
        o.save(sheet)
if __name__ == '__main__': sys.modules['skins'] = sys.modules['__main__']; main()
