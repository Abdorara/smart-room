# Khatwa 01: a low court sneaker of our own design in eleven parts. Every part is a closed solid with a back side.
import sys,pickle,time,numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from PIL import Image,ImageDraw
from last import *; import cut; from cut import *
ST=float(sys.argv[1]) if len(sys.argv)>1 else 1.; OUT=sys.argv[2] if len(sys.argv)>2 else 'shoe/parts.pkl'
FINE=ST<1.6; cut.WEB=not FINE
P={}
def put(part,mat,V,T,uv=None): P.setdefault(part,[]).append(dict(mat=mat,V=np.asarray(V,np.float32),T=np.asarray(T,np.int32),uv=None if uv is None else np.asarray(uv,np.float32)))
M=mesh(ST); V0,T0=M; c=np.cross(V0[T0[:,1]]-V0[T0[:,0]],V0[T0[:,2]]-V0[T0[:,0]]); 
if (c*nrm(V0[T0].mean(1))).sum()<0: T0=T0[:,::-1]; M=(V0,T0)
smin=lambda k,*a:-k*np.log(sum(np.exp(-np.clip(q,-60,60)/k) for q in a)); smax=lambda k,*a:-smin(k,*[-q for q in a]); ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def poly(pts,blur=2.6,q=4): # shape drawn in the side view, corners rounded by a blur
    im=Image.new('L',(360*q,200*q)); ImageDraw.Draw(im).polygon([((x+40)*q,z*q) for x,z in pts],fill=255); a=gaussian_filter(np.asarray(im,float)/255,blur*q)-.5
    return lambda x,z: map_coordinates(a,[np.clip(z*q-.5,0,200*q-1),np.clip((x+40)*q-.5,0,360*q-1)],order=1)*blur*2.5
zt=spl([(-10,101),(4,101),(14,98.5),(26,92.5),(42,86),(58,83),(74,84),(90,90),(103,99),(112,108),(119,117.5),(130,134)],3.)   # topline
wi=spl([(100,17),(118,16),(150,13.5),(180,11.5),(206,10),(230,10)],4.); wo=spl([(100,37),(120,36),(150,34.5),(180,32.5),(205,29.5),(230,27)],4.)
X=lambda p:p[...,0]; Z=lambda p:p[...,2]
def cap(p,front,w): # inside of a long tongue shape over the instep, >0 inside
    g=girth(p); W=w(X(p)); x=X(p)-(front-W); return W-np.where(x>0,np.hypot(np.maximum(x,0),g),g)
fin=lambda p:cap(p,207,wi); fout=lambda p:cap(p,223,wo); base=lambda p:Z(p)-19.
def xtoe(p): w=girth(p); return 257-.0030*w*w-58*ss(w,30,70)**1.45
ftoe=lambda p:np.minimum(X(p)-xtoe(p),base(p))
open_=lambda p:zt(X(p))-Z(p)
SIDE=poly([(181,130),(180,88),(185,66),(196,42),(204,18),(204,0),(66,0),(67,14),(74,33),(83,55),(107,56),(114.5,76.5),(136,78.5),(144,101),(147,130)],3.1)
HEEL=poly([(-40,0),(69,0),(66,24),(59,42),(47,56),(31,65.5),(14,69.5),(-40,70.3)],3.)
TAB=poly([(-40,73.5),(9,73.5),(17,78),(21,88),(20.5,98.6),(-40,100.4)],2.4)
print('mesh',len(V0)); t0=time.time()
def seat(part,pn,mat='main',seams=(),where=None):
    put(part,mat,pn['V'],pn['T']); put(part,'back',pn['Vb'],pn['Tb'])
    for g in seams:
        s=stitches(pn,g,where=where,sides=6 if FINE else 5,rings=5 if FINE else 4)
        if s: put(part,'stitch',*s)
