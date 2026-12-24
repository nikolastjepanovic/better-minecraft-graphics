"""Carved stone, pillars, bars, machines, safes, cages and doors as faces of blocks."""
from book import *
from faces import face
from face_house import BULB
from world_ import DOORS, FRAME, KNOB, RINGK, door_mat, planks, brace, straps, panel, window
import book
book.MORE += '''
float disc2(vec2 q,float r){ return length(q)-r; }
float star2(vec2 q,float k,float r,float m){ float a=atan(q.y,q.x),s=6.2832/k; a=mod(a+s*.5,s)-s*.5; q=length(q)*vec2(cos(a),abs(sin(a))); vec2 u=vec2(r,0),v=m*vec2(cos(s*.5),sin(s*.5)); vec2 e=v-u,w=q-u; float d=length(w-e*clamp(dot(w,e)/dot(e,e),0.,1.)); return d*sign(e.x*w.y-e.y*w.x>0.?-1.:1.); }
float knot(vec2 q){ float d=9.; for(int i=0;i<4;i++){ float a=.7854+1.5708*float(i); d=min(d,abs(length(q-vec2(cos(a),sin(a))*.36)-.30)-.055); } return min(d,abs(length(q)-.36)-.055); }
float swirl(vec2 q,float k,float w){ float r=length(q),a=atan(q.y,q.x); return (abs(fract(a/6.2832*k-r*1.5)-.5)-w)*r*1.6; }
float flake(vec2 q){ float a=atan(q.y,q.x),s=1.0472; a=abs(mod(a+s*.5,s)-s*.5); q=length(q)*vec2(cos(a),sin(a)); float d=max(q.y-.035,q.x-.72); for(int i=0;i<3;i++){ vec2 b=q-vec2(.28+.16*float(i),0); d=min(d,seg2(b,vec2(0),vec2(.13-.02*float(i),.15-.03*float(i)))-.026); } return min(d,length(q)-.10); }
float lotus(vec2 q){ float d=9.; q.y+=.34; for(int i=-3;i<4;i++) d=min(d,abs(petal2(q,1.5708+.46*float(i),.04,.78-.07*abs(float(i)),.15))-.018); d=min(d,abs(length(q)-.16)-.02); return min(d,max(abs(q.y+.15+.03*sin(q.x*16.))-.020,abs(q.x)-.62)); }
float sunpyr(vec2 q){ float s=min(disc2(q-vec2(0,.26),.17),9.); vec2 e=q-vec2(0,.26); float a=atan(e.y,e.x); float ray=max(abs(fract(a*2.5464+.5)-.5)*length(e)*.40-.022,abs(length(e)-.31)-.075); s=min(s,ray); float p1=max(abs(q.x+.30)*.80+(q.y+.12)*.60-.10,-q.y-.60); float p2=max(abs(q.x-.26)*.80+(q.y+.24)*.60-.08,-q.y-.60); return min(s,min(max(p1,-9.),p2)); }
float greek(vec2 q){ vec2 a=abs(q); float m=max(a.x,a.y),t=a.x>a.y?q.y:q.x; float u=fract((t+.88)/.352)*.352-.176; float v=m-.76; float d=abs(v-.095)-.018; d=min(d,max(abs(u+.12)-.018,abs(v)-.11)); d=min(d,max(abs(v+.09)-.018,abs(u+.02)-.12)); d=min(d,max(abs(u-.08)-.018,abs(v+.03)-.075)); return min(d,max(abs(v-.03)-.018,abs(u-.02)-.075)); }
'''
ORN = {'rose': 'float o=min(abs(length(q)-.70)-.050,abs(length(q)-.58)-.014); for(int i=0;i<8;i++){ o=min(o,petal2(q,.7854*float(i),.15,.38,.125)); o=min(o,petal2(q,.3927+.7854*float(i),.36,.17,.05)); } o=min(o,length(q)-.12);',
 'knot': 'float o=knot(q); o=min(o,abs(max(abs(q.x),abs(q.y))-.80)-.022);', 'quatre': 'vec2 a=abs(q); float s=min(length(a-vec2(.34,0))-.34,length(a-vec2(0,.34))-.34); float o=abs(s)-.050; o=min(o,abs(s+.13)-.016); o=min(o,star2(q,4.,.24,.10)); o=min(o,length(a-.66)-.11);',
 'sun': 'float o=sunpyr(q); o=min(o,abs(max(abs(q.x),abs(q.y))-.80)-.022);', 'sun2': 'float o=min(star2(q,12.,.70,.42),9.); o=max(o,-(abs(length(q)-.33)-.030)); vec2 y=vec2(abs(q.x)-.11,q.y-.07); o=max(o,-(length(y*vec2(1.,1.7))-.05)); o=max(o,-max(abs(length(q-vec2(0,.05))-.17)-.018,q.y+.04)); o=max(o,-(abs(q.x)-.018+max(abs(q.y+.01)-.05,0.)));',
 'greek': 'float o=greek(q); for(int i=0;i<8;i++) o=min(o,petal2(q,.7854*float(i),.10,.36,.10)); o=min(o,length(q)-.07);', 'flame': 'float o=9.; for(int i=0;i<5;i++){ float x=(float(i)-2.)*.22; vec2 e=q-vec2(x,-.62); float H=1.25-.55*abs(x)*2.; e.x+=.06*sin(e.y*7.+float(i)*2.1); float t=clamp(e.y/H,0.,1.); o=min(o,max(abs(e.x)-.17*sqrt(t+.02)*(1.-t)*1.5,max(-e.y,e.y-H))*.8); } o=min(o,abs(max(abs(q.x),abs(q.y))-.80)-.022);',
 'flake': 'float o=flake(q); o=min(o,abs(length(q)-.82)-.025);', 'lotus': 'float o=lotus(q); o=min(o,abs(max(abs(q.x),abs(q.y))-.80)-.022);', 'swirl': 'float o=max(swirl(q,3.,.17),length(q)-.62); o=min(o,abs(length(q)-.74)-.05);', 'gem': 'float o=max(star2(q,8.,.74,.40),-(star2(q,8.,.52,.27))); o=min(o,star2(q,4.,.32,.13)); vec2 a=abs(q); o=min(o,star2(a-.72,4.,.15,.06));',
 'round': 'float o=min(abs(length(q)-.74)-.055,min(abs(length(q)-.52)-.04,length(q)-.26));'}
