import os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *; from PIL import Image
CODE = '''
const vec3 OAK=vec3(.20,.105,.045);
float map(vec3 p){ ID=0; float d=9.; vec3 q=rz(p,-PI/4.); q=ry(q,.35);
  // blade
  float y=q.y+.16; float w=.115-.018*clamp(y,0.,1.)-.0; float tip=(y-1.02)*.62; float b=max(abs(q.x)+max(tip,0.)*1.0-w,-(y)); b=max(b,y-1.22); float th=.048*(1.-abs(q.x)/w*.92); float fu=.018*smoothstep(.030,.0,abs(q.x))*smoothstep(.95,.7,y); b=max(b,abs(q.z)-th+fu)*.72; d=part(d,b,1,q);
  vec3 g=q-vec3(0,-.19,0); float gd=box(g+vec3(0,.10*g.x*g.x,0),vec3(.27-.02*abs(g.z),.036+.022*smoothstep(.1,.27,abs(g.x)),.055),.02); d=part(d,gd,2,q);
  vec3 h=q-vec3(0,-.47,0); float hd=cyl(h,.046+.006*sin(h.y*120.+atan(h.z,h.x))+.010*cos(h.y*5.),.25,.01); d=part(d,hd,3,q); d=part(d,egg(q-vec3(0,-.76,0),vec3(.078,.078,.06)),2,q); return d; }
Mat matter(int id,vec3 p,vec3 n,vec3 l){ if(id==1) return iron(l,n); if(id==2) return steel(l,n,vec3(.40,.38,.35),.6); return leather(l,n,vec3(.10,.045,.02)); }
'''
t = time.time(); a = render(CODE, 128, spp=96); print(time.time() - t); b = render(CODE.replace('return iron(l,n)', 'return gem(vec3(.35,.93,.88),n,.75)'), 128, spp=96); c = render(CODE.replace('return iron(l,n)', 'return gold(l,n)'), 128, spp=96); print(time.time() - t)
o = Image.new('RGBA', (3 * 516, 516), (43, 45, 51, 255))
for i, x in enumerate((a, b, c)): m = Image.fromarray((x * 255 + .5).astype('uint8')).resize((512, 512), Image.LANCZOS); o.alpha_composite(m, (i * 516, 0))
o.convert('RGB').save(sys.argv[1])
