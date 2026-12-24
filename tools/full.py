import json,sys,time,os,urllib.request as u
D,O=sys.argv[1:3]; L=json.load(open(D+'/list2.json'))
for n in sys.argv[3].split():
    f=f'{O}/{n}.jpg'
    if os.path.exists(f): continue
    a=n.rstrip('0123456789'); t=L[a][int(n[len(a):])]
    for k in range(4):
        try: open(f,'wb').write(u.urlopen(u.Request(t[1],headers={'User-Agent':'texture-list/1.0'}),timeout=90).read()); print(n,t[2],t[3],t[4],t[5],flush=True); break
        except Exception as e: print(n,e,flush=True); time.sleep(20)
    time.sleep(4)