CHI = {'cinnabar': ('polished_cinnabar', 'lotus'), 'deepslate': ('polished_deepslate', 'quatre'), 'nether_bricks': ('smooth_stone', 'flame'), 'packed_ice': ('packed_ice', 'flake'), 'polished_blackstone': ('polished_blackstone', 'knot'), 'quartz_block': ('quartz_block_side', 'greek'), 'quartz_block_top': ('quartz_block_side', 'round'),
 'red_sandstone': ('red_sandstone_top', 'sun2'), 'resin_bricks': ('smooth_stone', 'sun2'), 'sandstone': ('sandstone_top', 'sun'), 'soulshale': ('smooth_stone', 'swirl'), 'stone_bricks': ('smooth_stone', 'rose'), 'sulfur': ('polished_sulfur', 'gem'), 'tuff': ('polished_tuff', 'knot'), 'tuff_bricks': ('polished_tuff', 'rose'), 'tuff_bricks_top': ('polished_tuff', 'round'), 'tuff_top': ('polished_tuff', 'quatre')}
RELIEF = 'vec2 e=1.-abs(p.xy); float ed=min(e.x,e.y); float z=-.05*smoothstep(.035,.0,ed); vec2 q=p.xy; %s float pan=max(abs(q.x),abs(q.y))-.885; z-=.11*smoothstep(.012,-.022,pan); if(pan<0.) z+=.125*smoothstep(.022,-.030,o)*(.8+.2*smoothstep(0.,-.10,o)); ID=1; return (p.z-z-.006*fbm3(p*18.))*.5;'
@face('chiseled_(' + '|'.join(CHI) + ')', relief=.4)
def chisel(n): b, o = CHI[n[9:]]; return RELIEF % ORN[o], 'Mat matter(int id,vec3 p,vec3 n,vec3 l){ Mat m=photoM(p.xy,n,%s,.8); %s return m; }' % ('.25' if b in ('packed_ice', 'quartz_block_side', 'resin_block', 'polished_blackstone') else '.72', {'nether_bricks': 'm.c*=vec3(.34,.10,.13);', 'soulshale': 'm.c*=vec3(.10,.42,.46);', 'resin_bricks': 'm.c=m.c*vec3(2.4,.62,.04); m.rough=.2; m.soft=.5;'}.get(n[9:], '')), dict(base=b)
COP = {'': BULB[''], 'exposed_': BULB['exposed_'], 'weathered_': BULB['weathered_'], 'oxidized_': BULB['oxidized_']}
@face('(exposed_|weathered_|oxidized_)?chiseled_copper', relief=.35)
def ccop(n): return RELIEF % ORN['gem'], matters({1: COP[n[:-15]]})
@face('(quartz|purpur|calcite)_pillar_(side|top)', relief=.4)
def pillar(n):
    b = {'q': 'quartz_block_side', 'p': 'smooth_stone', 'c': 'calcite'}[n[0]]; m = 'Mat matter(int id,vec3 p,vec3 n,vec3 l){ Mat m=photoM(p.xy,n,.4,.6); %s return m; }' % ('m.c*=vec3(1.55,.92,1.60);' if n[0] == 'p' else '')
    if n.endswith('top'): return RELIEF % ORN['round'], m, dict(base=b)
    return 'float f=fract((p.x+1.)*3.)*2.-1.; float z=-.13*sqrt(max(1.-f*f*1.18,0.))*step(abs(f),.92); ID=1; return (p.z-z)*.45;', m, dict(base=b)
