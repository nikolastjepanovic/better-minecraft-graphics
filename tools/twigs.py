"""Twigs with whole leaves for the crowns of the trees: name_leaves_bush.png
usage: twigs.py <pack.zip with the leaf pictures> <textures/block folder> [sheet.png]"""
import io,sys,zipfile,zlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
pack,out=zipfile.ZipFile(sys.argv[1]),sys.argv[2]
N=1024 # drawn large, then made small
S=256
# length and width of a leaf, how many, shape, twigs
KINDS={'oak':(.135,.074,100,'lobed'),'dark_oak':(.165,.090,95,'lobed'),'pale_oak':(.150,.080,90,'lobed'),'birch':(.115,.078,120,'toothed'),
 'jungle':(.190,.084,72,'plain'),'acacia':(.075,.030,260,'plain'),'mangrove':(.165,.078,90,'plain'),'azalea':(.120,.066,110,'plain'),'flowering_azalea':(.120,.066,105,'plain'),
 'cherry':(.100,.092,125,'flower'),'spruce':(0,0,0,'needles'),'orange_poplar':(.130,.108,95,'heart'),'red_poplar':(.130,.108,95,'heart'),'yellow_poplar':(.130,.108,95,'heart')}
def outline(shape,t):
    """half of the width at each place along a leaf, 0 at its stem"""
    w=np.sin(np.pi*np.clip(t,0,1)**.80)**.85
    if shape=='lobed': w=w*(.74+.26*np.cos(t*np.pi*2*3.6+2.4))*(1.08)
    if shape=='toothed': w=np.sin(np.pi*np.clip(t,0,1)**.62)**.95*(1+.07*np.abs((t*11)%1-.5)*2-.05)
    if shape=='heart': w=np.sin(np.pi*np.clip(t,0,1)**.55)**.9*(1+.05*np.abs((t*9)%1-.5)*2)
    return w
def stamp(rgb,alpha,x,y,angle,length,width,shape,tone,r):
    q=int(length*N*.75)+4; cx,cy=x*N,y*N; mx,my=cx+np.cos(angle)*length*N/2,cy+np.sin(angle)*length*N/2
    x0,x1,y0,y1=[int(np.clip(v,0,N)) for v in (mx-q,mx+q,my-q,my+q)]
    if x1<=x0 or y1<=y0: return
    Y,X=np.mgrid[y0:y1,x0:x1]; dx,dy=(X-cx)/N,(Y-cy)/N; c,s=np.cos(angle),np.sin(angle)
    bend=r.uniform(-.25,.25); t=(dx*c+dy*s)/length; v=(-dx*s+dy*c)/width*2-bend*np.sin(np.pi*np.clip(t,0,1)) ; w=outline(shape,t)
    inside=(t>0)&(t<1)&(np.abs(v)<w); stem=(t>-.22)&(t<=.03)&(np.abs(v)<.09)
    a=np.abs(v); tilt=r.uniform(-.26,.26)
    side=((t*8-a*1.7)%1); vein=np.exp(-((side-.5)/.09)**2)*.12*(a<w*.92)
    light=.80+tilt*np.sign(v)*.6+.10*np.sin(np.pi*t)-.10*(a/np.maximum(w,.02))**3+vein+.26*np.exp(-(a/.055)**2)+.10*np.cos((side)*2*np.pi)*.4
    if shape=='flower': # five petals
        u=np.hypot(dx-c*length/2,dy-s*length/2)/(length/2); th=np.arctan2(dy-s*length/2,dx-c*length/2)-angle
        pet=.55+.45*np.abs(np.cos(th*2.5))**.55; inside=u<pet; stem=stem&False
        light=.78+.30*u-.18*np.exp(-((np.cos(th*2.5))/.16)**2)*(u>.2); heart=u<.17
    sub=rgb[y0:y1,x0:x1]; al=alpha[y0:y1,x0:x1]
    # each leaf throws a little shadow on those below
    sh=nd.shift((inside).astype(np.float32),(N*.006,N*.004),order=0); sh=nd.uniform_filter(sh,int(N*.012)); sub*=(1-.42*sh)[...,None]
    m=inside|stem
    if shape=='flower': val=np.clip(light,0,1.25)[...,None]*tone; val=np.where(heart[...,None],np.array([.62,.20,.36]),val)
    else: val=np.where(stem[...,None]&~inside[...,None],tone*.62,np.clip(light,.2,1.3)[...,None]*tone)
    sub[m]=val[m]; al[m]=1
