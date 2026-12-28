# Cutting panels out of the last: split a triangle mesh along a level of a field, real distance to the edge, rounded edges, stitches
import numpy as np
from scipy.spatial import cKDTree
from last import nrm,proj
def split(V,T,s,l,extra=None):
    s=s.copy(); s[np.abs(s-l)<1e-4]=l+1e-4; up=s[T]>l; k=up.sum(1); c=(k==1)|(k==2)
    if not c.any(): return V,T,s,extra
    Tc=T[c]; u=up[c]; odd=np.where(k[c]==1,np.argmax(u,1),np.argmin(u,1)); a=Tc[np.arange(len(Tc)),odd]; b=Tc[np.arange(len(Tc)),(odd+1)%3]; d=Tc[np.arange(len(Tc)),(odd+2)%3]
    E=np.sort(np.concatenate([np.stack([a,b],1),np.stack([a,d],1)]),1); U,inv=np.unique(E,axis=0,return_inverse=True); inv=inv.ravel(); w=((l-s[U[:,0]])/(s[U[:,1]]-s[U[:,0]]))[:,None]
    nv=V[U[:,0]]*(1-w)+V[U[:,1]]*w; n0=len(V); m1=n0+inv[:len(a)]; m2=n0+inv[len(a):]
    T2=np.concatenate([T[~c],np.stack([a,m1,m2],1),np.stack([m1,b,d],1),np.stack([m1,d,m2],1)]); ex=None if extra is None else np.concatenate([extra,extra[U[:,0]]*(1-w)+extra[U[:,1]]*w])
    return np.concatenate([V,nv]),T2,np.concatenate([s,np.full(len(nv),l)]),ex
def keep(V,T,mask,*at):
    T=T[mask]; u,i=np.unique(T,return_inverse=True); return (V[u],i.reshape(T.shape),*[a[u] for a in at])
def border(T): # edges used once, in the direction of the triangle
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); S=np.sort(E,1); _,i,c=np.unique(S,axis=0,return_index=True,return_counts=True); return E[i[c==1]]
def chains(E):
    nx={}; 
    for a,b in E.tolist(): nx.setdefault(a,[]).append(b); nx.setdefault(b,[]).append(a)
    seen=set(); out=[]
    for start in sorted(nx,key=lambda k:len(nx[k])!=1):
        if start in seen: continue
        line=[start]; seen.add(start); cur=start
        while True:
            n=[k for k in nx[cur] if k not in seen]
            if not n: break
            cur=n[0]; line.append(cur); seen.add(cur)
        if len(line)>4: out.append((line,line[0] in nx[line[-1]] and len(line)>2))
    return out
def levelline(V,T,s,l):
    on=np.abs(s-l)<1e-9; E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); E=np.unique(np.sort(E[on[E].all(1)],1),axis=0); return chains(E)
def resample(P,step,closed=False):
    if closed: P=np.concatenate([P,P[:1]])
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); n=max(2,int(round(L[-1]/step))); t=np.linspace(0,L[-1],n+1); 
    if closed: t=t[:-1]
    return np.stack([np.interp(t,L,P[:,i]) for i in range(3)],1)
WEB=False
PR=[(0,0),(.07,.36),(.2,.62),(.42,.82),(.75,.95),(1.15,1.0)]
PW=[(0,0),(.32,.74),(1.15,1.0)]
def prof(d,r=1.):
    d=d/r; PR_=PW if WEB else PR; return np.interp(d,[a for a,_ in PR_],[b for _,b in PR_])
def panel(M,f,t=1.6,base=0.,puff=0.,puffw=9.,groove=(),r=1.,back=True,bump=None,free=None):
    """f: field (>0 inside). t: thickness, base: height of the layer below, groove: distances from the edge of the seams"""
    V,T=M; s=f(V); m=(s[T]>-4).any(1); V,T,s=keep(V,T,m,s); V,T,s,_=split(V,T,s,0.); V,T,s=keep(V,T,(s[T]>=0).all(1)&(s[T]>0).any(1),s)
    # small islands out
    B=border(T); P=V[B]; w=np.linspace(0,1,9)[:-1]; pts=(P[:,None,0]*(1-w[None,:,None])+P[:,None,1]*w[None,:,None]).reshape(-1,3); d=cKDTree(pts).query(V)[0]; d[np.unique(B)]=0
    V0,Tq=V,T
    lv=[a*r for a,_ in (PW if WEB else PR)[1:]]
    for g in groove: lv+= [g-.62,g,g+.62] if WEB else [g-.62,g-.3,g,g+.3,g+.62]
    for l in sorted(lv): V,T,d,_=split(V,T,d,l)
    n=nrm(V); p=proj(V,2); bs=base(p) if callable(base) else base; H=bs+t*prof(d,r)+puff*(1-np.exp(-d/puffw))
    for g in groove: H-=.42*np.exp(-((d-g)/.34)**2)
    if bump is not None: H+=bump(p,d)
    out=dict(V=p+n*H[:,None],T=T,d=d,n=n,H=H,P=p); lines={g:[(np.array(c),cl) for c,cl in levelline(V,T,d,g)] for g in groove}
    if back and not WEB: out['Vb']=p+n*np.reshape(bs*np.ones(len(p)),(-1,1)); out['Tb']=T[:,::-1]
    if back and WEB: n0=nrm(V0); p0=proj(V0,2); b0=base(p0) if callable(base) else base; out['Vb']=p0+n0*np.reshape(b0*np.ones(len(p0)),(-1,1)); out['Tb']=Tq[:,::-1]
    out['seams']=lines; return out
def stitches(pn,g,L=2.7,gap=.85,rad=.36,where=None,sides=6,rings=5,lift=.12):
    Vs=[];Ts=[];o=0
    a=np.linspace(-1,1,rings); prof_r=np.sqrt(np.clip(1-np.abs(a)**3.2,.02,1)); th=np.linspace(0,2*np.pi,sides,endpoint=False)
    for idx,cl in pn['seams'][g]:
        P=resample(pn['V'][idx],L+gap,cl); N=resample(pn['n'][idx],L+gap,cl) if False else None
        tree=cKDTree(pn['V'][idx]); q=(P[:-1]+P[1:])/2 if not cl else (P+np.roll(P,-1,0))/2; tg=(P[1:]-P[:-1]) if not cl else np.roll(P,-1,0)-P
        l=np.linalg.norm(tg,axis=1,keepdims=True); ok=l[:,0]>1.; q,tg=q[ok],tg[ok]/l[ok]; ni=pn['n'][idx][tree.query(q)[1]]; bt=np.cross(tg,ni); bt/=np.linalg.norm(bt,axis=1,keepdims=True)
        if where is not None: k=where(q); q,tg,ni,bt=q[k],tg[k],ni[k],bt[k]
        tg=tg+bt*.10; tg/=np.linalg.norm(tg,axis=1,keepdims=True)
        for c,t_,n_,b_ in zip(q,tg,ni,bt):
            ring=c+t_*(a*L/2)[:,None]+n_*(lift+.16*(1-a**2))[:,None]; v=(ring[:,None]+(b_[None]*np.cos(th)[:,None]+n_[None]*np.sin(th)[:,None])[None]*(prof_r*rad)[:,None,None]).reshape(-1,3); Vs.append(v)
            i=np.arange(sides); q0=[np.stack([r*sides+i,r*sides+(i+1)%sides,(r+1)*sides+(i+1)%sides,(r+1)*sides+i],1) for r in range(rings-1)]; Ts.append(np.concatenate(q0)+o); o+=len(v)
    if not Vs: return None
    Q=np.concatenate(Ts); return np.concatenate(Vs),np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