@face('netherite_block', relief=.25)
def nblock(n): return 'vec2 g=fract(p.xy)-.5; float b=box2(g,vec2(.47),.03); float z=-.05*smoothstep(-.012,.012,b)+.004*fbm3(p*12.); vec2 c=abs(g)-.40; float w=length(c)-.045; if(w<0.) z=max(z,sqrt(max(.045*.045-pow(w+.045,2.),0.))); ID=1; return (p.z-z)*.5;', matters({1: 'netherite(l,n)'})
@face('(copper|iron|exposed_copper|weathered_copper|oxidized_copper)_bars', relief=.3)
def bars(n):
    k = n[:-5]; m = 'steel(l,n,vec3(.40,.40,.42),.6)' if k == 'iron' else COP[k[:-6]]
    return 'float d=9.; for(int i=0;i<5;i++){ vec3 q=p-vec3(-1.+.5*float(i),0,0); d=part(d,length(q.xz)-.085,1,q); d=part(d,ball(vec3(q.x,abs(q.y)-.70,q.z),.13)*.9,1,q); } d=part(d,max(abs(abs(p.y)-.70)-.055,abs(p.z)-.055)-.012,1,p.yxz); return d;', matters({1: m})
RIV = 'for(int i=0;i<4;i++){ vec2 c=vec2(i%2==0?-.86:.86,i<2?-.86:.86); float w=length(p.xy-c)-.05; if(w<0.) z=max(z,sqrt(max(.0025-pow(w+.05,2.),0.))); } '
CASE = 'float r=max(abs(p.x),abs(p.y)); float z=-.05*smoothstep(.965,1.,r)-.05*smoothstep(.745,.725,r); ID=r>.735?1:2; ' + RIV
def gear(x, y, r, k, t, iid): return f'{{ vec2 e=rot({t})*(p.xy-vec2({x},{y})); float a=atan(e.y,e.x),l=length(e); float gd=l-{r}-{r * .13:.3f}*smoothstep(-.35,.35,sin(a*{k}.)); gd=max(gd,-(l-{r * .22:.3f})); gd=max(gd,-max(abs(l-{r * .56:.3f})-{r * .17:.3f},.05-abs(fract(a*.7958)-.5)*l)); if(gd<0.){{ z=max(z,.02+.02*smoothstep(0.,-.03,gd)); ID={iid}; }} }} '
@face('crafter_(bottom|east|west|north|south|top)(_crafting|_triggered)?', relief=.3)
def crafter(n):
    k = n.split('_')[1]; s = n.split('_')[2] if n.count('_') > 1 else ''; on = bool(s); lamp = 'glowing(plain(vec3(.7,.03,.01),.3,n),vec3(1.7,.10,.03))' if on else 'polish(l,n,vec3(.16,.012,.008))'
    m = {1: 'steel(l,n,vec3(.42,.42,.44),.6)', 2: 'steel(l,n,vec3(.15,.14,.14),.8)', 3: 'steel(l,n,vec3(.80,.58,.26),.35)', 4: lamp, 5: 'wood(l*1.4,n,vec3(.34,.18,.07))', 6: 'plain(vec3(.012),.9,n)'}
    if k == 'top': g = 'vec2 g=fract((p.xy+.69)/.46)-.5; if(r<.69){ float b=box2(g,vec2(.40),.05); z=b<0.?-.13:.01; ID=b<0.?5:3; if(b<0.&&length(g)<.10){ z=-.10; ID=4; } } '
    elif k == 'bottom': g = 'if(r<.72){ ID=2; float s=abs(fract(p.y*4.)-.5)-.22; z-=.05*smoothstep(.02,-.02,s); } '
    elif k == 'north': g = ('float h=box2(p.xy-vec2(0,-.18),vec2(.46,.26),.04); if(h<.075){ ID=3; z=.02; } if(h<0.){ ID=%s; } ' % ('6; z=-.5' if s == 'crafting' else '2; z=-.02+.03*step(.5,fract(p.y*9.))')) + 'for(int i=0;i<3;i++){ float w=length(p.xy-vec2(-.34+.34*float(i),.42))-.085; if(w<.03){ ID=3; z=.02; } if(w<0.){ ID=4; z=.05; } } '
    elif k == 'south': g = 'for(int i=0;i<9;i++){ float w=length(p.xy-vec2(-.42+.42*float(i%3),-.42+.42*float(i/3)))-.10; if(w<.035){ ID=3; z=.02; } if(w<0.){ ID=4; z=.06*(1.-pow((w+.10)/.10,2.))+.02; } } '
    else: t = .25 if s == 'crafting' else 0.; g = gear('-.22', '.20', .34, 12, f'{t}', 3) + gear('.36', '-.10', .22, 8, f'{-t * 1.5 + .2}', 1) + gear('-.12', '-.44', .20, 8, f'{-t * 1.5}', 1) + 'float w=length(p.xy-vec2(.46,.48))-.09; if(w<0.){ ID=4; z=.04; } '
    return CASE + g + 'return (p.z-z)*.35;', matters(m)