zs=spl([(-6,34),(20,33.4),(60,31),(110,29),(150,28.4),(200,29.2),(240,31.4),(270,34),(296,36)],8.) # upper edge of the sole
vis=lambda q:q[:,2]>zs(q[:,0])-1
# --- upper
from scipy.ndimage import zoom
_rg=np.random.default_rng(4); _ns=[gaussian_filter(_rg.normal(size=(64,32,32)),1.3,mode='wrap') for _ in range(3)]; _ns=[a/a.std() for a in _ns]
def soft(k,sc,amp): return lambda p,d: amp*np.clip(d/6,0,1)*map_coordinates(_ns[k],[(p[:,i]+80)/sc for i in range(3)],order=3,mode='grid-wrap')
f=lambda p:np.minimum.reduce([X(p)-126,base(p),-(fin(p)+5.5)]); vamp=panel(M,f,1.4,0,puff=.5,puffw=30,bump=soft(0,9.,.10)); 
seat('vamp',vamp)
f=lambda p:np.minimum.reduce([152-X(p),base(p),open_(p)-15,-(fin(p)+5.5)]); quarter=panel(M,f,1.4,0,puff=.6,puffw=14,bump=soft(1,8.,.13)); seat('quarter',quarter)
def low(pn,k): # the edge reaches down to the layer below
    e=pn['d']<1e-9; pn['V'][e]-=pn['n'][e]*k
toe=panel(M,ftoe,1.6,lambda p:1.4+1.5*(1-ss(X(p),194,214)),puff=.35,puffw=12,groove=(2.4,4.9),bump=soft(2,10.,.07)); seat('toe',toe,seams=(2.4,4.9),where=vis)
for sg,nm in ((1,'sideL'),(-1,'sideR')):
    side=panel(M,lambda p:np.minimum.reduce([SIDE(X(p),Z(p)),base(p),-(fout(p)-9),sg*(p[...,1]-cb(X(p)))-2]),1.45,1.35,puff=.5,puffw=10,groove=(2.5,),bump=soft(1,9.,.10)); seat(nm,side,seams=(2.5,),where=lambda q:vis(q)&(fout(q)<1)&(ftoe(q)<-.5))
heel=panel(M,lambda p:np.minimum(HEEL(X(p),Z(p)),base(p)),1.6,1.35,puff=.8,puffw=12,groove=(2.4,4.8),bump=soft(0,9.,.08)); seat('heel',heel,seams=(2.4,4.8),where=vis)
tab=panel(M,lambda p:TAB(X(p),Z(p)),1.8,1.9,puff=2.2,puffw=7,groove=(2.4,)); low(tab,1.6); seat('heel',tab,seams=(2.4,))
eye=panel(M,lambda p:np.minimum(smin(1.6,fout(p),-fin(p)),smin(3.2,fout(p)+.6,open_(p)+1.6)),1.7,2.3,puff=.35,puffw=8,groove=(2.3,)); low(eye,1.6)
low(toe,.0)
# eyelets
def onlast(x,w): # point of the surface at x with girth w (signed)
    x=np.asarray(x,float); w=np.asarray(w,float); lo=np.zeros_like(x); hi=np.full_like(x,60.); sg=np.where(w<0,-1.,1.)
    def pt(a): # turn around a centre under the ridge
        th=a/60*np.pi*.62; cz=np.minimum(h(x)-26,60)+0*x; cy=cr(x); d=np.stack([0*x,sg*np.sin(th),np.cos(th)],-1); q=np.stack([x,cy,cz],-1); l=np.zeros_like(x); r=np.full_like(x,95.)
        for _ in range(30):
            m=(l+r)/2; i=F(q+d*m[...,None])>0; l=np.where(i,m,l); r=np.where(i,r,m)
        return q+d*l[...,None]
    for _ in range(26):
        m=(lo+hi)/2; g=girth(pt(m)); i=g<np.abs(w); lo=np.where(i,m,lo); hi=np.where(i,hi,m)
    return pt(lo)
