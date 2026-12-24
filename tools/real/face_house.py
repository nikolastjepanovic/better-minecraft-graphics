"""Tiles, bee nests, cakes, bamboo, lamps, tables and other faces of blocks with a front of their own."""
import math
from book import *
from faces import face
import book
from cloth_ import palette
C16 = 'white|orange|magenta|light_blue|yellow|lime|pink|gray|light_gray|cyan|purple|blue|brown|green|red|black'
book.MORE += '''
Mat glaze(vec3 p,vec3 n,vec3 c){ Mat m=plain(c*(.86+.22*fbm(vec3(p.xy*5.,3.))),.07,rough3(n,p,4.,.03)); float cr=cells(vec3(p.xy*5.,1.)).y-cells(vec3(p.xy*5.,1.)).x; m.c*=mix(.80,1.,smoothstep(.0,.035,cr)); m.coat=1.; return m; }
float petal2(vec2 q,float a,float r,float l,float w){ q=rot(-a)*q; q.x-=r; float t=clamp(q.x/l,0.,1.); return max(abs(q.y)-w*sin(3.1416*pow(t,.8)),max(-q.x,q.x-l)); }
Mat straw(vec3 p,vec3 n,vec3 c){ float s=noise(vec3(p.x*7.,p.y*60.,1.))*.6+noise(vec3(p.x*13.+4.,p.y*110.,2.))*.4; return plain(c*(.45+.95*s),.8,normalize(n+vec3(0,(noise(vec3(p.x*7.,p.y*60.+.4,1.))-s)*1.6,0))); }
Mat photoM(vec2 q,vec3 n,float rough,float k){ vec3 c=photo(q); float e=.012; float g=dot(c,vec3(.333)); float gx=dot(photo(q+vec2(e,0)),vec3(.333))-g, gy=dot(photo(q+vec2(0,e)),vec3(.333))-g; return plain(c,rough,normalize(n-vec3(gx,gy,0)*k)); }
'''
# painted tiles as they are made in Spain, Portugal and Morocco. Four of them around a corner make a bigger pattern.
TILE = {'white': (0, 'vec3(.80,.80,.76)', 'vec3(.03,.10,.38)', 'vec3(.72,.45,.06)'), 'orange': (1, 'vec3(.78,.74,.62)', 'vec3(.68,.20,.02)', 'vec3(.04,.22,.36)'), 'magenta': (2, 'vec3(.80,.72,.76)', 'vec3(.46,.04,.32)', 'vec3(.12,.02,.16)'), 'light_blue': (3, 'vec3(.80,.82,.82)', 'vec3(.06,.34,.62)', 'vec3(.02,.09,.30)'),
 'yellow': (4, 'vec3(.84,.60,.07)', 'vec3(.80,.78,.68)', 'vec3(.42,.17,.02)'), 'lime': (5, 'vec3(.74,.78,.60)', 'vec3(.24,.48,.03)', 'vec3(.05,.17,.03)'), 'pink': (0, 'vec3(.84,.76,.74)', 'vec3(.78,.24,.34)', 'vec3(.40,.06,.12)'), 'gray': (3, 'vec3(.42,.43,.44)', 'vec3(.055,.06,.07)', 'vec3(.70,.70,.68)'),
 'light_gray': (1, 'vec3(.62,.62,.59)', 'vec3(.20,.22,.24)', 'vec3(.80,.80,.76)'), 'cyan': (4, 'vec3(.02,.27,.31)', 'vec3(.72,.76,.70)', 'vec3(.01,.08,.11)'), 'purple': (5, 'vec3(.74,.70,.78)', 'vec3(.22,.04,.38)', 'vec3(.72,.46,.07)'), 'blue': (2, 'vec3(.78,.79,.78)', 'vec3(.02,.05,.36)', 'vec3(.06,.26,.62)'),
 'brown': (3, 'vec3(.66,.52,.36)', 'vec3(.17,.07,.025)', 'vec3(.62,.24,.05)'), 'green': (1, 'vec3(.72,.74,.60)', 'vec3(.03,.20,.05)', 'vec3(.60,.38,.05)'), 'red': (4, 'vec3(.40,.02,.02)', 'vec3(.80,.74,.62)', 'vec3(.12,.01,.01)'), 'black': (5, 'vec3(.030,.030,.034)', 'vec3(.56,.40,.13)', 'vec3(.40,.03,.03)')}