@face('vault_(front|side|top|bottom).*', relief=.35)
def vault(n):
    k = n.split('_')[1]; om = n.endswith('ominous'); on = '_on' in n or 'eject' in n; ej = 'eject' in n; g = 'vec3(.12,1.1,1.5)' if om else 'vec3(1.7,.62,.08)'
    m = {1: 'steel(l,n,vec3(.20,.22,.25),.75)', 2: 'steel(l,n,vec3(.11,.13,.16),.8)', 3: 'steel(l,n,vec3(.80,.50,.28),.4)' if not om else 'patina(l,n,.75)', 4: f'glowing(plain(vec3(.1),.4,n),{g})' if on else 'polish(l,n,vec3(.03,.03,.035))', 6: f'glowing(plain(vec3(0),.9,n),{g}*.35)' if ej else 'plain(vec3(.008),.9,n)'}
    if k == 'front': g = 'float l=length(p.xy); float a=atan(p.y,p.x); if(l<.70){ ID=1; z=.0; if(l>.60){ ID=3; z=.05; } } for(int i=0;i<8;i++){ float b=.3927+.7854*float(i); vec2 e=rot(b)*p.xy; } float bt=length(vec2(abs(fract(a*1.27324)-.5)*l*.785,l-.65))-.032; if(bt<0.){ ID=1; z=.08; } for(int i=0;i<3;i++){ vec2 e=rot(1.0472*float(i)+.5236)*p.xy; if(abs(e.y)<.030&&l<.47){ ID=3; z=.09; } } if(abs(l-.42)<.038){ ID=3; z=.11; } if(l<.17){ ID=3; z=.12; } float ky=min(length(p.xy-vec2(0,.035))-.045,max(abs(p.x)-.020-.02*(-p.y),abs(p.y+.04)-.065)); if(ky<0.){ ID=%s; z=.02; } for(int i=-1;i<2;i+=2){ float w=length(p.xy-vec2(.50*float(i),.84)*1.)-.055; if(w<.02){ ID=3; z=.03; } if(w<0.){ ID=4; z=.05; } } ' % ('4' if on else '6')
    elif k == 'side': g = 'if(r<.72){ ID=2; float s=abs(abs(p.x)-abs(p.y))-.045; if(s<0.){ ID=1; z=.0; } float l=length(p.xy); if(l<.24){ ID=3; z=.04; } if(l<.15){ ID=4; z=.07*(1.-l*l*30.)+.03; } } '
    else: g = 'float l=length(p.xy); if(l<.66){ ID=3; z=.02; } if(l<.58){ ID=%s; z=%s; } if(l<.58&&min(abs(p.x),abs(p.y))<.035){ ID=1; z=.02; } ' % (('6', '-.3') if ej and k == 'top' else ('2', '-.06'))
    return CASE + g + 'return (p.z-z)*.35;', matters(m)
