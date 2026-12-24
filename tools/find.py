import json,sys,io,os,time,re,urllib.request as u,urllib.parse as q
from PIL import Image,ImageDraw
D=sys.argv[1]; H={'User-Agent':'texture-list/1.0'}
def get(x):
    for k in range(3):
        try: return u.urlopen(u.Request(x,headers=H),timeout=25).read()
        except Exception as e: err=e; time.sleep(2)
    raise err
def api(**p):
    p.update(action='query',format='json',prop='imageinfo',iiprop='url|size|extmetadata',iiextmetadatafilter='LicenseShortName|Artist',iiurlwidth='330')
    return json.loads(get('https://commons.wikimedia.org/w/api.php?'+q.urlencode(p))).get('query',{}).get('pages',{}).values()
os.makedirs(D+'/photo',exist_ok=True); cat=[]
for s in sys.argv[2].split(';'):
    try: P=list(api(generator='search',gsrsearch=s+' filetype:bitmap',gsrnamespace=6,gsrlimit=50))
    except Exception as e: print(s,e); continue
    n=0
    for p in P:
        i=p['imageinfo'][0]; l=i['extmetadata'].get('LicenseShortName',{}).get('value','')
        if i['width']<1200 or n>=5 or not any(w in l.lower() for w in('cc0','public')): continue
        n+=1; cat.append((p['title'],i['url'],i['thumburl'],i['width'],i['height'],round(i['size']/1e6,1),l))
    time.sleep(.8)
o=Image.new('RGB',(6*300,((len(cat)+5)//6)*250)); d=ImageDraw.Draw(o)
for k,c in enumerate(cat):
    try: im=Image.open(io.BytesIO(get(c[2]))).convert('RGB'); im.thumbnail((296,225)); o.paste(im,(k%6*300,k//6*250))
    except Exception as e: pass
    d.text((k%6*300,k//6*250+230),f'{k} {c[0][5:36]} {c[3]} {c[5]}MB',fill='white'); time.sleep(.25)
o.save(D+'/found.png'); json.dump(cat,open(D+'/found.json','w')); print(len(cat))
