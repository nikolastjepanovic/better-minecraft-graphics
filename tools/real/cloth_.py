"""Bundles, cushions, candles, books, paper, signs of clay and stone, records, eggs of creatures."""
from book import *
import book, colorsys, io, math, os, sys, zipfile
import numpy as np
@thing('(\\w+_)?bundle(_open_(back|front))?')
def bundle(n):
    c = color_of(n) or (.30, .135, .055); half = n.rsplit('_', 1)[-1] if '_open_' in n else ''
    body = 'float s=egg(q-vec3(0,-.30,0),vec3(.70,.60,.60)); s=su(s,cone(q,vec3(0,-.1,0),vec3(0,.42,0),.42,.20),.25); float a=atan(q.z,q.x); s+=.022*sin(a*11.+3.*noise(q*2.))*smoothstep(-.5,.35,q.y); '
    if not half: g = body + 'float nk=max(length(q.xz)-.17-.03*sin(a*11.),abs(q.y-.45)-.05); s=su(s,nk,.05); float fl=length(vec2(length(q.xz)-.0,0.))-(.15+.42*max(q.y-.46,0.)+.05*sin(a*7.)); fl=max(abs(fl)-.022,abs(q.y-.64)-.18); s=min(s,fl); d=part(d,s*.7,1,q); d=part(d,ring(q-vec3(0,.46,0),.205,.034),2,q); d=part(d,stick(q,vec3(.12,.44,.17),vec3(.30,.10,.42),.026),2,q); d=part(d,stick(q,vec3(.05,.44,.19),vec3(.10,.04,.50),.026),2,q); d=part(d,ball(q-vec3(.31,.08,.43),.045),2,q);'
    else: g = body + 'float R=.50+.10*sin(a*5.)*.3; float rim=max(abs(length(q.xz)-(.40+.25*max(q.y,0.)))-.030,abs(q.y-.22)-.30); s=max(s,q.y-.16); s=max(abs(s)-.03,-9.); s=min(s,rim); d=part(d,s*.7,1,q); d=part(d,ring(q-vec3(0,.10,0),.47,.03),2,q); if(ID>0&&q.z' + ('>' if half == 'back' else '<') + '.0*q.x+.0) { if(q.y>' + ('-.02' if half == 'back' else '9.') + ') ID=99; } '
    if half == 'back': return 'float d=9.; vec3 q=rx(p,.35); ' + g.replace('if(ID>0&&q.z>.0*q.x+.0) { if(q.y>-.02) ID=99; }', 'if(q.z>.05) ID=99;') + ' return d;', matters({1: f'leather(l,n,{v3(np.array(c) * .8)})', 2: 'cloth(l,n,vec3(.55,.42,.22))'})
    if half == 'front': return 'float d=9.; vec3 q=rx(p,.35); ' + g.replace('if(ID>0&&q.z<.0*q.x+.0) { if(q.y>9.) ID=99; }', 'if(q.z<=.05) ID=99;') + ' return d;', matters({1: f'leather(l,n,{v3(np.array(c) * .8)})', 2: 'cloth(l,n,vec3(.55,.42,.22))'})
    return 'float d=9.; vec3 q=ry(p,.2); q.y+=.05; ' + g + ' return d;', matters({1: f'leather(l,n,{v3(np.array(c) * .8)})', 2: 'cloth(l,n,vec3(.55,.42,.22))'})
