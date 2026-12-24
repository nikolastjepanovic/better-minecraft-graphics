"""Tools, weapons and what is carried in the hand. Handles run along y, the picture is turned so that the head is up right."""
from book import *
TIER = dict(wooden='wood(l.yxz,n,vec3(.34,.20,.09))', stone='stone(l*1.4,n,vec3(.36,.36,.37))', copper='copper(l,n)', iron='iron(l,n)', golden='gold(l,n)', diamond='gem(vec3(.20,.80,.80),n,.80)', netherite='netherite(l,n)')
HAFT = 'wood(l,n,vec3(.30,.165,.07))'
TURN = 'vec3 q=rz(p,-PI/4.);'
def tier(name, extra=''):
    t = name.split('_')[0]; return matters({1: TIER[t], 2: HAFT, 3: {'golden': 'steel(l,n,vec3(.75,.50,.20),.5)', 'netherite': 'steel(l,n,vec3(.55,.40,.22),.5)', 'diamond': 'steel(l,n,vec3(.50,.52,.55),.4)', 'wooden': 'leather(l,n,vec3(.16,.08,.035))', 'stone': 'leather(l*1.5,n,vec3(.15,.08,.04))', 'copper': 'steel(l,n,vec3(.60,.33,.22),.6)'}.get(t, 'steel(l,n,vec3(.42,.41,.40),.6)'), 4: 'leather(l,n,vec3(.13,.055,.025))'})
HANDLE = 'float hy=clamp(q.y,-1.22,%s); vec3 hq=q-vec3(.018*sin(q.y*2.2),0,0); float hr=.058+.012*smoothstep(-.9,-1.2,q.y)+.004*sin(q.y*9.); d=part(d,max(length(hq.xz*vec2(1.12,.9))-hr,abs(q.y-(%s-1.22)*.5)-(%s+1.22)*.5)-.004,2,q);'
def handle(top): return HANDLE % (top, top, top)

@thing('(wooden|stone|copper|iron|golden|diamond|netherite)_sword')
def sword(n):
    if n.startswith('wooden'): fu = '0.'
    else: fu = '.020*smoothstep(.034,.0,abs(b.x))*smoothstep(.86,.6,b.y)'
    return f'''float d=9.; {TURN} q=ry(q,.32); vec3 b=q-vec3(0,-.50,0); float w=.125-.022*clamp(b.y/1.7,0.,1.); float tip=max(b.y-1.36,0.); float s=max(abs(b.x)-w+tip*tip*1.05+tip*.12,max(-b.y,b.y-1.72)); float th=.050*(1.-.93*clamp(abs(b.x)/max(w-tip*tip*1.05-tip*.12,.01),0.,1.)); s=max(s,abs(b.z)-th+{fu})*.62; d=part(d,s,1,b);
    vec3 g=q-vec3(0,-.52,0); float gd=box(g+vec3(0,.16*g.x*g.x,0),vec3(.33,.036+.030*smoothstep(.16,.33,abs(g.x)),.060),.024); d=part(d,gd,3,q); d=part(d,box(g,vec3(.085,.062,.078),.02),3,q);
    vec3 h=q-vec3(0,-.83,0); float hd=cyl(h,.056+.006*sin(h.y*110.+atan(h.z,h.x))+.010*cos(h.y*5.),.27,.012); d=part(d,hd,4,q); d=part(d,egg(q-vec3(0,-1.15,0),vec3(.098,.092,.075)),3,q); return d;''', tier(n)

@thing('(wooden|stone|copper|iron|golden|diamond|netherite)_pickaxe')
def pickaxe(n):
    rough = '-.02*fbm3(q*9.)' if n.startswith('stone') else ''
    return f'''float d=9.; {TURN} q=ry(q,.30); {handle('1.02')} vec3 b=q-vec3(0,.86,0); float t=clamp(abs(b.x)/.86,0.,1.); float a=bez(b.xy,vec2(-.88,-.50),vec2(0,.42),vec2(.88,-.50))-mix(.092,.012,t*t); float s=extr(a,b.z,mix(.078,.018,t),.012){rough}; s=min(s,box(b+vec3(0,.02,0),vec3(.115,.135,.098),.02)); d=part(d,s*.8,1,b); d=part(d,box(q-vec3(0,.66,0),vec3(.074,.035,.074),.02),3,q); return d;''', tier(n)