RX=np.array([203.,190.5,178,165.5,153,140.5,128]); RW=wi(RX)+7.2
def disc(part,mat,c,n,r,rings,seg=24):
    a=np.cross(n,[1,0,0.2]); a/=np.linalg.norm(a); b_=np.cross(n,a); th=np.linspace(0,2*np.pi,seg,endpoint=False); V=[];T=[]
    for i,(rr,hh) in enumerate(rings): V.append(c+(a[None]*np.cos(th)[:,None]+b_[None]*np.sin(th)[:,None])*rr*r+n*hh)
    V=np.concatenate(V+[c[None]+n*rings[-1][1]]); i=np.arange(seg)
    for k in range(len(rings)-1): T+= [np.stack([k*seg+i,k*seg+(i+1)%seg,(k+1)*seg+(i+1)%seg],1),np.stack([k*seg+i,(k+1)*seg+(i+1)%seg,(k+1)*seg+i],1)]
    k=len(rings)-1; T.append(np.stack([k*seg+i,k*seg+(i+1)%seg,np.full(seg,len(V)-1)],1)); return V,np.concatenate(T)
eyeH=2.3+1.7+.30
seat('eyestay',eye,seams=(2.3,))
E3={}
for sd in (1,-1):
    for i in range(7):
        q=onlast(RX[i],sd*RW[i]); n=nrm(q); E3[sd,i]=(q,n); v,t=disc('eyestay','main',q+n*(eyeH-.12),n,1.,[(3.7,-.3),(3.5,.16),(3.15,.34),(2.8,.2),(2.6,-.1)]); put('eyestay','main',v,t); v,t=disc('eyestay','dark',q+n*(eyeH-.12),n,1.,[(2.8,.16),(2.4,.14)]); put('eyestay','dark',v,t)
# holes in the vamp
for i,x in enumerate(np.arange(217.5,256,6.)):
    ws=np.arange(-4,5)*6.4+(3.2 if i%2 else 0)
    for w in ws:
        if abs(w)>23.5-i*1.2: continue
        q=onlast(x,w if abs(w)>.01 else .01); 
        if ftoe(q)>-8 or fout(q)>-5: continue
        n=nrm(q); v,t=disc('vamp','main',q+n*1.86,n,1.,[(1.45,-.2),(1.3,.05),(1.08,.09),(.9,-.02)],14); put('vamp','main',v,t); v,t=disc('vamp','dark',q+n*1.88,n,1.,[(.95,.03),(.7,.0)],12); put('vamp','dark',v,t)
print('upper',round(time.time()-t0,1))
# --- collar and lining: a padded roll along the topline
s=open_(V0); V,T,s,_=split(V0,T0,s,0.); ch=max(levelline(V,T,s,0.),key=lambda c:len(c[0]))[0]; C=V[ch]; C=resample(C,1.,True); C=np.stack([gaussian_filter(C[:,i],2.,mode='wrap') for i in range(3)],1); C=proj(C)
k=int(np.argmax(C[:,0])); C=np.roll(C,-k,0); kp=(girth(C)>20)|(C[:,0]<108); C=C[kp]; 
if C[0,1]<0: C=C[::-1]
C=resample(C,1.6 if FINE else 3.); N=nrm(C); G=np.gradient(C,axis=0); G/=np.linalg.norm(G,axis=1,keepdims=True); B=np.cross(N,G); B/=np.linalg.norm(B,axis=1,keepdims=True); B*=np.where(B[:,2:]>0,-1,1)
pf=CubicSpline(np.arange(18),[(26,-1.2),(20.6,-.3),(18.4,2.2),(14,3.6),(9,4.9),(5,5.3),(1.5,4.4),(-1.2,2.0),(-2.4,-1.2),(-1.6,-4.6),(1,-7.1),(5,-8.4),(10,-8.6),(16,-8.0),(24,-7.0),(32,-6.2),(40,-5.4),(52,-4.6)])
u=np.linspace(0,17,52 if FINE else 26); pr=pf(u); hk=(.42+.58*ss(C[:,0],10,40)); rows=[]
for (s_,o_),uu in zip(pr,u):
    deep=np.clip((C[:,2]-37)/52,.5,1.6); sc=np.where(s_>16,16+(s_-16)*(deep if uu>12 else 1),s_); q=C+B*np.reshape(sc,(-1,1)); q=proj(q); nn=nrm(q); oo=o_*hk if (o_>0) else o_; ov=np.clip(-s_,0,9); rows.append(q+nn*np.reshape(oo,(-1,1)))