@face('trial_spawner_(side|top|bottom).*', relief=.4)
def tspawn(n):
    k = n.split('_')[2]; om = n.endswith('ominous'); act = '_active' in n or 'eject' in n; g = ('vec3(.10,1.0,1.4)' if om else 'vec3(1.9,.62,.06)') if act else ('vec3(.0,.06,.09)' if om else 'vec3(.10,.03,.0)')
    m = {1: 'steel(l,n,vec3(.19,.21,.24),.75)', 3: 'steel(l,n,vec3(.72,.45,.26),.5)', 4: f'glowing(plain(vec3(.01),.8,n),{g}*smoothstep(.75,.1,length(l.xy))*(.5+.9*fbm(l*4.)))', 2: 'steel(l,n,vec3(.10,.12,.15),.8)'}
    ej = 'float l=length(p.xy); if(l<.40){ ID=3; z=.04; } if(l<.31){ ID=4; z=-.35; } ' if 'eject' in n else ''
    g = 'if(r<.74){ ID=4; z=-.40; vec2 e=rot(.7854)*p.xy; vec2 f=abs(fract(e*2.2)-.5)/2.2; float s=min(f.x,f.y)-.040; if(s<0.){ ID=1; z=-.02+.03*sqrt(max(-s/.04,0.)); } float kn=length(f)-.075; if(kn<0.){ ID=3; z=.03; } } ' if k != 'bottom' else 'if(r<.72) ID=2; '
    return CASE + g + ej + 'return (p.z-z)*.25;', matters(m)
@face('respawn_anchor_(bottom|side\\d|top|top_off)', relief=.25)
def anchor(n):
    m = {1: 'obsid(l,n)', 2: 'steel(l,n,vec3(.80,.58,.26),.35)', 3: 'polish(l,n,vec3(.05,.03,.02))', 4: 'glowing(plain(vec3(.8,.5,.2),.4,n),vec3(1.9,1.1,.35)*(.6+.8*noise(l*9.)))', 5: 'glowing(plain(vec3(.02),.5,n),mix(vec3(.10,.0,.30),vec3(.95,.25,1.9),smoothstep(.35,.75,fbm(vec3(rot(length(l.xy)*4.+turn*6.2832)*l.xy*2.4,1.)))))'}
    st = 'vec2 w=p.xy*1.6; float ck=cells(vec3(w,3.)).y-cells(vec3(w,3.)).x; float z=-.05*(1.-smoothstep(.0,.05,ck)); ID=1; float l=length(p.xy); float a=atan(p.x,p.y)+3.1416; '
    if 'side' in n: g = f'if(abs(l-.60)<.055||abs(l-.26)<.035){{ ID=2; z=.05; }} if(l>.295&&l<.545){{ float s=floor(a/1.5708); ID=s<{int(n[-1])}.?4:3; z=.02; if(abs(fract(a/1.5708+.5)-.5)*1.5708*l<.030){{ ID=2; z=.05; }} }} if(l<.225){{ ID={"4" if int(n[-1]) else "3"}; z=.06*(1.-l*l*15.); }} '
    elif n.endswith('bottom'): g = ''
    else: g = 'float r=max(abs(p.x),abs(p.y)); if(l<.78){ ID=2; z=.05; } if(l<.68){ ID=%s; z=-.12; } ' % ('3' if n.endswith('off') else '5')
    return st + g + 'return (p.z-z)*.4;', matters(m)