@thing('(wooden|stone|copper|iron|golden|diamond|netherite)_axe')
def axe(n):
    rough = '-.022*fbm3(q*9.)' if n.startswith('stone') else ''
    return f'''float d=9.; {TURN} q=ry(q,{-.20 if n[0]=='g' else -.34}); {handle('.98')} vec3 b=q-vec3(-.06,.56,0); float x=-b.x; float up=.17+.95*max(x-.12,0.)*max(x-.12,0.)*1.1, lo=.17+2.0*max(x-.10,0.)*max(x-.10,0.); float s=max(b.y-up,-b.y-lo); s=max(s,length(b.xy-vec2(.32,-.06))-.92); s=max(s,-x-.17); float th=.084*(1.-.95*smoothstep(-.05,.62,x)); s=max(s*.7,abs(b.z)-th+.05*dot(b.xy,b.xy)){rough}; d=part(d,s*.75,1,b); d=part(d,box(b-vec3(.20,0,0),vec3(.075,.13,.07),.02),1,b); d=part(d,box(q-vec3(0,.94,0),vec3(.050,.06,.03),.01),3,q); return d;''', tier(n)

@thing('(wooden|stone|copper|iron|golden|diamond|netherite)_shovel')
def shovel(n):
    return f'''float d=9.; {TURN} q=ry(q,.42); {handle('.42')} vec3 b=q-vec3(0,.74,0); b.z+=.55*b.x*b.x-.12*b.y*b.y; float w=.27-.10*smoothstep(.1,.50,b.y)*smoothstep(.1,.5,b.y); float s=max(abs(b.x)-w,-b.y-.33); s=max(s,length(b.xy*vec2(1.25,1.)-vec2(0,-.12))-.60); s=max(s,abs(b.z)-.026+.012*smoothstep(.1,.5,b.y))*.7; float rib=length(vec2(b.x,b.z*1.1))-.052*smoothstep(.34,-.3,b.y); s=min(s,max(rib,abs(b.y+.02)-.34)*.8); d=part(d,s,1,b); d=part(d,cyl(q-vec3(0,.34,0),.078,.14,.015),{1 if n[0] in 'cign' else 3},q); d=part(d,box(q-vec3(0,-1.19,0),vec3(.20,.05,.05),.045),2,q.yxz); return d;''', tier(n)

@thing('(wooden|stone|copper|iron|golden|diamond|netherite)_hoe')
def hoe(n):
    return f'''float d=9.; {TURN} q=ry(q,{-.20 if n[0]=='g' else -.36}); {handle('.88')} vec3 b=q-vec3(-.36,.62,0); float c=b.y+.30*b.x*b.x; float s=max(abs(b.x)-.37,abs(c)-(.075+.14*smoothstep(.06,-.36,b.x))); s=max(s,abs(b.z)+.06*c*c-.060*(1.-.75*smoothstep(.1,-.36,b.x)))*.75; s-=.006; d=part(d,s,1,b); d=part(d,box(q-vec3(0,.65,0),vec3(.095,.12,.09),.02),1,q); d=part(d,box(q-vec3(0,.86,0),vec3(.05,.045,.03),.01),3,q); return d;''', tier(n)