SHAPES = ['a=min(abs(length(k)-1.22)-.085,abs(length(k)-1.0)-.022); for(int i=0;i<5;i++) a=min(a,petal2(k,.157+.314*float(i),.16,.74,.10)); b=length(k)-.10; b=min(b,length(k-2.)-.42); for(int i=0;i<5;i++) b=min(b,petal2(2.-k,.157+.314*float(i),.46,.30,.060));',
 'vec2 c=k-1.; float s8=min(max(abs(c.x),abs(c.y))-.42,(abs(c.x)+abs(c.y))*.7071-.42); a=abs(s8)-.045; for(int i=0;i<8;i++) b=min(b,petal2(c,.7854*float(i),.07,.30,.085)); a=min(a,min(abs(length(k)-.55),abs(length(2.-k)-.55))-.05); a=min(a,min(abs(length(vec2(k.x,2.-k.y))-.55),abs(length(vec2(2.-k.x,k.y))-.55))-.05); b=min(b,min(length(k)-.30,length(2.-k)-.30)); b=min(b,min(length(vec2(k.x,2.-k.y))-.30,length(vec2(2.-k.x,k.y))-.30));',
 'vec2 c=k-1.; float r=length(c); a=abs(r-.80)-.05; for(int i=0;i<8;i++){ a=min(a,petal2(c,.7854*float(i),.16,.56,.13)); b=min(b,petal2(c,.3927+.7854*float(i),.30,.42,.055)); } b=min(b,r-.11); a=min(a,min(min(length(k),length(2.-k)),min(length(vec2(k.x,2.-k.y)),length(vec2(2.-k.x,k.y))))-.24);',
 'vec2 c=abs(k-1.); float dm=(c.x+c.y)*.7071; a=min(abs(dm-.70)-.040,abs(dm-.58)-.014); a=min(a,min(petal2(c,0.,.12,.40,.11),petal2(c,1.5708,.12,.40,.11))); b=min(petal2(c,.7854,.08,.36,.085),length(c)-.075); vec2 e=1.-c; b=min(b,min(petal2(e,.7854,.05,.36,.10),min(petal2(e,.25,.10,.30,.05),petal2(e,1.32,.10,.30,.05))));',
 'float r=length(k); a=min(abs(r-1.05)-.10,abs(r-.50)-.035); for(int i=0;i<4;i++){ float an=.196+.3927*float(i); b=min(b,petal2(k,an,1.20,.42,.10)); a=min(a,length(k-vec2(cos(an),sin(an))*.78)-.065); } b=min(b,r-.22); float w=length(2.-k); a=min(a,abs(w-.42)-.05); b=min(b,w-.22);',
 'vec2 g=fract(k*2.)-.5; vec2 h=floor(k*2.); float st=min(max(abs(g.x),abs(g.y))-.26,(abs(g.x)+abs(g.y))*.7071-.26)*.5; a=st; b=mod(h.x+h.y,2.)<.5?st+.075:length(g)*.5-.055; if(mod(h.x+h.y,2.)<.5) b=max(b,-(length(g)*.5-.05)); a=max(a,-max(b-.018,-9.)); a=min(a,(min(.5-abs(g.x),.5-abs(g.y))*.5-.016));']
@face(f'({C16})_glazed_terracotta', relief=.06, dim=.6)
def tile(n):
    s, g, a, b = TILE[n[:-18]]
    fn = f'vec2 pat(vec2 q){{ vec2 k=q+1.; float a=9.,b=9.; {SHAPES[s]} return vec2(a,b); }}'
    return 'vec2 e=1.-abs(p.xy); float d=(p.z+.022*smoothstep(.035,.0,min(e.x,e.y))-.004*smoothstep(.02,-.02,min(pat(p.xy).x,pat(p.xy).y)))*.8; ID=1; return d;', '@@' + fn + f'Mat matter(int id,vec3 p,vec3 n,vec3 l){{ vec2 k=pat(p.xy+.010*vec2(noise(p*9.)-.5,noise(p*9.+4.)-.5)); vec3 c={g}; c=mix(c,{a},smoothstep(.010,-.010,k.x)); c=mix(c,{b},smoothstep(.010,-.010,k.y)); vec2 e=1.-abs(p.xy); if(min(e.x,e.y)<.018) return clay(p,n,vec3(.42,.38,.33)); return glaze(p,n,c*(.90+.18*noise(vec3(p.xy*2.,{s}.)))); }}'