@face('lodestone_(top|side)', relief=.3)
def lode(n):
    g = 'float l=length(p.xy); float s=min(star2(p.xy,4.,.66,.13),star2(rot(.7854)*p.xy,4.,.42,.13)); if(abs(l-.72)<.035||s<0.){ ID=2; z=-.02+(s<0.?.05*smoothstep(.0,-.09,s):.0); } ' if n.endswith('top') else 'if(abs(abs(p.y)-.62)<.060){ ID=2; z=.02; } float s=star2(p.xy,4.,.38,.10); if(s<0.||abs(length(p.xy)-.42)<.025){ ID=2; z=-.01; } '
    return 'vec2 e=1.-abs(p.xy); float z=-.05*smoothstep(.05,.0,min(e.x,e.y)); ID=1; ' + g + 'return (p.z-z)*.45;', matters({1: 'photoM(p.xy,n,.75,.8)', 2: 'steel(l,n,vec3(.80,.58,.26),.4)'}), dict(base='smooth_stone')
@face('grindstone_(side|round)', relief=.2, mask=True)
def grind(n):
    if n.endswith('round'): return 'ID=1; return (p.z-.05*fbm3(p*12.))*.8;', matters({1: 'stone(l*1.4,n,vec3(.40,.38,.35))'})
    return 'vec2 q=p.xy-vec2(-.25,.25); float l=length(q); ID=1; float z=-.05*smoothstep(.62,.75,l)+.012*sin(l*46.); if(l<.20){ ID=2; z=.05; } if(l<.09){ ID=3; z=.09; } return (p.z-z-.02*fbm3(p*14.))*.6;', matters({1: 'stone(l*1.4,n,vec3(.40,.38,.35))', 2: 'steel(l,n,vec3(.20,.19,.19),.8)', 3: 'steel(l,n,vec3(.60),.3)'})
@face('stonecutter_(side|top|bottom)', relief=.25, mask=True)
def cutter(n):
    m = {1: 'photoM(p.xy,n,.7,.8)', 2: 'wood(l.yxz*1.3,n,vec3(.30,.16,.06))', 3: 'steel(l,n,vec3(.45),.5)', 4: 'plain(vec3(.01),.9,n)'}
    if n.endswith('side'): return 'float z=0.; ID=2; if(p.y>.0){ ID=3; z=.03; } if(p.y>.09){ ID=1; z=.0;} if(p.y<-.0&&abs(p.x)<.62&&p.y>-.80){ z=-.07; ID=1; } for(int i=0;i<2;i++){ float w=length(vec2(abs(p.x)-.82,p.y+.5+.0*float(i)))-.05; if(w<0.){ ID=3; z=.04; } } return (p.z-z)*.5;', matters(m), dict(base='smooth_stone')
    return 'float r=max(abs(p.x),abs(p.y)); float z=0.; ID=1; if(r>.84){ ID=3; z=.03; } ' + ('float s=max(abs(p.y)-.055,abs(p.x)-.62); if(s<.06){ ID=3; z=.02; } if(s<0.){ ID=4; z=-.4; } if(abs(abs(p.y)-.46)<.022&&r<.8){ ID=3; z=.02; } ' if n.endswith('top') else '') + 'return (p.z-z)*.4;', matters(m), dict(base='smooth_stone')
@face('reinforced_deepslate_(side|top|bottom)', relief=.35)
def reinf(n): return CASE + 'if(r<.735){ ID=3; z=-.07; float s=abs(abs(p.x)-abs(p.y))*.7071-.085; if(s<0.){ ID=1; z=-.0; } if(length(p.xy)<.20){ ID=1; z=.05; } for(int i=0;i<4;i++){ vec2 e=rot(1.5708*float(i)+.7854)*p.xy-vec2(.45,0); if(length(e)<.045) z=.04; } } return (p.z-z)*.4;', matters({1: 'steel(l,n,vec3(.38,.40,.36),.8)', 2: 'photoM(p.xy,n,.7,.8)', 3: 'photoM(p.xy,n,.7,.8)'}), dict(base='deepslate_top')
@face('creaking_heart(_top)?(_awake|_dormant)?', relief=.4)
def creak(n):
    aw = n.endswith('awake'); top = '_top' in n; m = {1: 'bark(l*.8,n,vec3(.30,.27,.25))', 2: 'glowing(resin(l,n),vec3(1.4,.42,.03)*(.5+.9*fbm(l*4.)))' if aw else ('resin(l,n)' if n.endswith('dormant') else 'plain(vec3(.035,.02,.015),.8,n)'), 3: 'wood(l*1.5,n,vec3(.55,.50,.46))'}
    if top: return 'float l=length(p.xy)+.03*noise(p*6.); ID=l>.86?1:3; float z=l>.86?-.02+.05*fbm3(p*9.):-.02+.008*sin(l*70.); if(l<.34){ ID=2; z=.03*fbm3(p*7.)-.03; } return (p.z-z)*.5;', matters(m)
    return 'float z=-.10*pow(abs(sin(p.x*9.+2.*fbm(vec3(p.xy*vec2(2.,1.2),1.)))),3.)-.05*fbm3(vec3(p.x*9.,p.y*2.5,2.)); ID=1; float h=length(p.xy*vec2(1.5,1.))-.44+.10*(noise(p*5.)-.5); if(h<.13) z=max(z,.07-.5*abs(h-.06)); if(h<0.){ ID=2; z=-.16+.06*fbm3(p*6.); } return (p.z-z)*.4;', matters(m)