R=np.stack(rows); r_,c_=R.shape[:2]; i,j=np.meshgrid(np.arange(r_-1),np.arange(c_-1),indexing='ij'); a=i*c_+j; Q=np.stack([a,a+1,a+c_+1,a+c_],-1).reshape(-1,4); T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); Rv=R.reshape(-1,3)
fn=np.cross(Rv[T[:,1]]-Rv[T[:,0]],Rv[T[:,2]]-Rv[T[:,0]]); mid=Rv[T].mean(1); outw=(fn*nrm(mid)).sum(1)[:len(T)//8].sum(); T=T if outw>0 else T[:,::-1]
put('collar','lining',Rv,T,np.stack(np.broadcast_arrays(np.arange(c_)[None]*1.6,u[:,None]*4),-1).reshape(-1,2))
# --- tongue
L1=np.linspace(214,122,60 if FINE else 30); sl=(h(np.array(121.))-h(np.array(123.)))/-2; d0=np.array([-1,-sl*1.0]); d0=np.array([-(1),-(h(np.array(123.))-h(np.array(121.)))/2*-1]) 
g2=np.array([-1.,(h(np.array(121.))-h(np.array(123.)))/2]); g2/=np.linalg.norm(g2); path=[np.stack([L1,h(L1)-1.4],1)]; q=path[0][-1]; ang=np.arctan2(g2[1],g2[0]); ex=[]
for k in range(1,(31 if FINE else 16)): ang-=np.radians(.75*(30/(30 if FINE else 15))); q=q+(37/(30 if FINE else 15))*np.array([np.cos(ang),np.sin(ang)]); ex.append(q)
path=np.concatenate(path+[np.array(ex)]); tg=np.gradient(path,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); al=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]); LT=al[-1]
nn=np.stack([-tg[:,1],tg[:,0]],1); nn*=np.where(nn[:,1:]<0,-1,1)
kv=np.interp(path[:,0],[70,90,112,122,150,190,214],[.0115,.0125,.018,.0225,.022,.0105,.008]); kv=gaussian_filter(kv,2); yc=np.interp(path[:,0],[60,122],[0,0])+cr(np.clip(path[:,0],100,290))
hw=np.interp(al,[0,40,LT*.7,LT],[21,26,31,32.5]); e=np.clip((LT-al)/16,0,1); hw=hw-11*(1-np.sqrt(np.clip(1-(1-e)**2,0,1))); th=np.interp(al,[0,LT*.55,LT*.72,LT*.92,LT],[2.6,3.4,7.,8.6,7.8]); ve=np.clip((LT-al)/5.,0,1); th=th*np.sqrt(np.clip(1-(1-ve)**2,.0004,1))
nu=41 if FINE else 21; un=np.sin(np.linspace(-1,1,nu)*np.pi/2)
def tsurf(i,uq,off): w=uq*hw[i]; dr=kv[i]*w*w/(1+.35*kv[i]*np.abs(w)); y=yc[i]+w*(1-.10*(uq*uq)); return np.stack([path[i,0]-nn[i,0]*dr+nn[i,0]*off,y,path[i,1]-nn[i,1]*dr+nn[i,1]*off],-1)
rim=lambda q:np.sqrt(np.clip(1-np.abs(q)**5,0,1)); quilt=lambda i,q:-.55*np.exp(-((np.abs(q)*hw[i]-(hw[i]-5))/.8)**2)*(al[i]<LT-6)
ring=[]
for i in range(len(path)): 
    top=tsurf(i,un,0*un+quilt(i,un)-th[i]*.35*(1-rim(un))); bot=tsurf(i,un[::-1],-th[i]*(.35+.65*rim(un[::-1]))); ring.append(np.concatenate([top,bot[1:-1]]))