HEX = 'vec2 hx(vec2 q,out vec2 id){ vec2 s=vec2(1.,1.7320508); vec2 a=mod(q,s)-s*.5,b=mod(q-s*.5,s)-s*.5; vec2 g=dot(a,a)<dot(b,b)?a:b; id=q-g; g=abs(g); return vec2(.5-max(g.x,dot(g,vec2(.5,.8660254))),0.); } '
@face('honeycomb_block', wrap=False, relief=.5)
def comb(n): return 'vec2 i; vec2 q=p.xy*vec2(3.,2.5980762)*1.; float e=hx(q,i).x; vec2 w=mod(floor(i*vec2(2.,1.1547005)+.5)+.01,vec2(12.,6.)); float full=h31(vec3(floor(w),1.)); float h=-.34*smoothstep(.035,.10,e); float hon=full>.45?-.10-.02*e:-9.; ID=1; float z=max(h,hon); if(hon>h) ID=full>.82?3:2; return (p.z-z-.01*noise(p*8.))*.45;', '@@' + HEX + matters({1: 'wax(l,n,vec3(.80,.42,.06))', 2: 'honey(l,n)', 3: 'wax(l,n,vec3(.86,.62,.26))'})
book.MORE += 'Mat honey(vec3 p,vec3 n){ Mat m=plain(mix(vec3(.80,.33,.015),vec3(.95,.55,.06),fbm(p*2.5)),.03,rough3(n,p,3.,.05)); m.coat=1.; m.soft=.8; return m; }\n'
@face('honey_block_(side|top|bottom)', wrap=True, relief=.10)
def honeyb(n): return 'float z=.05*fbm3(p*1.6); for(int i=0;i<16;i++){ vec3 h=h33(vec3(i,3,8)); float r=.035+.06*h.z; vec2 c=(h.xy*2.-1.)*.92; z=max(z,(r-length(p.xy-c))*.25); } ID=1; return (p.z-z)*.8;', 'Mat matter(int id,vec3 p,vec3 n,vec3 l){ Mat m=honey(p,n); float b=9.; for(int i=0;i<16;i++){ vec3 h=h33(vec3(i,3,8)); float r=.035+.06*h.z; float q=length(p.xy-(h.xy*2.-1.)*.92)-r; if(q<0.) m.c=mix(m.c,vec3(1.,.74,.22),smoothstep(-r,-.0,q)*.8); } return m; }'
NEST = 'float y=p.y; float rr=.10*sin(p.x*2.2+.6)+.05*sin(p.x*5.); float k=(y+rr)*4.; float f=fract(k); float z=-.10*(1.-sqrt(max(1.-pow(2.*f-1.,2.),0.)))-.02*fbm3(vec3(p.x*6.,p.y*22.,1.));'
@face('bee_nest_(front|front_honey|side|top|bottom)', wrap=False, relief=.35)
def nest(n):
    k = n[9:]; m = {1: 'nestpaper(l,n)', 2: 'plain(vec3(.018,.010,.006),.9,n)', 3: 'honey(l,n)'}
    if k in ('top', 'bottom'): return ('vec2 q=p.xy*vec2(1.,1.06); float r=max(length(q),max(abs(p.x),abs(p.y))*.96)+.03*fbm3(p*3.); float f=fract(r*4.5); float z=-.09*(1.-sqrt(max(1.-pow(2.*f-1.,2.),0.)))-.02*fbm3(vec3(p.xy*14.,1.)); ID=1; ' + ('float h=length(p.xy)-.17; if(h<0.) { z=-.5; ID=2; } ' if k == 'bottom' else '') + 'return (p.z-z)*.6;'), matters(m)
    hole = '' if k == 'side' else 'float h=length((p.xy-vec2(.05,-.10))*vec2(1.,1.12))+.03*noise(p*5.); z=max(z,.05-abs(h-.33)*.9); ID=1; if(h<.27){ z=-.6; ID=2; } '
    drip = '' if k != 'front_honey' else 'float hd=9.; for(int i=0;i<4;i++){ float x=float[4](-.10,.03,.17,.27)[i],L=float[4](.42,.66,.34,.20)[i]; vec2 q=p.xy-vec2(x,-.34); float w=.045+.018*smoothstep(-L*.6,-L,q.y); hd=min(hd,length(vec2(q.x,q.y-clamp(q.y,-L,.05)))-w); } hd=min(hd,length((p.xy-vec2(.05,-.34))*vec2(1.,1.9))-.24); if(hd<0.){ z=max(z,.03+.5*sqrt(max(-hd,0.)*.12)); ID=3; } '
    return NEST + ' ID=1; ' + hole + drip + ' return (p.z-z)*.5;', matters(m)