@thing('(\\w+)_cushion')
def cushion(n): c = v3(color_of(n)); return 'float d=9.; vec3 q=ry(rx(p*1.28,.52),.5); vec3 e=abs(q); float b=max(1.-.55*pow(e.x/.86,3.)-.55*pow(e.z/.86,3.),0.); float s=max(max(e.x,e.z)-.84+.10*(1.-max(e.x,e.z)/.86*min(e.x,e.z)/.86)*step(.0,1.)*.5,abs(q.y)-.40*sqrt(b)*(.80+.2*smoothstep(0.,.25,length(q.xz))))*.6-.02; s-=.010*noise(q*9.); d=part(d,s,1,q); float w=max(e.x,e.z); d=part(d,length(vec2(w-.82+.05*(1.-min(e.x,e.z)/.82),q.y))-.036,2,q); d=part(d,ball(q-vec3(0,.33,0),.06),2,q); for(int i=0;i<1;i++){ vec3 k=e-vec3(.82,0,.82); d=part(d,cone(k,vec3(0),vec3(.07,-.10,.07),.045,.06)*.8,3,q);} return d;', matters({1: f'cloth(l.xzy,n,{c})', 2: f'cloth(l*2.,n,{c}*.55)', 3: f'hair(l,n,vec3(.62,.46,.20))'})
@thing('(\\w+_)?candle')
def candle(n):
    c = color_of(n) or (.80, .62, .38); return 'float d=9.; vec3 q=rx(p,.18); float a=atan(q.z,q.x); float s=max(length(q.xz)-.27-.012*sin(a*5.+q.y*3.),abs(q.y+.18)-.72); s=ss(s,egg(q-vec3(0,.56,0),vec3(.20,.07,.20)),.05); for(int i=0;i<5;i++){ float b=float(i)*1.3; float L=.15+.32*h11(float(i)*2.3); vec3 e=q-vec3(cos(b)*.275,.50,sin(b)*.275); s=su(s,stick(e,vec3(0),vec3(0,-L,0),.038),.05);} s=min(s,cyl(q-vec3(0,-.86,0),.40,.035,.03)); d=part(d,s*.8,1,q); d=part(d,cone(q,vec3(0,.45,0),vec3(.03,.78,0),.022,.017),2,q); return d;', matters({1: f'wax(l,n,{v3(c)})', 2: 'plain(vec3(.03,.025,.02),.9,n)'})

BOOKG = 'vec3 q=ry(rx(p,.72),.62); d=part(d,box(q-vec3(.02,0,0),vec3(.60,.13,.80),.015),2,q); float cv=max(box(q,vec3(.66,.185,.86),.03),-box(q-vec3(.12,0,0),vec3(.66,.135,1.2),.005)); d=part(d,cv,1,q); d=part(d,max(length((q.xy-vec2(-.60,0))*vec2(1.2,1.))-.19,abs(q.z)-.86)*.8,1,q); for(int i=0;i<4;i++){ vec3 e=vec3(abs(q.x-.02)-.56,abs(q.y)-.17,abs(q.z)-.76); d=part(d,box(e,vec3(.085,.035,.085),.015),3,q);} for(int i=-1;i<2;i++) d=part(d,max(length((q.xy-vec2(-.60,0))*vec2(1.2,1.))-.215,abs(q.z-.45*float(i))-.035)*.8,3,q);'
@thing('book|enchanted_book|writable_book|written_book|knowledge_book')
def books(n):
    c = {'book': 'vec3(.20,.085,.035)', 'enchanted_book': 'vec3(.26,.035,.24)', 'writable_book': 'vec3(.15,.045,.025)', 'written_book': 'vec3(.09,.05,.22)', 'knowledge_book': 'vec3(.05,.20,.05)'}[n]
    x = ''
    if n == 'enchanted_book': x = 'd=part(d,length(vec2(length((q.xz-vec2(.04,0)))-.30,q.y-.187))-.018,4,q); d=part(d,length(vec2(abs(q.x-.04)*.866+abs(q.z)*.5-.20,q.y-.187))-.014,4,q);'
    if n == 'writable_book': x = 'vec3 f=rz(p-vec3(.36,.30,.55),-.65); d=part(d,max(max(abs(f.x-.10*f.y*f.y)-.11*smoothstep(-.35,.0,f.y)*sqrt(clamp((.62-f.y)/.7,0.,1.)),abs(f.z)-.012),abs(f.y)-.62)*.6,5,f); d=part(d,stick(f,vec3(0,-.68,0),vec3(.03,.5,0),.018),6,f);'
    if n in ('written_book', 'knowledge_book'): x = 'd=part(d,box(q-vec3(.04,.185,-.2),vec3(.34,.012,.16),.01),3,q); d=part(d,box(q-vec3(.04,.19,.92),vec3(.05,.01,.16),.005),7,q);'
    return f'float d=9.; {BOOKG} {x} return d;', matters({1: f'leather(l,n,{c})', 2: 'pages(l,n)', 3: 'steel(l,n,vec3(.80,.60,.28),.35)', 4: 'glowing(gold(l,n),vec3(.6,.15,.9)*.8)', 5: 'hair(l,n,vec3(.86,.85,.82))', 6: 'bone(l,n,vec3(.75,.68,.55))', 7: 'cloth(l,n,vec3(.55,.03,.03))'})
