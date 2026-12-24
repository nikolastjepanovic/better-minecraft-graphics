import sys,json,io,zipfile,re; sys.path.insert(0,sys.argv[1]+'/anim')
import shapes,numpy as np
from PIL import Image,ImageDraw
S=sys.argv[1]; L=shapes.load(S+'/live/models.txt'); jar=zipfile.ZipFile(sys.argv[2]); M=json.load(open(S+'/anim/match.json'))
low=[(n,b[0][1] if b else None,b[0][2:] if b else 0) for n,b in M.items() if not b or b[0][3]<.9]
print(len(low)); print('; '.join(f'{n}>{l}{c}' for n,l,c in low)[:6000])
sel=[n for n in M if M[n] and not re.search(r'equipment|banner|pot|chest|sign|boat|shulker|bed/|armor|villager/(type|prof)|cat/|player/|_baby|baby_|eyes|_marking|collar|harness|conduit|bell|book|enchant|trident|projectile|arrow',n)]
C=110; W=11; im=Image.new('RGB',(W*C,((len(sel)+W-1)//W)*(C+12)),(60,60,60)); d=ImageDraw.Draw(im); T=[]
for i,n in enumerate(sel):
    t=Image.open(io.BytesIO(jar.read(shapes.E+n+'.png'))).convert('RGBA'); w,h=t.size; best=None
    for a,b,c,s in shapes.rects(L[M[n][0][1]],w,h):
        if s['own'][2]>-.5: continue
        ar=(b-a).prod(); 
        sc=ar*(4 if 'head' in c['part'] else 1)
        if best is None or sc>best[0]: best=(sc,a,b,c['part'])
    if not best: continue
    _,a,b,p=best; a=np.round(a).astype(int); b=np.round(b).astype(int); f=t.crop((*a,*b)); k=min(C//f.width,C//f.height); f=f.resize((f.width*k,f.height*k),0); x,y=i%W*C,i//W*(C+12); im.paste(f,(x,y+11),f)
    d.text((x+1,y),n.split('/')[-1][:18],fill=(255,255,0)); T.append((n,p,tuple(int(q) for q in (*a,*(b-a)))))
im.save(S+'/heads.png'); print(im.size); json.dump(T,open(S+'/anim/heads.json','w'))
