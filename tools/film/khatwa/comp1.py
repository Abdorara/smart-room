# joins the picture of the site, the 3D film, the words and the touch point
import sys,json,os,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont; from multiprocessing import Pool
sys.argv+=['']; 
from importlib import util
src=open('cap1.py').read(); ns={'__name__':'x'}; exec('import json,numpy as np\n'+src[src.index('def hom'):src.index('def inv')],ns); hom=ns['hom']
BT=.75;FPS=30;NF=360; J=json.load(open('reel1.json')); TAP=json.load(open('taps.json')); sr=open('shoe/reel1.py').read(); q={}; exec('\n'.join(l for l in sr.split('\n') if l.startswith('WORLD=')),q); WORLD=q['WORLD']
W,H=1080,1920; ON=dict(chalk='ffffff',electric='0c1030',tomato='3a0710',bubble='ffffff',volt='ffffff',mint='ffffff',sky='ffffff',grape='1d0745',gum='3a2106',ink='171a33'); rgb=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
def F(s,wg,wd=100): f=ImageFont.truetype('fonts/archivo.ttf',s); f.set_variation_by_axes([wg,wd]); return f
BS=lambda s:ImageFont.truetype('fonts/bs900.ttf',s)
def words():
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); d.text((58,246),'Website 4 of 100',font=F(36,700),fill=255,anchor='ls'); f=BS(110); d.text((55,344),'BUILD THE SNEAKER',font=f,fill=255,anchor='ls'); d.text((55,438),'BEFORE YOU BUY IT.',font=f,fill=255,anchor='ls')
    d.text((58,1382),'Comment',font=F(36,700),fill=255,anchor='ls'); d.text((55,1500),'KICKS',font=BS(142),fill=255,anchor='ls'); d.text((58,1541),'and try it yourself',font=F(36,700),fill=255,anchor='ls'); return np.asarray(im,float)/255
WM=words()
def world(f):
    b=f/FPS/BT; o,n,t='chalk','chalk',9
    for bb,w,c in WORLD:
        if b>=bb: o,n,t=n,c,(b-bb)*BT
    return o,n,t
def flood(f): # inside the circle of the new colour the words change too
    b=f/FPS/BT; last=None
    for bb,w,c in WORLD:
        if b>=bb: last=(bb,(b-bb)*BT)
    if not last or last[1]>=.82: return None
    e=1-(1-last[1]/.82)**2.6; return J['parts'][str(last[0])],e*2150
yy,xx=np.mgrid[0:H,0:W]
def comp(f,d3,dp,out=None):
    a=cv2.imread(f'{d3}/f{f:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); al=np.clip(a[...,3:]/255,0,1); a=a[...,:3]
    pg=cv2.imread(f'{dp}/p{f:04d}.jpg'); M=hom(J['corners'][f])@np.diag([.5,.5,1.]); s=cv2.warpPerspective(pg,M,(W,H),flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    # the edge of the screen is drawn exactly, only the parts in front of it come from the render
    Mi=np.linalg.inv(hom(J['corners'][f])); den=Mi[2,0]*xx+Mi[2,1]*yy+Mi[2,2]; u=(Mi[0,0]*xx+Mi[0,1]*yy+Mi[0,2])/den-195; v=(Mi[1,0]*xx+Mi[1,1]*yy+Mi[1,2])/den-432
    rr=51.5; dx=np.abs(u)-195+rr; dy=np.abs(v)-432+rr; sd=np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-rr; cov=np.clip(.5-sd*1.42,0,1); band=np.abs(sd)<4.5
    near_=(((sd<-6)&(sd>-16)&(al[...,0]>.4))|((sd>2.5)&(sd<9)&(a.max(-1)>72))).astype(np.uint8); near_=cv2.dilate(near_,np.ones((23,23),np.uint8))>0; fix=band&~near_
    a=np.where(fix[...,None],np.array([9.,6.,5.]),a); al=np.where(fix,1-cov,al[...,0])[...,None]
    # island of the camera
    c=hom(J['corners'][f])@np.array([195,22,1.]); 
    quad=np.array([(hom(J['corners'][f])@np.array([x,y,1.])) for x,y in ((-3,-3),(393,-3),(393,867),(-3,867))]); quad=(quad[:,:2]/quad[:,2:]).astype(np.float32); inside=np.zeros((H,W),np.float32); cv2.fillConvexPoly(inside,np.round(quad).astype(int),1.)
    near=cv2.GaussianBlur(al[...,0]*inside,(0,0),26); near=np.roll(np.roll(near,16,1),26,0)*inside; s=s*(1-.42*near[...,None]) # the parts throw a soft shadow on the glass
    g=np.clip(((xx-c[0]/c[2])*.8+(yy-c[1]/c[2])*.45)/900,0,1); s=s*(1-.0)+255*.035*(1-g[...,None]); im=a*al+s*(1-al)
    # words
    o,n,t=world(f); fl=flood(f); co,cn=rgb(ON[o])[::-1],rgb(ON[n])[::-1]
    if fl: r=np.hypot(xx-fl[0][0],yy-fl[0][1]); k=np.clip(fl[1]-r+.5,0,1)[...,None]
    else: k=1.
    col=co*(1-k)+cn*k if fl else cn; m=WM[...,None]; keep=np.ones_like(m); im=im*(1-m)+col*m
    # touch point
    for ft,kind,x,y in TAP:
        u=(f-ft)/FPS
        for u in (u,):
            if -.42<u<.42:
                if kind=='ui': v=hom(J['corners'][f])@np.array([x,y,1.]); X,Y=v[:2]/v[2]
                else: X,Y=x,y
                op=min(1,(u+.42)/.2)*min(1,(.42-u)/.22); pr=np.exp(-((u)/.07)**2); R=37-9*pr; r=np.hypot(xx-X,yy-Y); disc=np.clip(R-r+.5,0,1)*(.50+.28*pr); rg=np.clip(3.2-abs(r-R)+.5,0,1)*.95; sh=np.exp(-np.clip(r-R,0,None)/9.)*.20*(r>=R-1); im=im*(1-(sh*op)[...,None]); im=im*(1-(disc*op)[...,None])+255*(disc*op)[...,None]; im=im*(1-(rg*op)[...,None])+255*(rg*op)[...,None]
                if u>0: R2=37+190*u; rr=np.clip(2.5-abs(r-R2)+.5,0,1)*(1-u/.42)*.7; im=im*(1-rr[...,None])+255*rr[...,None]
    im=np.clip(im,0,255).astype(np.uint8); cv2.imwrite(out or f'fin1/c{f:04d}.png',im); return f
if __name__=='__main__':
    m=sys.argv[1]
    if m=='sheet':
        fr=[round(float(b)*BT*FPS)%NF for b in sys.argv[2].split(',')]; ims=[]
        for f in fr: comp(f,sys.argv[3],sys.argv[4],'/tmp/_c.png'); ims.append(Image.open('/tmp/_c.png').convert('RGB'))
        k=int(sys.argv[6]); im=Image.new('RGB',(k*len(ims),k*16//9)); [im.paste(a.resize((k,k*16//9),Image.LANCZOS),(k*i,0)) for i,a in enumerate(ims)]; im.save(sys.argv[5],quality=90)
    else:
        os.makedirs('fin1',exist_ok=True)
        with Pool(2) as p: 
            for i in p.starmap(comp,[(f,sys.argv[2],sys.argv[3]) for f in range(NF)],8): pass
