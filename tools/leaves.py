"""Leaves that stick out of the block on every open side, so that trees are round and not made of cubes.
usage: leaves.py <pack.zip with the leaf pictures> <game jar> <assets folder>"""
import io,json,os,sys,zipfile
import numpy as np
from PIL import Image
from scipy import ndimage as nd
pack,jar,out=zipfile.ZipFile(sys.argv[1]),zipfile.ZipFile(sys.argv[2]),sys.argv[3]
T=out+'/minecraft/textures/block/'; M=out+'/minecraft/models/block/'; os.makedirs(T,exist_ok=True); os.makedirs(M,exist_ok=True)
def plane(a,b,axis,angle,side,faces):
    return {'from':a,'to':b,'rotation':{'origin':[8,8,8],'axis':axis,'angle':angle},'shade':False,
            'faces':{f:{'uv':[0,0,16,16],'texture':'#bush','tintindex':0,'cullface':side} for f in faces}}
cube={'from':[0,0,0],'to':[16,16,16],'faces':{f:{'uv':[0,0,16,16],'texture':'#all','tintindex':0,'cullface':f} for f in ('down','up','north','south','west','east')}}
E=[cube]
for angle in (45,-45):
    E+=[plane([-4,5,8],[20,22,8],'y',angle,'up',('north','south')),plane([-4,-6,8],[20,11,8],'y',angle,'down',('north','south')),
        plane([-4,8,-6],[20,8,11],'z',angle,'north',('up','down')),plane([-4,8,5],[20,8,22],'z',angle,'south',('up','down')),
        plane([-6,8,-4],[11,8,20],'x',angle,'west',('up','down')),plane([5,8,-4],[22,8,20],'x',angle,'east',('up','down'))]
json.dump({'parent':'block/block','textures':{'particle':'#all'},'elements':E},open(M+'leaves.json','w'),separators=(',',':'))
names=[n.split('/')[-1][:-5] for n in jar.namelist() if n.startswith('assets/minecraft/blockstates/') and n.endswith('_leaves.json')]
for k,name in enumerate(sorted(names)):
    f='assets/minecraft/textures/block/%s.png'%name
    im=Image.open(io.BytesIO((pack if f in pack.namelist() else jar).read(f))).convert('RGBA'); s=256
    a=np.array(im.resize((s,s),Image.LANCZOS)).astype(float); r=np.random.default_rng(k+5)
    y,x=np.mgrid[0:s,0:s]/(s-1)*2-1
    n=sum(w*(lambda g:g/g.std())(nd.gaussian_filter(r.standard_normal((s,s)),q)) for q,w in ((22,.10),(8,.085),(3,.05)))
    luma=nd.gaussian_filter(a[...,:3].mean(2),1.5); luma=(luma-luma.mean())/(luma.std()+1e-6) # whole leaves stay, the gaps between them go first
    inside=np.sqrt(x*x+y*y)+n-.07*np.clip(luma,-2,2)<.80
    lab,c=nd.label(inside); 
    if c>1: inside=lab==1+np.argmax(nd.sum(inside,lab,range(1,c+1)))
    holes=(n*1.6+.05*luma<-.21)|(a[...,3]<128); alpha=np.where(inside&~holes,255,0)
    solid=a[...,3]>=128; i=nd.distance_transform_edt(~solid,return_distances=False,return_indices=True); rgb=a[...,:3][tuple(i)]
    # Deeper leaves are darker
    rgb*=(.80+.24*np.clip(np.sqrt(x*x+y*y),0,1))[...,None]
    Image.fromarray(np.dstack([np.clip(rgb,0,255),alpha]).astype('uint8')).save(T+name+'_bush.png',optimize=True)
    meta=f+'.mcmeta'
    src=pack if meta in pack.namelist() else jar if meta in jar.namelist() else None
    if src: open(T+name+'_bush.png.mcmeta','wb').write(src.read(meta))
    json.dump({'parent':'minecraft:block/leaves','textures':{'all':'minecraft:block/'+name,'bush':'minecraft:block/'+name+'_bush'}},open(M+name+'.json','w'))
    # Turned at random, so that no pattern shows
    os.makedirs(out+'/minecraft/blockstates',exist_ok=True)
    json.dump({'variants':{'':[{'model':'minecraft:block/'+name,**({'x':q} if q else {}),**({'y':w} if w else {})} for q in (0,180) for w in (0,90,180,270)]}},open(out+'/minecraft/blockstates/'+name+'.json','w'))
    print(name,round((alpha>0).mean(),2),src.read(meta) if src else None)
