"""Buckets, bottles, carts and other things that hold something."""
from book import *
from food_ import fish_code, fish_m, FISH, PUFF, PUFF_M
from stuff_ import METAL
import book
BUCKET = 'vec3 q=ry(rx(p,.42),.35); q.y+=.10; float R=.60+.24*q.y; float b=length(q.xz)-R; float w=max(abs(b)-.026,abs(q.y+.05)-.62); d=part(d,w*.85,1,q); d=part(d,ring(q-vec3(0,.57,0),.735,.036),1,q); d=part(d,max(length(q.xz)-.46,abs(q.y+.64)-.03),1,q); d=part(d,ring(q-vec3(0,-.60,0),.465,.028),1,q); d=part(d,max(abs(b)-.036,abs(q.y-.12)-.022)*.85,1,q); vec3 h=q-vec3(0,.50,0); float han=length(vec2(length(vec2(q.x,(h.y)*1.0+.30*q.z))-.80,q.z*1.0+.52*max(h.y+.3,0.)*-1.*-.0-.30*max(-h.y,0.)*0.))-.028; vec3 hh=rx(q-vec3(0,.45,0),-1.05); han=max(length(vec2(length(hh.xy)-.78,hh.z))-.026,-hh.y); d=part(d,han,1,q); d=part(d,min(ball(q-vec3(.78,.45,0),.055),ball(q-vec3(-.78,.45,0),.055)),1,q);'
SURF = 'd=part(d,max(length(q.xz)-.71,abs(q.y-.40-%s)-.03)*.8,%d,q);'
WAT = 'water(l,n)'
book.MORE += 'Mat water(vec3 p,vec3 n){ Mat r=plain(mix(vec3(.015,.12,.22),vec3(.05,.30,.42),fbm(p*4.)),.03,rough3(n,p,7.,.05)); r.coat=1.; r.soft=.2; return r; }\n'
@thing('(\\w+_)?bucket')
def bucket(n):
    k = n[:-7] if n != 'bucket' else ''; m = {1: 'steel(l,n,vec3(.60,.61,.63),.45)', 2: WAT}; s = SURF % ('.012*sin(q.x*9.+q.z*7.)', 2) if k else ''; x = ''
    up = '(ry(rz(q-vec3(.0,.50,.05),%s),%s))'
    if k == 'lava': m[2] = 'glowing(stone(l,n,vec3(.10,.04,.03)),mix(vec3(3.4,.72,.04),vec3(.35,.03,.0),smoothstep(.46,.58,fbm(l*5.))))'
    elif k == 'milk': m[2] = 'wax(l,n,vec3(.94,.93,.90))'
    elif k == 'powder_snow': s = 'd=part(d,(egg(q-vec3(0,.36,0),vec3(.72,.40,.72))+.10*(fbm3(q*4.)-.45))*.8,2,q);'; m[2] = 'plain(vec3(.88,.92,.97)*(.9+.12*noise(l*60.)),.9,rough3(n,l,40.,.25))'
    elif k in FISH: x = fish_code('ry(rz(q-vec3(.02,.70,.02),%s),.35)*vec3(-1,1,1)' % '1.9', .72, {'cod': .27, 'salmon': .27, 'tropical_fish': .40}[k]); m.update(fish_m(*FISH[k]))
    elif k == 'pufferfish': x = PUFF.replace('POS', '(ry(q-vec3(0,.62,0),-.55)*1.45)').replace('d=part(d,', 'd=part(d,.69*'); m.update(PUFF_M)
    elif k == 'tadpole': x = 'for(int i=0;i<2;i++){ vec3 f=ry(q-vec3(float[2](-.26,.28)[i],.50,float[2](.18,-.12)[i]),float[2](.6,2.2)[i]); d=part(d,(su(egg(f,vec3(.20,.13,.15)),max(abs(f.z-.04*sin(f.x*12.))-.02,max(abs(f.y)-.10,max(-f.x-.55,f.x+.10))),.05))*.7,60,f); d=part(d,ball(vec3(f.xy,abs(f.z))-vec3(.12,.06,.08),.035),61,f);}'; m.update({60: 'skin(l,n,vec3(.10,.065,.04))', 61: 'polish(l,n,vec3(.01))'})
    elif k == 'axolotl': x = 'vec3 f=ry(q-vec3(0,.62,.10),-.35); float a=su(egg(f,vec3(.34,.24,.30)),egg(f-vec3(0,-.05,-.40),vec3(.24,.20,.46)),.12); d=part(d,a*.85,60,f); vec3 e=vec3(abs(f.x),f.yz); d=part(d,ball(e-vec3(.22,.06,.21),.042),61,f); for(int i=0;i<3;i++){ vec3 b=vec3(.56,.32-.26*float(i),-.12); d=part(d,cone(e,vec3(.26,.12-.10*float(i),-.05),b,.045,.018)-.022*noise(e*30.),62,f);} d=part(d,max(length(vec2(length(e.xy*vec2(1.,1.4)-vec2(0,.05))-.16,f.z-.27))-.008,e.y+.05),62,f);'; m.update({60: 'skin(l,n,vec3(.90,.52,.56))', 61: 'polish(l,n,vec3(.01))', 62: 'flesh(l,n,vec3(.70,.10,.22))'})
    elif k == 'sulfur_cube': s = ''; x = 'vec3 f=ry(q-vec3(0,.50,0),.4); d=part(d,box(f,vec3(.42,.42,.42),.09)-.012*noise(f*8.),60,f); vec3 e=vec3(abs(f.x),f.yz); d=part(d,box(e-vec3(.18,.10,.42),vec3(.075,.075,.03),.02),61,f);'; m.update({60: 'gem(vec3(.86,.80,.16),n,.35)', 61: 'polish(l,n,vec3(.03,.02,.0))'})
    return f'float d=9.; {BUCKET} {s} {x} return d;', matters(m)
