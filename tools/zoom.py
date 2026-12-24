import sys
from PIL import Image,ImageDraw
D=sys.argv[1]; Image.MAX_IMAGE_PIXELS=None
o=Image.new('RGB',(2000,1400)); x=y=0; row=0
for a in sys.argv[3:]:
    n,b,w=a.split(':'); b=tuple(map(int,b.split(','))); w=int(w); c=Image.open(f'{D}/{n}.jpg').convert('RGB').crop(b); h=int((b[3]-b[1])*w/(b[2]-b[0])); c=c.resize((w,h),Image.LANCZOS); d=ImageDraw.Draw(c)
    st=max(10,int(round((b[2]-b[0])/8,-1)))
    for X in range(b[0]-b[0]%st+st,b[2],st): p=(X-b[0])*w/(b[2]-b[0]); d.line((p,0,p,h),fill=(255,0,0)); d.text((p+2,0),str(X),fill=(255,255,0))
    for Y in range(b[1]-b[1]%st+st,b[3],st): p=(Y-b[1])*w/(b[2]-b[0]); d.line((0,p,w,p),fill=(255,0,0)); d.text((0,p+1),str(Y),fill=(255,255,0))
    if x+w>2000: x=0; y+=row; row=0
    o.paste(c,(x,y)); d=ImageDraw.Draw(o); d.text((x+4,y+h-12),n,fill=(0,255,0)); x+=w+4; row=max(row,h+4)
o.save(sys.argv[2])
