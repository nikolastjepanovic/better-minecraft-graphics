"""The list of all things, and parts that several of them share."""
import re
THINGS = []
def thing(pattern):
    def keep(f): THINGS.append((re.compile('^(?:' + pattern + ')$'), f)); return f
    return keep
def matters(d): return 'Mat matter(int id,vec3 p,vec3 n,vec3 l){ ' + ' '.join(f'if(id=={k}) return {v};' for k, v in d.items()) + ' return plain(vec3(.5),.6,n); }'
MORE = '''
Mat glowing(Mat m,vec3 g){ m.glow=g; return m; }
Mat flint(vec3 p,vec3 n){ Mat r=plain(vec3(.035,.037,.042)*(.6+1.3*fbm(p*4.))+.14*smoothstep(.66,.74,fbm(p*6.+4.)),.24,rough3(n,p,7.,.10)); r.coat=1.; return r; }
Mat hair(vec3 p,vec3 n,vec3 c){ float f=noise(vec3(p.x*95.,p.y*4.,p.z*95.)),g=noise(vec3(p.x*38.,p.y*3.,p.z*38.)); return plain(c*(.30+.65*f+.45*g),.65,rough3(n,vec3(p.x*9.,p.y*.4,p.z*9.),9.,.35)); }
Mat cork(vec3 p,vec3 n){ vec2 k=cells(p*22.); return plain(vec3(.46,.28,.14)*(.55+.6*smoothstep(.0,.3,k.y-k.x))*(.7+.5*fbm(p*12.)),.9,rough3(n,p,30.,.2)); }
Mat paint(vec3 p,vec3 n,vec3 c){ Mat r=plain(c*(.9+.15*fbm(p*8.)),.22,rough3(n,p,12.,.025)); r.coat=1.; return r; }
Mat wax(vec3 p,vec3 n,vec3 c){ Mat r=plain(c*(.88+.18*fbm(p*5.)),.38,rough3(n,p,8.,.05)); r.coat=.7; r.soft=.6; return r; }
Mat fur(vec3 p,vec3 n,vec3 c){ return plain(c*(.35+.95*fbm(p*vec3(34.,12.,34.))),.9,rough3(n,p*vec3(1.,.35,1.),42.,.5)); }
vec3 marks(vec2 q){ return lin(texture(art,q*.5+.5).rgb); }
float marksA(vec2 q){ return texture(art,q*.5+.5).a; }
'''
CARROT = 'vec3 c=POS; float cy=c.y; float cr=.27*sqrt(clamp((cy+.95)/1.45,0.,1.))*(1.-.35*smoothstep(.36,.54,cy)); d=part(d,max(length(c.xz)-cr-.006*sin(cy*46.+2.*noise(c*5.))*step(.4,noise(c*vec3(6.,18.,6.))),abs(cy+.21)-.74)*.55,20,c); for(int i=0;i<6;i++){ float a=float(i)*1.05; vec3 e=vec3(cos(a)*.22,1.02-.08*float(i%3),sin(a)*.18); d=part(d,(length(vec2(seg2(c.xy,vec2(0,.46),e.xy),c.z-e.z*clamp((cy-.46)*1.8,0.,1.)))-.030-.045*smoothstep(.6,.95,cy)*(.4+noise(c*20.)))*.6,21,c); }'
CARROT_M = {20: 'flesh(l*vec3(1.,3.,1.),n,mix(vec3(.80,.22,.02),vec3(.62,.13,.01),noise(l*vec3(3.,26.,3.))))', 21: 'leaf(l,n,vec3(.10,.26,.03))'}
MORE += 'Mat leaf(vec3 p,vec3 n,vec3 c){ Mat r=plain(c*(.55+.9*fbm(p*9.)),.45,rough3(n,p,14.,.15)); r.coat=.6; r.soft=.25; return r; }\n'
FUNGUS = 'vec3 c=POS; d=part(d,max(length(c.xz)-.12-.03*sin(c.y*7.),abs(c.y+.45)-.42)*.7,22,c); vec3 e=c-vec3(0,.05,0); d=part(d,max(egg(e,vec3(.62,.52,.62)),-(e.y+.10))*.8,noise(e*7.+3.)>.70?24:23,e);'
FUNGUS_M = {22: 'flesh(l,n,vec3(.38,.18,.22))', 23: 'flesh(l,n,vec3(.02,.36,.33))', 24: 'glowing(flesh(l,n,vec3(.95,.45,.08)),vec3(.10,.03,.0))'}
ROCKET = 'vec3 c=POS; d=part(d,cyl(c-vec3(0,.02,0),.20,.46,.015),30,c); d=part(d,max(length(c.xz)-.27*(.92-c.y)/.46,max(.46-c.y,c.y-.92))*.8,31,c); d=part(d,box(c-vec3(.17,-.55,.05),vec3(.022,.72,.022),.008),2,c); d=part(d,length(vec2(length(c.xz-vec2(-.04-.08*sin(c.y*9.),0)),max(abs(c.y+.62)-.16,0.)))-.014,32,c);'
ROCKET_M = {30: 'paper(l,n,fract((l.y*1.2+atan(l.z,l.x)/6.2832)*2.)<.5?vec3(.62,.03,.03):vec3(.86,.84,.80))', 31: 'paper(l,n,vec3(.60,.03,.03))', 32: 'cloth(l,n,vec3(.32,.28,.22))'}
def arrow_code(pos, s, head=True, shaft=True):
    k = 1.18 / s; o = f'{pos} a*={k:.4f}; '
    if shaft: o += f'd=part(d,{1/k:.4f}*max(length(a.xz)-.034,abs(a.y+.06)-1.06),10,a); for(int i=0;i<3;i++){{ vec3 f=ry(a,float(i)*2.0944+.5); float yy=f.y+.86; float fw=.17*smoothstep(-.33,-.18,yy)*smoothstep(.36,-.05,yy); d=part(d,{1/k:.4f}*max(max(abs(f.z)-.007,abs(yy)-.33),max(f.x-.03-fw,-f.x))*.8,12,vec3(f.x,f.y-f.x*.9,f.z)); }} d=part(d,{1/k:.4f}*max(length(a.xz)-.042-.004*sin(a.y*130.),abs(a.y-.80)-.09),13,a);'
    if head: o += f'vec3 h=a-vec3(0,1.02,0); float hw=.135*clamp((.28-h.y)/.46,0.,1.); float hs=max(abs(h.x)-hw,max(h.y-.28,-h.y-.18+.55*abs(h.x))); d=part(d,{1/k:.4f}*max(hs,abs(h.z)-.034*(1.-.9*clamp(abs(h.x)/max(hw,.01),0.,1.)))*.6,11,h);'
    return o
