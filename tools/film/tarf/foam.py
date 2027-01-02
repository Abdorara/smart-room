# the inside of a dough, cut open: bubbles that were kneaded in, grow, push each other flat, set and tear
import numpy as np, numba as nb
from skimage.measure import marching_cubes
X0,X1,Y0,Y1,Z0,Z1=-2.35,2.35,-4.1,4.1,-1.75,.16
def seeds(seed=4):
    r=np.random.default_rng(seed); P=[]; R=[]
    def put(n,lo,hi,zlo,zhi,gap,pw=1.):
        k=0; tries=0
        while k<n and tries<n*60:
            tries+=1; p=np.array([r.uniform(X0-.2,X1+.2),r.uniform(Y0-.2,Y1+.2),r.uniform(zlo,zhi)]); q=lo+(hi-lo)*r.random()**pw
            if P:
                A=np.array(P); d=np.linalg.norm(A-p,axis=1)-np.array(R)*gap
                if d.min()<q*gap: continue
            P.append(p); R.append(q); k+=1
    # the hole that the camera will leave through, in the middle
    P.append(np.array([.10,.05,-.42])); R.append(.86)
    put(30,.42,.74,-.80,-.12,.80); put(150,.20,.38,-1.05,-.02,.84); put(1300,.06,.17,-1.2,.03,.88,1.5)
    P=np.array(P); R=np.array(R); ph=r.uniform(0,1,len(R)); e=np.stack([r.uniform(.82,1.22,len(R)),r.uniform(.82,1.22,len(R)),r.uniform(.85,1.1,len(R))],1); return P,R,ph,e
@nb.njit(parallel=False,fastmath=True,cache=True)
def splat(d1,d2,i1,P,R,E,h,x0,y0,z0):
    nx,ny,nz=d1.shape
    for b in range(len(R)):
        m=R[b]*1.45+.16
        for i in range(max(0,int((P[b,0]-m-x0)/h)),min(nx,int((P[b,0]+m-x0)/h)+2)):
            dx=(x0+i*h-P[b,0])/E[b,0]
            for j in range(max(0,int((P[b,1]-m-y0)/h)),min(ny,int((P[b,1]+m-y0)/h)+2)):
                dy=(y0+j*h-P[b,1])/E[b,1]
                for k in range(max(0,int((P[b,2]-m-z0)/h)),min(nz,int((P[b,2]+m-z0)/h)+2)):
                    dz=(z0+k*h-P[b,2])/E[b,2]; d=(dx*dx+dy*dy+dz*dz)**.5-R[b]
                    if d<d1[i,j,k]: d2[i,j,k]=d1[i,j,k]; d1[i,j,k]=d; i1[i,j,k]=b
                    elif d<d2[i,j,k]: d2[i,j,k]=d
def noise3(shape,cells,seed):
    from scipy.ndimage import zoom
    r=np.random.default_rng(seed); g=r.normal(size=[int(np.ceil(s/c))+3 for s,c in zip(shape,cells)]); z=zoom(g,[ (s)/(q-2) for s,q in zip(shape,g.shape)],order=3); return z[:shape[0],:shape[1],:shape[2]]
class Foam:
    def __init__(s,h=.03):
        s.h=h; s.P,s.R,s.ph,s.E=seeds(); s.n=[int((b-a)/h)+1 for a,b in((X0,X1),(Y0,Y1),(Z0,Z1))]
        s.z=(Z0+np.arange(s.n[2])*h).astype(np.float32); s.N=noise3(s.n,(9,9,7),3).astype(np.float32); s.N2=noise3(s.n,(26,26,20),8).astype(np.float32)
    def mesh(s,g,wall,tear,breath=0.):
        """g: 0..1 how far the bubbles have grown, wall: thickness of the walls, tear: 0..1 the walls open"""
        d1=np.full(s.n,.5,np.float32); d2=np.full(s.n,.6,np.float32); i1=np.zeros(s.n,np.int32)
        gi=np.clip(g*1.25-.25*s.ph,0,1); r=np.where(s.R>.3,s.R*(.38+.76*gi**.9),s.R*(.66+.48*gi**.8))*(1+breath*np.sin(s.ph*6.283))
        splat(d1,d2,i1,s.P,r.astype(np.float64),s.E,s.h,X0,Y0,Z0)
        w=wall*(1+.30*s.N2)
        if tear>0: w=w-np.clip((s.N2*.8+.45*s.N-1.5+2.2*tear)*2.2,0,1)*.5    # where the wall is thinnest it opens first
        gas=np.maximum(d1,-(d2-d1)*.5+w*.5)                                # below zero: gas
        # soft corners
        solid=np.maximum(gas,(Z0+.16)-s.z[None,None,:])+.006*s.N
        cut=-s.z[None,None,:]+.012*s.N+.03*s.N2                            # the cut itself
        k=.035; a=np.clip(.5+.5*(cut-solid)/k,0,1); f=cut*(1-a)+solid*a-k*a*(1-a)
        v,t,n,_=marching_cubes(f.astype(np.float32),0.,spacing=(s.h,)*3,gradient_direction='ascent'); v+=np.array([X0,Y0,Z0]); return v.astype(np.float32),t.astype(np.int32)
if __name__=='__main__':
    import time; F=Foam(.03); 
    for g,w,te in((0,.1,0),(.5,.07,0),(1,.045,.0),(1,.04,1)):
        t0=time.time(); v,t=F.mesh(g,w,te); print(g,len(v),len(t),round(time.time()-t0,2))
