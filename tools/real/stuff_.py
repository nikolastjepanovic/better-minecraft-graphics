"""Metals, stones, powders and what creatures leave behind."""
from book import *
METAL = dict(iron='steel(l,n,vec3(.62,.62,.63),.25)', gold='gold(l,n)', copper='copper(l,n)', netherite='netherite(l,n)')
@thing('(iron|gold|copper|netherite)_ingot|brick|nether_brick|resin_brick')
def ingot(n):
    if n.endswith('ingot'): return 'float d=9.; ' + V(.62, .62) + 'float t=(q.y+.20)*.22; float s=box(q,vec3(.86-t,.22,.40-t),.05); s=ss(s,box(q-vec3(0,.24,0),vec3(.62,.05,.20),.04),.03); s-=.006*noise(q*7.); d=part(d,s*.9,1,q); return d;', matters({1: METAL[n[:-6]]}), dict(calm=n[0] == 'g')
    c = {'brick': 'clay(l,n,mix(vec3(.42,.12,.065),vec3(.30,.075,.045),fbm(l*3.)))', 'nether_brick': 'clay(l,n,vec3(.060,.018,.022))', 'resin_brick': 'wax(l,n,vec3(.85,.20,.012))'}[n]
    return 'float d=9.; ' + V(.62, .62) + 'float s=box(q,vec3(.86,.25,.42),.045)+.03*(fbm3(q*4.)-.4)*smoothstep(.0,.9,length(q)); s=max(s,-(length((q-vec3(.92,.28,.40))*vec3(1,1,1))-.16-.05*noise(q*9.))); d=part(d,s*.8,1,q); return d;', matters({1: c})
@thing('(iron|gold|copper)_nugget')
def nugget(n): return '''float d=9.; for(int i=0;i<3;i++){ vec3 c=vec3(float[3](-.34,.36,.02)[i],float[3](-.22,-.26,.34)[i],float[3](.1,.05,-.05)[i]); vec3 e=ry(rx(p-c,.5+float(i)),float(i)*1.7); float s=egg(e,vec3(.36,.24,.28)); s+=.07*(fbm3(e*7.+float(i)*4.)-.45); d=part(d,s*.7,1,e+c); } return d;''', matters({1: METAL[n.split('_')[0]]})
@thing('raw_(iron|gold|copper)')
def raw(n):
    k = n[4:]; c = {'iron': 'mix(steel(l,n,vec3(.60,.52,.46),.7),stone(l,n,vec3(.45,.25,.16)),0.)', 'gold': '', 'copper': ''}
    m = {'iron': 'fbm(l*5.)>.47?steel(l,n,vec3(.70,.62,.56),.7):stone(l,n,vec3(.42,.22,.13))', 'gold': 'fbm(l*5.)>.36?steel(l,n,vec3(1.,.68,.24),.45):stone(l,n,vec3(.40,.27,.12))', 'copper': 'fbm(l*5.)>.44?steel(l,n,vec3(.90,.46,.30),.5):stone(l,n,mix(vec3(.36,.15,.08),vec3(.10,.42,.32),smoothstep(.5,.6,noise(l*4.+7.))))'}[k]
    return 'float d=9.; vec3 q=ry(rx(p,.4),.5); float s=egg(q,vec3(.82,.72,.62))+.34*(fbm3(q*2.6+%d.)-.45); vec2 k=cells(q*4.5); s-=.07*smoothstep(.0,.5,k.y-k.x); d=part(d,s*.6,1,q); return d;' % len(k), matters({1: m})
GEMCUT = 'float s=abs(q.y+.0)-9.; float a=atan(q.z,q.x); float k=PI/4.; float r=length(q.xz); float f1=r*cos(mod(a+k*.5,k)-k*.5); float f2=r*cos(mod(a,k)-k*.5); float crown=max(f1*.62+(q.y-.18)*1.0-.60,f2*.50+(q.y-.18)*1.05-.50); float pav=max(f1*.80-(q.y)*.62-.68,f2*.76-(q.y)*.68-.70); s=max(max(crown*.82,pav),max(q.y-.44,f1-.86)); '
@thing('diamond')
def diamond(n): return 'float d=9.; ' + V(.42, .35) + 'q.y-=.10; q*=1.02; ' + GEMCUT + 'd=part(d,s*.9,1,q); return d;', matters({1: 'gem(vec3(.72,.97,1.),n,1.)'}), dict(exposure=.8)
@thing('emerald')
def emerald(n): return 'float d=9.; ' + V(.30, .45) + 'vec3 e=abs(q); float s=max(max(e.x-.56,e.y-.82),(e.x+e.y)*.7071-.78); float t=e.z+.0; s=max(s,max(max((e.x-.40)*.62+t*.80-.26,(e.y-.66)*.62+t*.80-.26),((e.x+e.y)*.7071-.66)*.62+t*.80-.26)); s=max(s,t-.34); d=part(d,s*.95,1,q); return d;', matters({1: 'gem(vec3(.12,.86,.34),n,1.)'}), dict(exposure=.9)
def crystals(k, c, seed, extra='', clear=.8, thick=.20):
    return f'''float d=9.; float s=1e3; for(int i=0;i<{k};i++){{ vec3 r=h33(vec3(i,{seed},4.)); float a=(r.x-.5)*1.9,L=.75+.75*r.y*(1.-.4*abs(r.x-.5)*2.); vec3 e=rx(rz(p-vec3((r.x-.5)*-.5,-.78,(r.z-.5)*.3),-a*.8),(r.z-.5)*.9); float R={thick}*(.55+.6*r.z); vec2 g=vec2(length(e.xz),atan(e.z,e.x)+r.y*6.); float hx=g.x*cos(mod(g.y,PI/3.)-PI/6.); float t=max(hx-R,max(hx*.62+(e.y-L)*.52,-e.y)); s=min(s,t); }} d=part(d,s*.85,1,p); {extra} return d;''', matters({1: c, 2: 'stone(l,n,vec3(.25,.22,.28))'})
