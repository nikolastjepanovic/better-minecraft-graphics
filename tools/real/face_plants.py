"""Plants, mushrooms and corals, rendered as real bodies in front of nothing."""
from book import *
from faces import face
import book
book.MORE += '''
float branch(vec3 q,float len,float r,float an,float k,int n,float sw){ float d=9.,s=1.; q.x+=.05*sin(q.y*5.+sw); for(int i=0;i<n;i++){ d=min(d,cone(q,vec3(0),vec3(0,len,0),r,r*.74)*s); q.y-=len; q=ry(q,1.9+float(i)*.7+sw); q.x=abs(q.x); q=rz(q,-an); q/=k; s*=k; } return d; }
Mat coralm(vec3 p,vec3 n,vec3 c){ float g=noise(p*42.); vec3 a=mix(c*.55,c*1.25,smoothstep(.3,.75,fbm(p*6.))); Mat m=plain(mix(a,min(c*2.2+.12,vec3(.95)),smoothstep(.74,.86,g)*.6),.55,rough3(n,p,26.,.35)); m.coat=.5; m.soft=.25; return m; }
'''
def P(rx): return face(rx, trace=True, dim=0, relief=0)
STEM = 'd=part(d,length(vec2(bez(p.xy,vec2({x0},-1.05),vec2({cx},{cy}),vec2({x1},{y1})),p.z))-{r},2,p); '
def stem(x1, y1, x0=0, cx=None, cy=-.4, r=.026): return STEM.format(x0=x0, cx=(x0 if cx is None else cx), cy=cy, x1=x1, y1=y1, r=r)
def blade(x, lean, h, w=.075, z=0, i=3): return f'{{ vec3 e=p-vec3({x},-1.02,{z}); float t=clamp(e.y/{h},0.,1.); e.x-={lean}*t*t; d=part(d,max(max(abs(e.x)-{w}*pow(sin(3.14*(t*.88+.10)),.7),abs(e.z-.25*abs(e.x))-.014),max(-e.y,e.y-{h}))*.55,{i},e); }} '
GREEN = {2: 'leaf(l,n,vec3(.09,.26,.035))', 3: 'leaf(l,n,vec3(.07,.25,.03))'}
def bloom(x, y, k, r, w, tilt=.5, turn=0., heart=.05, i=1, cup=.0): return f'{{ vec3 f=ry(rx(p-vec3({x},{y},.05),{tilt}),{turn}); for(int k=0;k<{k};k++){{ vec3 g=ry(f,6.2832*float(k)/{k}.); g.y-={cup}*g.x*g.x*4.; d=part(d,egg(g-vec3({r},.0,0),vec3({r},.018,{w}))*.8,{i},g); }} d=part(d,egg(f-vec3(0,.02,0),vec3({heart},{heart}*.9,{heart})),9,f); }} '
@P('blue_orchid')
def orchid(n):
    s = stem(-.18, .62, cx=.22, cy=.2) + stem(.42, .30, x0=0, cx=.05, cy=-.2, r=.02) + stem(-.52, -.02, cx=-.05, cy=-.5, r=.018); b = [(-.20, .66, .1), (.10, .48, .9), (.46, .34, .5), (.30, .02, 1.2), (-.56, .02, .3), (-.30, -.22, .8)]
    return 'float d=9.; ' + s + ''.join(bloom(x, y, 5, .115, .075, 1.15, t, .042, cup=.6) for x, y, t in b) + blade(-.02, -.62, .55, .11) + blade(.02, .60, .60, .11, .1) + 'return d;', matters({**GREEN, 1: 'petal(l,n,mix(vec3(.75,.86,.95),vec3(.04,.30,.80),smoothstep(.03,.13,length(l.xz))))', 9: 'petal(l,n,vec3(.90,.72,.20))'})
