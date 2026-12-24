"""Motifs of banners and shields with soft, drawn edges instead of squares. usage: motifs.py <client jar> <out folder>"""
import io,os,sys,zipfile
import numpy as np
from PIL import Image
from scipy import ndimage as nd
J,out=zipfile.ZipFile(sys.argv[1]),sys.argv[2]; r=np.random.default_rng(4); n=0
for f in J.namelist():
    if not (f.startswith(('assets/minecraft/textures/entity/banner/','assets/minecraft/textures/entity/shield/')) and f.endswith('.png')) or '_base' in f or f.endswith(('/base.png','gradient.png','gradient_up.png')): continue
    a=np.asarray(Image.open(io.BytesIO(J.read(f))).convert('RGBA'),float)/255; k=1024//a.shape[1]; al=np.kron(a[...,3]>.5,np.ones((k,k))); s=nd.gaussian_filter(al,k*.62); m=np.clip((s-.5)*k*.22+.5,0,1)
    # a thread is as wide as in the cloth below
    y,x=np.mgrid[0:al.shape[0],0:al.shape[1]]; w=.90+.05*np.sin(x*1.55)*np.sin(y*1.55)+.05*nd.gaussian_filter(r.standard_normal(al.shape),9)*9; edge=nd.gaussian_filter(m,3); w*=.80+.20*np.clip((edge-.35)/.5,0,1)
    im=Image.fromarray((np.dstack([w.clip(0,1)]*3+[m])*255).astype('uint8')); p='\\\\?\\'+os.path.abspath(out+'/'+f).replace('/','\\'); os.makedirs(os.path.dirname(p),exist_ok=True); im.save(p); n+=1
print(n,'motifs')