book.MORE += 'Mat resin(vec3 p,vec3 n){ Mat m=plain(mix(vec3(.62,.16,.01),vec3(.85,.38,.04),fbm(p*5.)),.06,rough3(n,p,5.,.1)); m.coat=1.; m.soft=.6; return m; }\n'
@face('(repeating_|chain_)?command_block_(front|back|side|conditional)', relief=.25)
def command(n):
    c = {'r': 'vec3(.24,.14,.46)', 'c': 'vec3(.22,.46,.36)'}[n[0]] if not n.startswith('command') else 'vec3(.62,.34,.18)'; k = n.rsplit('_', 1)[-1]
    m = {1: f'paint(l,n,{c})', 2: 'steel(l,n,vec3(.10,.10,.11),.6)', 3: 'polish(l,n,vec3(.01,.02,.02))', 4: 'glowing(plain(vec3(.1),.4,n),vec3(.25,1.3,.35))', 5: 'glowing(plain(vec3(.1),.4,n),vec3(1.5,.75,.1)*step(.5,fract(h11(floor(l.x*3.7+9.)+floor(l.y*9.)*7.)+turn)))'}
    a = {'front': 'float s=max(abs(p.y)-.30*(1.-(p.x+.1)/.5),max(-p.x-.12,p.x-.40)); s=min(s,max(abs(p.y)-.09,abs(p.x+.26)-.18));', 'back': 'float s=abs(length(p.xy)-.22)-.05;', 'side': 'float s=max(abs(p.x)-.26*(1.-(p.y+.1)/.5),max(-p.y-.12,p.y-.40)); s=min(s,max(abs(p.x)-.08,abs(p.y+.26)-.18));', 'conditional': 'float s=min(abs((abs(p.x)+abs(p.y))*.7071-.26)-.04,length(p.xy)-.07);'}[k]
    return CASE + 'if(r<.735){ ID=2; float b=box2(p.xy,vec2(.56,.50),.04); if(b<0.){ ID=3; z=-.10; ' + a + ' if(s<0.) ID=4; } vec2 g=fract(vec2(p.x*7.4,p.y*18.))-.5; if(b>.06&&max(abs(g.x),abs(g.y))<.28&&abs(p.x)<.6){ ID=5; z=-.02; } } return (p.z-z)*.45;', matters(m)
W = 'acacia|birch|cherry|dark_oak|jungle|mangrove|oak|pale_oak|spruce|poplar|bamboo|crimson|warped|iron|copper|exposed_copper|weathered_copper|oxidized_copper'
@face(f'({W})_door_(top|bottom)', relief=.4)
def fdoor(n):
    k, h = n.split('_door_'); s = '.5' if h == 'top' else '-.5'; kind = 'copper' if k.endswith('copper') else k
    return f'float d=9.; vec3 q=vec3(p.x*.5,p.y*.5+{s},p.z*.5); {FRAME}{DOORS[kind]()} d=part(d,o*.85,1,q); return d*1.6;', door_mat(k)