R=np.stack(ring); r_,c_=R.shape[:2]; i,j=np.meshgrid(np.arange(r_-1),np.arange(c_),indexing='ij'); a=i*c_+j; b2=i*c_+(j+1)%c_; Q=np.stack([a,b2,b2+c_,a+c_],-1).reshape(-1,4); T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); Rv=np.concatenate([R.reshape(-1,3),R[-1].mean(0)[None],R[0].mean(0)[None]]); j=np.arange(c_); T=np.concatenate([T]+([np.stack([(r_-1)*c_+j,(r_-1)*c_+(j+1)%c_,np.full(c_,r_*c_)],1)] if FINE else [])+[np.stack([(j+1)%c_,j,np.full(c_,r_*c_+1)],1)])
fn=np.cross(Rv[T[:,1]]-Rv[T[:,0]],Rv[T[:,2]]-Rv[T[:,0]]); vol=(Rv[T[:,0]]*fn).sum(); T=T if vol>0 else T[:,::-1]; put('tongue','mesh',Rv,T)
# label on the tongue
i0=int(np.searchsorted(al,LT-32)); i1=int(np.searchsorted(al,LT-11)); ii=np.linspace(i0,i1,14); uu=np.linspace(-15,15,16); VV=[];UV=[]
for a_,k in enumerate(ii):
    k0=int(k); fr=k-k0
    for w in uu:
        A=tsurf(k0,np.array([w/hw[k0]]),np.array([.0]))[0]; Bb=tsurf(min(k0+1,len(path)-1),np.array([w/hw[min(k0+1,len(path)-1)]]),np.array([.0]))[0]; q=A*(1-fr)+Bb*fr; nq=np.array([nn[k0,0],0,nn[k0,1]]); ed=min(a_,13-a_,(w+15)/2,(15-w)/2); VV.append(q+nq*(.9 if ed>.01 else -.3)); UV.append(((w+15)/30,a_/13))
i,j=np.meshgrid(np.arange(13),np.arange(15),indexing='ij'); a=i*16+j; Q=np.stack([a,a+1,a+17,a+16],-1).reshape(-1,4); T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); VV=np.array(VV); fn=np.cross(VV[T[:,1]]-VV[T[:,0]],VV[T[:,2]]-VV[T[:,0]]); T=T if fn[:,2].sum()>0 else T[:,::-1]; put('tongue','label',VV,T,UV)
# --- laces
hs=CubicSpline  # height over the last along a strand
def ribbon(pts,nor,w=7.4,t=1.7,name='laces'):
    pts=np.asarray(pts); tg=np.gradient(pts,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); bt=np.cross(tg,nor); bt/=np.linalg.norm(bt,axis=1,keepdims=True); nor=np.cross(bt,tg); m=16 if FINE else 10; th=np.linspace(0,2*np.pi,m,endpoint=False); cx=np.sign(np.cos(th))*np.abs(np.cos(th))**.55; cy=np.sign(np.sin(th))*np.abs(np.sin(th))**.75
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]); wd=np.full(len(pts),w)
    V=(pts[:,None]+bt[:,None]*cx[None,:,None]*wd[:,None,None]/2+nor[:,None]*cy[None,:,None]*t/2).reshape(-1,3); r=len(pts); m1=m+1; V=V.reshape(r,m,3); V=np.concatenate([V,V[:,:1]],1).reshape(-1,3); uv=np.stack(np.broadcast_arrays(np.linspace(0,1,m1)[None],L[:,None]/ (w*2.1)),-1).reshape(-1,2)
    i,j=np.meshgrid(np.arange(r-1),np.arange(m),indexing='ij'); a=i*m1+j; Q=np.stack([a,a+m1,a+m1+1,a+1],-1).reshape(-1,4); T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); e0=np.arange(1,m-1); T=np.concatenate([T,np.stack([0*e0,e0,e0+1],1),np.stack([0*e0+(r-1)*m1,e0+(r-1)*m1+1,e0+(r-1)*m1],1)])
    fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T=T if (V[T[:,0]]*fn).sum()>0 else T[:,::-1]; put(name,'lace',V,T,uv)
