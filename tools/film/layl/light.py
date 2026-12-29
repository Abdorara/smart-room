# where the evening sun goes: through the glass, through the perfume, onto the ground. Writes ground.npy (map of light, 1 = full sun)
import numpy as np, sys
EL=np.radians(27); AZ=np.radians(24) # the sun stands behind the bottle, a little to the right
SUN=np.array([np.sin(AZ)*np.cos(EL), np.cos(AZ)*np.cos(EL), np.sin(EL)],np.float32) # towards the sun; x right, y away from the camera, z up
BX,CX=1.02,-1.18; YAW=np.radians(-22) # bottle, carton
HB=.5; RB=.105; RS=.392; CZ=-.005+HB; SIG=-np.log(np.array([1.,.55,.10],np.float32))/.70*.95; LVL=.30+HB
X0,X1,Y0,Y1=-4.5,4.5,-6.5,2.5; R=1800
rng=np.random.default_rng(1)
def rot(v,a): c,s=np.cos(a),np.sin(a); return np.stack([v[:,0]*c-v[:,1]*s, v[:,0]*s+v[:,1]*c, v[:,2]],1)
def rbox(ro,rd,sz,ra): # distance to the rounded box from outside, -1 if missed (after Inigo Quilez)
    with np.errstate(all='ignore'):
        m=1/rd; n=m*ro; k=np.abs(m)*(sz+ra); t1=-n-k; t2=-n+k; tN=t1.max(1); tF=t2.min(1); miss=(tN>tF)|(tF<0); t=tN.copy(); p=ro+tN[:,None]*rd; s=np.sign(p); o=ro*s; d=rd*s; p=p*s-sz; p=np.maximum(p,p[:,[1,2,0]]); flat=p.min(1)<0
        oc=o-sz; dd=d*d; oo=oc*oc; od=oc*d; r2=ra*ra; T=np.full(len(ro),1e20,np.float32); b=od.sum(1); c=oo.sum(1)-r2; h=b*b-c; T=np.where(h>0,-b-np.sqrt(np.maximum(h,0)),T)
        for i,j,q in ((1,2,0),(2,0,1),(0,1,2)):
            a=dd[:,i]+dd[:,j]; b=od[:,i]+od[:,j]; c=oo[:,i]+oo[:,j]-r2; h=b*b-a*c; u=(-b-np.sqrt(np.maximum(h,0)))/a; ok=(h>0)&(u>0)&(u<T)&(np.abs(o[:,q]+d[:,q]*u)<sz[q]); T=np.where(ok,u,T)
        out=np.where(flat,t,np.where(T>1e19,-1,T)); return np.where(miss,-1,out)
def refr(d,n,e): c=-(d*n).sum(1); k=1-e*e*(1-c*c); v=e*d+(e*c-np.sqrt(np.maximum(k,0)))[:,None]*n; return v,k<0
def fres(ci,e): s2=(1-ci*ci)/(e*e); ct=np.sqrt(np.maximum(1-s2,0)); a=(ci-e*ct)/(ci+e*ct); b=(e*ci-ct)/(e*ci+ct); return np.where(s2>=1,1,.5*(a*a+b*b))
def nbox(p,sz): v=np.sign(p)*np.maximum(np.abs(p)-sz,0); return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-6)
def jit(n,a=.0085): # the sun is a small disc
    r=np.sqrt(rng.random(n))*a; f=rng.random(n)*6.2832; u=np.cross(SUN,[0,0,1.]); u/=np.linalg.norm(u); w=np.cross(SUN,u); d=SUN+np.outer(r*np.cos(f),u)+np.outer(r*np.sin(f),w); return (d/np.linalg.norm(d,axis=1,keepdims=True)).astype(np.float32)
sz=np.array([HB-RB]*3,np.float32); C=np.array([0,0,HB],np.float32)
def cylhit(o,d,z0,z1,r): 
    a=d[:,0]**2+d[:,1]**2; b=o[:,0]*d[:,0]+o[:,1]*d[:,1]; c=o[:,0]**2+o[:,1]**2-r*r; h=b*b-a*c; q=np.sqrt(np.maximum(h,0)); ta=(-b-q)/a; tb=(-b+q)/a; za=o[:,2]+ta*d[:,2]; zb=o[:,2]+tb*d[:,2]; return (h>0)&(tb>0)&(np.maximum(za,zb)>z0)&(np.minimum(za,zb)<z1)
def boxhit(o,d,half,top): 
    with np.errstate(all='ignore'): m=1/d; lo=np.array([-half,-half,0]); hi=np.array([half,half,top]); a=(lo-o)*m; b=(hi-o)*m; return np.maximum(a,b).min(1)>np.maximum(np.minimum(a,b).max(1),0)
# straight light
g=np.stack(np.meshgrid((np.arange(R)+.5)/R*(X1-X0)+X0,(np.arange(R)+.5)/R*(Y1-Y0)+Y0),-1).reshape(-1,2).astype(np.float32); P=np.concatenate([g,np.full((len(g),1),1e-4,np.float32)],1); E=np.zeros((R*R,3),np.float32); NS=14
for k in range(NS):
    d=jit(len(P)); o=rot(P-np.array([BX,0,0],np.float32),-YAW); dd=rot(d,-YAW); hb=rbox(o-C,dd,sz,RB)>0; me=cylhit(o,dd,1.0,1.1,.172)|cylhit(o,dd,1.1,1.2,.062)|cylhit(o,dd,1.162,1.44,.128)
    o2=rot(P-np.array([CX,0,0],np.float32),-np.radians(14)); d2=rot(d,-np.radians(14)); E+=(~(hb|me|boxhit(o2,d2,.46,1.42)))[:,None]