@P('lily_of_the_valley')
def lily(n):
    b = [(-.60, .40), (-.44, .56), (-.22, .64), (-.72, .20), (-.02, .56)]
    return 'float d=9.; ' + 'd=part(d,length(vec2(bez(p.xy,vec2(.05,-1.05),vec2(.35,.95),vec2(-.72,.42)),p.z))-.020,2,p); ' + ''.join(f'{{ vec3 e=p-vec3({x},{y - .06},.04); d=part(d,stick(e,vec3(0,.10,0),vec3(.05,.22,-.03),.010),2,e); float a=atan(e.z,e.x); float s=egg(e,vec3(.098,.105,.098)); s=su(s,cone(e,vec3(0,-.05,0),vec3(0,-.105,0),.075,.105+.014*sin(a*6.)),.03); s=max(s,-egg(e-vec3(0,-.07,0),vec3(.078,.10,.078))); d=part(d,s*.8,1,e); }} ' for x, y in b) + blade(.12, .38, 1.35, .20) + blade(.02, .62, .95, .19, .15) + 'return d;', matters({**GREEN, 1: 'petal(l,n,vec3(.90,.91,.86))'})
@P('torchflower')
def torchf(n): return 'float d=9.; ' + stem(0, .30, r=.045) + 'for(int i=0;i<6;i++){ float a=float(i)*1.047; vec3 e=ry(p-vec3(0,.22,0),a); float t=clamp(e.y/.72,0.,1.); e.x-=.16*sin(t*3.14)+.02; d=part(d,max(max(abs(e.z)-.13*sin(3.14*pow(t*.95+.03,.8)),abs(e.x+.5*e.z*e.z)-.018),max(-e.y,e.y-.72))*.6,1,vec3(e.x,t,e.z)); } d=part(d,egg(p-vec3(0,.24,0),vec3(.12,.10,.12)),4,p); ' + ''.join(blade(.0, l, h, w, z, i) for l, h, w, z, i in ((-.75, .55, .10, 0, 3), (.75, .60, .10, .05, 3), (-.45, .72, .10, .1, 5), (.42, .70, .10, -.05, 5), (.12, .5, .1, .2, 3))) + 'return d;', matters({2: 'leaf(l,n,vec3(.20,.24,.10))', 3: 'leaf(l,n,vec3(.02,.17,.13))', 5: 'leaf(l,n,vec3(.15,.05,.17))', 1: 'glowing(petal(l,n,mix(vec3(.85,.16,.03),vec3(.95,.62,.05),smoothstep(.2,.8,l.y))),vec3(.35,.14,.01)*l.y)', 4: 'petal(l,n,vec3(.42,.06,.04))'})
def cap(x, y, r, h, s, i=1, st=4): return f'{{ vec3 e=rz(p-vec3({x},{y},0),{s}); float c=egg(e,vec3({r},{h},{r})); c=max(c,-e.y-.02+.05*(1.-length(e.xz)/{r})); c=ss(c,egg(e-vec3(0,-{h}*.30,0),vec3({r}*.90,{h}*.75,{r}*.90)),.02); d=part(d,c*.8,{i},e); d=part(d,cone(p,vec3({x},{y}+{h}*.5,0),vec3({x}*.8,-1.05,0),{r}*.20,{r}*.27)-.008*noise(p*9.),{st},p); d=part(d,max(length(vec2(length(e.xz)-{r}*.24,e.y+.16*0.+.10))-.03,-9.),{st},e); }} '
SPOT = 'Mat matter(int id,vec3 p,vec3 n,vec3 l){ if(id==1){ if(n.y<-.25&&length(l)>.0&&l.y<.05){ float g=.5+.5*sin(atan(l.z,l.x)*60.); return plain(%s*(.45+.6*g),.8,n); } vec2 k=cells(l*%s); float s=smoothstep(%s,%s-.05,k.x); Mat m=skin(l,n,mix(%s*(.7+.5*fbm(l*6.)),%s,s)); return m; } if(id==4) return bone(l*1.5,n,%s); return leaf(l,n,vec3(.08,.2,.03)); }'
@P('(red|brown)_mushroom|(crimson|warped)_fungus')
def mush(n):
    k = n.split('_')[0]; s = {'red': ('vec3(.80,.76,.66)', '5.2', '.27', '.27', 'vec3(.58,.018,.012)', 'vec3(.88,.84,.74)', 'vec3(.82,.76,.62)'), 'brown': ('vec3(.62,.46,.32)', '4.', '.02', '.02', 'vec3(.34,.17,.08)', 'vec3(.4,.25,.14)', 'vec3(.66,.52,.38)'), 'crimson': ('vec3(.45,.12,.08)', '4.6', '.27', '.27', 'vec3(.32,.012,.018)', 'vec3(.92,.34,.03)', 'vec3(.34,.10,.09)'), 'warped': ('vec3(.10,.34,.32)', '4.6', '.26', '.26', 'vec3(.015,.30,.28)', 'vec3(.92,.34,.04)', 'vec3(.20,.05,.13)')}[k]
    g = {'red': cap('.05', '-.28', '.42', '.36', '-.08') + cap('-.45', '-.70', '.20', '.18', '.2') + cap('.52', '-.74', '.15', '.15', '-.2'), 'brown': cap('-.04', '-.30', '.50', '.24', '.06') + cap('.48', '-.70', '.24', '.13', '-.15'), 'crimson': cap('0.', '-.10', '.58', '.34', '.05') + cap('.02', '.28', '.34', '.26', '-.1'), 'warped': cap('0.', '.10', '.60', '.20', '.04') + cap('-.36', '-.52', '.26', '.12', '.15')}[k]
    return 'float d=9.; ' + g + 'return d;', SPOT % s