def spear_(n, small):
    return f'''float d=9.; {TURN} q=ry(q,.42); d=part(d,max(length(q.xz-vec2(.012*sin(q.y*3.),0))-.040,abs(q.y+.32)-.95),2,q); vec3 b=q-vec3(0,.86,0); float w=.165*sin(clamp((b.y+.30)/.72,0.,1.)*PI*.62+1.05*step(9.,b.y)); w=.17*smoothstep(-.33,-.16,b.y)*sqrt(clamp((.42-b.y)/.58,0.,1.)); float s=max(abs(b.x)-w,max(-b.y-.33,b.y-.42)); s=max(s,abs(b.z)-.045*(1.-.9*clamp(abs(b.x)/max(w,.02),0.,1.)))*.6; d=part(d,s,1,b); float y=q.y-.52; d=part(d,max(length(q.xz)-.058-.007*abs(sin(y*75.+atan(q.z,q.x)*.5)),abs(y)-.13),4,q); return d;''', tier(n)
thing('(wooden|stone|copper|iron|golden|diamond|netherite)_spear')(lambda n: spear_(n, 0))

@thing('mace')
def mace(n): return f'''float d=9.; {TURN} q=ry(q,.5); d=part(d,cyl(q-vec3(0,-.30,0),.052+.010*step(.5,fract(q.y*3.2)),.88,.01),2,q); vec3 b=q-vec3(0,.72,0); float s=box(b,vec3(.33),.05); vec3 a=abs(b); s=min(s,box(vec3(a.x-.34,b.y,b.z),vec3(.06,.13,.13),.03)); s=min(s,box(vec3(b.x,a.y-.34,b.z),vec3(.13,.06,.13),.03)); s=min(s,box(vec3(b.x,b.y,a.z-.34),vec3(.13,.13,.06),.03)); s=max(s,-(abs(abs(a.x-a.y)-.07)-.012)*1.-.0)-.0; s=min(s,box(b,vec3(.30),.05)); d=part(d,s*.9,1,b); d=part(d,cyl(q-vec3(0,.34,0),.095,.05,.02),3,q); d=part(d,cyl(q-vec3(0,-1.14,0),.085,.05,.03),3,q); return d;''', matters({1: 'steel(l,n,vec3(.26,.28,.32),.9)', 2: 'steel(l,n,vec3(.42,.48,.66),.3)', 3: 'steel(l,n,vec3(.55,.52,.47),.5)'})

@thing('trident')
def trident(n): return f'''float d=9.; {TURN} q=ry(q,.3); d=part(d,cyl(q-vec3(0,-.38,0),.048,.84,.01),1,q); float x=abs(q.x); float s=length(vec2(max(x-.0,0.)*0.+min(length(vec2(x,q.z)),9.),0))-.045*smoothstep(1.22,.95,q.y); s=max(s,max(q.y-1.22,.3-q.y)); float a=bez(vec2(x,q.y),vec2(0,.38),vec2(.36,.36),vec2(.33,.78)); a=length(vec2(a,q.z))-.045; s=min(s,a); float o=max(length(vec2(x-.33+.02*(q.y-.78),q.z))-.046*smoothstep(1.08,.86,q.y),max(q.y-1.08,.76-q.y)); s=min(s,o); vec2 k=vec2(min(x,abs(x-.33)),q.y); float c=max(abs(k.x)-(.115-(q.y-((x>.17)?.80:.94))*.75)*step((x>.17)?.80:.94,q.y),abs(q.z)-.016); c=max(c,q.y-((x>.17)?.95:1.09)); s=min(s,max(c,((x>.17)?.80:.94)-q.y)*.6); d=part(d,s*.85,1,q); d=part(d,ball(q-vec3(0,.38,0),.085),2,q); d=part(d,cyl(q-vec3(0,-1.2,0),.07,.05,.03),2,q); return d;''', matters({1: 'steel(l,n,mix(vec3(.16,.42,.38),vec3(.45,.62,.55),fbm(l*7.)),.75)', 2: 'steel(l,n,vec3(.72,.58,.32),.5)'})