@thing('amethyst_shard')
def amethyst(n): return crystals(3, 'gem(mix(vec3(.80,.55,.98),vec3(.45,.16,.80),clamp(.5-l.y*.6,0.,1.)),n,.93)', 3, thick=.30)
@thing('prismarine_crystals')
def pcry(n): return crystals(7, 'glowing(gem(vec3(.72,.93,.88),n,.75),vec3(.03,.06,.05))', 9)
@thing('quartz')
def quartz(n): return crystals(5, 'gem(vec3(.96,.93,.90),n,.55)', 5, thick=.27)
@thing('ice_crystal|icicle')
def icec(n):
    if n == 'icicle': return 'float d=9.; for(int i=0;i<3;i++){ float x=float[3](-.42,.05,.45)[i],L=float[3](.95,1.65,1.15)[i],R=float[3](.17,.25,.18)[i]; vec3 e=p-vec3(x,.92,0); float t=clamp(-e.y/L,0.,1.); d=part(d,max((length(e.xz)-R*pow(1.-t,.75)-.018*sin(e.y*17.+float(i)))*.7,max(e.y,-e.y-L)),1,p); } return d;', matters({1: 'gem(vec3(.80,.93,1.),n,1.)'})
    return crystals(8, 'gem(vec3(.72,.90,1.),n,.93)', 21, thick=.24)
@thing('echo_shard')
def echo(n): return 'float d=9.; vec3 q=ry(rz(p,-.7),.5); float s=max(facets(q*vec3(1.5,.72,1.9),.62,5.,18)*.55,abs(q.y)-.98); d=part(d,s,1,q); return d;', matters({1: 'glowing(gem(vec3(.012,.06,.075),n,0.),vec3(.0,.42,.46)*smoothstep(.60,.70,fbm(l*5.))*.9)'})
@thing('prismarine_shard')
def pshard(n): return 'float d=9.; vec3 q=ry(rz(p,-.55),.45)*1.35; float s=facets(q*vec3(1.35,.74,1.9),.62,8.,14)*.42; d=part(d,s,1,q); return d;', matters({1: 'polish(l,n,mix(vec3(.14,.42,.36),vec3(.36,.62,.52),fbm(l*4.)))'})
@thing('lapis_lazuli')
def lapis(n): return 'float d=9.; vec3 q=ry(rx(p,.4),.6); float s=facets(q*vec3(1.,1.2,1.1),.74,2.,22)*.75-.02+.02*fbm3(q*9.); d=part(d,s,1,q); return d;', matters({1: '(noise(l*17.)>.83)?gold(l,n):polish(l,n,mix(vec3(.012,.035,.36),vec3(.30,.36,.62),smoothstep(.60,.78,fbm(l*5.))))'})
@thing('coal|charcoal')
def coal(n):
    if n == 'coal': return 'float d=9.; vec3 q=ry(rx(p,.4),.6); float s=facets(q*vec3(1.,1.15,1.1),.76,7.,26)*.8+.05*(fbm3(q*6.)-.4); d=part(d,s*.9,1,q); return d;', matters({1: 'coalish(l,n)'}).replace('Mat matter', 'Mat coalish(vec3 p,vec3 n){ float a=noise(p*5.); Mat r=plain(vec3(.012+.012*a),.20+.35*a,rough3(n,p,16.,.22)); r.coat=1.; return r; }\nMat matter')
    return 'float d=9.; for(int i=0;i<3;i++){ vec3 e=p-vec3(float[3](-.05,-.30,.38)[i],float[3](.34,-.34,-.40)[i],float[3](-.1,.1,.15)[i]); e=rz(ry(e,.4+float(i)),float[3](.35,-.25,.6)[i]); float s=box(e,vec3(.62,.20,.22)*float[3](1.,.92,.6)[i],.05)+.09*(fbm3(e*vec3(4.,9.,9.)+float(i)*3.)-.45); d=part(d,s*.65,1,e.yxz); } return d;', matters({1: 'burnt(l,n)'}).replace('Mat matter', 'Mat burnt(vec3 p,vec3 n){ float f=noise(vec3(p.x*60.,p.y*5.,p.z*60.)),c=smoothstep(.05,.0,abs(fract(p.y*3.5+fbm(p*4.))-.5)); Mat r=plain(vec3(.022,.019,.018)*(.5+1.6*f)*(1.-.8*c)+vec3(.03)*smoothstep(.7,.8,fbm(p*8.)),.75,rough3(n,vec3(p.x*5.,p.y,p.z*5.),9.,.3)); return r; }\nMat matter')
