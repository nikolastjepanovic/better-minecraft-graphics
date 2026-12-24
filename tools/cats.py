import json,sys,time,os,urllib.request as u,urllib.parse as q
D=sys.argv[1]; H={'User-Agent':'texture-list/1.0'}
def get(x):
    for k in range(5):
        try:
            b=u.urlopen(u.Request(x,headers=H),timeout=40).read()
            if b[:9]!=b'{"error":': return b
            err=b[:90]
        except Exception as e: err=e
        time.sleep(15)
    raise RuntimeError(err)
def api(**k): return json.loads(get('https://commons.wikimedia.org/w/api.php?'+q.urlencode(dict(action='query',format='json',**k)))).get('query',{})
def files(c):
    return [p for p in api(generator='categorymembers',gcmtitle='Category:'+c,gcmtype='file',gcmlimit=200,prop='imageinfo',iiprop='url|size|mime|extmetadata',iiextmetadatafilter='LicenseShortName',iiurlwidth=330).get('pages',{}).values() if 'imageinfo' in p]
P=D+'/list2.json'; cat=json.load(open(P)) if os.path.exists(P) else {}
for a in sys.argv[2].split(';'):
    n,cs=a.split(':')
    if cat.get(n): continue
    c=[]; seen=set()
    try:
        todo=cs.split('|')
        for t in list(todo): todo+=[m['title'][9:] for m in api(list='categorymembers',cmtitle='Category:'+t,cmtype='subcat',cmlimit=40).get('categorymembers',[]) if not any(w in m['title'].lower() for w in('art','stamp','heraldry','skelet','taxiderm','map','video','logo','statue','sculpt','food','by country','dead','drawing'))][:9]; time.sleep(1)
        for t in todo:
            if len(c)>=6: break
            for p in files(t):
                i=p['imageinfo'][0]; l=(i.get('extmetadata') or {}).get('LicenseShortName',{}).get('value','')
                if p['title'] in seen or i['width']<1400 or i.get('mime')!='image/jpeg' or not any(w in l.lower() for w in('cc0','public')) or len(c)>=6: continue
                seen.add(p['title'])
                try: open(f'{D}/{n}{len(c)}.jpg','wb').write(get(i['thumburl'])); c.append((p['title'],i['url'],i['width'],i['height'],i['size'],l)); time.sleep(1.5)
                except Exception as e: print(n,e,flush=True)
            time.sleep(1)
    except Exception as e: print(n,e,flush=True)
    cat[n]=c; json.dump(cat,open(P,'w')); print(n,len(c),flush=True)