book.MORE += 'Mat nestpaper(vec3 p,vec3 n){ float a=noise(vec3(p.x*5.,p.y*34.,2.)),b=fbm(vec3(p.x*2.,p.y*7.,5.)); vec3 c=mix(vec3(.42,.27,.13),vec3(.76,.58,.34),smoothstep(.3,.7,b)); c=mix(c,vec3(.24,.14,.07),smoothstep(.62,.8,a)*.6); return plain(c*(.75+.45*noise(p*50.)),.92,rough3(n,p*vec3(1.,5.,1.),16.,.22)); }\n'

@face('cake_(side|inner|top|bottom)', mask=True, relief=.25)
def cakes(n):
    k = n[5:]; m = {1: 'crumb(l,n,vec3(.82,.56,.24))', 2: 'wax(l,n,vec3(.93,.91,.87))', 3: 'flesh(l,n,vec3(.62,.03,.04))', 4: 'skin(l,n,vec3(.60,.015,.02)*(noise(l*50.)>.80?1.8:1.))'}
    if k == 'bottom': return 'ID=1; return (p.z+.03*fbm3(p*9.))*.8;', matters({1: 'crust(l,n,vec3(.70,.40,.15))'})
    if k == 'top': return 'ID=2; float d=(p.z-.02*sin(length(p.xy)*30.)*.35)*.8; for(int i=0;i<8;i++){ float b=float(i)*PI/4.; vec2 c=vec2(cos(b),sin(b))*.60; d=part(d,ring(rx(p-vec3(c,.02),PI/2.),.105,.05),2,p); d=part(d,ball(p-vec3(c,.10),.105),4,p-vec3(c,0)); } for(int i=0;i<26;i++){ float b=float(i)*.2417; d=part(d,ball(p-vec3(vec2(cos(b),sin(b))*.86,.0),.085),2,p);} for(int i=0;i<22;i++){ vec3 h=h33(vec3(i,2,1)); float a=h.x*6.28; vec3 q=rz(p-vec3(vec2(cos(a),sin(a))*.40*sqrt(h.y),.01),h.z*6.); d=part(d,stick(q,vec3(-.03,0,0),vec3(.03,0,0),.012),4,q);} return d;', matters(m)
    top = '-.02'  # the cake is half as high as the block
    if k == 'inner': return 'float y=p.y; ID=1; float z=-.03*fbm3(p*16.); if(abs(y+.50+.01*sin(p.x*9.))<.055){ ID=3; z=.01;} if(y>-.13+.02*sin(p.x*7.)){ ID=2; z=.02; } if(abs(y+.62)<.0){ID=2;} return (p.z-z)*.7;', matters(m)
    return 'float y=p.y; float dr=y+.30-.12*sin(p.x*9.+.6)*step(-2.,y)-.08*sin(p.x*17.+2.); ID=1; float z=-.04*fbm3(p*12.); if(abs(y+.62+.015*sin(p.x*8.))<.05){ ID=3; z=.0;} if(dr>0.){ ID=2; z=.03+.09*sqrt(min(dr*4.,1.)); } return (p.z-z)*.45;', matters(m)
book.MORE += 'Mat crumb(vec3 p,vec3 n,vec3 c){ vec2 k=cells(p*16.); float h=smoothstep(.10,.34,k.x); return plain(c*mix(.45,1.08,h)*(.85+.25*noise(p*40.)),.9,rough3(n,p,26.,.35)); }\n'

