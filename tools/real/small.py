"""Torches with a wrapped head and a living flame, the brewing stand, lanterns, the heavy core and the cage of the spawner.

usage: small.py <client jar> <out folder> [regex]
"""
import io, json, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import book, render, faces
from book import matters
J, OUT = sys.argv[1:3]; WANT = sys.argv[3] if len(sys.argv) > 3 else '.*'; jar = zipfile.ZipFile(J); faces.jar = jar; N = 256; T = 'assets/minecraft/textures/block/'; os.makedirs(f'{OUT}/{T}', exist_ok=True); os.makedirs(f'{OUT}/assets/minecraft/models/block', exist_ok=True)
C = book.MORE + 'Mat jar_(vec3 p,vec3 n,vec3 c){ Mat m=plain(c,.05,n); m.coat=1.; return m; }\nfloat tw(vec3 p,float r){ float a=atan(p.z,p.x); return length(p.xz)-r-.012*sin(p.y*46.+a*2.)-.006*noise(p*30.); }\n'
def body(code, m, size=N): return render.render(C + 'float map(vec3 p){ ID=0; LOCAL=p; float d=9.; ' + code + ' return d; }\n' + matters(m), size, 3, 64)
def X(px): return px / 8 - 1
def store(n, frames, glow=None, time=2):
    """frames: pictures with alpha; glow: how much each point shines"""
    c = np.concatenate(frames); h, w = c.shape[:2]; g = np.zeros((h, w)) if glow is None else np.concatenate(glow); im = render.bleed(c)
    Image.fromarray((np.dstack([im[..., :3], c[..., 3]]).clip(0, 1) * 255 + .5).astype('uint8')).save(f'{OUT}/{T}{n}.png')
    l = nd.gaussian_filter(im[..., :3].mean(2), 1.2); gy, gx = np.gradient(l); z = np.dstack([.5 - gx * 5, .5 - gy * 5, np.ones((h, w)), np.ones((h, w))]).clip(0, 1); Image.fromarray((z * 255).astype('uint8')).save(f'{OUT}/{T}{n}_n.png')
    Image.fromarray((np.dstack([np.full((h, w), .35), np.full((h, w), 10 / 255), np.zeros((h, w)), np.where(g > .02, g * .98, 1)]).clip(0, 1) * 255).astype('uint8')).save(f'{OUT}/{T}{n}_s.png')
    if len(frames) > 1: json.dump({'animation': {'frametime': time, 'interpolate': False}}, open(f'{OUT}/{T}{n}.png.mcmeta', 'w'))
def flame(k, frames, colors, cx=8, base=8.2, top=.4, wide=2.5):
    r = np.random.default_rng(7); L = 128; field = sum(nd.gaussian_filter(r.standard_normal((L, L)), s, mode='wrap') * s * w for s, w in ((9, 1.2), (4.5, .6), (2.2, .3))); t = k / frames; y, x = (np.mgrid[0:N, 0:N] + .5) / N * 16
    def f(px, py): return nd.map_coordinates(field, [py % L, px % L], order=1, mode='grid-wrap')
    up = (base - y) / (base - top); side = f(x * 9 + 40, y * 6 + t * L) * .55; bend = f(np.full_like(x, 11.), y * 4 + t * L) * 1.1 * np.clip(up, 0, 1); u = (x - cx - bend) / wide
    shape = np.where(up > 0, np.sqrt(np.clip(up + .06, 0, 1)) * (1 - np.clip(up, 0, 1)) ** .75 * 1.55, 0) + side * .95 * np.clip(up * 2, 0, 1); heat = np.clip((shape - abs(u)) * 1.45, 0, 1) * (up > -.04); heat = nd.gaussian_filter(heat, .8)
    stops = np.array(colors, float); q = np.clip(heat * 1.02, 0, 1) ** 1.15 * (len(stops) - 1); i = np.minimum(q.astype(int), len(stops) - 2); w = (q - i)[..., None]; c = stops[i] * (1 - w) + stops[i + 1] * w; return c, (heat > .10).astype(float), np.clip(.45 + heat, 0, 1) * (heat > .10)