@thing('netherite_scrap')
def scrap(n): return 'float d=9.; vec3 q=ry(rx(p,.5),.4); float s=abs(q.z-.16*sin(q.x*4.)-.12*cos(q.y*5.))*.7-.075; float o=facets(vec3(q.xy,0.)*vec3(1.05,1.2,1.),.70,6.,14)+.07*noise(q*9.); s=max(s,o*.8); d=part(d,s*.7,1,q); return d;', matters({1: 'fbm(l*4.)>.52?steel(l,n,vec3(.30,.20,.16),.9):steel(l,n,vec3(.16,.11,.10),1.)'})
def pile(c, seed=0, grain=1.0, extra='', extra_m=None, tray=''):
    return f'float d=9.; vec3 q=rx(p,.42); q.y+=.42; float r=length(q.xz); float h=.92*exp(-r*r*3.0)-.06*r; float s=(q.y-h+.09*(fbm3(q*5.+{seed}.)-.45)+{.030 * grain}*noise(q*{26 / grain:.1f}))*.52; s=max(s,-q.y-.10); s=max(s,r-.92+.06*noise(q*7.)); d=part(d,s,1,q); for(int i=0;i<16;i++){{ vec3 k=h33(vec3(i,{seed},8)); float a=k.x*6.283; vec3 c=vec3(cos(a),0,sin(a))*(.70+.24*k.y); d=part(d,ball(q-c-vec3(0,-.04,0),.018+.03*k.z),1,q); }} {tray}{extra} return d;', matters({1: c, **(extra_m or {})})
@thing('(\\w+)_dye')
def dye(n): c = v3(color_of(n)); return pile(f'powder(l,n,{c})', len(n), tray='float b=length(vec2(length(q.xz),(q.y+.62)*1.0))-1.; b=egg(q-vec3(0,.02,0),vec3(.99,.42,.99)); b=max(abs(b)-.035,q.y+.02); d=part(d,b*.8,2,q);', extra_m={2: 'wood(l.yxz*1.2,n,vec3(.20,.10,.045))'})
@thing('redstone|glowstone_dust|gunpowder|sugar|blaze_powder|bone_meal')
def dust(n):
    m = dict(redstone='glowing(powder(l,n,vec3(.42,.006,.004)),vec3(.05,.0,.0)*step(.72,noise(l*60.))*4.)', glowstone_dust='glowing(powder(l,n,vec3(.92,.55,.14)),vec3(.55,.30,.05)*step(.62,noise(l*55.)))', gunpowder='powder(l,n,vec3(.055,.056,.060))', sugar='sugar(l,n)', blaze_powder='glowing(powder(l,n,vec3(.95,.24,.01)),vec3(1.1,.22,.0)*step(.55,noise(l*50.)))', bone_meal='powder(l,n,vec3(.80,.77,.70))')[n]
    a = pile(m, len(n), 1.0); return a[0], a[1].replace('Mat matter', 'Mat sugar(vec3 p,vec3 n){ Mat r=plain(vec3(.93),.25,normalize(n+1.1*(h33(floor(p*70.))-.5))); r.coat=1.; return r; }\nMat matter')
@thing('bone')
def bone(n): return 'float d=9.; vec3 q=rz(p,-PI/4.); q=ry(q,.4); float s=length(q.xz)-.115-.035*q.y*q.y+.0; s=max(s,abs(q.y)-.86); vec3 e=vec3(abs(q.x),abs(q.y),q.z); s=su(s,ball(e-vec3(.125,.92,0),.165),.12); s=ss(s,length(vec2(q.x,abs(q.y)-1.12))-.075,.08); d=part(d,s,1,q); return d;', matters({1: 'bone(l,n,vec3(.86,.80,.66))'})
@thing('string')
def string(n): return 'float d=9.; vec3 q=rx(p,.55); for(int i=0;i<4;i++){ float a=float(i); vec3 e=ry(q,a*1.3); float r=length(e.xz*vec2(1.,1.2)); float s=length(vec2(r-.52-.10*sin(atan(e.z,e.x)*2.+a)-.05*a,e.y-.07*sin(atan(e.z,e.x)*3.+a*2.)-.06*a))-.030; d=part(d,s*.8,1,e); } float t=length(vec2(bez(p.xy,vec2(.45,-.30),vec2(.95,-.85),vec2(.20,-.88)),p.z))-.028; d=part(d,t,1,p); return d;', matters({1: 'twine(l,n)'}).replace('Mat matter', 'Mat twine(vec3 p,vec3 n){ float s=.5+.5*sin(p.y*90.+atan(p.z,p.x)*46.); return plain(vec3(.80,.78,.72)*(.45+.6*s),.9,rough3(n,p,40.,.2)); }\nMat matter')
@thing('feather')
def feather(n): return 'float d=9.; vec3 q=rz(p,-PI/4.+.06); q.x+=.10*q.y*q.y-.05; q=ry(q,.35); d=part(d,length(vec2(q.x,q.z-.012))-.020*(1.2-q.y*.5)*.9,2,q); float w=.27*smoothstep(-.62,-.30,q.y)*sqrt(clamp((1.16-q.y)/1.3,0.,1.)); float x=abs(q.x); float gap=smoothstep(.30,.42,noise(vec3((q.y-x*.8)*5.,step(0.,q.x),3.))); float s=max(x-w*(.62+.38*gap),abs(q.z+.35*x*x)-.010); s=max(s,abs(q.y)-1.16); d=part(d,s*.6,1,q); return d;', matters({1: 'barb(l,n)', 2: 'bone(l,n,vec3(.85,.80,.70))'}).replace('Mat matter', 'Mat barb(vec3 p,vec3 n){ float a=(p.y-abs(p.x)*.8)*120.; Mat r=plain(vec3(.90,.89,.87)*(.62+.38*sin(a)*.5+.2*fbm(p*6.)),.8,normalize(n+vec3(.25*cos(a)*.6,.35*cos(a),0))); r.soft=.3; return r; }\nMat matter')
@thing('leather|rabbit_hide')
def hide(n):
    m = 'leather(l*.7,n,vec3(.32,.135,.055))' if n == 'leather' else 'fur(l,n,vec3(.42,.29,.17))'
    return 'float d=9.; vec3 q=rx(p,.25); float a=atan(q.y,q.x); float r=.74+.10*cos(a*4.+.5)+.07*cos(a*3.)+.03*sin(a*9.); r*=mix(1.,.9,step(0.,q.y)); float o=length(q.xy*vec2(1.,.92))-r; float z=.09*sin(q.x*4.+1.)*cos(q.y*3.)+.10*dot(q.xy,q.xy); float s=max(o,abs(q.z-z)-.035)*.62-.012; d=part(d,s,1,q); return d;', matters({1: m})
