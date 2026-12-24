// ---- numbers from nowhere
uniform sampler2D art; uniform sampler2D art1; uniform int seed; uniform int count; uniform float pixel; uniform float turn;
int ID = 0; vec3 LOCAL; // LOCAL: place in the space of the part, for grain that follows it
uint rs; float rnd(){ rs = rs*747796405u+2891336453u; uint w=((rs>>((rs>>28u)+4u))^rs)*277803737u; w=(w>>22u)^w; return float(w)/4294967295.0; }
float h11(float p){ p=fract(p*.1031); p*=p+33.33; p*=p+p; return fract(p); }
float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
vec3 h33(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }
float noise(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*noise(p); p=p*2.03+17.1; a*=.5; } return s; }
float fbm3(vec3 p){ return .57*noise(p)+.29*noise(p*2.1+5.)+.14*noise(p*4.3+9.); }
vec2 cells(vec3 p){ vec3 i=floor(p),f=fract(p); float a=9.,b=9.; for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)for(int z=-1;z<2;z++){ vec3 g=vec3(x,y,z); vec3 r=g+h33(i+g)-f; float d=dot(r,r); if(d<a){b=a;a=d;}else if(d<b)b=d; } return sqrt(vec2(a,b)); }
float cellid(vec3 p){ vec3 i=floor(p),f=fract(p); float a=9.,k=0.; for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)for(int z=-1;z<2;z++){ vec3 g=vec3(x,y,z); vec3 r=g+h33(i+g)-f; float d=dot(r,r); if(d<a){a=d;k=h31(i+g+7.);} } return k; }
// ---- bodies
#define PI 3.14159265
mat2 rot(float a){ float c=cos(a),s=sin(a); return mat2(c,s,-s,c); } // rot(a)*v turns v counterclockwise
vec3 rx(vec3 p,float a){ p.yz=rot(-a)*p.yz; return p; } vec3 ry(vec3 p,float a){ p.xz=rot(-a)*p.xz; return p; } vec3 rz(vec3 p,float a){ p.xy=rot(-a)*p.xy; return p; }
float ball(vec3 p,float r){ return length(p)-r; }
float egg(vec3 p,vec3 r){ float k0=length(p/r),k1=length(p/(r*r)); return k0<1e-4?-min(r.x,min(r.y,r.z)):k0*(k0-1.)/k1; }
float box(vec3 p,vec3 b,float r){ vec3 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r; }
float box2(vec2 p,vec2 b,float r){ vec2 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
float stick(vec3 p,vec3 a,vec3 b,float r){ vec3 q=p-a,d=b-a; float h=clamp(dot(q,d)/dot(d,d),0.,1.); return length(q-d*h)-r; }
float cone(vec3 p,vec3 a,vec3 b,float r1,float r2){ vec3 q=p-a,d=b-a; float h=clamp(dot(q,d)/dot(d,d),0.,1.); return (length(q-d*h)-mix(r1,r2,h))*.9; }
float seg2(vec2 p,vec2 a,vec2 b){ vec2 q=p-a,d=b-a; return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.)); }
float cyl(vec3 p,float r,float h,float e){ vec2 d=vec2(length(p.xz)-r,abs(p.y)-h)+e; return min(max(d.x,d.y),0.)+length(max(d,0.))-e; }
float ring(vec3 p,float R,float r){ return length(vec2(length(p.xz)-R,p.y))-r; }
float extr(float d,float z,float h,float e){ vec2 w=vec2(d,abs(z)-h)+e; return min(max(w.x,w.y),0.)+length(max(w,0.))-e; }
float su(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
float ss(float a,float b,float k){ return -su(-a,b,k); } // a without b
float si(float a,float b,float k){ return -su(-a,-b,k); }
float tri(vec2 p,vec2 a,vec2 b,vec2 c){ vec2 e0=b-a,e1=c-b,e2=a-c,v0=p-a,v1=p-b,v2=p-c; vec2 q0=v0-e0*clamp(dot(v0,e0)/dot(e0,e0),0.,1.),q1=v1-e1*clamp(dot(v1,e1)/dot(e1,e1),0.,1.),q2=v2-e2*clamp(dot(v2,e2)/dot(e2,e2),0.,1.); float s=sign(e0.x*e2.y-e0.y*e2.x); vec2 d=min(min(vec2(dot(q0,q0),s*(v0.x*e0.y-v0.y*e0.x)),vec2(dot(q1,q1),s*(v1.x*e1.y-v1.y*e1.x))),vec2(dot(q2,q2),s*(v2.x*e2.y-v2.y*e2.x))); return -sqrt(d.x)*sign(d.y); }
float bez(vec2 p,vec2 A,vec2 B,vec2 C){ vec2 a=B-A,b=A-2.*B+C,c=a*2.,d=A-p; float kk=1./max(dot(b,b),1e-6),kx=kk*dot(a,b),ky=kk*(2.*dot(a,a)+dot(d,b))/3.,kz=kk*dot(d,a),pp=ky-kx*kx,q=kx*(2.*kx*kx-3.*ky)+kz,h=q*q+4.*pp*pp*pp; if(h>=0.){ h=sqrt(h); vec2 x=(vec2(h,-h)-q)/2.,uv=sign(x)*pow(abs(x),vec2(1./3.)); float t=clamp(uv.x+uv.y-kx,0.,1.); return length(d+(c+b*t)*t);} float z=sqrt(-pp),v=acos(clamp(q/(pp*z*2.),-1.,1.))/3.,m=cos(v),n=sin(v)*1.732050808; vec2 t=clamp(vec2(m+m,-n-m)*z-kx,0.,1.); vec2 u=d+(c+b*t.x)*t.x,w=d+(c+b*t.y)*t.y; return sqrt(min(dot(u,u),dot(w,w))); }
float facets(vec3 p,float r,float s,int n){ float d=-9.; for(int i=0;i<n;i++){ vec3 k=normalize(h33(vec3(i,s,3.1))*2.-1.); d=max(d,dot(p,k)-r*(.82+.30*h11(float(i)*3.7+s))); } return d; } // a broken stone
float part(float d,float e,int id){ if(e<d){ ID=id; return e; } return d; }
float part(float d,float e,int id,vec3 l){ if(e<d){ ID=id; LOCAL=l; return e; } return d; }
// ---- matter
struct Mat { vec3 c; float rough; float metal; float coat; float glass; float ior; vec3 glow; vec3 n; float soft; };
Mat plain(vec3 c,float rough,vec3 n){ return Mat(c,rough,0.,0.,0.,1.5,vec3(0),n,0.); }
vec3 rough3(vec3 n,vec3 p,float s,float a){ vec3 q=p*s; float e=.12; float o=fbm3(q); return normalize(n-a*(vec3(fbm3(q+vec3(e,0,0)),fbm3(q+vec3(0,e,0)),fbm3(q+vec3(0,0,e)))-o)/e); }
vec3 lin(vec3 c){ return pow(c,vec3(2.2)); }
Mat steel(vec3 p,vec3 n,vec3 tint,float worn){ // forged and brushed metal
  float scr=noise(vec3(p.x*140.,p.y*6.,p.z*140.))+.6*noise(vec3(p.x*24.,p.y*90.,p.z*30.)); float spot=smoothstep(.52,.75,fbm(p*7.+3.)); vec3 m=rough3(rough3(n,p,vec3(5.).x,.035+.10*worn),vec3(p.x*3.,p.y*.3,p.z*3.),22.,.015+.02*worn);
  Mat r=plain(tint*(.86+.16*scr)*(1.-worn*.42*spot),.17+.15*worn+.06*scr+.25*worn*spot,m); r.metal=1.; return r; }
Mat iron(vec3 p,vec3 n){ return steel(p,n,vec3(.60,.60,.61),.35); }
Mat gold(vec3 p,vec3 n){ return steel(p,n,vec3(1.,.63,.15),.10); }
Mat copper(vec3 p,vec3 n){ return steel(p,n,vec3(.93,.50,.33),.25); }
Mat netherite(vec3 p,vec3 n){ return steel(p,n,vec3(.125,.108,.118),.7); }
Mat wood(vec3 p,vec3 n,vec3 c){ // fibers run along y
  vec3 q=p; q.xz+=.05*vec2(fbm3(vec3(p.x*2.,p.y*1.3,p.z*2.)),fbm3(vec3(p.z*2.,p.y*1.3,p.x*2.+7.))); float rings=.5+.5*sin(length(q.xz+vec2(.31,.17))*95.+6.*fbm3(vec3(q.x*3.,q.y*.8,q.z*3.))); float fib=noise(vec3(q.x*170.,q.y*5.,q.z*170.)),pore=smoothstep(.72,.86,noise(vec3(q.x*110.,q.y*7.,q.z*110.)));
  Mat r=plain(c*(.62+.32*rings+.30*fib)*(1.-.5*pore)*(.8+.4*fbm3(p*vec3(5.,1.5,5.))),.52+.2*fib,rough3(n,vec3(p.x*8.,p.y*.4,p.z*8.),9.,.10)); r.coat=.35; return r; }
Mat leather(vec3 p,vec3 n,vec3 c){ vec2 k=cells(p*26.); float w=fbm(p*5.); vec3 m=rough3(rough3(n,p,24.,.16),p,6.,.12); Mat r=plain(c*(.66+.5*w)*(.72+.45*smoothstep(0.,.35,k.y-k.x)),.48+.2*w,m); r.coat=.35; return r; }
Mat cloth(vec3 p,vec3 n,vec3 c){ float a=.5+.5*sin(p.x*190.),b=.5+.5*sin(p.y*190.); Mat r=plain(c*(.62+.30*a*b+.30*fbm(p*9.)),.95,rough3(n,p,38.,.16)); return r; }
Mat wool(vec3 p,vec3 n,vec3 c){ return plain(c*(.55+.75*fbm(p*18.)),1.,rough3(n,p,26.,.42)); }
Mat paper(vec3 p,vec3 n,vec3 c){ return plain(c*(.80+.28*fbm(p*4.)+.05*noise(p*120.)),.9,rough3(n,p,5.,.10)); }
Mat stone(vec3 p,vec3 n,vec3 c){ float a=fbm(p*6.),g=noise(p*70.); return plain(c*(.45+.75*a+.28*g),.82,rough3(rough3(n,p,9.,.28),p,34.,.20)); }
Mat clay(vec3 p,vec3 n,vec3 c){ return plain(c*(.72+.34*fbm(p*7.)+.12*noise(p*85.)),.85,rough3(n,p,26.,.14)); }
Mat bone(vec3 p,vec3 n,vec3 c){ float a=fbm(p*vec3(9.,3.,9.)),o=smoothstep(.62,.8,noise(p*45.)); Mat r=plain(c*(.72+.4*a)*(1.-.45*o),.42,rough3(n,p,18.,.10)); r.coat=.5; r.soft=.3; return r; }
Mat powder(vec3 p,vec3 n,vec3 c){ float g=noise(p*95.),k=noise(p*46.); return plain(c*(.50+.45*g+.35*k),.95,rough3(rough3(n,p,30.,.55),p,75.,.45)); }
Mat gem(vec3 c,vec3 n,float clear){ Mat r=plain(c,.012,n); r.coat=1.; r.glass=clear; r.ior=1.9; return r; }
Mat glass(vec3 c,vec3 n){ Mat r=plain(c,.004,n); r.coat=1.; r.glass=1.; r.ior=1.45; return r; }
Mat flesh(vec3 p,vec3 n,vec3 c){ float a=fbm(p*8.); Mat r=plain(c*(.70+.5*a),.35+.2*a,rough3(n,p,16.,.12)); r.coat=.8; r.soft=.45; return r; }
Mat skin(vec3 p,vec3 n,vec3 c){ Mat r=plain(c,.30,rough3(n,p,22.,.05)); r.coat=.9; r.soft=.35; return r; }
vec3 photo(vec2 q){ return texture(art1,q*.5+.5).rgb; }