@thing('shears')
def shears(n): return f'''float d=9.; vec3 q=rz(p,-PI/4.); for(int i=0;i<2;i++){{ float g=i==0?1.:-1.; vec3 b=q; b.xy=rot(-g*.24)*b.xy; b.z-=g*.022; float w=.105*sqrt(clamp((1.20-b.y)/1.05,0.,1.)); float s=max(abs(b.x-.02*g)-w,max(-b.y,b.y-1.2)); s=max(s,abs(b.z)-.018); d=part(d,s*.7,1,b); vec2 o=b.xy-vec2(.10*g,-.72); float r=abs(length(o*vec2(1.25,.85))-.24); d=part(d,(length(vec2(r,b.z))-.052)*.8,2,b); d=part(d,stick(b,vec3(0,.02,0),vec3(.05*g,-.45,0),.05),2,b); }} d=part(d,cyl(rx(q,PI/2.),.065,.07,.02),1,q); return d;''', matters({1: 'steel(l,n,vec3(.66,.66,.67),.15)', 2: 'skin(l,n,vec3(.02,.02,.022))'})

@thing('flint_and_steel')
def fas(n): return '''float d=9.; vec3 q=ry(rz(p-vec3(-.38,.34,0),.35),.35); float a=atan(q.y,q.x); float r=length(q.xy*vec2(1.,.82)); float s=extr(max(abs(r-.40)-.075,-(q.x*1.-.18)*1.*-1.),q.z,.06,.02); s=max(s,q.x-.24); d=part(d,s,1,q); d=part(d,stick(q,vec3(.22,.36,0),vec3(.30,.26,0),.05),1,q); d=part(d,stick(q,vec3(.22,-.36,0),vec3(.30,-.26,0),.05),1,q); vec3 f=rx(ry(p-vec3(.42,-.40,0),.5),.4); float k=max(facets(f*vec3(1.,.9,1.5),.40,3.,16)*.62,-(length(f-vec3(-.45,.4,.5))-.36)); k-=.012*noise(f*9.); d=part(d,k,2,f); return d;''', matters({1: 'steel(l,n,vec3(.42,.42,.44),.6)', 2: 'flint(l,n)'})

@thing('flint')
def flint(n): return '''float d=9.; vec3 f=rx(ry(rz(p,-.5),.45),.35); float k=facets(f*vec3(1.15,.78,1.7),.66,11.,20)*.55; for(int i=0;i<7;i++){ vec3 c=(h33(vec3(i,4,2))*2.-1.)*vec3(.7,.95,.5); c=normalize(c)*vec3(.85,1.1,.62); k=max(k,-(length(f-c)-.36)*.8);} d=part(d,k*.8,1,f); return d;''', matters({1: 'flint(l,n)'})

@thing('brush')
def brush(n): return f'''float d=9.; {TURN} q=ry(q,.3); d=part(d,cyl(q-vec3(0,-.72,0),.07+.030*cos((q.y+.62)*4.2),.50,.03),2,q); d=part(d,cyl(q-vec3(0,-.10,0),.125+.010*step(.6,fract(q.y*9.)),.17,.015),1,q); vec3 b=q-vec3(0,.52,0); float a=atan(b.z,b.x); float r=length(b.xz)*(1.); float w=.12+.13*smoothstep(-.5,.1,b.y)-.12*smoothstep(.25,.62,b.y); d=part(d,max(r-w-.010*noise(vec3(a*14.,b.y*1.5,1.)),abs(b.y)-.54+.08*noise(vec3(b.x*30.,b.z*30.,2.)))*.6,3,b); return d;''', matters({1: 'steel(l,n,vec3(.80,.48,.30),.3)', 2: HAFT, 3: 'hair(l,n,vec3(.62,.42,.26))'})