def bottle(shape, liquid=None, stop=True, only=0):
    # shape: 0 round, 1 with a handle to throw, 2 wide
    body = {0: 'float o=ball(p-vec3(0,-.30,0),.58);', 1: 'float o=egg(p-vec3(0,-.34,0),vec3(.62,.54,.60));', 2: 'float o=cyl(p-vec3(0,-.42,0),.56,.40,.16);', 3: 'float o=cyl(p-vec3(0,-.34,0),.46,.52,.14);'}[shape]
    neck = 'o=su(o,cyl(p-vec3(0,.38,0),.17,.36,.03),.16); ' if shape != 3 else 'o=su(o,cyl(p-vec3(0,.38,0),.24,.34,.03),.18); '
    top = '.17' if shape != 3 else '.24'
    glass = f'float g=max(abs(o)-.012,-9.); g=max(g,p.y-.72); d=part(d,g*.8,91,p); d=part(d,ring(p-vec3(0,.70,0),{top},.045),91,p);'
    cork = f'd=part(d,cyl(p-vec3(0,.80,0),{top}-.02,.13,.03),3,p);' if stop else ''
    fill = f'd=part(d,max(o+.035,p.y+{liquid[0]}+.01*sin(p.x*9.))*.8,2,p);' if liquid else ''
    if only == 2: glass = cork = ''
    if only == 1: fill = ''
    return f'float d=9.; {body} {neck} {glass} {cork} {fill} return d;'
CORK = {3: 'cork(l,n)'}
@thing('glass_bottle|potion|potion_overlay|splash_potion|lingering_potion|honey_bottle|experience_bottle|dragon_breath|ominous_bottle')
def bottles(n):
    if n == 'glass_bottle': return bottle(0, stop=False), matters(CORK)
    if n == 'potion': return bottle(0), matters(CORK)
    if n == 'potion_overlay': return bottle(0, ('.02',), only=2), matters({2: 'brew(l,n,vec3(.90))'})
    if n == 'splash_potion': return bottle(1).replace(' return d;', ' d=part(d,ring(p-vec3(0,.45,0),.19,.035),4,p); d=part(d,length(vec2(length(p.xy-vec2(.27,.50))-.13,p.z))-.03,4,p); return d;'), matters({**CORK, 4: 'steel(l,n,vec3(.55,.55,.57),.4)'})
    if n == 'lingering_potion': return bottle(1).replace(' return d;', ' d=part(d,ring(p-vec3(0,.45,0),.19,.035),4,p); for(int i=0;i<2;i++) d=part(d,length(vec2(length(vec2(abs(p.x),p.y)-vec2(.27,.50))-.13,p.z))-.03,4,p); return d;'), matters({**CORK, 4: 'steel(l,n,vec3(.62,.30,.62),.4)'})
    c = {'honey_bottle': (2, 'vec3(.86,.36,.02)', ''), 'experience_bottle': (0, 'vec3(.52,.90,.12)', 'vec3(.30,.62,.05)*smoothstep(.45,.75,fbm(l*7.))'), 'dragon_breath': (0, 'vec3(.80,.22,.62)', 'vec3(.55,.08,.42)*smoothstep(.45,.70,fbm(l*5.))'), 'ominous_bottle': (3, 'vec3(.05,.14,.14)', 'vec3(.02,.22,.24)*smoothstep(.5,.72,fbm(l*5.))')}[n]
    lab = ' d=part(d,max(abs(o)-.022,max(abs(p.y+.45)-.20,-p.z+.02))*.8,5,p); return d;' if n in ('honey_bottle', 'ominous_bottle') else ' return d;'
    m = f'brew(l,n,{c[1]})'; m = f'glowing({m},{c[2]})' if c[2] else m
    return bottle(c[0], ('-.05',)).replace(' return d;', lab), matters({**CORK, 2: m, 5: 'paper(l,n,mix(vec3(.62,.48,.28),vec3(.20,.10,.04),smoothstep(.05,.03,abs(length(l.xy-vec2(0,-.45))-.12))))'})