@P('nether_wart_stage[012]')
def wart(n):
    i = int(n[-1]); h = (.42, .92, 1.38)[i]; g = ''.join(f'{{ vec3 e=p-vec3({x},-1.05,{z}); float H={h * f:.3f}; e.x-=.06*sin(e.y*4.+{x}*9.); float s=cone(e,vec3(0),vec3(0,H,0),.085,.055); s=su(s,egg(e-vec3(0,H,0),vec3({r},{r}*.86,{r})),.06); s-=.035*noise(e*13.); d=part(d,s*.7,1,e); }} ' for x, z, f, r in ((-.62, 0, 1, .10 + .055 * i), (.55, .05, .90, .10 + .05 * i), (-.05, .15, .55, .08 + .04 * i), (.20, -.1, .72, .06 + .035 * i), (-.88, .1, .45, .05 + .03 * i), (.88, 0, .5, .05 + .03 * i)))
    return 'float d=9.; ' + g + 'return d;', matters({1: 'flesh(l,n,mix(vec3(.17,.008,.012),vec3(.46,.022,.028),smoothstep(.35,.7,fbm(l*5.))))'})
@P('dead_bush')
def dbush(n): return 'float d=9.; vec3 q=p-vec3(0,-1.05,0); d=part(d,branch(q,.50,.055,.52,.80,6,.3)*.75,1,p); d=part(d,branch(rz(q,.42),.34,.040,.60,.80,5,1.4)*.75,1,p); d=part(d,branch(rz(q,-.46),.36,.040,.55,.80,5,2.6)*.75,1,p); return d;', matters({1: 'bark(l,n,vec3(.27,.155,.07))'})
@P('lily_pad')
def pad(n): return 'float r=length(p.xy); float a=atan(p.x,p.y-.02); float o=r-.90-.02*sin(a*9.); o=max(o,.10*0.+(.20*(p.y)-abs(p.x))*.95*step(0.,p.y)); float z=.10*smoothstep(.70,.93,r); float v=pow(abs(cos(a*8.)),40.)*smoothstep(.0,.2,r)*(1.-r); float s=max(o,abs(p.z-z)-.02-.02*v)*.6; ID=1; return s;', 'Mat matter(int id,vec3 p,vec3 n,vec3 l){ float r=length(l.xy),a=atan(l.x,l.y-.02); float v=pow(abs(cos(a*8.)),30.); float w=smoothstep(.06,.0,abs(fbm(l*5.)-.5)); Mat m=plain(vec3(.40)*(.75+.35*fbm(l*6.))*(1.-.12*w)+.16*v,.28,rough3(n,l,14.,.12)); m.coat=1.; m.soft=.2; return m; }'
@P('sunflower_back')
def sback(n): return 'float d=9.; for(int k=0;k<16;k++){ vec3 g=rz(p,.3927*float(k)+.1); float R=k%2==0?.30:.36; d=part(d,egg(g-vec3(R,0,-.05*float(k%2)),vec3(.16,.085,.02))*.8,k%2==0?1:3,g); } d=part(d,egg(p-vec3(0,0,.05),vec3(.26,.26,.10)),2,p); d=part(d,cyl(rx(p-vec3(0,0,.18),PI/2.),.07,.12,.03),2,p); return d;', matters({**GREEN, 1: 'petal(l,n,vec3(.80,.48,.03))', 3: 'leaf(l,n,vec3(.10,.27,.04))'})
@P('cactus_flower')
def cflower(n): return 'float d=9.; vec3 q=p-vec3(0,-.92,0); for(int j=0;j<3;j++) for(int k=0;k<9;k++){ float a=6.2832*(float(k)+.5*float(j))/9.; vec3 g=ry(q,a); float A=.55+.28*float(j); g=rz(g,-(1.5708-A)); float t=clamp(g.y/.98,0.,1.); d=part(d,max(max(abs(g.z)-.13*sin(3.14*pow(t*.96+.02,1.15)),abs(g.x+.10*sin(t*3.1)+.6*g.z*g.z)-.016),max(-g.y,g.y-.98+.10*float(j)))*.55,1,vec3(g.x,t,g.z)); } for(int k=0;k<14;k++){ float a=float(k)*2.4; vec3 b=vec3(cos(a)*.16,.52,sin(a)*.16); d=part(d,stick(q,vec3(0),b,.010),4,q); d=part(d,ball(q-b,.026),9,q);} return d;', matters({1: 'petal(l,n,mix(vec3(.62,.10,.18),vec3(.92,.46,.50),smoothstep(.1,.9,l.y)))', 4: 'petal(l,n,vec3(.80,.74,.45))', 9: 'petal(l,n,vec3(.92,.66,.10))'})
@P('(open|closed)_eyeblossom')
def eyeb(n):
    op = n[0] == 'o'; f = bloom(0, .22, 6, .20, .10, .75, .2, .085, cup=.5) if op else 'd=part(d,egg(p-vec3(0,.20,0),vec3(.17,.22,.17))+.014*sin(atan(p.z,p.x)*6.),1,p*vec3(1,0,1)); '
    return 'float d=9.; ' + stem(0, .15, cx=.10, cy=-.4, r=.03) + f + blade(0, -.50, .52, .10) + blade(0, .52, .56, .10, .05) + 'return d;', matters({2: 'leaf(l,n,vec3(.055,.045,.045))', 3: 'leaf(l,n,vec3(.075,.060,.060))', 1: 'petal(l,n,vec3(.72,.68,.70))' if op else 'petal(l,n,vec3(.34,.30,.32))', 9: 'glowing(petal(l,n,vec3(.95,.45,.03)),vec3(1.6,.55,.02))'})