CANE = 'float cn=q.x*CNT; float ci=floor(cn); float cx=fract(cn)*2.-1.; float jn=fract(q.y*.5+h11(mod(ci,2.*CNT)+3.)); float z=-.13+.13*sqrt(max(1.-cx*cx,0.))+.022*exp(-pow((jn-.5)*46.,2.))-.012*exp(-pow((jn-.515)*90.,2.));'
@face('(stripped_)?bamboo_block(_top)?|bamboo_(planks|mosaic)|bamboo_fence_particle|bamboo_fence_gate_particle', relief=.35)
def bamboo(n):
    col = 'mix(vec3(.17,.33,.045),vec3(.40,.46,.10),fbm(vec3(l.x*9.,l.y*1.5,2.)))' if n in ('bamboo_block', 'bamboo_block_top') else 'mix(vec3(.62,.46,.15),vec3(.78,.62,.27),fbm(vec3(l.x*9.,l.y*1.5,2.)))'
    m = {1: f'cane(l,n,{col})', 2: 'cane(l.yxz,n.yxz,%s)' % col.replace('l.x', 'l.y').replace('l.y*1.5', 'l.x*1.5'), 3: 'plain(vec3(.10,.07,.03),.9,n)', 4: 'horn(l*2.,n,vec3(.76,.62,.33))'}
    if n.endswith('_top'): return 'vec2 g=p.xy*2.; vec2 i=floor(g); vec2 f=fract(g)-.5; float r=length(f)*.5; ID=4; float z=-.5; if(r<.232){ z=r>.150?0.:-.22; ID=r>.205?1:(r>.150?4:3);} else ID=3; return (p.z-z)*.3;', matters(m)
    if n == 'bamboo_mosaic': return 'vec2 g=p.xy; vec2 i=floor(g); bool s=mod(i.x+i.y,2.)<.5; vec2 q=s?g:g.yx; ' + CANE.replace('CNT', '4.') + ' ID=s?1:2; return (p.z-z)*.5;', matters(m)
    if n.startswith('bamboo_planks') or 'particle' in n: return 'vec2 q=p.yx; ' + CANE.replace('CNT', '4.') + ' ID=2; return (p.z-z)*.5;', matters(m)
    return 'vec2 q=p.xy; ' + CANE.replace('CNT', '2.') + ' ID=1; return (p.z-z)*.5;', matters(m)
book.MORE += 'Mat cane(vec3 p,vec3 n,vec3 c){ float s=noise(vec3(p.x*70.,p.y*3.,1.)); Mat m=plain(c*(.78+.36*s)*(noise(vec3(p.xy*vec2(9.,4.),7.))>.80?.72:1.),.30,normalize(n+vec3((s-.5)*.12,0,0))); m.coat=.8; return m; }\n'

BULB = {'': 'steel(l,n,vec3(.93,.50,.33),.35)', 'exposed_': 'steel(l,n,mix(vec3(.70,.42,.32),vec3(.42,.50,.42),smoothstep(.42,.62,fbm(l*3.))),.8)', 'weathered_': 'patina(l,n,.55)', 'oxidized_': 'patina(l,n,.92)'}
LENS = 'float r=length(p.xy); float a=atan(p.y,p.x); float e=box2(p.xy,vec2(1.),.0); float z=0.; z-=.05*smoothstep(-.035,.0,e); ID=1; float bv=abs(abs(max(abs(p.x),abs(p.y))-.90))-.012; z-=.02*smoothstep(.01,-.01,bv); for(int i=0;i<4;i++){ vec2 c=vec2(i%2==0?-.76:.76,i<2?-.76:.76); float w=length(p.xy-c)-.075; if(w<0.) z=max(z,sqrt(max(.075*.075-pow(w+.075,2.),0.))*.7); } float rg=abs(r-.66)-.085; if(rg<0.) z=.10*sqrt(max(1.-pow((r-.66)/.085,2.),0.))+.02; if(r<.575){ ID=2; z=.20*sqrt(max(1.-r*r/.36,0.))-.02+.012*sin(r*60.); } '
@face('(exposed_|weathered_|oxidized_)?copper_bulb(_lit)?(_powered)?', relief=.3)
def bulbs(n):
    k = n.split('copper_bulb')[0]; lit = '_lit' in n; pw = n.endswith('_powered'); power = {'': 1., 'exposed_': .8, 'weathered_': .62, 'oxidized_': .45}[k]
    cage = 'float cg=min(abs(p.x),abs(p.y))-.030; if(r<.60&&cg<0.){ ID=1; z=.25*sqrt(max(1.-r*r/.40,0.))+.03; } if(r<.085){ ID=3; z=.29; } '
    glass = f'glowing(plain(vec3(.9,.5,.2),.05,n),mix(vec3(2.6,1.75,.75),vec3(1.5,.62,.12),smoothstep(.0,.6,length(l.xy)))*{power})' if lit else 'polish(l,n,mix(vec3(.16,.085,.04),vec3(.05,.03,.02),smoothstep(.0,.6,length(l.xy))))'
    return LENS + cage + 'return (p.z-z)*.35;', matters({1: BULB[k], 2: glass, 3: 'glowing(plain(vec3(.6,.02,.01),.3,n),vec3(1.6,.05,.02))' if pw else BULB[k]})