FIRE = dict(torch=[(.55, .06, .0), (.95, .32, .02), (1, .66, .12), (1, .90, .50), (1, .98, .86)], soul_torch=[(.0, .10, .35), (.02, .40, .75), (.15, .75, .95), (.62, .95, 1), (.93, 1, 1)], copper_torch=[(.0, .22, .06), (.10, .58, .18), (.35, .88, .35), (.75, 1, .62), (.97, 1, .90)])
STICK = 'd=part(d,length((p.xz-vec2(.010*sin(p.y*5.),0))*1.)-.100-.012*noise(p*vec3(14.,3.,14.))+max(p.y-.0,0.),2,p); d=max(d,p.y-.05); vec3 h=p-vec3(0,.05,0); '
RAG = 'd=part(d,max(length(h.xz)-.150-.022*sin(h.y*42.+atan(h.z,h.x)*1.)-.018*noise(h*12.),abs(h.y)-.17)*.8,1,h); d=part(d,ring(rz(h+vec3(0,.14,0),.12),.140,.024),3,h); '
def shape(name, elements, **more): json.dump({'ambientocclusion': False, 'textures': {'particle': '#torch'}, 'elements': elements, **more}, open(f'{OUT}/assets/minecraft/models/block/{name}.json', 'w'), indent=1)
def torches():
    for n in ('torch', 'soul_torch', 'copper_torch'):
        b = body(STICK + RAG, {1: 'rag_' if 0 else 'cloth(p*.8,n,mix(vec3(.055,.040,.028),vec3(.012),smoothstep(-.12,.14,l.y)))' if n != 'copper_torch' else 'steel(p,n,vec3(.55,.21,.095),.5)', 2: 'wood(p*1.4,n,vec3(.27,.15,.065))' if n != 'soul_torch' else 'wood(p*1.4,n,vec3(.17,.10,.06))', 3: 'wood(p*3.,n,vec3(.42,.30,.16))'}); fr, gl = [], []
        for k in range(12):
            c, a, g = flame(k, 12, FIRE[n]); al = np.maximum(b[..., 3], a); o = np.where((a > 0)[..., None], c, b[..., :3]); fr.append(np.dstack([o, al])); gl.append(g)
        store(n, fr, [np.max(gl, 0)] * 12)
    for n, on in (('redstone_torch', 1), ('redstone_torch_off', 0)):
        code = STICK + 'd=part(d,max(length(h.xz)-.135,abs(h.y+.10)-.07),3,h); vec3 g=p-vec3(0,.24,0); vec3 k=vec3(abs(g.x),g.y,abs(g.z)); d=part(d,max(max(k.x*.866+k.z*.5,k.z)-.125+max(g.y-.06,0.)*.55,abs(g.y)-.27)*.8,1,g); for(int i=0;i<3;i++){ float t=float(i)*2.1+.4; vec3 e=rz(ry(g+vec3(0,.16,0),t),.55); vec3 q=vec3(abs(e.x),e.y,abs(e.z)); d=part(d,max(max(q.x*.866+q.z*.5,q.z)-.060+max(e.y-.12,0.)*.5,abs(e.y-.10)-.17)*.8,1,e); } '
        b = body(code, {1: 'glowing(gem(vec3(.45,.008,.004),n,.2),vec3(.62,.018,.010)*(.45+.55*smoothstep(.12,.0,length(l.xz))))' if on else 'gem(vec3(.16,.006,.006),n,.1)', 2: 'wood(p*1.4,n,vec3(.27,.15,.065))', 3: 'steel(p,n,vec3(.42,.40,.36),.5)'}); red = (b[..., 0] > b[..., 1] * 2.6) & (b[..., 0] > .35); store(n, [b], [red * .95] if on else None)
    for name, dx, dy, rot in (('template_torch', 0, 0, None), ('template_torch_wall', -8, 3.5, {'origin': [0, 3.5, 8], 'axis': 'z', 'angle': -22.5})):
        def el(a, b, f, light=0, flat=False):
            e = {'from': [a[0] + dx, a[1] + dy, a[2]], 'to': [b[0] + dx, b[1] + dy, b[2]], 'shade_direction_override': 'up', 'faces': {s: {'uv': u, 'texture': '#torch'} for s, u in f.items()}}
            if rot: e['rotation'] = rot
            if light: e['light_emission'] = light
            return e
        side = lambda u: {s: u for s in ('north', 'east', 'south', 'west')}; stick = el((7.2, 0, 7.2), (8.8, 7, 8.8), {**side([7.2, 9, 8.8, 16]), 'down': [7.2, 13, 8.8, 14.6]}); head = el((6.8, 6.6, 6.8), (9.2, 7.75, 9.2), {**side([6.8, 8.25, 9.2, 9.4]), 'up': [7.2, 8.3, 8.8, 9.2], 'down': [7.2, 8.3, 8.8, 9.2]})
        fl = [el((4.5, 7.7, 8), (11.5, 16, 8), {'north': [4.5, 0, 11.5, 8.3], 'south': [4.5, 0, 11.5, 8.3]}, 15), el((8, 7.7, 4.5), (8, 16, 11.5), {'east': [4.5, 0, 11.5, 8.3], 'west': [4.5, 0, 11.5, 8.3]}, 15)]; shape(name, [stick, head] + fl)
        gem = [el((5.5, 7, 8), (10.5, 12.5, 8), {'north': [5.5, 3.5, 10.5, 9], 'south': [5.5, 3.5, 10.5, 9]}, 12), el((8, 7, 5.5), (8, 12.5, 10.5), {'east': [5.5, 3.5, 10.5, 9], 'west': [5.5, 3.5, 10.5, 9]}, 12), el((7, 7, 7), (9, 10.6, 9), {**side([7, 5.4, 9, 9]), 'up': [7.4, 5, 8.6, 6]}, 12)]
        shape(name.replace('torch', 'redstone_torch'), [stick] + gem); shape(name + '_unlit', [stick] + [{k: v for k, v in g.items() if k != 'light_emission'} for g in gem])