@thing('rabbit_foot')
def rfoot(n): return 'float d=9.; vec3 q=rz(p,.5); float s=cone(q,vec3(-.10,.62,0),vec3(.05,-.10,0),.17,.20); s=su(s,egg(q-vec3(.12,-.48,0),vec3(.22,.46,.20)),.18); s-=.03*noise(q*vec3(26.,9.,26.)); d=part(d,s*.7,1,q); d=part(d,cyl(rz(q-vec3(-.12,.72,0),.12),.185,.09,.03),2,q); d=part(d,length(vec2(length(q.xy-vec2(-.15,.92))-.09,q.z))-.022,2,q); return d;', matters({1: 'fur(l,n,vec3(.62,.46,.28))', 2: 'steel(l,n,vec3(.80,.60,.30),.3)'})
@thing('slime_ball|clay_ball|snowball|ender_pearl|ice_ball|magma_cream|heart_of_the_sea|ender_eye|fire_charge|wind_charge')
def round_(n):
    s, m = {'slime_ball': ('egg(q,vec3(.80,.74,.78))+.06*(fbm3(q*3.)-.4)', 'glowing(gem(vec3(.45,.90,.32),n,.62),vec3(.015,.05,.01))'), 'clay_ball': ('egg(q,vec3(.76,.70,.76))+.14*(fbm3(q*2.6)-.4)', 'clay(l,n,vec3(.36,.40,.46))'),
            'snowball': ('ball(q,.76)+.10*(fbm3(q*6.)-.4)', 'snow(l,n)'), 'ender_pearl': ('ball(q,.78)', 'pearl(l,n)'), 'ice_ball': ('ball(q,.76)+.05*(cells(q*3.).x-.4)', 'gem(vec3(.70,.88,1.),n,.85)'), 'magma_cream': ('ball(q,.76)+.16*(fbm3(q*4.)-.4)', 'fbm(l*4.)>.52?glowing(flesh(l,n,vec3(.95,.35,.02)),vec3(.9,.25,.01)):flesh(l,n,vec3(.38,.40,.05))'),
            'heart_of_the_sea': ('ball(q,.78)', 'sea(l,n)'), 'ender_eye': ('ball(q,.78)', 'eye(l,n)'), 'fire_charge': ('ball(q,.74)+.20*(fbm3(q*4.)-.45)', 'glowing(stone(l,n,vec3(.05,.035,.03)),vec3(3.2,.75,.05)*smoothstep(.055,.0,abs(fbm(l*4.5+3.)-.47)))'), 'wind_charge': ('ball(q,.62)-.16*abs(sin(3.*atan(q.y,q.x)+7.*length(q.xy)))*smoothstep(1.,.2,abs(q.z))', 'glowing(cloudy(l,n),vec3(.10,.13,.18))')}[n]
    return f'float d=9.; vec3 q=ry(rx(p,.25),.4); float s={s}; d=part(d,s*.8,1,q); return d;', matters({1: m}).replace('Mat matter', '''Mat snow(vec3 p,vec3 n){ Mat r=plain(vec3(.90,.93,.97)*(.86+.2*fbm(p*9.)),.6,rough3(rough3(n,p,14.,.25),p,60.,.35)); r.soft=.5; return r; }
Mat pearl(vec3 p,vec3 n){ float a=fbm(p*3.+2.*fbm(p*4.)); Mat r=plain(mix(vec3(.004,.09,.075),vec3(.10,.46,.36),smoothstep(.35,.7,a)),.06,n); r.coat=1.; r.glow=vec3(.0,.05,.04)*smoothstep(.5,.75,a); return r; }
Mat sea(vec3 p,vec3 n){ float a=fbm(p*2.6+3.*fbm(p*3.)); Mat r=plain(mix(vec3(.004,.06,.16),vec3(.08,.55,.75),smoothstep(.35,.72,a)),.03,n); r.coat=1.; r.glow=vec3(.02,.35,.50)*smoothstep(.56,.72,a); return r; }
Mat eye(vec3 p,vec3 n){ vec3 f=normalize(vec3(-.15,.18,1.)); vec3 q=normalize(p); float t=acos(clamp(dot(q,f),-1.,1.)); vec3 u=normalize(cross(vec3(0,1,0),f)); float x=dot(q,u); float slit=smoothstep(.06,.03,abs(x)*(1.+3.*t*t)-.02+.05*t); float a=atan(dot(q,cross(f,u)),x); float ir=.6+.4*noise(vec3(a*9.,t*6.,1.)); vec3 c=t<.62?mix(vec3(.05,.42,.20),vec3(.62,.72,.18),smoothstep(.55,.12,t))*ir:mix(vec3(.10,.36,.28),vec3(.02,.13,.11),smoothstep(.6,1.1,t))*(.6+.6*fbm(p*5.)); c=mix(c,vec3(.003),t<.55?slit:0.); c*=mix(.25,1.,smoothstep(.0,.04,abs(t-.62))); Mat r=plain(c,.03,n); r.coat=1.; r.glow=c*.22*step(t,.62); return r; }
Mat cloudy(vec3 p,vec3 n){ Mat r=plain(vec3(.72,.82,.95),.6,rough3(n,p,6.,.2)); r.soft=.7; return r; }
Mat matter''')
@thing('ghast_tear')
def tear(n): return 'float d=9.; vec3 q=rz(p,-.25); float y=q.y+.25; float r=.52*sqrt(max(1.-y*y/(.30),0.)); float s=y<0.?length(vec3(q.x,y,q.z))-.52:max(length(q.xz)-.52*pow(clamp(1.-y/1.08,0.,1.),1.35),y-1.08)*.6; d=part(d,s,1,q); return d;', matters({1: 'gem(vec3(.90,.96,.98),n,.9)'})
@thing('phantom_membrane')
def membrane(n): return 'float d=9.; vec3 q=ry(rx(p,.3),.35); float a=atan(q.y+.8,q.x+.75); float r=length(q.xy+vec2(.75,.8)); float o=max(r-1.55+.10*abs(sin(a*7.)),max(-a+.12,a-1.45)); o=max(o,.10-r); float z=.10*sin(a*9.); float s=max(o,abs(q.z-z)-.018-.022*pow(abs(cos(a*4.6)),24.))*.55; d=part(d,s,1,q); return d;', matters({1: 'skinny(l,n)'}).replace('Mat matter', 'Mat skinny(vec3 p,vec3 n){ float v=smoothstep(.06,.0,abs(fbm(p*3.5)-.45)); Mat r=plain(mix(vec3(.55,.50,.38),vec3(.30,.22,.16),v)*(.7+.5*fbm(p*8.)),.38,rough3(n,p,10.,.14)); r.coat=.8; r.soft=.4; return r; }\nMat matter')
@thing('(turtle|armadillo)_scute')
def scute(n):
    c = 'vec3(.10,.24,.05),vec3(.26,.38,.10)' if n[0] == 't' else 'vec3(.26,.10,.075),vec3(.52,.27,.20)'
    return 'float d=9.; vec3 q=ry(rx(p,.45),.35); float a=atan(q.y,q.x); float o=length(q.xy)*cos(mod(a+.3,PI/3.)-PI/6.)-.70; float h=.30-.36*dot(q.xy,q.xy)*.8; float s=max(o,abs(q.z-h)-.07)*.7-.03; s+=.012*sin(o*52.); d=part(d,s,1,q); return d;', matters({1: f'horn(l,n,mix({c},.5+.5*sin((length(l.xy))*40.)*fbm(l*5.)))'})
