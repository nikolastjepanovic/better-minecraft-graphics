import json,sys,time,os,urllib.request as u,urllib.parse as q
D=sys.argv[1]; H={'User-Agent':'texture-list/1.0'}; os.makedirs(D+'/photo',exist_ok=True)
def get(x):
    for k in range(4):
        try: return u.urlopen(u.Request(x,headers=H),timeout=40).read()
        except Exception as e: err=e; time.sleep(25)
    raise err
def one(url,n,lic):
    b=get(url); open(f'{D}/photo/{n}.jpg','wb').write(b); print(n,len(b)//1000,'kB',lic,flush=True); time.sleep(6)
time.sleep(30)
f=json.load(open(D+'/f1/found.json')); g=json.load(open(D+'/f2/found.json'))
one(f[0][1],'pig',f[0][6]); one(f[1][1],'pig2',f[1][6]); one(g[1][1],'rabbit',g[1][6]); one(g[4][1],'whitefur',g[4][6])
T={'File:Flock of sheep.jpg':'sheep','File:Meadow-animals-sheep-wool (23958982779).jpg':'sheep2',"File:Cowhide fur skin in a furrier's shop, 2011.jpg":'cowhide','File:Lactation Sow.JPG':'sow','File:Nokota Horse Stud Band.jpg':'horses'}
d=json.loads(get('https://commons.wikimedia.org/w/api.php?'+q.urlencode(dict(action='query',format='json',titles='|'.join(T),prop='imageinfo',iiprop='url|extmetadata',iiextmetadatafilter='LicenseShortName'))))
for p in d['query']['pages'].values():
    if 'imageinfo' in p: i=p['imageinfo'][0]; one(i['url'],T[p['title']],i['extmetadata'].get('LicenseShortName',{}).get('value'))
def find(s,n,skip):
    P=json.loads(get('https://commons.wikimedia.org/w/api.php?'+q.urlencode(dict(action='query',format='json',generator='search',gsrsearch=s,gsrnamespace=6,gsrlimit=50,prop='imageinfo',iiprop='url|size|extmetadata',iiextmetadatafilter='LicenseShortName',iiurlwidth=330)))).get('query',{}).get('pages',{}).values(); k=0
    for p in P:
        i=p['imageinfo'][0]; l=i['extmetadata'].get('LicenseShortName',{}).get('value','')
        if i['width']>=1500 and any(w in l.lower() for w in('cc0','public')) and k<5:
            open(f"{D}/photo/_{n}{k}.jpg",'wb').write(get(i['thumburl'])); print(n,k,p['title'],i['url'],l,flush=True); k+=1; time.sleep(3)
    time.sleep(5)
for s,n in(('Holstein cow portrait filetype:bitmap','cow'),('cattle USDA dairy face filetype:bitmap','dairy'),('gray wolf USFWS filetype:bitmap','wolf'),('hen feathers filetype:bitmap','hen'),('chicken USDA poultry filetype:bitmap','poultry'),('brown horse filetype:bitmap','horse')):
    try: find(s,n,0)
    except Exception as e: print(s,e,flush=True)