book.MORE += '''
Mat pages(vec3 p,vec3 n){ float s=.5+.5*sin(p.y*230.+3.*noise(p*9.)); return plain(vec3(.80,.70,.50)*(.55+.5*s)*(.85+.25*fbm(p*5.)),.9,normalize(n+vec3(0,.35*cos(p.y*230.),0))); }
Mat vinyl(vec3 p,vec3 n,vec3 c){ float r=length(p.xz); float g=sin(r*330.); vec3 t=normalize(vec3(p.x,0,p.z)+1e-4); Mat m=plain(r<.34?c*(.85+.2*noise(p*40.)):vec3(.011),r<.34?.6:.10,r<.34?n:normalize(n+t*g*.16*step(.0,sin(r*24.)+.92))); m.coat=r<.34?.3:1.; if(r>.10&&r<.335){ float w=step(.93,abs(sin(r*85.)))*step(.2,noise(vec3(atan(p.z,p.x)*6.,r*30.,1.))); m.c*=1.-.6*w; } return m; }
Mat old(vec3 p,vec3 n,vec3 c,float ink,vec3 k){ float e=fbm(p*3.); vec3 b=c*(.62+.6*e)*(.92+.12*noise(p*90.)); b*=mix(1.,.55,smoothstep(.62,.95,max(abs(p.x),abs(p.y)))); return plain(mix(b,k*(.7+.5*noise(p*40.)),ink),.88,rough3(n,p,7.,.14)); }
'''
@thing('paper')
def paper(n): return 'float d=9.; for(int i=0;i<3;i++){ vec3 q=ry(rx(rz(p,.25-.12*float(i)),-.45),.35); float z=q.z+.10*float(i)-.05*sin(q.x*3.+float(i))-.10*smoothstep(.35,.9,q.x+q.y)*(q.x+q.y); d=part(d,max(box2(q.xy,vec2(.60,.80),.01),abs(z)-.008)*.8,1,q); } return d;', matters({1: 'paper(l,n,vec3(.88,.86,.80))'})
SHEET = 'vec3 q=ry(rx(p,-.22),.18); float z=q.z-.05*sin(q.x*3.2+.5)-.05*cos(q.y*2.8); float o=box2(q.xy,vec2(.86,.84),.03)+.05*(fbm3(vec3(q.xy*7.,3.))-.45); d=part(d,max(o,abs(z)-.014)*.7,1,q); '
ROLL = 'd=part(d,(length(vec2(q.y-.86,q.z-.03))-.085)*.8+max(abs(q.x)-.86,0.),2,q); d=part(d,(length(vec2(q.y+.86,q.z-.03))-.085)*.8+max(abs(q.x)-.86,0.),2,q);'
def dark_marks(n, inner=.60):
    """where the drawing of the game shows something on paper, as a soft mask"""
    return 'float lum=dot(texture(art,l.xy*%s*.5+.5).rgb,vec3(.33)); ' % inner