@thing('fishing_rod(_cast)?|carrot_on_a_stick|warped_fungus_on_a_stick')
def rod(n):
    line = '' if n.endswith('cast') else '''vec3 t=rz(vec3(0,1.16,0),PI/4.); float li=length(vec2(bez(p.xy,t.xy,vec2(.80,.1),vec2(.52,-.52)),p.z))-.009; d=part(d,li,5,p); '''
    end = {'fishing_rod': 'vec3 k=p-vec3(.52,-.60,0); d=part(d,egg(k-vec3(0,.03,0),vec3(.085,.10,.085)),k.y>.03?6:7,k); float hk=length(vec2(abs(length(k.xy-vec2(-.05,-.22))-.065),k.z))-.014; hk=max(hk,-(k.x*0.+max(k.y+.20,-(k.x+.05)))); d=part(d,min(hk,stick(k,vec3(.015,-.06,0),vec3(.015,-.22,0),.013)),1,k);',
           'carrot_on_a_stick': CARROT.replace('POS', 'rz(p-vec3(.50,-.66,0),.35)*2.6').replace('d=part(d,', 'd=part(d,(1./2.6)*'), 'warped_fungus_on_a_stick': FUNGUS.replace('POS', '(p-vec3(.50,-.72,0))*2.3').replace('d=part(d,', 'd=part(d,(1./2.3)*')}.get(n, '')
    return f'''float d=9.; {TURN} float bend=.06*smoothstep(0.,1.2,q.y)*0.; q=ry(q,.3); d=part(d,max(length(q.xz)-.046+.013*q.y,abs(q.y)-1.18),2,q); for(int i=0;i<4;i++){{ float y=-.25+float(i)*.42; d=part(d,ring(q-vec3(.07,y,0),.030,.010),1,q); }} d=part(d,cyl(q-vec3(0,-.95,0),.066,.20,.02),3,q); vec3 r=(q-vec3(.12,-.62,0)).yxz; if({1 if n.startswith('fish') else 0}==1){{ d=part(d,cyl(r.xzy.xzy,.0001,.0001,.0),1,q); d=part(d,min(cyl((q-vec3(.11,-.62,0)).yxz.yxz,.11,.05,.02),box(q-vec3(.05,-.62,0),vec3(.06,.05,.03),.01)),1,q);}} {line}{end} return d;''', matters({1: 'steel(l,n,vec3(.55,.55,.57),.3)', 2: 'wood(l,n,vec3(.30,.165,.07))', 3: 'cork(l,n)', 5: 'plain(vec3(.85),.6,n)', 6: 'skin(l,n,vec3(.65,.03,.02))', 7: 'skin(l,n,vec3(.85))', **CARROT_M, **FUNGUS_M})

@thing('spyglass(_model)?')
def spyglass(n):
    if n.endswith('model'): return None
    return f'''float d=9.; {TURN} q=ry(q,.35); q=rx(q,.38); d=part(d,cyl(q-vec3(0,-.72,0),.135,.36,.02),1,q); d=part(d,cyl(q-vec3(0,-.02,0),.172,.38,.02),1,q); d=part(d,cyl(q-vec3(0,.70,0),.215,.40,.02),2,q); d=part(d,cyl(q-vec3(0,.34,0),.235,.05,.02),1,q); float o=max(cyl(q-vec3(0,1.10,0),.250,.07,.02),-(length(q.xz)-.19)); d=part(d,o,1,q); d=part(d,cyl(q-vec3(0,1.09,0),.20,.02,.005),3,q); d=part(d,cyl(q-vec3(0,-1.08,0),.16,.05,.02),1,q); return d;''', matters({1: 'steel(l,n,vec3(.90,.62,.30),.35)', 2: 'leather(l*.8,n,vec3(.20,.075,.035))', 3: 'gem(vec3(.20,.42,.55),n,0.)'})