CORAL = {'tube': 'vec3(.035,.10,.62)', 'brain': 'vec3(.62,.12,.38)', 'bubble': 'vec3(.42,.035,.44)', 'fire': 'vec3(.56,.022,.035)', 'horn': 'vec3(.68,.52,.045)'}
@P('(dead_)?(tube|brain|bubble|fire|horn)_coral(_fan)?')
def coral(n):
    dead = n.startswith('dead'); k = n.replace('dead_', '').split('_')[0]; c = 'vec3(.33,.30,.28)' if dead else CORAL[k]; m = matters({1: f'coralm(l,n,{c})', 2: f'coralm(l,n,{c}*.18)'}); s = sum(map(ord, k)) % 7
    if n.endswith('fan'):
        # a sea fan: fine branches from one foot, grown together like lace
        lobes = {'tube': 5, 'brain': 3, 'bubble': 7, 'fire': 4, 'horn': 6}[k]
        return f'vec2 q=p.xy-vec2(0,-1.08); float r=length(q),a=atan(q.x,q.y); float R=1.32*(.80+.20*abs(cos(a*{lobes}.*.5)))*(.78+.22*cos(a*.95))+.05*(noise(vec3(q*9.,{s}.))-.5); float w=a+.10*sin(r*7.+a*3.)+.05*noise(vec3(q*6.,1.)); float f=6.+floor(r*5.)*4.; float rib=(abs(fract(w*f*.5)-.5))/f*2.*r-.017*(1.25-.5*r); float web=(abs(fract(r*9.+.35*sin(w*f*1.57*2.))-.5))/9.-.011; float o=max(min(rib,web),r-R); o=max(o,abs(a)-1.42); float z=.10*sin(a*3.)+.05*sin(r*6.); ID=1; return (length(vec2(max(o,0.),p.z-z))-.020+min(o,0.)*.0)*.45;', m
    g = {'tube': ''.join(f'{{ vec3 e=rz(p-vec3({x},-1.05,{z}),{-x * .35:.3f}); float H={h}; e.x+=.03*sin(e.y*6.+{x}*5.); float s=max(length(e.xz)-{r}*(.86+.22*e.y/H),max(-e.y,e.y-H))-.02; float h=max(length(e.xz)-{r}*.62,-(e.y-H+.16)); s=ss(s,h,.03); s-=.012*sin(e.y*30.); d=part(d,s*.75,h<.03?2:1,e); }} ' for x, z, h, r in ((-.58, 0, 1.15, .16), (-.20, .12, 1.62, .17), (.20, 0, 1.30, .18), (.60, .1, 1.0, .16), (0, .30, .85, .15), (-.82, .1, .62, .12), (.84, .05, .60, .12), (.38, .32, .62, .13))),
         'brain': 'vec3 e=p-vec3(0,-.35,0); float s=egg(e,vec3(.78,.70,.60)); s=su(s,cone(p,vec3(0,-1.05,0),vec3(0,-.6,0),.34,.30),.15); vec3 w=e+.10*vec3(noise(e*4.),noise(e*4.+5.),noise(e*4.+9.)); float g=abs(fract(fbm(w*2.3)*8.)-.5); s+=.055*smoothstep(.16,.02,g); d=part(d,s*.55,g<.09?2:1,e);',
         'bubble': 'for(int i=0;i<34;i++){ vec3 h=h33(vec3(i,2,6)); float a=float(i)*2.4; float R=.74*sqrt((float(i)+.5)/34.); float y=-.95+1.25*h.y*(1.-R*R*1.1); vec3 c=vec3(cos(a)*R,y,sin(a)*R*.55); d=su(d,ball(p-c,.11+.09*h.z),.025); } d=min(d,cone(p,vec3(0,-1.05,0),vec3(0,-.3,0),.40,.30)); ID=1; LOCAL=p;',
         'fire': 'vec3 q=p-vec3(0,-1.05,0); d=part(d,branch(q,.46,.095,.48,.83,6,.2)*.7,1,p); d=part(d,branch(rz(q,.5),.36,.075,.50,.83,5,1.2)*.7,1,p); d=part(d,branch(rz(q,-.52),.38,.075,.46,.83,5,2.2)*.7,1,p);',
         'horn': 'vec3 q=p-vec3(0,-1.05,0); for(int i=0;i<9;i++){ float a=(float(i)-4.)*.24; vec3 e=ry(rz(q,-a),float(i)*1.3); float L=.95+.55*h11(float(i)*3.7); d=part(d,(cone(e,vec3(0),vec3(0,L,0),.115,.045)-.020*noise(e*22.))*.8,1,p); for(int k=0;k<3;k++){ vec3 f=ry(e-vec3(0,L*(.40+.18*float(k)),0),float(k)*2.1); d=part(d,cone(f,vec3(0),vec3(.20,.26,0),.060,.030)-.015*noise(f*22.),1,p); } }'}[k]
    return 'float d=9.; ' + g + ' return d;', m
@face('spore_blossom', trace=True, dim=0, relief=0, mask=False)
def spore(n): return 'float d=9.; for(int k=0;k<1;k++){ vec3 e=p-vec3(0,-1.,0); float t=clamp(e.y/1.86,0.,1.); float w=.84*sin(3.14*pow(t*.97+.02,.72)); d=part(d,max(max(abs(e.x)-w,abs(e.z-.12*cos(e.x*3.))-.02-.012*pow(abs(cos(atan(e.x,e.y+.2)*16.)),12.)),max(-e.y,e.y-1.86))*.5,1,vec3(e.x,t,e.z)); } return d;', matters({1: 'petal(l,n,mix(vec3(.90,.55,.10),mix(vec3(.62,.06,.32),vec3(.92,.34,.62),smoothstep(.1,.85,l.y)),smoothstep(.02,.16,l.y)))'})