E/=NS
# light through the bottle
def through(n):
    d=-jit(n); u=np.cross(SUN,[0,0,1.]); u/=np.linalg.norm(u); w=np.cross(u,SUN); A=1.9; a=(rng.random((n,2))-.5)*A; o=(np.array([0,0,HB])+SUN*4+np.outer(a[:,0],u)+np.outer(a[:,1],w)).astype(np.float32); o=rot(o,-YAW); d=rot(d,-YAW)
    blocked=cylhit(o,d,1.0,1.1,.172)|cylhit(o,d,1.1,1.2,.062)|cylhit(o,d,1.162,1.44,.128); t=rbox(o-C,d,sz,RB); ok=(t>0)&~blocked; o,d,t=o[ok],d[ok],t[ok]; W=np.full((len(o),3),A*A/n,np.float32)
    p=o-C+d*t[:,None]; m=nbox(p,sz); W*=(1-fres(np.maximum(-(d*m).sum(1),0),1.5))[:,None]; x,_=refr(d,m,1/1.5); alive=np.ones(len(p),bool); OUT=[]
    for it in range(5):
        far=p+x*4; te=4-rbox(far,-x,sz,RB); oc=p-np.array([0,0,-.005]); b=(oc*x).sum(1); c=(oc*oc).sum(1)-RS*RS; h=b*b-c; ts=np.where(h>0,-b-np.sqrt(np.maximum(h,0)),-1); inb=(ts>1e-3)&(ts<te)
        q=p+x*np.where(inb,ts,te)[:,None]; m=q-np.array([0,0,-.005]); m/=np.linalg.norm(m,axis=1,keepdims=True); f=fres(np.maximum(-(x*m).sum(1),0),1.365/1.5); y,tir=refr(x,m,1.5/1.365); refl=x-2*(x*m).sum(1)[:,None]*m
        L=np.maximum(-2*((q-np.array([0,0,-.005]))*y).sum(1),0); q2=q+y*L[:,None]; m2=(q2-np.array([0,0,-.005]))/RS; z,tir2=refr(y,-m2,1.365/1.5); W2=W*(1-f)[:,None]*np.exp(-SIG*L[:,None]); z=np.where(tir2[:,None],y,z)
        gin=inb&~tir; p1=np.where(gin[:,None],q2+z*1e-3,q+refl*1e-3); x1=np.where(gin[:,None],z,refl); W1=np.where(gin[:,None],W2,W)
        # leaves the block
        mb=nbox(q,sz); co=np.maximum((x*mb).sum(1),0); fb=fres(co,1/1.5); yo,_=refr(x,-mb,1.5); out=~inb&(fb<.999); top=(q[:,2]>.49)&(np.hypot(q[:,0],q[:,1])<.17); keep=out&~top
        OUT.append((q[keep]+C,yo[keep],W[keep]*(1-fb[keep])[:,None])); rb=x-2*(x*mb).sum(1)[:,None]*mb
        p=np.where(inb[:,None],p1,q+rb*1e-3).astype(np.float32); x=np.where(inb[:,None],x1,rb); x=(x/np.linalg.norm(x,axis=1,keepdims=True)).astype(np.float32); W=np.where(inb[:,None],W1,W*np.where(out,fb,1)[:,None]*(~top)[:,None]); k=W.max(1)>1e-3*W.max(); p,x,W=p[k],x[k],W[k]
    return [np.concatenate(v) for v in zip(*OUT)]
M=np.zeros((R*R,3)); N=2_500_000; B=8
for b in range(B):
    q,y,w=through(N); q=rot(q.astype(np.float32),YAW)+np.array([BX,0,0]); y=rot(y,YAW); dn=y[:,2]<-.02; q,y,w=q[dn],y[dn],w[dn]; t=q[:,2]/-y[:,2]; h=q+y*t[:,None]; i=((h[:,0]-X0)/(X1-X0)*R).astype(int); j=((h[:,1]-Y0)/(Y1-Y0)*R).astype(int); ok=(i>=0)&(i<R)&(j>=0)&(j<R); ix=j[ok]*R+i[ok]
    for c in range(3): M[:,c]+=np.bincount(ix,w[ok][:,c],R*R)
px=(X1-X0)/R*(Y1-Y0)/R; M/=B*px*np.sin(EL)
from scipy.ndimage import gaussian_filter
M=M.reshape(R,R,3).astype(np.float32); M=np.stack([gaussian_filter(M[...,c],1.3) for c in range(3)],-1); np.save('ground_d.npy',E.reshape(R,R,3).astype(np.float32)); np.save('ground_c.npy',M); print(M.max(),np.percentile(M[M.sum(2)>.05],[50,90,99,99.9]))
from PIL import Image
T=(np.clip((E.reshape(R,R,3)*.5+M*.5)[::-1],0,1)**(1/2.2)*255).astype(np.uint8); Image.fromarray(T).resize((900,900)).save('ground.png')