@thing('nautilus_shell')
def nshell(n): return 'float d=9.; vec3 q=ry(rx(p,.15),.45); float a=mod(atan(q.y,q.x)+2.2,6.2832),r=length(q.xy); float sp=.98*exp(-.175*a); float s=length(vec2(r-sp*.52,q.z*1.05))-sp*.46; s=min(s,egg(q-vec3(0,.02,0),vec3(.30,.30,.26))); s=ss(s,length((q-vec3(-.50,-.66,0))*vec3(1.,1.,.9))-.26,.06); d=part(d,s*.62,1,q); return d;', matters({1: 'nautilus(l,n)'}).replace('Mat matter', 'Mat nautilus(vec3 p,vec3 n){ float a=atan(p.y,p.x); float st=smoothstep(.45,.62,.5+.5*sin(a*13.+3.*length(p.xy)+2.*fbm(p*4.)))*smoothstep(.15,.5,p.y*.7+.35); Mat r=plain(mix(vec3(.86,.80,.70),vec3(.42,.13,.04),st)*(.85+.2*fbm(p*7.)),.10,rough3(n,p,9.,.02)); r.coat=1.; return r; }\nMat matter')
@thing('shulker_shell')
def sshell(n): return 'float d=9.; vec3 q=ry(rx(p,.55),.75); vec3 e=vec3(abs(q.x),q.y,abs(q.z)); float t=.10*q.y; float s=box(q,vec3(.62-t,.50,.62-t),.14); s=max(abs(s)-.05,-q.y-.38+.12*step(.30,e.x)*step(.30,e.z)-.06); s=max(s,q.y-.52); s-=.022*step(abs(max(e.x,e.z)-.34),.035); d=part(d,s*.9,1,q); return d;', matters({1: 'horn(l,n,vec3(.36,.20,.38)*(.7+.5*fbm(l*6.)))'})
@thing('ink_sac|glow_ink_sac')
def ink(n): m = 'flesh(l,n,vec3(.018,.016,.024))' if n == 'ink_sac' else 'glowing(flesh(l,n,vec3(.02,.24,.22)),vec3(.02,.45,.38)*smoothstep(.5,.72,fbm(l*5.)))'; return 'float d=9.; vec3 q=rz(p,-.3); float s=egg(q-vec3(0,-.22,0),vec3(.56,.62,.46)); s=su(s,cone(q,vec3(0,.25,0),vec3(.05,.86,0),.20,.07),.26); s+=.05*(fbm3(q*vec3(7.,2.5,7.))-.4); d=part(d,s*.75,1,q); return d;', matters({1: m})
@thing('blaze_rod|breeze_rod|stick|bamboo|sugar_cane')
def rods(n):
    m = {'blaze_rod': 'glowing(steel(l,n,vec3(1.,.62,.12),.5),vec3(1.1,.42,.02)*smoothstep(.40,.72,fbm(l*vec3(8.,3.,8.))))', 'breeze_rod': 'glowing(steel(l,n,vec3(.62,.70,.95),.2),vec3(.06,.09,.18))', 'stick': 'bark(l,n,vec3(.24,.135,.065))', 'bamboo': 'horn(l,n,mix(vec3(.16,.34,.045),vec3(.42,.46,.12),fbm(l*vec3(3.,1.,3.))))', 'sugar_cane': 'horn(l,n,mix(vec3(.20,.42,.07),vec3(.50,.55,.20),fbm(l*vec3(5.,1.5,5.))))'}[n]
    if n == 'sugar_cane': return 'float d=9.; for(int i=0;i<3;i++){ vec3 e=p-vec3(float[3](-.40,.03,.44)[i],float[3](-.1,.05,-.15)[i],float[3](.05,.15,0.)[i]); e=rz(e,float[3](.06,-.02,-.08)[i]); float k=fract(e.y*2.6+float(i)*.4)-.5; d=part(d,max(length(e.xz)-.105-.022*exp(-k*k*160.),abs(e.y)-.85),1,e); for(int j=0;j<3;j++){ float g=(j+i)%2==0?1.:-1.; vec3 f=e-vec3(0,.15+.27*float(j),0); f.x*=g; float L=clamp(f.x/.42,0.,1.); d=part(d,max(max(abs(f.y-.52*f.x*(1.6-1.9*f.x))-.050*sqrt(1.-L)-.004,abs(f.z-.10*f.x)-.012),max(-f.x,f.x-.42))*.6,2,f); } } return d;', matters({1: m, 2: 'leaf(l,n,vec3(.14,.36,.045))'})
    shape = {'stick': 'length(e.xz)-.075-.02*fbm3(e*5.)', 'bamboo': 'length(e.xz)-.125-.022*exp(-pow((fract(e.y*1.7)-.5)*9.,2.))'}.get(n, 'length(e.xz)-.095-.018*sin(e.y*21.+atan(e.z,e.x))')
    twig = {'stick': 'd=part(d,cone(q,vec3(.02,.25,0),vec3(.30,.55,.05),.045,.02),1,q);', 'bamboo': 'for(int j=0;j<2;j++){ vec3 f=q-vec3(.08,float(j)*.6-.15,0); float t=clamp(f.x/.62,0.,1.); d=part(d,max(max(abs(f.y-.45*f.x+.5*f.x*f.x)-.085*sin(t*3.14)*(1.2-.5*t),abs(f.z-.10*f.x)-.012),max(-f.x,f.x-.62))*.6,2,f);}'}.get(n, '')
    return f'float d=9.; vec3 q=rz(p,-PI/4.); vec3 e=q; e.x+=.05*sin(q.y*2.6); d=part(d,max({shape},abs(q.y)-1.12)*.85,1,e); {twig} return d;', matters({1: m, 2: 'leaf(l,n,vec3(.14,.36,.045))'})
