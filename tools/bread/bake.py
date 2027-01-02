import numpy as np, cv2, sys
sys.path.insert(0,'loaf'); from shape import *
from scipy.ndimage import gaussian_filter as G, map_coordinates
v=np.load('loaf/fit.npy'); P=(v[0],1.,v[1],v[2],v[3],v[4],v[5]); L,W,H,pw,qw,ph,qh=P
S2=4096/2000
def samp(im,p):
    return cv2.remap(im,(p[...,0]*S2).astype(np.float32),(p[...,1]*S2).astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255
lin=lambda c:np.where(c<.04045,c/12.92,((np.clip(c,0,2)+.055)/1.055)**2.4); srgb=lambda c:np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055)
# ---- crust
im=cv2.imread('src/whole.jpg'); ca=(v[6],v[7],v[8],v[9]*v[8],v[10],v[11])
Wd,Ht=2048,1024
tt=((np.arange(Wd)+.5)/Wd*2-1)*.985; aa=(np.arange(Ht)+.5)/Ht*2*np.pi
t,a=np.meshgrid(tt,aa); X=points(t,a,P)
def normals(X):
    du=np.gradient(X,axis=1); dv=np.gradient(X,axis=0); n=np.cross(dv,du); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    c=X-np.array([0,0,.35]); return n*np.sign((n*c).sum(-1,keepdims=True))
N=normals(X); C,R=cam(*ca[:3]); C=C+np.array([0,0,.35]); V=C-X; V/=np.linalg.norm(V,axis=-1,keepdims=True); nv=(N*V).sum(-1)
def look(tq,aq):
    Xq=points(tq,aq,P); p,_=project(Xq,*ca); c0=np.array([v[10],v[11]])
    return samp(im,c0+(p-c0)*.985)