@face('redstone_lamp(_on)?', relief=.3)
def lamp(n):
    on = n.endswith('_on'); g = 'glowing(plain(vec3(.9,.5,.2),.05,n),mix(vec3(2.4,1.5,.6),vec3(1.3,.5,.10),smoothstep(.0,.42,length(fract(l.xy)-.5))))' if on else 'polish(l,n,mix(vec3(.24,.10,.035),vec3(.09,.035,.015),smoothstep(.0,.42,length(fract(l.xy)-.5))))'
    return 'vec2 g=fract(p.xy)-.5; float b=box2(g,vec2(.395),.10); float z=0.; ID=1; float e=box2(p.xy,vec2(1.),.0); z-=.05*smoothstep(-.03,.0,e); if(b<0.){ ID=2; z=-.03+.13*(1.-pow(length(g)/.62,2.))+.006*sin(length(g)*70.);} else z+=.03*smoothstep(.0,.02,b)-.0; for(int i=0;i<9;i++){ vec2 c=vec2(i%3-1,i/3-1)*.94; float w=length(p.xy-c)-.045; if(w<0.){ z=max(z,.03+sqrt(max(.045*.045-pow(w+.045,2.),0.)));} } return (p.z-z)*.45;', matters({1: 'steel(l,n,vec3(.16,.12,.10),.7)', 2: g})
@face('target_(side|top)', relief=.12)
def target(n): return 'float r=length(p.xy)+.012*noise(p*9.); float z=.03*noise(vec3(p.x*4.,p.y*40.,1.)); ID=1; if(r<.90){ ID=2; z=.05+.015*noise(vec3(p.x*30.,p.y*30.,1.)); } for(int i=0;i<7;i++){ vec3 h=h33(vec3(i,3,7)); float w=length(p.xy-(h.xy*1.4-.7))-.022; if(w<0.){ z=-.05; ID=3; } } if(abs(r-.90)<.035){ ID=4; z=.09*sqrt(max(1.-pow((r-.90)/.035,2.),0.)); } return (p.z-z)*.5;', matters({1: 'straw(l,n,vec3(.72,.50,.17))', 2: 'cloth(l,n,fract(length(l.xy)*2.8+.0)<.5?vec3(.60,.025,.02):vec3(.80,.76,.66))', 3: 'plain(vec3(.02),.9,n)', 4: 'braidf(l,n,vec3(.56,.38,.16))'})
book.MORE += 'Mat braidf(vec3 p,vec3 n,vec3 c){ float s=.5+.5*sin(atan(p.y,p.x)*70.+length(p.xy)*60.); return plain(c*(.45+.75*s),.8,n); }\n'
@face('daylight_detector_(top|inverted_top|side)', relief=.12)
def solar(n):
    if n.endswith('side'): return 'float z=0.; ID=1; if(p.y>-.34){ z=.02; ID=2; } if(abs(p.y+.32)<.03) z=-.06; return (p.z-z)*.6;', matters({1: 'wood(l.yxz,n,vec3(.30,.17,.07))', 2: 'steel(l,n,vec3(.60,.62,.64),.3)'}), dict(mask=True)
    c = 'vec3(.014,.030,.11)' if not n.startswith('daylight_detector_i') else 'vec3(.055,.012,.075)'
    return 'float e=box2(p.xy,vec2(.90),.0); float z=0.; ID=1; if(e>0.){ ID=2; z=.06; } else { vec2 g=fract((p.xy+.9)/.6)-.5; if(max(abs(g.x),abs(g.y))>.482||abs(g.x)+abs(g.y)>.93){ ID=3; z=-.02;} else if(abs(abs(g.x)-.20)<.014){ ID=4; z=.006;} else if(abs(fract(g.y*15.)-.5)<.06){ ID=4; z=.003; } } return (p.z-z)*.7;', matters({1: f'cell(l,n,{c})', 2: 'steel(l,n,vec3(.66,.68,.70),.25)', 3: 'plain(vec3(.75,.77,.80),.5,n)', 4: 'steel(l,n,vec3(.78,.79,.80),.1)'})