@thing('map|filled_map|\\w+_map')
def maps(n):
    if n == 'map': m = 'old(l,n,vec3(.66,.52,.32),smoothstep(.02,.008,abs(fract(l.x*3.)-.5)*.33)*.12+smoothstep(.02,.008,abs(fract(l.y*3.)-.5)*.33)*.12,vec3(.2,.1,.04))'; return f'float d=9.; {SHEET} {ROLL} return d;', matters({1: m, 2: 'old(l*.5,n,vec3(.66,.52,.32),0.,vec3(0))'})
    if n == 'filled_map': m = 'old(l,n,mix(vec3(.62,.50,.32),fbm(l*2.4+4.)>.50?vec3(.20,.34,.11):vec3(.12,.27,.40),smoothstep(.70,.64,max(abs(l.x),abs(l.y)))),max(smoothstep(.022,.006,abs(fbm(l*2.4+4.)-.50)),smoothstep(.03,.012,abs(max(abs(l.x),abs(l.y))-.68)))*.8,vec3(.14,.07,.03))'; return f'float d=9.; {SHEET} {ROLL} return d;', matters({1: m, 2: 'old(l*.5,n,vec3(.66,.52,.32),0.,vec3(0))'})
    base = lambda x, y, w, h: f'box2(q-vec2({x},{y}),vec2({w},{h}),.0)'; roof = lambda x, y, w, h: f'max((abs(q.x-({x}))*{h}+(q.y-({y}))*{w})/length(vec2({w},{h}))-{w}*{h}/length(vec2({w},{h})),-(q.y-({y})))'
    door = (base(0, -.30, .07, .12), '.22,.11,.05'); H = lambda wall, top: [(base(0, -.22, .27, .20), wall), (roof(0, -.02, .38, .30), top), door]
    P = {'plains_village': H('.55,.40,.22', '.50,.20,.08'), 'savanna_village': H('.62,.26,.10', '.45,.32,.16'), 'taiga_village': H('.34,.32,.30', '.16,.10,.05'), 'snowy_village': [('max(length(q-vec2(0,-.40))-.44,-q.y-.40)', '.62,.78,.86'), ('max(length(q-vec2(0,-.40))-.14,-q.y-.40)', '.10,.14,.20')], 'desert_village': [(base(0, -.16, .32, .26), '.70,.52,.26'), (base(-.24, .14, .06, .05), '.70,.52,.26'), (base(.24, .14, .06, .05), '.70,.52,.26'), door],
         'desert_pyramid': [(roof(0, -.42, .50, .58), '.74,.56,.28'), (roof(0, -.42, .12, .20), '.20,.12,.05')], 'jungle_pyramid': [(base(0, -.34, .42, .08), '.32,.38,.22'), (base(0, -.18, .30, .08), '.36,.42,.26'), (base(0, -.02, .18, .08), '.32,.38,.22'), (base(0, -.26, .06, .16), '.08,.10,.05')], 'ocean_monument': [(base(0, -.30, .44, .10), '.10,.42,.40'), (base(-.30, -.08, .07, .13), '.14,.48,.44'), (base(.30, -.08, .07, .13), '.14,.48,.44'), (roof(0, -.20, .20, .42), '.16,.52,.48')],
         'woodland_mansion': [(base(0, -.20, .42, .20), '.30,.18,.10'), (roof(-.24, .0, .20, .22), '.12,.08,.06'), (roof(.24, .0, .20, .22), '.12,.08,.06'), (base(-.24, -.16, .06, .06), '.80,.60,.15'), (base(.24, -.16, .06, .06), '.80,.60,.15'), door], 'swamp_hut': [('max(abs(abs(q.x)-.18)-.025,abs(q.y+.36)-.12)', '.18,.12,.07'), (base(0, -.12, .26, .15), '.26,.22,.10'), (roof(0, .03, .36, .22), '.12,.15,.06')], 'abandoned_camp': [(roof(0, -.40, .46, .56), '.72,.66,.52'), (roof(0, -.40, .13, .34), '.18,.10,.05')],
         'buried_treasure': [('(min(abs(q.x+q.y+.12),abs(q.x-q.y-.12))*.7071-.045)+max(length(q-vec2(0,-.12))-.32,0.)', '.60,.03,.02')], 'buried_ancient_city': [('max(abs(max(abs(q.x)*1.1,abs(q.y+.12))-.32)-.075,-q.y-.42)', '.04,.20,.24'), (base(0, -.14, .14, .14), '.02,.55,.60')], 'buried_mineshaft': [('min(max(abs(abs(q.x)-.22)-.035,abs(q.y+.16)-.26),max(abs(q.y-.10)-.04,abs(q.x)-.32))', '.36,.21,.09'), (base(0, -.18, .17, .22), '.05,.04,.03')], 'buried_trial_chambers': [(base(0, -.14, .32, .30), '.58,.28,.14'), ('abs(length(q-vec2(0,-.14))-.16)-.03', '.12,.45,.38'), ('length(q-vec2(0,-.14))-.06', '.95,.55,.08')],
         'warm_ocean_ruins': [('max(abs(abs(abs(q.x)-.18)-.0)-.055,abs(q.y+.18)-.24)', '.66,.56,.36'), (base(0, .10, .34, .05), '.66,.56,.36'), ('max(abs(q.y+.42+.03*sin(q.x*20.))-.025,abs(q.x)-.44)', '.10,.38,.50')]}[n[:-4]]
    s = sum(map(ord, n)) % 50; draw = ' '.join(f'e={x}; c=mix(c,vec3({k})*(.75+.5*w),smoothstep(.008,-.008,e)*.85); c=mix(c,vec3(.09,.045,.02),smoothstep(.022,.010,abs(e))*.92);' for x, k in P)
    code = f'''Mat matter(int id,vec3 p,vec3 n,vec3 l){{ if(id==2) return old(l*.5,n,vec3(.66,.52,.32),0.,vec3(0)); vec2 q=l.xy*1.02+.012*vec2(noise(l*9.),noise(l*9.+5.)); q.y+=.02; float w=fbm(l*7.); Mat m=old(l,n,vec3(.68,.54,.34),0.,vec3(0)); vec3 c=m.c; float f=fbm(vec3(l.xy*1.7,{s}.)); float far=smoothstep(.40,.52,length(l.xy-vec2(0,-.12))); c=mix(c,vec3(.20,.34,.40),smoothstep(.45,.40,f)*far*.45); c=mix(c,vec3(.12,.06,.03),smoothstep(.012,.004,abs(f-.45))*far*.8);
 vec2 r=l.xy-vec2(-.52,.52); float a=atan(r.y,r.x),z=length(r); c=mix(c,vec3(.12,.06,.03),smoothstep(.02,.0,min(star2x(r),abs(z-.13)-.004))*.8); float t=clamp((l.x+.62)/1.0,0.,1.); float path=abs(l.y-(.42-.34*t+.10*sin(t*9.)))-.012; c=mix(c,vec3(.45,.03,.02),smoothstep(.01,.0,path)*step(.5,fract(t*13.))*step(-.45,l.x)*step(l.x,.62)*far); float e; {draw} m.c=c; return m; }}'''
    return f'float d=9.; {SHEET} {ROLL} return d;', code
