import json,sys,io,os,zipfile,urllib.request as u,time
from PIL import Image,ImageDraw
D=sys.argv[1]; R=json.load(open(D+'/wiki.json')); im=[]
want=('Meadow-animals-sheep','Flock of sheep','fur skin','Nokota','Halbury','guinea pig')
seen=set()
for o in R.values():
    for t,url,w,h in o:
        if any(k in t for k in want) and t not in seen:
            seen.add(t)
            try: im.append((t[5:35]+f' {w}x{h}',Image.open(io.BytesIO(u.urlopen(u.Request(url,headers={'User-Agent':'texture-list/1.0'}),timeout=20).read())).convert('RGB')))
            except Exception as e: print(t,e)
            time.sleep(.6)
for k in sorted(os.listdir(D+'/ph')): im.append((k,Image.open([f'{D}/ph/{k}/{f}' for f in os.listdir(f'{D}/ph/{k}') if f.startswith('Color')][0]).convert('RGB')))
for k in('Asphalt025C','Lava003','Fabric084'):
    z=zipfile.ZipFile(f'{D}/{k}.zip'); im.append((k,Image.open(io.BytesIO(z.read([n for n in z.namelist() if n.endswith('_Color.jpg')][0]))).convert('RGB')))
o=Image.new('RGB',(5*330,3*350)); d=ImageDraw.Draw(o)
for i,(k,p) in enumerate(im): p.thumbnail((326,326)); o.paste(p,(i%5*330,i//5*350)); d.text((i%5*330,i//5*350+330),k,fill='white')
o.save(D+'/new.png')