MORE_S = '''
Mat polish(vec3 p,vec3 n,vec3 c){ Mat r=plain(c*(.85+.25*fbm(p*7.)),.14,rough3(n,p,9.,.03)); r.coat=1.; return r; }
Mat horn(vec3 p,vec3 n,vec3 c){ Mat r=plain(c*(.8+.3*noise(p*30.)),.28,rough3(n,p,12.,.06)); r.coat=.9; r.soft=.15; return r; }
Mat bark(vec3 p,vec3 n,vec3 c){ float f=fbm(vec3(p.x*14.,p.y*4.,p.z*14.)); return plain(c*(.35+1.2*f),.9,rough3(n,vec3(p.x*4.,p.y,p.z*4.),7.,.5)); }
'''
import book; book.MORE += MORE_S
@thing('nether_star')
def star(n): return 'float d=9.; vec3 q=ry(rx(p,.2),.3); vec3 e=abs(q); float s=1e3; s=min(s,(e.x*.32+e.y+e.z*1.1-.26)); s=min(s,(e.y*.32+e.x+e.z*1.1-.26)); vec3 f=abs(rz(q,PI/4.)); s=min(s,f.x*.5+f.y+f.z*1.1-.22); s=min(s,f.y*.5+f.x+f.z*1.1-.22); d=part(d,s*.55,1,q); return d;', matters({1: 'glowing(gem(vec3(.95,.97,.90),n,.55),vec3(.40,.42,.36))'})
@thing('disc_fragment_5')
def frag(n): return 'float d=9.; vec3 q=rx(p,.7); q.xz*=.62; q.xz+=vec2(-.62,.42); float r=length(q.xz); float s=max(cyl(q,1.,.045,.01),facets(vec3(q.x+.52,0.,q.z-.40)*1.5,.60,4.,12)*.6); d=part(d,s,1,q); return d;', matters({1: 'vinyl(l,n,vec3(.01,.30,.30))'})
@thing('resin_clump')
def resin(n): return 'float d=9.; float s=1e3; for(int i=0;i<6;i++){ vec3 r=h33(vec3(i,3,2)); vec3 c=(r-.5)*vec3(1.05,.95,.4); s=su(s,egg(p-c,vec3(.24,.21,.22)*(.7+.7*r.z)),.14); } d=part(d,s*.9,1,p); return d;', matters({1: 'gem(vec3(.98,.42,.04),n,.72)'})
@thing('honeycomb')
def comb(n): return 'float d=9.; vec3 q=ry(rx(p,.3),-.35); vec2 g=q.xy*3.4; vec2 s2=vec2(1.,1.7320508); vec2 a=mod(g,s2)-s2*.5,b=mod(g-s2*.5,s2)-s2*.5; vec2 h=dot(a,a)<dot(b,b)?a:b; vec2 e=abs(h); float hx=max(e.x,e.x*.5+e.y*.8660254); vec2 c=g-h; float in_=length(c/3.4)-.66; float s=max((hx-.5)*.29,in_*.0+max(length(q.xy)-.82,-1.)); float wall=(.5-hx)/3.4; float body=max(max(length(c/3.4)-.70,abs(q.z)-.20),-max(.030-wall,-(abs(q.z)-.07))); d=part(d,body*.8,1,q); float hon=max(max(length(c/3.4)-.70,abs(q.z)-.12-.04*h11(dot(floor(c*2.),vec2(3.1,7.7)))),.030-wall); if(h11(dot(floor(c*2.+.5),vec2(3.1,7.7)))>.35) d=part(d,hon*.8,2,q); return d;', matters({1: 'wax(l,n,vec3(.82,.44,.07))', 2: 'gem(vec3(.98,.55,.05),n,.45)'})
@thing('totem_of_undying')
def totem(n):
    # a small idol of cast gold: round head with ears, big eyes of emerald, arms folded on the belly, a carved foot
    return 'float d=9.; vec3 q=ry(rx(p,.10),.38); vec3 e=vec3(abs(q.x),q.yz); float s=egg(q-vec3(0,.46,0),vec3(.42,.40,.36)); s=su(s,egg(q-vec3(0,-.30,0),vec3(.36,.50,.31)),.10); s=su(s,egg(e-vec3(.42,.46,0),vec3(.10,.15,.07)),.05); s=su(s,cone(q,vec3(0,.80,0),vec3(0,1.0,-.03),.10,.03),.07); s=su(s,cone(e,vec3(.34,-.02,.05),vec3(.44,-.30,.16),.105,.085),.05); s=su(s,cone(e,vec3(.44,-.30,.16),vec3(.10,-.30,.34),.085,.075),.04); s=su(s,egg(e-vec3(.17,-.76,.14),vec3(.15,.09,.22)),.05); s=su(s,cone(q,vec3(0,.50,.36),vec3(0,.34,.43),.040,.075),.05); s=su(s,length(vec2(length((e.xy-vec2(.17,.52))*vec2(1.,1.15))-.125,e.z-.31))-.030,.03); s=ss(s,length(vec2(q.y-.20-.35*q.x*q.x,q.z-.38))-.030+max(abs(q.x)-.17,0.),.02); for(int i=0;i<3;i++) s=ss(s,length(vec2(q.y+.50+.075*float(i),length(q.xz)-.335+.05*float(i)))-.013,.012); s=ss(s,length(vec2(abs(q.y-.74)-.018,length(q.xz)-.27))-.010,.01); s=min(s,cyl(q-vec3(0,-.90,.03),.42,.065,.03)); d=part(d,s*.8,1,q); d=part(d,egg(e-vec3(.17,.52,.30),vec3(.098,.085,.062)),2,q); d=part(d,ball(q-vec3(0,.70,.31),.045),2,q); return d;', matters({1: 'steel(l,n,mix(vec3(1.,.68,.25),vec3(.50,.27,.07),smoothstep(.42,.7,fbm(l*7.))),.3)', 2: 'gem(vec3(.05,.72,.22),n,0.)'})