book.MORE += 'float star2x(vec2 r){ float a=mod(atan(r.y,r.x)+.7854,1.5708)-.7854; r=length(r)*vec2(cos(a),abs(sin(a))); return max(r.y-.045*(1.-r.x/.20),r.x-.20); }\n'
@thing('(\\w+)_banner_pattern')
def pattern(n): return f'float d=9.; {SHEET.replace("vec2(.86,.84)", "vec2(.72,.80)")} {ROLL.replace(".86,0.)", ".78,0.)")} return d;', '''Mat matter(int id,vec3 p,vec3 n,vec3 l){ if(id==2) return old(l*.5,n,vec3(.72,.62,.46),0.,vec3(0)); vec2 k=l.xy*vec2(.86,.80)+.012*vec2(noise(l*14.),noise(l*14.+5.)); vec3 t=marks(k); float lu=dot(t,vec3(.33)); float ink=smoothstep(.34,.20,lu)*step(max(abs(l.x),abs(l.y)),.62); float fr=smoothstep(.02,.008,abs(max(abs(l.x)*1.08,abs(l.y)*.98)-.64)); return old(l,n,vec3(.74,.64,.47),max(ink*.93,fr*.7),vec3(.10,.045,.03)); }'''
@thing('(\\w+)_pottery_sherd')
def sherd(n):
    s = sum(map(ord, n)); return f'''float d=9.; vec3 q=ry(rx(p,.22),-.25)*1.25; float o=-9.; for(int i=0;i<7;i++){{ float a=.8976*float(i)+.5*h11(float(i)+{s % 97}.); o=max(o,dot(q.xy,vec2(cos(a),sin(a)))-.62-.20*h11(float(i)*3.+{s % 89}.)); }} o+=.05*(noise(vec3(q.xy*7.,{s % 13}.))-.5); float z=q.z+.16*q.x*q.x; float lu=dot(texture(art,q.xy*.44+.5).rgb,vec3(.33)); float s=max(o,abs(z)-.085)-.02; s+=.030*smoothstep(.36,.27,lu)*step(0.,z)*smoothstep(-.06,-.18,o); d=part(d,s*.6,1,q); return d;''', 'Mat matter(int id,vec3 p,vec3 n,vec3 l){ float lu=dot(texture(art,l.xy*.44+.5).rgb,vec3(.33)); float k=smoothstep(.37,.27,lu)*step(0.,l.z+.16*l.x*l.x-.03); vec3 c=mix(vec3(.46,.165,.085),vec3(.33,.12,.07),fbm(l*3.)); return clay(l,n,mix(c,vec3(.085,.030,.022),k*.8)); }'
@thing('(\\w+)_smithing_template')
def template(n):
    up = n.startswith('netherite'); s = sum(map(ord, n)); c = palette(n)
    base = v3(np.clip(np.array(c[0]) * .8, .02, .7)); second = v3(np.clip(np.array(c[1]) * .7, .01, .6))
    return f'''float d=9.; vec3 q=ry(rx(rz(p,-.12),.20),-.32); float o=box2(q.xy,vec2(.62,.82),.12)+.05*(noise(vec3(q.xy*5.,{s % 11}.))-.5); vec3 t=texture(art,q.xy*.53+.5).rgb; float cy=smoothstep(.10,.26,min(t.g,t.b)-t.r); float s=max(o,abs(q.z)-.11)-.03-.02*(fbm3(q*7.)-.4); s+=.035*cy*step(0.,q.z); s-=.03*step(abs(o+.10),.035)*step(0.,q.z); d=part(d,s*.6,cy>.5&&q.z>0.?2:1,q); return d;''', matters({1: f'stone(l,n,mix({base},{second},smoothstep(.46,.60,fbm(l*2.6+{s % 7}.))))', 2: 'glowing(gem(vec3(.12,.75,.80),n,0.),vec3(.04,.42,.46))'})