book.MORE += 'Mat brew(vec3 p,vec3 n,vec3 c){ Mat r=plain(c*(.62+.6*smoothstep(-.9,.1,p.y))*(.9+.2*fbm(p*5.)),.05,n); r.coat=1.; r.soft=.75; float b=smoothstep(.10,.07,cells(p*6.).x); r.c=mix(r.c,min(c*1.6,vec3(1)),b*.6); return r; }\n'
@thing('(\\w+_)?minecart')
def cart(n):
    k = n[:-9]; m = {1: 'steel(l,n,vec3(.40,.40,.42),.7)', 2: 'steel(l,n,vec3(.22,.21,.21),.8)'}; x = {'': '', 'chest': 'd=part(d,box(q-vec3(0,.30,0),vec3(.50,.38,.40),.03),3,q.yxz); d=part(d,box(q-vec3(0,.42,0),vec3(.52,.025,.42),.01),4,q); for(int i=-1;i<2;i+=2) d=part(d,box(q-vec3(.42*float(i),.30,0),vec3(.035,.39,.42),.01),4,q); d=part(d,box(q-vec3(0,.40,.42),vec3(.07,.09,.04),.02),5,q);',
        'furnace': 'd=part(d,box(q-vec3(0,.30,0),vec3(.48,.40,.40),.03)-.02*noise(q*8.),3,q); float o=max(length(vec2(q.x,max(q.y-.22,0.)))-.22,abs(q.z-.44)-.10); o=max(o,-q.y+.02); d=part(d,box(q-vec3(0,.20,.42),vec3(.25,.20,.015),.01),4,q);', 'hopper': 'float R=.30+.30*smoothstep(.1,.6,q.y); d=part(d,max(max(abs(q.x)-R-.18,abs(q.z)-R-.10),abs(q.y-.32)-.36)*.8,3,q); d=part(d,box(q-vec3(0,.69,0),vec3(.64,.02,.56),.01),3,q); d=max(d,-box(q-vec3(0,.72,0),vec3(.50,.22,.42),.05));',
        'tnt': 'd=part(d,box(q-vec3(0,.32,0),vec3(.48,.42,.40),.02),3,q); d=part(d,box(q-vec3(0,.34,0),vec3(.49,.12,.41),.01),4,q); for(int i=0;i<4;i++) d=part(d,length(vec2(length(q.xz-vec2(float[4](-.2,.2,-.2,.2)[i],float[4](-.16,-.16,.16,.16)[i])),max(abs(q.y-.76)-.12,0.)))-.02,5,q);', 'command_block': 'd=part(d,box(q-vec3(0,.32,0),vec3(.46,.42,.40),.04),3,q); d=part(d,box(vec3(abs(q.x)-.20,abs(q.y-.34)-.16,q.z-.41),vec3(.07,.06,.02),.01),4,q); d=part(d,box(q-vec3(0,.76,0),vec3(.22,.02,.18),.01),4,q);'}[k and k[:-1] if k.endswith('_') else k]
    k = k.rstrip('_'); m.update({'chest': {3: 'wood(l*1.3,n,vec3(.36,.19,.07))', 4: 'steel(l,n,vec3(.24,.23,.22),.7)', 5: 'steel(l,n,vec3(.75,.60,.32),.3)'}, 'furnace': {3: 'stone(l,n,vec3(.26))', 4: 'glowing(plain(vec3(.05,.03,.02),.9,n),mix(vec3(2.8,.7,.06),vec3(.2,.02,.0),smoothstep(.35,.65,fbm(l*7.))))'}, 'hopper': {3: 'steel(l,n,vec3(.17,.17,.18),.7)'}, 'tnt': {3: 'paper(l,n,vec3(.55,.03,.02))', 4: 'paper(l,n,vec3(.82,.80,.74))', 5: 'cloth(l,n,vec3(.25,.22,.18))'}, 'command_block': {3: 'steel(l,n,vec3(.62,.36,.20),.6)', 4: 'glowing(plain(vec3(.1),.4,n),vec3(.9,.45,.18))'}}.get(k, {}))
    return f'float d=9.; vec3 q=ry(rx(p,.48),.62); q.y+=.12; q*=1.02; vec3 u=q; float t=.10*(q.y+.3); float s=box(q-vec3(0,-.10,0),vec3(.78+t,.40,.52+t),.05); float in_=box(q-vec3(0,.02,0),vec3(.72+t,.42,.46+t),.04); s=max(s,-in_); d=part(d,s*.9,1,q); d=part(d,max(abs(box2(q.xz,vec2(.82,.56),.05))-.035,abs(q.y-.29)-.035),1,q); for(int i=0;i<6;i++) d=part(d,ball(vec3(q.x-(-.62+.248*float(i)),q.y+.02,abs(q.z)-.56),.028),2,q); vec3 w=vec3(abs(q.x)-.46,q.y+.56,abs(q.z)-.42); d=part(d,cyl(w.yzx.zxy,.17,.045,.015)*0.+max(length(w.xy)-.18,abs(w.z)-.05),2,w); d=part(d,max(length(w.xy)-.205,abs(w.z+.05)-.016),2,w); {x} return d;', matters(m)