ARROW_M = {10: 'wood(l*1.5,n,vec3(.42,.25,.11))', 11: 'flint(l*2.,n)', 12: 'hair(l,n,vec3(.80,.79,.77))', 13: 'plain(vec3(.55,.48,.38),.8,n)'}
def V(tilt=.5, turn=.6): return f'vec3 q=ry(rx(p,{tilt}),{turn});'
DYE = dict(white=(.80, .80, .78), light_gray=(.36, .36, .34), gray=(.075, .085, .095), black=(.012, .012, .016), brown=(.155, .065, .025), red=(.45, .018, .015), orange=(.80, .19, .012), yellow=(.86, .50, .02), lime=(.21, .52, .014), green=(.075, .16, .012), cyan=(.01, .23, .26), light_blue=(.05, .38, .66), blue=(.035, .045, .36), purple=(.16, .025, .36), magenta=(.52, .045, .42), pink=(.82, .25, .36))
WOODS = dict(oak=(.30, .175, .075), spruce=(.125, .066, .028), birch=(.52, .39, .20), jungle=(.32, .155, .075), acacia=(.40, .13, .05), dark_oak=(.055, .027, .010), mangrove=(.20, .035, .028), cherry=(.62, .30, .27), pale_oak=(.60, .54, .50), poplar=(.40, .33, .26), bamboo=(.58, .42, .11), crimson=(.16, .028, .065), warped=(.022, .16, .15))
def v3(c): return 'vec3(%.4f,%.4f,%.4f)' % tuple(c)
def color_of(n, table=DYE):
    return next((table[k] for k in sorted(table, key=len, reverse=True) if n.startswith(k + '_')), None)
