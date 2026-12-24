import json,sys,time,os,urllib.request as u,urllib.parse as q
D=sys.argv[1]; H={'User-Agent':'texture-list/1.0'}
def get(x):
    for k in range(4):
        try: return u.urlopen(u.Request(x,headers=H),timeout=40).read()
        except Exception as e: err=e; time.sleep(20)
    raise err
L=[a.split(':') for a in sys.argv[2].split(';')]; cat=json.load(open(D+'/list.json')) if os.path.exists(D+'/list.json') else {}
for n,s in L:
    if n in cat: continue
    try: P=json.loads(get('https://commons.wikimedia.org/w/api.php?'+q.urlencode(dict(action='query',format='json',generator='search',gsrsearch=s+' filetype:bitmap',gsrnamespace=6,gsrlimit=50,prop='imageinfo',iiprop='url|size|extmetadata',iiextmetadatafilter='LicenseShortName',iiurlwidth=330)))).get('query',{}).get('pages',{}).values()
    except Exception as e: print(n,e,flush=True); continue
    P=sorted(P,key=lambda p:p.get('index',99)); c=[]
    for p in P:
        i=p['imageinfo'][0]; l=i['extmetadata'].get('LicenseShortName',{}).get('value','')
        if i['width']>=1400 and any(w in l.lower() for w in('cc0','public')) and len(c)<4:
            try: open(f'{D}/{n}{len(c)}.jpg','wb').write(get(i['thumburl'])); c.append((p['title'],i['url'],i['width'],i['height'],i['size'],l)); time.sleep(2)
            except Exception as e: print(n,e,flush=True)
    cat[n]=c; json.dump(cat,open(D+'/list.json','w')); print(n,len(c),flush=True); time.sleep(3)