ns=46 if FINE else 22
for i in range(7):
    for sd in (1,-1):
        x0=RX[i]; wh=RW[i]; x1=RX[i]-(9.4 if i<6 else 9.0); wend=-(wi(x1)+4.5); u=np.linspace(0,1,ns); w=wh+(wend-wh)*u; x=x0+(x1-x0)*u; p=onlast(x,sd*np.where(np.abs(w)<.05,.05,w)); n=nrm(p); win=wi(x)
        # over the own edge, across the tongue, under the other edge
        H=np.where(w>0,np.interp(w,[0,win.mean()-5,win.mean()-.5,wh-3.6,wh-1.2,wh],[1.35,2.4,5.0,5.45,5.0,3.0]),np.interp(-w,[0,win.mean()-8,win.mean()-2,win.mean()+5],[1.35,.75,.35,.3])); H=gaussian_filter(H,ns/46*1.6,mode='nearest'); top=(sd==1)==(i%2==0); H=H+(1.75 if top else 0)*np.exp(-((w)/7.5)**4)
        ribbon(p+n*H[:,None],n)
u=np.linspace(-1,1,ns); w=u*RW[0]; x=RX[0]+4.6*(1-np.abs(u)**2.5)*0+0*u; p=onlast(x,np.where(np.abs(w)<.05,.05,w)); n=nrm(p); H=np.interp(np.abs(w),[0,RW[0]-8,RW[0]-3.6,RW[0]-1.2,RW[0]],[4.2,5.2,5.45,5.0,3.0]); H=gaussian_filter(H,1.2,mode='nearest'); ribbon(p+n*(H+.0)[:,None],n)
print('collar, tongue, laces',round(time.time()-t0,1))
# --- sole
from skimage.measure import find_contours
gx=np.arange(-8,300,.5); gy=np.arange(-62,62,.5); A,Bq=np.meshgrid(gx,gy,indexing='ij'); cn=max(find_contours(F(np.stack([A,Bq,0*A+32.],-1)),0.),key=len)*.5; O=np.column_stack([cn[:,0]-8,cn[:,1]-62,0*cn[:,0]])[:-1]
NO=1560 if FINE else 420; O=resample(O,.25,True); O=np.stack([gaussian_filter(O[:,i],10,mode='wrap') for i in range(3)],1); O=resample(O,np.linalg.norm(np.diff(np.concatenate([O,O[:1]]),axis=0),axis=1).sum()/NO,True)[:NO]; NO=len(O)
if (O[:,0]*np.roll(O[:,1],-1)-np.roll(O[:,0],-1)*O[:,1]).sum()<0: O=O[::-1]
tn=np.roll(O,-1,0)-np.roll(O,1,0); tn/=np.linalg.norm(tn,axis=1,keepdims=True); ON=np.stack([tn[:,1],-tn[:,0],0*tn[:,0]],1); So=np.arange(NO)*(np.linalg.norm(np.diff(O,axis=0),axis=1).sum()/NO)
ground=lambda x:np.where(x<26,((26-x)/30.)**2*2.6,0)+np.where(x>200,(np.maximum(x-200,0)/94.)**2.1*12.5,0)
def loft(part,mat,prof,closed_in=None,rib=None):
    rows=[]
    for k,(o,zf) in enumerate(prof): 
        oo=o(So) if callable(o) else np.full(NO,float(o)); q=O+ON*oo[:,None]; q[:,2]=zf(q[:,0]); rows.append(q)
    R=np.stack(rows); r=len(R); i,j=np.meshgrid(np.arange(r-1),np.arange(NO),indexing='ij'); a=i*NO+j; b2=i*NO+(j+1)%NO; Q=np.stack([a,a+NO,b2+NO,b2],-1).reshape(-1,4); T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); V=R.reshape(-1,3); put(part,mat,V,T); return R