CACHE = {}
def pixels(n):
    if n not in CACHE:
        from PIL import Image; F = f'assets/minecraft/textures/item/{n}.png'; CACHE[n] = np.asarray(Image.open(io.BytesIO(zipfile.ZipFile(sys.argv[1]).read(F))).convert('RGBA'), float) / 255
    return CACHE[n]
def palette(n, k=4):
    """the main colors of a thing, as light: most used first, without the dark outline"""
    a = pixels(n); a = a[:a.shape[1]]; w = a[..., 3] > .5; p = np.pad(w, 1); inn = p[2:, 1:-1] & p[:-2, 1:-1] & p[1:-1, 2:] & p[1:-1, :-2] & w; c = a[inn][:, :3] if inn.sum() > 12 else a[w][:, :3]; c = c ** 2.2
    cent = c[np.linspace(0, len(c) - 1, k).astype(int)] + np.random.default_rng(1).normal(0, .002, (k, 3))
    for _ in range(12):
        i = ((c[:, None] ** .45 - np.maximum(cent, 0)[None] ** .45) ** 2).sum(2).argmin(1); cent = np.array([c[i == j].mean(0) if (i == j).any() else cent[j] for j in range(k)])
    o = np.argsort([-(i == j).sum() for j in range(k)]); return [tuple(cent[j]) for j in o]
@thing('(\\w+)_spawn_egg')
def spawn(n):
    c = palette(n, 4); s = sum(map(ord, n)) % 91; kind = sum(map(ord, n[:3])) % 3
    a, b, e, f = (v3(np.clip(x, .006, .82)) for x in c)
    k = ['smoothstep(.50,.55,fbm(w*3.2))', 'smoothstep(.52,.57,noise(w*vec3(9.,3.2,9.)))', 'smoothstep(.56,.61,noise(w*6.))'][kind]
    return 'float d=9.; vec3 q=rz(rx(p,.15),-.20); float y=q.y+.10; float s=egg(vec3(q.x,y,q.z)*vec3(1.+.18*y,1.,1.+.18*y),vec3(.62,.80,.62)); d=part(d,s*.85,1,q); return d;', f'''Mat matter(int id,vec3 p,vec3 n,vec3 l){{ vec3 w=l+{s}.+.10*vec3(fbm(l*7.),fbm(l*7.+3.),fbm(l*7.+6.)); vec3 c=mix({a},{b},{k}); c=mix(c,{e},smoothstep(.60,.64,noise(w*8.+40.))); c=mix(c,{f},smoothstep(.72,.76,noise(w*17.+9.))); c*=.82+.30*fbm(l*4.); c=mix(c,c*.35,smoothstep(.80,.85,noise(l*42.))*.7); Mat r=plain(c,.36,rough3(n,l,55.,.05)); r.coat=.8; r.soft=.15; return r; }}'''