BOWWOOD = 'wood(l,n,vec3(.24,.115,.045))'
@thing('bow(_pulling_[012])?')
def bow(n):
    k = {'bow': 0, 'bow_pulling_0': .35, 'bow_pulling_1': .62, 'bow_pulling_2': .92}[n]
    # the bow stands up left, the string points to the lower right, the arrow flies to the upper left
    arrow = arrow_code('vec3 a=q-vec3(%f,0,.02); a=rz(a,PI/2.); a.y+=-.62;' % (.12 + k * .72), .74) if k else ''
    return f'''float d=9.; vec3 q=rz(p,PI/4.*-1.); q=vec3(q.x,q.y,q.z); q=rz(p,-PI/4.); q.x=-q.x; q.x*=-1.; q=vec3(q.x+.42,q.y,q.z); q.y=abs(q.y)*1.; float yy=q.y; vec2 tip=vec2({.22 + k * .22:.3f},{1.08 - k * .12:.3f}); float b=bez(q.xy,vec2(-.16,-.02),vec2({-.20 + k * .05:.3f},.72),tip); float w=mix(.055,.026,smoothstep(.1,1.1,yy)); d=part(d,(length(vec2(b,q.z*.72))-w)*.8,2,q); d=part(d,(length(vec2(b,q.z*.8))-.066-.005*sin(yy*110.))*.8+max(yy-.17,0.),4,q); float s=length(vec2(seg2(q.xy,tip,vec2({.22 + k * .72:.3f},0.)),q.z))-.010; d=part(d,s,5,q); d=part(d,ball(q-vec3(tip,0),.030),3,q); q=rz(p,-PI/4.); q.x+=.42; {arrow} return d;''', matters({2: BOWWOOD, 3: 'bone(l,n,vec3(.75,.68,.55))', 4: 'leather(l,n,vec3(.10,.045,.022))', 5: 'plain(vec3(.80,.77,.70),.7,n)', **ARROW_M})

@thing('(arrow|spectral_arrow|tipped_arrow_base|tipped_arrow_head)')
def arrow(n):
    m = dict(ARROW_M)
    if n == 'spectral_arrow': m[11] = 'glowing(gold(l,n),vec3(.5,.36,.06))'; m[12] = 'glowing(hair(l,n,vec3(.85,.62,.15)),vec3(.12,.08,.0))'
    if n == 'tipped_arrow_head': m[11] = 'gem(vec3(.92),n,0.)'
    return f'float d=9.; {TURN} ' + arrow_code('vec3 a=ry(q,.5);', 1.18, head=n != 'tipped_arrow_base', shaft=n != 'tipped_arrow_head') + ' return d;', matters(m)

@thing('crossbow_(standby|pulling_[012]|arrow|firework)')
def crossbow(n):
    k = {'standby': 0, 'pulling_0': .3, 'pulling_1': .6}.get(n[9:], .92)
    load = arrow_code('vec3 a=rz(q-vec3(0,.18,.13),0.);', .66) if n.endswith('arrow') else ROCKET.replace('POS', '(q-vec3(0,.12,.16))*1.5').replace('d=part(d,', 'd=part(d,.66*') if n.endswith('firework') else ''
    return f'''float d=9.; vec3 q=rz(p,PI/4.); q=ry(rx(q,-.30),.12); q.y-=.02; d=part(d,box(q-vec3(0,-.12,0),vec3(.085,.98,.075),.03),2,q); d=part(d,box(q-vec3(0,-.95,-.02),vec3(.12,.16,.09),.04),2,q); float x=abs(q.x); vec2 tip=vec2({.98 - k * .18:.3f},{.36 - k * .32:.3f}); float b=bez(vec2(x,q.y),vec2(-.02,.72),vec2(.62,.80),tip); d=part(d,(length(vec2(b,q.z*.6))-mix(.062,.030,smoothstep(.1,.9,x)))*.8,1,q.yxz); d=part(d,length(vec2(seg2(vec2(x,q.y),tip,vec2(0,{.34 - k * .80:.3f})),q.z-.09))-.012,5,q); d=part(d,box(q-vec3(0,.72,0),vec3(.13,.11,.10),.02),3,q); d=part(d,box(q-vec3(0,-.46,.09),vec3(.06,.07,.04),.02),3,q); d=part(d,(length(vec2(abs(length(q.xy-vec2(0,.96))-.13),q.z))-.030),3,q); {load} return d;''', matters({1: 'steel(l,n,vec3(.34,.33,.33),.6)', 2: BOWWOOD, 3: 'steel(l,n,vec3(.45,.44,.43),.5)', 5: 'plain(vec3(.80,.77,.70),.7,n)', **ARROW_M, **ROCKET_M})