def win4(x, w): return ''.join(window(a, b, w, w) for a in (-x, x) for b in (-x, x))
TRAPS = {'oak': win4(.17, .115) + RINGK.replace('.36,-.10', '.0,-.35').replace('q.x-.36,q.y+.025', 'q.x,q.y+.275'), 'spruce': planks(5) + straps((.30, -.30)), 'birch': panel(0, 0, .33, .33) + window(0, 0, .16, .16), 'jungle': ''.join(window(x, 0, .075, .30) for x in (-.24, 0, .24)), 'acacia': ''.join(window(x, y, .075, .13) for x in (-.24, 0, .24) for y in (-.18, .18)),
 'dark_oak': panel(-.18, .18, .13, .13) + panel(.18, .18, .13, .13) + panel(-.18, -.18, .13, .13) + panel(.18, -.18, .13, .13), 'mangrove': 'float cx=length(q.xy)-.30; o=ss(o,cx,.015); d=part(d,max(cx,abs(q.z)-.012),91,q); d=part(d,max(min(abs(q.x),abs(q.y))-.022,max(cx,abs(q.z)-.06)),2,q); ', 'cherry': 'for(int i=0;i<4;i++){ float a=float(i)*PI/2.; float f=length(q.xy-.17*vec2(cos(a),sin(a)))-.125; o=ss(o,f,.015); d=part(d,max(f,abs(q.z)-.012),91,q);} ',
 'pale_oak': window(0, 0, .22, .22) + 'd=part(d,max(min(abs(q.x+q.y),abs(q.x-q.y))*.7071-.022,max(max(abs(q.x),abs(q.y))-.24,abs(q.z)-.06)),2,q); ', 'poplar': ''.join(panel(0, y, .36, .07) for y in (.30, .10, -.10, -.30)), 'bamboo': 'float k=q.x*8.; float bz=sqrt(max(.25-pow(fract(k)-.5,2.),0.))/8.; o=max(max(abs(q.x)-.5,abs(q.y)-.5),abs(q.z)-.045-bz)*.7; ' + brace((.32, -.32), .05), 'crimson': planks(4) + brace((.36, -.36), .07) + window(0, 0, .13, .13),
 'warped': 'o=ss(o,box2(q.xy,vec2(.13,.30),.12),.03); d=part(d,max(box2(q.xy,vec2(.13,.30),.12),abs(q.z)-.012),91,q); ', 'iron': win4(.17, .10) + 'for(int i=0;i<4;i++) d=part(d,ball(vec3(abs(q.x)-.42,abs(q.y)-.42*float(i%2),abs(q.z)-.097),.03),3,q); ', 'copper': 'for(int i=0;i<4;i++){ vec2 e=rot(1.5708*float(i))*q.xy-vec2(.23,0); float f=max(abs(e.y)-.55*(e.x+.12),e.x-.10); o=ss(o,f,.01); d=part(d,max(f,abs(q.z)-.012),91,q);} d=part(d,cyl(rx(q,PI/2.),.09,.13,.02),3,q); '}
@face(f'({W})_trapdoor', relief=.4)
def ftrap(n):
    k = n[:-9]; kind = 'copper' if k.endswith('copper') else k; return f'float d=9.; vec3 q=p*.5; {FRAME.replace("vec3(.5,1.,.095)", "vec3(.5,.5,.095)")}{TRAPS[kind]} d=part(d,o*.85,1,q); return d*1.6;', door_mat(k)

# doors and hatches out of photographed wood
import re as _re
def _wood(put, name):
    def f(n):
        r = put(n); k = _re.split('_door_|_trapdoor', n)[0]
        if k in ('iron', 'bamboo', 'crimson', 'warped') or k.endswith('copper'): return r
        b = f'stripped_{k}_' + ('stem' if k in ('crimson', 'warped') else 'log'); m = r[1]
        m = m.replace('Mat matter(', 'Mat old_(', 1) + ' Mat matter(int id,vec3 p,vec3 n,vec3 l){ if(id==1) return photoM(l.xy*1.6,n,.6,.8); if(id==2){ Mat m=photoM(l.xy*1.6+.37,n,.6,.8); m.c*=.72; return m; } return old_(id,p,n,l); }'
        return r[0], '@@' + m.replace('Mat old_(', 'Mat matter_(', 1).replace('return old_(', 'return matter_('), dict(base=b)
    return f
from faces import FACES as _F
for i, (p, f, o) in enumerate(_F):
    if f in (fdoor, ftrap): _F[i] = (p, _wood(f, ''), o)