@thing('music_disc_\\w+')
def disc(n):
    a = pixels(n); h, w = a.shape[:2]; x = a[h // 2 - 3:h // 2 + 2, w // 2 - 3:w // 2 + 3].reshape(-1, 4); x = x[x[:, 3] > .5][:, :3]; sat = x.max(1) - x.min(1); c = x[np.argsort(-(sat + .25 * x.max(1)))[:4]].mean(0) ** 2.2
    return 'float d=9.; vec3 q=ry(rx(p,.88),.4); float s=cyl(q,.92,.022,.012); s=max(s,-(length(q.xz)-.045)); d=part(d,s*.9,1,q); return d;', matters({1: f'vinyl(l,n,{v3(np.clip(c, .02, .9))})'})
def hand_angle(n, red):
    """the direction that the needle or the sun has in the game's drawing"""
    a = pixels(n); a = a[:a.shape[1]]; h = a.shape[0]; y, x = np.mgrid[0:h, 0:h]; y = (h - 1) / 2 - y; x = x - (h - 1) / 2
    return a, x, y
@thing('(recovery_)?compass_(\\d\\d)')
def compass(n):
    i = int(n[-2:]); ang = math.pi - i / 32 * 2 * math.pi  # number 16 points up, higher numbers turn clockwise
    rec = n[0] == 'r'; ang = -(i - 16) / 32 * 2 * math.pi
    return f'float d=9.; vec3 q=rx(p,-.38); vec3 e=q.xzy; e.y=-e.y; e=vec3(q.x,q.z,q.y); float s=max(length(e.xz)-.86,abs(e.y)-.16)-.02; s=max(s,-max(length(e.xz)-.74,-e.y+.02)); d=part(d,s*.9,1,e); d=part(d,ring(e-vec3(0,.16,0),.81,.060),1,e); d=part(d,cyl(e-vec3(0,.02,0),.75,.02,.0),2,vec3(q.xy,0)); vec3 k=q; k.xy=rot({-ang:.5f})*k.xy; float w=.085*(1.-abs(k.y)/.62); d=part(d,max(abs(k.x)-w,max(abs(k.y)-.62,abs(q.z-.10)-.018+.012*abs(k.x)/max(w,.01)))*.6,k.y>0.?3:4,k); d=part(d,cyl(e-vec3(0,.11,0),.055,.04,.02),1,e); d=part(d,max(length(e.xz)-.77,abs(e.y-.17)-.010),91,e); d=part(d,length(vec2(length(q.xy-vec2(0,.96))-.085,q.z))-.028,1,q); return d;', matters({1: 'steel(l,n,%s,.3)' % ('vec3(.24,.27,.30)' if rec else 'vec3(.80,.60,.30)'), 2: 'rose(l,n,%d)' % rec, 3: 'paint(l,n,vec3(.02,.55,.60))' if rec else 'paint(l,n,vec3(.62,.02,.015))', 4: 'steel(l,n,vec3(.72),.1)'})
book.MORE += '''
Mat rose(vec3 l,vec3 n,int rec){ float r=length(l.xy),a=atan(l.y,l.x); vec3 b=rec==1?vec3(.012,.055,.075):vec3(.80,.74,.60); vec3 k=rec==1?vec3(.10,.55,.60):vec3(.06,.04,.03); float t=step(r,.70)*step(.60,r)*step(.86,abs(cos(a*18.)))+step(.55,r)*step(r,.70)*step(.985,abs(cos(a*2.))); float st=max(step(abs(mod(a+PI/8.*2.,PI/2.)-PI/4.)*r,.09*(1.-r/.50))*step(r,.50),step(abs(mod(a,PI/2.)-PI/4.)*r,.06*(1.-r/.34))*step(r,.34)*.5); float ci=step(abs(r-.56),.010); return paper(l,n,mix(b,k,clamp(max(max(t,st),ci),0.,1.))); }
Mat heaven(vec3 l,vec3 n,float turn){ vec2 q=rot(-turn)*l.xy; float r=length(q); float day=smoothstep(-.06,.06,q.y); vec3 c=mix(vec3(.006,.010,.045),mix(vec3(.10,.32,.70),vec3(.36,.60,.88),smoothstep(.7,.1,q.y)),day); c=mix(c,vec3(.85,.35,.10),smoothstep(.12,.0,abs(q.y))*.6); float sun=length(q-vec2(0,.40)); float ra=.5+.5*cos(atan(q.y-.40,q.x)*12.); c=mix(c,vec3(.98,.66,.08),smoothstep(.15+.07*ra,.14+.06*ra,sun)); float mo=max(length(q+vec2(0,.40))-.14,-(length(q+vec2(.06,.36))-.13)); c=mix(c,vec3(.85,.86,.82),smoothstep(.01,.0,mo)); c+=(1.-day)*step(.90,noise(vec3(q*26.,2.)))*.8; Mat m=plain(c,.35,n); m.coat=1.; return m; }
'''
@thing('clock_(\\d\\d)')
def clock(n):
    i = int(n[-2:]); turn = -i / 64 * 2 * math.pi  # number 0 is noon, then the sun sinks
    return f'float d=9.; vec3 q=p*1.04; q.y+=.10; vec3 e=vec3(q.x,q.z,q.y); float s=max(length(e.xz)-.80,abs(e.y)-.15)-.02; s=max(s,-max(length(e.xz)-.68,-e.y+.03)); d=part(d,s*.9,1,e); d=part(d,ring(e-vec3(0,.16,0),.75,.065),1,e); d=part(d,cyl(e-vec3(0,.03,0),.70,.02,.0),2,q); for(int i=0;i<12;i++){{ float a=float(i)*PI/6.; d=part(d,box(rz(q-vec3(cos(a)*.62,sin(a)*.62,.06),a),vec3(i%3==0?.055:.03,.012,.012),.004),3,q); }} d=part(d,max(max(abs(q.x)-.028*(1.-clamp(q.y,0.,1.)),abs(q.y-.52)-.12),abs(q.z-.10)-.012),4,q); d=part(d,max(length(e.xz)-.72,abs(e.y-.16)-.010),91,e); d=part(d,cyl(q-vec3(0,.90,0),.075,.06,.02),1,q); d=part(d,length(vec2(length(q.xy-vec2(0,1.02))-.095,q.z))-.026,1,q); return d;', matters({1: 'gold(l,n)', 2: f'heaven(l,n,{turn:.4f})', 3: 'gold(l,n)', 4: 'paint(l,n,vec3(.5,.02,.02))'})
@thing('name_tag')
def tag(n): return 'float d=9.; vec3 q=ry(rz(p,-.70),.35); float o=box2(q.xy-vec2(0,-.12),vec2(.36,.70),.03); o=max(o,(abs(q.x)+q.y-.12)*.7071-.50); float s=extr(max(o,-(length(q.xy-vec2(0,.42))-.075)),q.z,.045,.012); d=part(d,s,1,q); d=part(d,length(vec2(length(q.xy-vec2(0,.42))-.095,abs(q.z)-.045))-.022,2,q); d=part(d,length(vec2(bez(q.xy,vec2(0,.42),vec2(-.34,.82),vec2(-.06,1.06)),q.z-.03))-.020,3,q); d=part(d,length(vec2(bez(q.xy,vec2(0,.42),vec2(.34,.82),vec2(-.06,1.06)),q.z+.03))-.020,3,q); return d;', matters({1: 'max(step(abs(abs(l.y+.24)-.10),.012),step(abs(l.y+.24+.20),.012))*step(abs(l.x),.24)>.5?paper(l,n,vec3(.12,.06,.03)):paper(l,n,vec3(.62,.45,.25))', 2: 'steel(l,n,vec3(.80,.60,.30),.3)', 3: 'cloth(l*2.,n,vec3(.55,.42,.26))'})
@thing('lead')
def lead(n): return 'float d=9.; vec3 q=rx(p,.45); float s=1e3; for(int i=0;i<3;i++){ vec3 e=ry(q-vec3(0,-.12+.13*float(i),0),float(i)*1.1); float a=atan(e.z,e.x); s=min(s,length(vec2(length(e.xz*vec2(1.,1.15))-.60+.03*float(i),e.y-.035*sin(a*2.)))-.062); } d=part(d,s*.8,1,q); d=part(d,length(vec2(bez(p.xy,vec2(.55,.12),vec2(.98,.60),vec2(.45,.80)),p.z))-.062,1,p); d=part(d,length(vec2(length((p.xy-vec2(.36,.80))*vec2(1.,1.2))-.11,p.z))-.035,2,p); return d;', matters({1: 'braid(l,n,vec3(.34,.17,.075))', 2: 'steel(l,n,vec3(.60),.3)'}).replace('Mat matter', 'Mat braid(vec3 p,vec3 n,vec3 c){ float a=atan(p.z,p.x); float s=.5+.5*sin(a*46.+p.y*60.); return plain(c*(.45+.8*s),.7,normalize(n+.35*vec3(cos(a*46.+p.y*60.),.3,0))); }\nMat matter')
@thing('firework_star(_overlay)?')
def fstar(n): return 'float d=9.; float s=ball(p,.66)+.05*(fbm3(p*7.)-.4); ' + ('d=part(d,s*.8,noise(p*6.5)>.60?2:99,p); return d;' if n.endswith('overlay') else 'd=part(d,s*.8,1,p); return d;'), matters({1: 'stone(l,n,vec3(.16,.16,.17))', 2: 'glowing(stone(l,n,vec3(.80)),vec3(.35))'})
@thing('firework_rocket')
def rocket(n): return 'float d=9.; ' + ROCKET.replace('POS', 'ry(rz(p-vec3(-.12,.14,0),-PI/4.),.4)*1.10') + ' return d;', matters(ROCKET_M | {2: 'wood(l,n,vec3(.40,.24,.11))'})
