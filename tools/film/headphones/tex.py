# circuit board and battery pictures (drawn from scratch)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
r=random.Random(7); N=2048
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; f=lambda s:ImageFont.truetype(F,s)
im=Image.new('RGB',(N,N),(10,52,38)); d=ImageDraw.Draw(im); g=(20,82,58); au=(214,164,84); w=(225,232,226)
h=Image.new('L',(N,N),90); hd=ImageDraw.Draw(h); m=Image.new('L',(N,N),0); md=ImageDraw.Draw(m)
for k in range(150):
    x,y=r.randrange(N),r.randrange(N); a=r.choice([0,45,90,135,180,225,270,315]); pts=[(x,y)]; ww=r.choice([5,5,7,11])
    for s in range(r.randrange(2,6)):
        L=r.randrange(60,340); x+=L*math.cos(math.radians(a)); y+=L*math.sin(math.radians(a)); pts.append((x,y)); a+=r.choice([-45,45])
    n=r.choice([1,1,3,5])
    for q in range(n):
        o=q*(ww+9); P=[(X+o,Y+o*.35) for X,Y in pts]; d.line(P,fill=g,width=ww,joint='curve'); hd.line(P,fill=140,width=ww,joint='curve')
        for X,Y in (P[0],P[-1]):
            for D,c in ((d,au),(md,255)): D.ellipse((X-11,Y-11,X+11,Y+11),fill=c)
            d.ellipse((X-4,Y-4,X+4,Y+4),fill=(6,14,10)); hd.ellipse((X-11,Y-11,X+11,Y+11),fill=170)
for k in range(70):
    x,y=r.randrange(80,N-80),r.randrange(80,N-80); s=r.choice(['R','C','L','U','D','T'])+str(r.randrange(1,60)); d.text((x,y),s,font=f(26),fill=w)
    if r.random()<.6: d.rectangle((x-8,y+34,x+60,y+70),outline=w,width=4)
im.save('pcb.png'); h.filter(ImageFilter.GaussianBlur(1.2)).save('pcb_h.png'); m.save('pcb_m.png')
b=Image.new('RGB',(1300,1800),(196,199,203)); d=ImageDraw.Draw(b); ink=(38,42,48)
d.text((120,330),'Li-ion',font=f(170),fill=ink); d.text((120,540),'3.7 V   600 mAh',font=f(104),fill=ink); d.text((120,690),'2.22 Wh',font=f(104),fill=ink)
d.line((120,870,1180,870),fill=ink,width=8)
F2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',58)
for i,t in enumerate(('Rechargeable cell','Charge to 4.2 V','Do not bend or pierce','Do not heat')): d.text((120,920+i*88),t,font=F2,fill=ink)
d.text((1060,60),'+',font=f(150),fill=(190,40,30)); d.text((130,50),'\u2212',font=f(150),fill=ink)
b.save('bat.png')