vis=np.clip((nv-.10)/.14,0,1)
dirc=look(t,a); mir=look(t,(np.pi-a)%(2*np.pi)); nvm=nv[(np.arange(Ht)[::-1]+Ht//2)%Ht]
# index of pi-a
idx=(Ht//2-1-np.arange(Ht))%Ht; nvm=nv[idx]; visM=np.clip((nvm-.10)/.14,0,1)
w1=vis+1e-4; w2=visM*(1-vis)+1e-5
col=(dirc*w1[...,None]+mir*w2[...,None])/(w1+w2)[...,None]
# white background that slipped in, and the bottom
bad=((col.min(-1)>.72)&(col.max(-1)-col.min(-1)<.12)).astype(np.float32); bad=np.clip(G(bad,3)*3,0,1)
u0=int(.27*Wd); rA=int(1.07/2*Ht); rB=int((2-.07)/2*Ht)%Ht
cu=np.arange(Wd); cu=np.where(cu<u0,np.clip(2*u0-cu,0,Wd-1),cu)
ro=np.arange(Ht); mid=(rA+rB)//2; ro=np.where((ro>rA)&(ro<=mid),2*rA-ro,ro); ro=np.where((ro>mid)&(ro<rB),(2*rB-ro)%Ht,ro)
col=col[ro][:,cu]; aa2=np.arange(Ht); dk=np.clip(np.minimum(aa2-rA,rB-aa2)/60,0,1); col=col*(1-.28*dk)[:,None,None]
k0=np.clip(1-np.abs(aa2-mid)/26,0,1)[:,None,None]; col=col*(1-k0)+G(col,(14,1,0))*k0
# take the light of the photo out, in part
Lm=(lin(col)@np.array([.07,.72,.21])); B=np.stack([np.ones_like(Lm),N[...,0],N[...,1],N[...,2]],-1); wgt=(vis>.5)
k,_,_,_=np.linalg.lstsq(B[wgt][::50],np.log(Lm[wgt][::50]+1e-3),rcond=None); print('light',k.round(2))
col=srgb(lin(col)/np.exp(.6*(B[...,1:]@k[1:]))[...,None]*1.0)
lum=col@np.array([.07,.72,.21]); hp=G(lum,1.2)-G(lum,26); hp=hp/np.abs(hp).max(); np.save('loaf/crust_h.npy',hp.astype(np.float32))
cv2.imwrite('loaf/crust.png',(np.clip(col,0,1)*255).astype(np.uint8))
# ---- faces: canonical plane y -1..1, z 0..1 (times H)
FW,FH=1400,700
yy,zz=np.meshgrid((np.arange(FW)+.5)/FW*2.06-1.03,1.03-(np.arange(FH)+.5)/FH*1.06)
ph_=np.linspace(0,2*np.pi,2000,endpoint=False); sy,sz=section(ph_); c0=(0,.42)
ang=np.arctan2((sz-c0[1])*H,sy); o=np.argsort(ang); rr=np.hypot((sz-c0[1])*H,sy)
pa=np.arctan2((zz-c0[1])*H,yy); pr=np.hypot((zz-c0[1])*H,yy); rc=np.interp(pa,np.concatenate([ang[o]-2*np.pi,ang[o],ang[o]+2*np.pi]),np.tile(rr[o],3)); rho=pr/rc
def star(poly,cen=None,sm=2.):
    poly=np.asarray(poly,float); cen=np.array(cen if cen is not None else [(poly[:,0].min()+poly[:,0].max())/2,(poly[:,1].max()*.58+poly[:,1].min()*.42)])
    # dense polygon
    q=np.concatenate([poly,poly[:1]]); d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]); s=np.linspace(0,d[-1],4000)[:-1]
    px=np.interp(s,d,q[:,0]); py=np.interp(s,d,q[:,1])
    an=np.arctan2(-(py-cen[1]),px-cen[0]); r=np.hypot(px-cen[0],py-cen[1]); bins=np.full(720,np.nan); ib=((an+np.pi)/(2*np.pi)*720).astype(int)%720
    for i in range(720):
        k=r[ib==i]; 
        if len(k): bins[i]=k.max()
    g=np.isnan(bins); xs=np.arange(720); bins[g]=np.interp(xs[g],xs[~g],bins[~g],period=720)
    bins=G(bins,sm,mode='wrap'); return cen,bins
RN=G(np.random.default_rng(5).normal(size=(FH,FW)),5); RN/=RN.std()
def rim(c,col,lo=.955,amt=1.):
    k=np.clip((rho+RN*.006-lo)/.03,0,1)[...,None]*amt; f=np.array(col[::-1],np.float32)*(1+.16*RN[...,None]); return c*(1-k)+f*k
def face(name,imf,poly,inset=.985,flip=False,zoom=1.,grade=None,cen=None,sm=2.,edge=None):
    im=cv2.imread(imf) if isinstance(imf,str) else imf; cen,b=star(poly,cen,sm); A=pa if not flip else np.pi-pa
    A=np.arctan2(np.sin(A),np.cos(A)); r=np.interp(A,(np.arange(-1,721)+.5)/720*2*np.pi-np.pi,np.concatenate([b[-1:],b,b[:1]]))
    rh=np.where(rho<.8,rho/zoom,.8/zoom+(rho-.8)*(1-.8/zoom)/.2) if zoom!=1 else rho
    rh=np.minimum(rh,1.02)*inset
    p=np.stack([cen[0]+rh*r*np.cos(A),cen[1]-rh*r*np.sin(A)],-1); c=samp(im,p)
    if grade is not None: c=grade(c)
    if edge is not None: c=rim(c,*edge)
    cv2.imwrite(f'loaf/face-{name}.png',(np.clip(c,0,1)*255).astype(np.uint8)); return c
def outline(imf,test):
    im=cv2.resize(cv2.imread(imf),(2000,int(2000*cv2.imread(imf).shape[0]/4096)),interpolation=cv2.INTER_AREA); m=test(im.astype(np.int32)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((21,21),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); return max(c,key=cv2.contourArea)[:,0]
lvl=lambda g,s=1.,t=(1,1,1):(lambda c: (lambda l: (l+(c**g-l)*s)*np.array(t[::-1]))((c**g@np.array([.07,.72,.21]))[...,None]))
out=[]
out.append(face('dar','src/white.jpg',outline('src/white.jpg',lambda i:(i[...,0]<222)|(i.max(-1)-i.min(-1)>26)),grade=lvl(1.12,1.0,(1,.985,.95))))
out.append(face('smid','src/white.jpg',outline('src/white.jpg',lambda i:(i[...,0]<222)|(i.max(-1)-i.min(-1)>26)),flip=True,zoom=1.35,grade=lvl(1.05,1.15,(1.02,.90,.60))))
out.append(face('jouz','src/cran2.jpg',[(712,925),(880,965),(1060,1003),(1250,1000),(1500,985),(1700,962),(1790,905),(1845,830),(1872,720),(1838,600),(1760,500),(1660,425),(1540,368),(1400,352),(1260,372),(1120,392),(990,440),(890,520),(810,610),(752,720),(718,830)],grade=lvl(1.02,.86,(1,.975,.95)),edge=((.50,.22,.07),.975,.7)))
kb=cv2.imread('src/black.jpg'); q=np.stack([1000+yy*455,640-(zz-.5)*455*H],-1); c=samp(kb,q); c=rim(lvl(.84,1.02,(1.02,.98,.95))(c),(.17,.075,.04),.95); cv2.imwrite('loaf/face-khal.png',(c*255).clip(0,255).astype(np.uint8)); out.append(c)
sp=[((300+x*3.8889)/2.048,(900+(y-450)*3.8889)/2.048) for x,y in [(40,842),(25,790),(35,730),(70,670),(140,610),(240,550),(330,510),(410,488),(520,505),(620,535),(700,570),(740,610),(755,680),(765,750),(770,810),(768,850),(700,868),(500,872),(300,873),(110,870),(60,857)]]
out.append(face('khmir','src/sour.jpg',sp,sm=7.,grade=lvl(.84,1.05,(1.03,1,.96)),edge=((.50,.24,.08),.968,.75)))
# dinkel: straight out of the photo, the plane is known
Xf=points(np.full_like(yy,v[12]),np.zeros_like(yy),P); hh=H*prof(v[12],ph,qh); ww=prof(v[12],pw,qw); lift=H*.30*(1-prof(v[12],ph,qh))*.55
Xf[...,0]=v[12]*L; Xf[...,1]=yy*ww*.985; Xf[...,2]=lift+zz*hh*.985
p,_=project(Xf,v[6],v[13],v[8],v[9]*v[8],v[14],v[15]); cut=cv2.imread('src/cut.jpg'); c=samp(cut,p); S2_=S2; S2=1.; tmp=(c*255).clip(0,255).astype(np.uint8); qp=[(x*1.5556,y*1.5556) for x,y in [(5,330),(25,250),(75,185),(140,108),(230,36),(310,12),(380,2),(520,4),(620,26),(700,64),(800,138),(860,192),(893,238),(891,320),(850,378),(740,401),(400,403),(120,400),(50,373)]]
out.append(face('qamh',cv2.copyMakeBorder(tmp,40,0,0,0,cv2.BORDER_REPLICATE),[(x,y+40) for x,y in qp],sm=4.,edge=((.45,.20,.07),.972,.7)))
sh=np.vstack([np.hstack([cv2.resize(o.astype(np.float32),(560,280)) for o in out[i:i+2]]) for i in (0,2,4)]); cr=cv2.resize(np.clip(col,0,1).astype(np.float32),(1120,560))
cv2.imwrite('loaf/sheet.jpg',(np.vstack([cr,sh]).clip(0,1)*255).astype(np.uint8))
import json; json.dump({'P':[float(x) for x in P],'cut':float(v[12]),'cam':[float(x) for x in v[6:12]],'camcut':[float(x) for x in (v[6],v[13],v[8],v[9]*v[8],v[14],v[15])]},open('loaf/fit.json','w'))