@thing('cauldron')
def cauldron(n): return 'float d=9.; vec3 q=ry(rx(p,.48),.5); q.y+=.02; float R=.66+.12*cos(q.y*2.2); float s=max(length(q.xz)-R,abs(q.y)-.58); s=max(s,-max(length(q.xz)-R+.07,-q.y-.46)); d=part(d,s*.85,1,q); d=part(d,ring(q-vec3(0,.58,0),.70,.055),1,q); for(int i=0;i<4;i++){ float a=float(i)*PI/2.+.6; d=part(d,cone(q,vec3(cos(a)*.52,-.5,sin(a)*.52),vec3(cos(a)*.62,-.88,sin(a)*.62),.10,.065),1,q);} vec3 e=vec3(abs(q.x)-.84,q.y-.25,q.z); d=part(d,length(vec2(length(e.xy)-.13,e.z))-.03,1,q); return d;', matters({1: 'steel(l,n,vec3(.10,.10,.105),1.)'})
@thing('hopper')
def hopper(n): return 'float d=9.; vec3 q=ry(rx(p,.50),.6); float a=max(max(abs(q.x),abs(q.z))-.72,abs(q.y-.45)-.24); a=max(a,-box(q-vec3(0,.60,0),vec3(.60,.32,.60),.03)); d=part(d,a-.01,1,q); d=part(d,box(q-vec3(0,.68,0),vec3(.76,.035,.76),.02)+0.*0.,1,q); d=max(d,-box(q-vec3(0,.62,0),vec3(.60,.34,.60),.03)); float R=.34+.34*smoothstep(-.35,.22,q.y); d=part(d,max(max(abs(q.x),abs(q.z))-R,max(q.y-.25,-q.y-.38))*.8,1,q); d=part(d,box(q-vec3(0,-.62,0),vec3(.20,.28,.20),.03),1,q); d=part(d,box(q-vec3(0,-.86,0),vec3(.24,.04,.24),.02),1,q); return d;', matters({1: 'steel(l,n,vec3(.19,.19,.20),.8)'})
@thing('brewing_stand')
def brewing(n): return 'float d=9.; vec3 q=ry(rx(p,.30),.3); d=part(d,cyl(q-vec3(0,.05,0),.055,.80,.02),1,q); d=part(d,ball(q-vec3(0,.86,0),.09),1,q); d=part(d,ring(q-vec3(0,.42,0),.12,.04),4,q); for(int i=0;i<3;i++){ vec3 e=ry(q,float(i)*2.094+.55); d=part(d,box(e-vec3(.42,-.84,0),vec3(.28,.07,.24),.03)-.01*noise(q*9.),2,q); d=part(d,length(vec2(bez(e.xy,vec2(.03,.45),vec2(.50,.50),vec2(.50,.18)),e.z))-.030,1,q); vec3 b=e-vec3(.50,-.30,0); float o=su(ball(b,.22),cyl(b-vec3(0,.28,0),.075,.20,.02),.08); d=part(d,max(abs(o)-.010,b.y-.46)*.8,91,b); d=part(d,max(o+.03,b.y-.0),3,b);} return d;', matters({1: 'glowing(steel(l,n,vec3(.80,.55,.22),.4),vec3(.12,.06,.0))', 2: 'stone(l,n,vec3(.24))', 3: 'brew(l,n,vec3(.70,.08,.20))', 4: 'gold(l,n)'})
@thing('flower_pot')
def pot(n): return 'float d=9.; vec3 q=ry(rx(p,.42),.3); float R=.52+.16*q.y; float s=max(length(q.xz)-R,abs(q.y+.12)-.56); s=max(s,-max(length(q.xz)-R+.075,-q.y-.40)); d=part(d,s*.85,1,q); float r=max(abs(length(q.xz)-.60)-.075,abs(q.y-.40)-.13)-.015; d=part(d,r,1,q); d=part(d,max(length(q.xz)-.54,abs(q.y-.24)-.05)-.03*noise(q*12.),2,q); return d;', matters({1: 'clay(l,n,vec3(.50,.19,.10))', 2: 'powder(l,n,vec3(.075,.045,.03))'})