top=zs; bot=lambda x:ground(x)+4.8
def lerp(a,b,t,add=0.): return lambda x:a(x)*(1-t)+b(x)*t+add
toeRib=lambda x:ss(x,238,256)+ss(-x,-34,-16)
xo=O[:,0]; ribs=toeRib(xo)*(.5+.5*np.sign(np.sin(So/2.9*2*np.pi))*np.abs(np.sin(So/2.9*2*np.pi))**.5)
PRF=[(-.6,lambda x:top(x)-14),(-.2,lambda x:top(x)-5),(.3,lambda x:top(x)-1.3),(.9,lambda x:top(x)-.35),(1.7,top),(3.7,top),(4.7,lambda x:top(x)-.22),(5.3,lambda x:top(x)-.75),(5.6,lambda x:top(x)-1.6),(5.7,lambda x:top(x)-3.2),(5.68,lambda x:top(x)-4.3),(5.4,lambda x:top(x)-4.7),(4.95,lambda x:top(x)-5.05),(4.8,lambda x:top(x)-5.6),(4.95,lambda x:top(x)-6.15),(5.45,lambda x:top(x)-6.5),(5.8,lambda x:top(x)-6.9),(5.95,lambda x:top(x)-7.8)]
base_o=6.0
for t in np.linspace(0,1,6): PRF.append((base_o+.12*t,lerp(lambda x:top(x)-8.4,lambda x:bot(x)+8.6,t)))
PRF+= [(6.35,lambda x:bot(x)+8.2),(7.05,lambda x:bot(x)+7.8),(7.3,lambda x:bot(x)+7.2)]
for t in np.linspace(0,1,9): PRF.append(((lambda t:(lambda s_:7.35-.15*t-.55*ribs*min(1,min(t,1-t)*8)))(t),lerp(lambda x:bot(x)+6.6,lambda x:bot(x)+1.4,t)))
PRF+= [(6.95,lambda x:bot(x)+.6),(6.3,lambda x:bot(x)+.1),(4.,lambda x:bot(x)+0.),(1.,lambda x:bot(x)+0.)]
Rm=loft('midsole','rubber',PRF)
# the stitches in the groove of the sole
gr=O+ON*5.0; gr[:,2]=top(gr[:,0])-5.6; pn=dict(V=gr,n=ON,seams={0:[(np.arange(NO),True)]}); put('midsole','stitch',*stitches(pn,0,L=4.6,gap=1.5,rad=.55,lift=.18,sides=6 if FINE else 5))
OP=[(1.,lambda x:bot(x)-.05),(5.6,lambda x:bot(x)-.05),(6.6,lambda x:bot(x)-.25),(7.1,lambda x:bot(x)-.9),(7.2,lambda x:bot(x)-1.8),(7.0,lambda x:ground(x)+1.5),(6.4,lambda x:ground(x)+.6),(5.4,lambda x:ground(x)+.12),(4.2,lambda x:ground(x))]
loft('outsole','sole',OP)
tree=cKDTree(O[:,:2]); 
def sheet(part,mat,off,zf,step,flip=False,uv=False): # a height field inside the outline
    g=np.stack(np.meshgrid(np.arange(-10,302,step),np.arange(-64,64,step),indexing='ij'),-1); nx,ny=g.shape[:2]; i,j=np.meshgrid(np.arange(nx-1),np.arange(ny-1),indexing='ij'); a=(i*ny+j).ravel(); alt=((i+j)%2).ravel()==0
    T=np.concatenate([np.stack([a,a+ny,a+ny+1],1)[alt],np.stack([a,a+ny+1,a+1],1)[alt],np.stack([a,a+ny,a+1],1)[~alt],np.stack([a+1,a+ny,a+ny+1],1)[~alt]]); g=g.reshape(-1,2); d,k=tree.query(g); sg=((g-O[k,:2])*ON[k,:2]).sum(1); sd=off-sg; V=np.column_stack([g,0*sg]); m=(sd[T]>-2*step).any(1); V,T,sd=keep(V,T,m,sd); V,T,sd,_=split(V,T,sd,0.); V,T,sd=keep(V,T,(sd[T]>=0).all(1)&(sd[T]>0).any(1),sd); V[:,2]=zf(V[:,0],V[:,1],sd)
    if flip: T=T[:,::-1]
    put(part,mat,V,T,np.column_stack([(V[:,0])/290.,(V[:,1]+55)/110.]) if uv else None); return V,T,sd