def stand():
    bottle = 'vec3 b=p-vec3(-.62,-.32,0); float s=su(ball(b,.255),cyl(b-vec3(0,.34,0),.075,.16,.02),.10); s=min(s,ring(b-vec3(0,.49,0),.080,.026)); d=part(d,s,b.y<.06?4:5,b); d=part(d,cyl(b-vec3(0,.56,0),.062,.07,.02),6,b); '
    arm = '{ float ar=length(vec2(bez(p.xy,vec2(.0,.62)*vec2(%s,1.),vec2(.72*%s,.78),vec2(.62*%s,.30)),p.z))-.040; d=part(d,ar,2,p); d=part(d,ring(p-vec3(.62*%s,.30,0),.105,.028),2,p); d=part(d,length(vec2(bez(p.xy,vec2(0),vec2(.30*%s,.05),vec2(.26*%s,.40)),p.z))-.022,2,p); } '
    a = lambda s: arm % ((s,) * 6)
    b = body('d=part(d,length(p.xz)-.085-.014*sin(p.y*17.+atan(p.z,p.x)),1,p); for(int i=0;i<3;i++) d=part(d,ring(p-vec3(0,-.55+.62*float(i),0),.10,.034),2,p); d=part(d,ball(p-vec3(0,.90,0),.095),2,p); ' + a('-1.') + a('1.') + bottle, {1: 'glowing(steel(p,n,vec3(.95,.55,.10),.4),vec3(.75,.30,.02)*(.35+.5*smoothstep(.4,.7,fbm(p*5.))))', 2: 'steel(p,n,vec3(.20,.19,.19),.7)', 4: 'jar_(p,n,vec3(.55,.03,.05)*(.7+.6*smoothstep(-.2,.1,l.y)))', 5: 'jar_(p,n,vec3(.62,.70,.74))', 6: 'cork(p,n)'}); g = (b[..., 0] > .75) & (b[..., 2] < .45) & (b[..., 3] > .5); g[:, :100] = False; g[:, 156:] = False; store('brewing_stand', [b], [g * .5])
def seen(n, code, m, keep, size=N):
    mm = C + ''; g = faces.shoot(mm + '\nfloat map(vec3 p){ ID=0; LOCAL=p; float d=9.; ' + code + ' return d; }\n' + matters(m), size); faces.save(OUT, n, [g], keep=keep)
