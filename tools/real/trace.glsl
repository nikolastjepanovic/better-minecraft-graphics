in vec2 uv; uniform vec3 view=vec3(0,0,1); layout(location=0) out vec4 result;
#ifndef FAR
#define FAR 1.6
#endif
#ifdef CALM
#define FLOOR .75
#else
#define FLOOR .28
#endif
#ifndef STEPS
#define STEPS 110
#endif
vec3 studio(vec3 d){ // a big window up left, a bright strip on the right, a light wall and a dark floor
  vec3 c=mix(vec3(.20,.19,.18),vec3(.62,.66,.72),smoothstep(-.5,.9,d.y)); vec3 k=normalize(vec3(-.55,.70,.62)); vec3 u=normalize(cross(vec3(0,1,0),k)),v=cross(k,u); float f=dot(d,k);
  if(f>0.){ vec2 q=vec2(dot(d,u),dot(d,v))/f; float w=smoothstep(.62,.50,abs(q.x))*smoothstep(.62,.50,abs(q.y)); c+=w*vec3(4.6,4.45,4.2)*(.55+.45*smoothstep(-.7,.6,q.y+q.x*.4)); }
#ifdef CALM
  c+=vec3(1.3,1.35,1.45)*smoothstep(.55,1.,dot(d,normalize(vec3(.95,.15,.10)))); // round and shiny things would show the strip as a ring
#else
  c+=vec3(2.2,2.4,2.8)*smoothstep(.10,.03,abs(d.x-.86))*smoothstep(-.7,.2,d.y+.4)*smoothstep(-.5,.1,d.z+.3);
#endif
  c+=vec3(.9,.86,.8)*smoothstep(.75,1.,d.z)*.30*(1.+.8*d.y); c*=mix(1.,FLOOR,smoothstep(.0,.35,-d.y)*smoothstep(-.9,-.1,d.z)); return c; }
vec3 nrm(vec3 p){ vec2 e=vec2(1,-1)*max(pixel*.45,.0009); return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx)); }
bool hit(inout vec3 o,vec3 d,float sgn,out int id,out vec3 l){ float t=0.; for(int i=0;i<STEPS;i++){ float h=map(o+d*t)*sgn; if(h<.0006){ map(o+d*t); id=ID; l=LOCAL; o+=d*t; return true; } t+=h*.88; if(t>4.5||dot(o+d*t,o+d*t)>FAR*FAR*3.) return false; } if(map(o+d*t)*sgn<.006){ id=ID; l=LOCAL; o+=d*t; return true; } return false; }
vec3 around(vec3 n){ float a=2.*PI*rnd(),z=2.*rnd()-1.,s=sqrt(1.-z*z); return normalize(n*1.0001+vec3(s*cos(a),s*sin(a),z)); }
vec3 gloss(vec3 r,vec3 n,float k){ vec3 g=normalize(r+k*k*1.15*vec3(sqrt(-2.*log(max(rnd(),1e-5)))*cos(2.*PI*rnd()),sqrt(-2.*log(max(rnd(),1e-5)))*cos(2.*PI*rnd()),sqrt(-2.*log(max(rnd(),1e-5)))*cos(2.*PI*rnd()))*.5); return dot(g,n)<0.?reflect(g,n):g; }
vec4 look(vec2 q){
  vec3 o=vec3(q,1.9),d=vec3(0,0,-1),w=vec3(1),c=vec3(0); float sgn=1.; bool seen=false;
  for(int b=0;b<10;b++){ int id; vec3 l; if(!hit(o,d,sgn,id,l)){ if(!seen) return vec4(0); c+=w*studio(d); break; }
    if(id==99&&!seen) return vec4(0);
    if(id==91){ vec3 g=nrm(o); float cz=abs(dot(g,d)); if(rnd()<.085+.9*pow(1.-cz,2.3)){ d=reflect(d,g); o+=d*.006; seen=true; w*=.95; } else { for(int k=0;k<60;k++){ o+=d*.006; if(map(o)>.004) break; } w*=vec3(.985,1.,.995); } continue; }
    seen=true; vec3 n=nrm(o); Mat m=matter(id,o,n,l); vec3 g=n; vec3 N=dot(m.n,m.n)>.1?m.n:n; if(dot(N,d)*sgn>0.) N=normalize(N-d*dot(N,d)*1.02);
    c+=w*m.glow; if(sgn<0.){ N=-n; g=-n; }
    float cs=clamp(-dot(N,d),0.,1.);
    if(m.glass>0.&&(sgn<0.||rnd()<m.glass)){ float e=sgn>0.?1./m.ior:m.ior; float r0=pow((m.ior-1.)/(m.ior+1.),2.),F=r0+(1.-r0)*pow(1.-cs,5.); vec3 t=refract(d,N,e); if(sgn<0.) w*=m.c; if(dot(t,t)<.1||rnd()<F){ d=reflect(d,N); o+=g*.0025; } else { d=t; o-=g*.004; sgn=-sgn; } if(sgn<0.&&b>5){ c+=w*m.c*.6; break; } continue; }
    if(m.metal>.5){ vec3 F=m.c+(1.-m.c)*pow(1.-cs,5.); w*=F; d=gloss(reflect(d,N),N,m.rough); }
    else { float F=(.04+.96*pow(1.-cs,5.))*mix(.35,1.,m.coat)*(1.-.75*m.rough); if(rnd()<F) d=gloss(reflect(d,N),N,m.rough*.7); else { w*=m.c; c+=w*m.soft*.16; w*=1.-m.soft*.15; d=around(N); } }
    o+=g*.003; if(b>2){ float k=clamp(max(w.x,max(w.y,w.z)),.05,.95); if(rnd()>k) break; w/=k; } }
  return vec4(min(c,vec3(12)),1); }
void main(){ vec4 s=vec4(0); ivec2 z=ivec2(gl_FragCoord.xy); rs=uint(z.x)*1973u+uint(z.y)*9277u+uint(seed)*26699u|1u; rnd(); rnd(); for(int i=0;i<count;i++) s+=look((uv+pixel*(vec2(rnd(),rnd())-.5))*view.z+view.xy); result=s; }