def stick(rgb,alpha,p,q,w0,w1,tone):
    n=int(np.hypot(q[0]-p[0],q[1]-p[1])*N/2)+2; Y,X=np.mgrid[0:N,0:N][0:2] if False else (None,None)
    for k in range(n):
        t=k/(n-1); x,y=(p[0]+(q[0]-p[0])*t)*N,(p[1]+(q[1]-p[1])*t)*N; w=(w0+(w1-w0)*t)*N; i=int(np.ceil(w))
        ys,xs=np.mgrid[int(y)-i:int(y)+i+1,int(x)-i:int(x)+i+1]; ok=((xs-x)**2+(ys-y)**2<=w*w)&(xs>=0)&(ys>=0)&(xs<N)&(ys<N)
        d=(xs-x)/max(w,1); rgb[ys[ok],xs[ok]]=(tone*(.75-.30*d[...,None]))[ok]; alpha[ys[ok],xs[ok]]=1
def make(name,length,width,count,shape):
    im=np.asarray(Image.open(io.BytesIO(pack.read(f'assets/minecraft/textures/block/{name}_leaves.png'))).convert('RGBA')).astype(float)
    solid=im[...,3]>128; mean=im[...,:3][solid].mean(0)/255; grey=np.ptp(mean)<.06; r=np.random.default_rng(zlib.crc32(name.encode()))
    tone=mean/mean.max()*(.80 if grey else max(mean.max()*1.12,.62)); wood=np.array([.50,.47,.42]) if grey else np.array([.33,.25,.18])
    if shape=='flower': tone=np.array([.98,.80,.88])
    rgb=np.zeros((N,N,3),np.float32); rgb[:]=tone*.7; alpha=np.zeros((N,N),np.float32); tips=[]
    # twigs from the middle outwards
    arms=7 if shape!='needles' else 9; turn=r.uniform(0,6.28)
    for i in range(arms):
        a=turn+i*2*np.pi/arms+r.uniform(-.25,.25); far=r.uniform(.33,.42); p=np.array([.5,.5]); 
        for k in range(5):
            q=p+far/5*np.array([np.cos(a),np.sin(a)]); tips+=[(p+(q-p)*u,a,k+u) for u in (0,.33,.66)]
            stick(rgb,alpha,p,q,.0075*(1-k/6),.0075*(1-(k+1)/6),wood)
            if k in (1,2,3):
                for sgn in (-1,1):
                    b=a+sgn*r.uniform(.6,1.0); e=q+far*.30*np.array([np.cos(b),np.sin(b)]); stick(rgb,alpha,q,e,.004,.002,wood); tips+=[(q+(e-q)*u,b,k+1+u) for u in (.3,.65,1.)]
            p=q; a+=r.uniform(-.2,.2)
    if shape=='needles':
        order=np.argsort([-t[2] for t in tips]); lines=[]
        for i in order:
            p,a,d=tips[i]
            for _ in range(26): lines.append((p+r.normal(0,.010,2),a+r.choice([-1,1])*r.uniform(.45,1.15),r.uniform(.045,.075),r.uniform(.62,1.05)))
        for p,a,l,b in lines: stick(rgb,alpha,p,p+l*np.array([np.cos(a),np.sin(a)]),.0032,.0014,tone*b*1.15)
    else:
        count=int(count*1.55); way=r.permutation(len(tips))
        for i in range(count):
            p,a,d=tips[way[i%len(tips)]]
            depth=i/count # those drawn first lie below
            b=a+r.choice([-1,1])*r.uniform(.25,1.25); k=r.uniform(.78,1.15); own=tone*(.52+.50*depth+r.uniform(-.07,.07))*(1+r.normal(0,.03,3)*(not grey))
            if shape=='flower' and r.random()<.12: stamp(rgb,alpha,p[0],p[1],b,.09,.035,'plain',np.array([.42,.52,.24])*(.7+.4*depth),r); continue
            stamp(rgb,alpha,p[0]+r.normal(0,.012),p[1]+r.normal(0,.012),b,length*k,width*k,shape,own,r)
            if name=='flowering_azalea' and r.random()<.16: stamp(rgb,alpha,p[0],p[1],b,.075,.07,'flower',np.array([.86,.46,.78]),r)
    # small, with the color of the leaves also just outside of them
    f=N//S; a=alpha.reshape(S,f,S,f).mean((1,3)); c=(rgb*alpha[...,None]).reshape(S,f,S,f,3).sum((1,3))/np.maximum(alpha.reshape(S,f,S,f).sum((1,3)),1e-3)[...,None]
    i=nd.distance_transform_edt(a<.3,return_distances=False,return_indices=True); c=c[tuple(i)]
    res=np.dstack([np.clip(c,0,1),(a>=.42)]); im=Image.fromarray((res*255).round().astype('uint8')); im.save(f'{out}/{name}_leaves_bush.png',optimize=True); return im,(a>=.42).mean()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as ex: res=list(ex.map(make,KINDS,*zip(*KINDS.values())))
    print({k:round(float(v[1]),2) for k,v in zip(KINDS,res)})
    if len(sys.argv)>3:
        o=Image.new('RGB',(7*266,2*266),(120,150,190))
        for k,(im,_) in enumerate(res): o.paste(im,(k%7*266,k//7*266),im)
        o.save(sys.argv[3])