def tread(x,y,d): # stairs across the foot, like the panel on the side
    s=x+.55*np.abs(y-cb(x))-6*np.sign(np.sin(y/9.)); a=np.abs((s%11.)/11.-.5)*11.; gv=1-ss(a,.7,2.5); rimm=ss(d,5.5,6.4); return ground(x)+3.0*gv*rimm
sheet('outsole','sole',4.2,tread,.8 if FINE else 1.6,True)
sheet('outsole','sole',1.02,lambda x,y,d:bot(x)-.05,3.)
def hexpit(x,y,d):
    a=9.5; q=np.stack([x/a,(y)/(a*np.sqrt(3))],-1); c1=np.round(q); c2=np.floor(q)+.5; r1=(q-c1)*[a,a*np.sqrt(3)]; r2=(q-c2)*[a,a*np.sqrt(3)]; e=lambda r:np.maximum(np.abs(r[...,0]),np.abs(r[...,0])*.5+np.abs(r[...,1])*np.sqrt(3)/2); m=np.minimum(e(r1),e(r2)); return top(x)-14-4.5*(1-ss(m,3.7,4.3))*ss(d,4,5)
sheet('midsole','rubber',-.6,hexpit,.8 if FINE else 1.6)
sheet('midsole','rubber',4.,lambda x,y,d:bot(x),3.,True)
# --- insole
def ins(x,y,d): up=(1-ss(d,0,13))**2; arch=ss(-y,8,34)*ss(x,60,110)*(1-ss(x,140,190)); return top(x)-9.5+up*(5.*(1-ss(x,60,190))+1.)+3.5*arch-1.3*(1-ss(d,0,1.6))**2
sheet('insole','insole',-3.4,ins,1.2 if FINE else 2.5,uv=True); sheet('insole','foam',-3.4,lambda x,y,d:ins(x,y,d*0+99)-4.2+np.minimum(d*1.2,0)+(1-ss(d,0,8))*4.2*(1-ss(x,60,190))*.9,1.2 if FINE else 2.5,True)
n=NO; q=O-ON*3.4
def rimz(f): v=q.copy(); v[:,2]=f; return v
up=rimz(ins(q[:,0],q[:,1],0*q[:,0])); dn=rimz(ins(q[:,0],q[:,1],0*q[:,0]+99)-4.2+4.2*(1-ss(q[:,0],60,190))*.9); j=np.arange(n); put('insole','foam',np.concatenate([up,dn]),np.concatenate([np.stack([j,j+n,(j+1)%n+n],1),np.stack([j,(j+1)%n+n,(j+1)%n],1)]))
P['toe']=[o if o['mat'] not in('main','back') or len(o['T'])<50 else o for o in P['toe']]
print({k:sum(len(o['T']) for o in v) for k,v in P.items()},round(time.time()-t0,1))
pickle.dump(P,open(OUT,'wb'))