book.MORE += 'Mat cell(vec3 p,vec3 n,vec3 c){ vec2 k=cells(vec3(p.xy*5.,2.)); float s=h31(floor(vec3(cellid(vec3(p.xy*5.,2.)))*9.)); Mat m=plain(c*(.55+1.1*s),.06,n); m.coat=1.; return m; }\n'
@face('enchanting_table_(top|side|bottom)', mask=True, relief=.2)
def ench(n):
    k = n[17:]; m = {1: 'obsid(l,n)', 2: 'velvet(l,n,vec3(.36,.012,.03))', 3: 'gold(l,n)', 4: 'gem(vec3(.12,.75,.80),n,0.)', 5: 'gold(l*2.,n)'}
    if k == 'bottom': return 'ID=1; vec2 q; return (p.z+.10*(1.-smoothstep(.0,.05,cells(vec3(p.xy*2.4,1.)).y-cells(vec3(p.xy*2.4,1.)).x)))*.5;', matters(m)
    if k == 'top': return 'float r=max(abs(p.x),abs(p.y)); vec2 c=abs(p.xy); float z=0.; ID=2; z+=.012*noise(p*6.); float o=(c.x+c.y)*.7071; if(r>.93||o>1.19){ ID=1; z=-.05; } float hem=min(abs(max(r-.93,o-1.19)+.035)-.022,abs(max(r-.93,o-1.19)+.10)-.007); if(hem<0.&&r<.93&&o<1.19){ ID=3; z=.03; } float a=atan(p.y,p.x),l=length(p.xy); float orn=min(abs(l-.62)-.014,abs(l-.52)-.007); for(int i=0;i<8;i++) orn=min(orn,petal2(p.xy,float(i)*.7854,.16,.32,.045)); if(orn<0.){ ID=5; z=.025; } vec3 g=vec3(c-.90,p.z); float d=(p.z-z)*.5; float s=(abs(g.x)+abs(g.y)+abs(g.z)-.13)*.5; int keep=ID; if(s<d){ d=s; ID=4; } return d;', matters(m)
    return 'float z=.0; ID=1; vec2 w=vec2(p.x*1.6,p.y*1.6); z=-.06*(1.-smoothstep(.0,.05,cells(vec3(w,3.)).y-cells(vec3(w,3.)).x)); float edge=.24+.20*(1.-abs(p.x))-.05*abs(sin(p.x*9.)); if(p.y>.62-edge*.9){ ID=2; z=.05+.02*sin(p.x*26.)*smoothstep(.5,.2,p.y); float h=p.y-(.62-edge*.9); if(h<.05||abs(h-.09)<.012){ ID=3; z=.08; } } float d=(p.z-z)*.4; vec3 g=vec3(abs(p.x)-.90,p.y-.42,p.z); float s=(abs(g.x)*1.2+abs(g.y)*.8+abs(g.z)-.13)*.5; if(s<d){ d=s; ID=4;} return d;', matters(m)
book.MORE += '''Mat obsid(vec3 p,vec3 n){ Mat m=plain(mix(vec3(.010,.007,.018),vec3(.05,.03,.085),smoothstep(.5,.75,fbm(p*3.))),.08,rough3(n,p,4.,.18)); m.coat=1.; return m; }
Mat velvet(vec3 p,vec3 n,vec3 c){ return plain(c*(.6+.7*fbm(p*4.))*(.85+.3*noise(p*90.)),.95,rough3(n,p,60.,.15)); }
'''