def lanterns():
    for n, metal, light in (('lantern', 'vec3(.16,.165,.18)', '1.,.62,.16'), ('soul_lantern', 'vec3(.16,.165,.18)', '.20,.85,1.'), ('copper_lantern', 'vec3(.50,.19,.09)', '.45,1.,.45'), ('exposed_copper_lantern', 'vec3(.35,.18,.12)', '.45,1.,.45'), ('weathered_copper_lantern', 'vec3(.15,.27,.20)', '.45,1.,.45'), ('oxidized_copper_lantern', 'vec3(.075,.29,.22)', '.45,1.,.45')):
        if T + n + '.png' not in jar.namelist(): continue
        a = faces.first(n); a = a[:a.shape[1]]; keep = (a[..., 3] > 99) * 1.; k = (np.array([0, 6, 2, 9]) / 8 - 1)
        code = 'float d1=p.z-.45; vec2 c=vec2(p.x+.625,p.y-.3125); vec2 t=vec2(p.x+.625,p.y+.5); vec2 u=vec2(p.x+.625,p.y-.875); if(p.x<-.24&&p.y<.76&&p.y>-.13){ float f=-box2(c,vec2(.27,.33),.04); f=min(f,abs(c.x)-.022); d=part(d,max(f,p.z-.72),1,p); d=part(d,p.z-.30,4,vec3(c,0)); vec2 r=abs(c)-vec2(.32,.38); d=part(d,max(length(r)-.030,p.z-.76),3,p); } else if(p.y<=-.13&&p.x<-.24){ d=part(d,p.z-.50-.10*smoothstep(.40,.0,max(abs(t.x),abs(t.y))),1,p); d=part(d,max(-box2(t,vec2(.30),.04),p.z-.70),1,p); } else if(p.y>=.76&&p.x<-.24){ d=part(d,p.z-.60+.6*abs(u.y),1,p); } else { d=part(d,p.z-.45-.12*cos(p.x*9.)*cos(p.y*9.),3,p); }'
        seen(n, code, {1: f'steel(p,n,{metal},.7)', 3: f'steel(p,n,{metal}*1.5,.5)', 4: f'glowing(plain(vec3(.05),.1,vec3(0,0,1)),vec3({light})*(.30+.85*smoothstep(.34,.02,length(l.xy*vec2(1.35,.85)+vec2(0,.05))))+vec3(1.)*.35*smoothstep(.14,.02,length(l.xy*vec2(1.6,.8)+vec2(0,.05))))'}, keep)
def others():
    a = faces.first('heavy_core')
    seen('heavy_core', 'vec2 c=p.x<0.&&p.y<0.?vec2(-.5,-.5):p.x<0.?vec2(-.5,.5):vec2(.5,.5); vec2 q=p.xy-c; vec2 b=abs(q); float m_=max(b.x,b.y); d=part(d,box(vec3(q,p.z-.40),vec3(.49,.49,.30),.05)+.008*fbm3(p*8.),1,p); d=part(d,max(-box2(q,vec2(.33),.04),box(vec3(q,p.z-.46),vec3(.48,.48,.34),.04)),2,p); d=part(d,max(length(b-.405)-.040,abs(p.z-.80)-.045),3,p); d=part(d,length(vec2(length(q)-.17,p.z-.70))-.050,3,p); d=part(d,egg(vec3(q,p.z-.68),vec3(.12,.12,.09)),4,p);', {1: 'steel(p,n,vec3(.085,.090,.105),.8)', 2: 'steel(p,n,vec3(.15,.155,.175),.7)', 3: 'steel(p,n,vec3(.30,.31,.34),.5)', 4: 'steel(p,n,vec3(.045,.048,.06),.4)'}, (a[..., 3] > 99) * 1.)
    g = body('vec2 b=abs(p.xy); float fr=max(-box2(p.xy,vec2(.84),.04),box(p,vec3(.99,.99,.10),.03)); d=part(d,fr,1,p); for(int i=0;i<4;i++){ float x=-.54+.36*float(i); d=part(d,max(length(vec2(p.x-x+.012*sin(p.y*20.),p.z))-.050,b.y-.9),2,p); d=part(d,max(length(vec2(p.y-x,p.z-.05))-.040,b.x-.9),2,p); } d=part(d,max(length(b-.915)-.045,p.z-.13),3,p);', {1: 'steel(p,n,vec3(.075,.085,.105),.8)', 2: 'steel(p,n,mix(vec3(.10,.11,.13),vec3(.16,.07,.035),smoothstep(.55,.7,fbm(p*4.))),.8)', 3: 'steel(p,n,vec3(.25,.26,.28),.5)'}); store('spawner', [g])
for f in (torches, stand, lanterns, others):
    if re.fullmatch(WANT, f.__name__): f(); print(f.__name__)