@thing('light_(\\d\\d)')
def bulb(n):
    g = int(n[-2:]) / 15; return 'float d=9.; vec3 q=rz(p,.25); float o=su(ball(q-vec3(0,.22,0),.52),cyl(q-vec3(0,-.38,0),.22,.20,.04),.22); d=part(d,max(abs(o)-.010,-q.y-.52),91,q); d=part(d,cyl(q-vec3(0,-.68,0),.235,.17,.03)-.018*sin(q.y*46.+atan(q.z,q.x)),1,q); d=part(d,cyl(q-vec3(0,-.89,0),.11,.05,.04),2,q); d=part(d,min(stick(vec3(abs(q.x),q.yz),vec3(.07,-.45,0),vec3(.20,.20,0),.014),length(vec2(q.y-.20-.05*sin(q.x*50.),q.z))-.022+max(abs(q.x)-.20,0.)),3,q); return d;', matters({1: 'steel(l,n,vec3(.72,.60,.36),.3)', 2: 'plain(vec3(.03),.5,n)', 3: f'glowing(steel(l,n,vec3(.5,.45,.4),.2),vec3(9.,5.6,2.)*{g * g + .0:.3f})'})
@thing('barrier')
def barrier(n): return 'float d=9.; vec3 q=ry(rx(p,.12),-.35); float r=length(q.xy); d=part(d,max(r-.88,abs(q.z)-.045)-.01,r>.62||abs((q.x+q.y)*.7071)<.10?1:2,q); d=part(d,max(abs(r-.88)-.03,abs(q.z)-.06),3,q); return d;', matters({1: 'paint(l,n,vec3(.62,.012,.012))', 2: 'paint(l,n,vec3(.85))', 3: 'steel(l,n,vec3(.6),.4)'})
@thing('structure_void')
def svoid(n): return 'float d=9.; vec3 q=ry(rx(p,.4),.6); vec3 k=abs(q); float m=max(max(k.x,k.y),k.z)-.62; d=part(d,max(m,-(min(min(max(k.x,k.y),max(k.y,k.z)),max(k.x,k.z))-.55)),1,q); return d;', matters({1: 'gem(vec3(.25,.75,.85),n,.5)'})
@thing('(ominous_)?trial_key')
def key(n): o = n[0] == 'o'; return 'float d=9.; vec3 q=ry(rz(p,-.5),.45)*1.12; q.y-=.02; d=part(d,box(q-vec3(0,-.30,0),vec3(.075,.62,.075),.03),1,q); d=part(d,box(q-vec3(.20,-.80,0),vec3(.17,.07,.06),.02),1,q); d=part(d,box(q-vec3(.17,-.56,0),vec3(.13,.06,.06),.02),1,q); d=part(d,cyl(q-vec3(0,.26,0),.14,.05,.02),1,q); float s=box(q-vec3(0,.62,0),vec3(.33,.33,.16),.08); vec3 e=vec3(abs(q.x),q.y-.66,q.z); s=ss(s,egg(e-vec3(.13,.03,.16),vec3(.085,.085,.08)),.02); s=ss(s,box(e-vec3(0,-.17,.17),vec3(.15,.035,.05),.01),.015); s=min(s,box(e-vec3(.30,.33,0),vec3(.07,.10,.09),.02)); d=part(d,s,2,q); d=part(d,ball(e-vec3(.13,.03,.12),.055),3,q); return d;', matters({1: 'steel(l,n,%s,.45)' % ('vec3(.36,.62,.50)' if o else 'vec3(.86,.46,.30)'), 2: 'stone(l,n,%s)' % ('vec3(.10,.12,.12)' if o else 'vec3(.22,.21,.20)'), 3: 'glowing(plain(vec3(.1),.3,n),%s)' % ('vec3(1.5,.05,.06)' if o else 'vec3(1.5,.62,.10)')})
@thing('goat_horn')
def ghorn(n): return 'float d=9.; vec3 q=p; float s=1e3; vec3 a=vec3(-.62,.52,.0); float r=.29; for(int i=0;i<12;i++){ float t=float(i+1)/12.; float an=-1.75+2.6*t; vec3 b=vec3(.05,.18,0)+vec3(cos(an+PI*.0)*.0,0,0)+vec3(-.67+1.35*t,.34-1.55*t+1.75*t*t*t,.12*t); float k=mix(.29,.045,t); s=min(s,cone(p,a,b,r,k)-.008*sin(t*60.)); a=b; r=k; } s=max(s,-(length((p-vec3(-.68,.58,.02))*vec3(1.,1.,1.))-.22)); d=part(d,s*.8,1,p); return d;', matters({1: 'horn(l,n,mix(vec3(.36,.28,.20),vec3(.075,.055,.045),smoothstep(-.5,.7,l.x+.2*fbm(l*6.)))*(.6+.5*noise(vec3((l.x-l.y)*22.,1.,1.))))'})
