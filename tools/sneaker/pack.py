# Small file of the sneaker for the web: fewer triangles, normals, two kinds of baked ambient light (alone, and in the finished shoe)
import pickle,numpy as np,json,trimesh,fast_simplification as fs,sys
from trimesh.ray.ray_pyembree import RayMeshIntersector
P=pickle.load(open('shoe/web.pkl','rb')); A=lambda v:np.asarray(v)
GOAL={'vamp':11500,'quarter':8000,'toe':9000,'sideL':4600,'sideR':4600,'heel':9500,'eyestay':8800}
def clean(V,T):
    a=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1); return T[a>1e-7]
def weld(V,T): u,i=np.unique(np.round(V,4),axis=0,return_inverse=True); T=i.ravel()[T]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; return u,T
def used(V,T,*at): u,i=np.unique(T,return_inverse=True); return (V[u],i.reshape(-1,3),*[a[u] for a in at])
def dec(V,T,n,ag=5):
    V,T=weld(V,T)
    if len(T)>n: V,T=fs.simplify(V.astype(np.float32),T.astype(np.int32),target_count=n,agg=ag); V,T=np.asarray(V,float),np.asarray(T)
    return used(V,clean(V,T))
def normals(V,T):
    c=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); e=[V[T[:,(k+1)%3]]-V[T[:,k]] for k in range(3)]; N=np.zeros_like(V)
    for k in range(3):
        a=e[k];b=-e[(k+2)%3]; w=np.arccos(np.clip((a*b).sum(1)/np.maximum(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1),1e-9),-1,1)); np.add.at(N,T[:,k],c/np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-9)**.5*w[:,None])
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
L=[]
for part,l in P.items():
    g={}
    for o in l: g.setdefault(o['mat'],[]).append(o)
    for mat,os_ in g.items():
        Vs,Ts,U,o0=[],[],[],0; nb=0
        for o in os_:
            V,T=o['V'].astype(float),o['T']
            if o['uv'] is None and mat not in('stitch','dark'):
                big=len(T)>2000; n=None
                if big: n={'rubber':13000 if len(T)>30000 else 1500,'sole':7500,'foam':900,'mesh':3600}.get(mat); 
                if n: V,T=dec(V,T,n)
                else: V,T=weld(V,T); V,T=used(V,clean(V,T))
            else: T=clean(V,T)
            if mat=='main' and part in('vamp','quarter') and len(T)>2000: V=V-normals(V,T)*.75   # the lower layer sits a little deeper, so fewer triangles never cut through the layer above
            if mat=='main' and part in('toe','heel','sideL','sideR','eyestay') and len(T)>2000: V=V+normals(V,T)*.22
            if mat=='back' and part in('toe','heel','sideL','sideR','eyestay'): V=V+normals(V,T)*.9
            if mat=='stitch': k=20; nb_=len(V)//k; ctr=V[:nb_*k].reshape(nb_,k,3).mean(1); c_=V[T].mean(1)-ctr[np.minimum(T[:,0]//k,nb_-1)]; fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T=T if (c_*fn).sum()>0 else T[:,::-1]; V=V+0
            Vs.append(V); Ts.append(T+o0); o0+=len(V); U.append(o['uv'] if o['uv'] is not None else np.zeros((len(V),2)))
        V=np.concatenate(Vs);T=np.concatenate(Ts);U=np.concatenate(U); uv=mat in('lace','label','insole'); 
        if mat=='lace': pass
        L.append(dict(part=part,mat=mat,V=V,T=T,U=U if uv else None,N=normals(V,T)))
rg=np.random.default_rng(1); K=96; u=(np.arange(K)+.5)/K; ph=np.arange(K)*2.399963; r=np.sqrt(u); D=np.stack([r*np.cos(ph),r*np.sin(ph),np.sqrt(1-u)],1)
def ao(V,N,mesh,far):
    R=RayMeshIntersector(mesh); up=np.where(np.abs(N[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]); a=np.cross(up,N); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(N,a); out=np.zeros(len(V))
    for d in D: q=a*d[0]+b*d[1]+N*d[2]; hit=R.intersects_first(V+N*.35+q*.05,q); 
    # distance matters: near walls darken more
    acc=np.zeros(len(V)); 
    for d in D:
        q=a*d[0]+b*d[1]+N*d[2]; o=V+N*.35; idx=R.intersects_first(o,q); m=idx>=0; w=np.zeros(len(V))
        if m.any(): t=mesh.triangles[idx[m]]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); den=(n*q[m]).sum(1); den=np.where(np.abs(den)<1e-9,1e-9,den); s=(n*(t[:,0]-o[m])).sum(1)/den; w[m]=np.clip(1-np.maximum(s,0)/far,0,1)**.6
        acc+=w
    return 1-acc/K
mk=lambda ls:trimesh.Trimesh(np.concatenate([l['V'] for l in ls]),np.concatenate([l['T']+o for l,o in zip(ls,np.cumsum([0]+[len(l['V']) for l in ls[:-1]]))]),process=False)
fl=trimesh.creation.box((900,900,2)); fl.apply_translation((145,0,-1.2)); allm=trimesh.util.concatenate([mk([l for l in L if l['mat']!='dark']),fl])
from scipy.spatial import cKDTree
RA=RayMeshIntersector(allm)
for part in P:
    ls=[l for l in L if l['part']==part]; m=mk([l for l in ls if l['mat']!='dark'])
    for l in ls: l['a0']=ao(l['V'],l['N'],m,90); l['a1']=ao(l['V'],l['N'],allm,120)
    for l in ls:
        if l['mat'] in('main','rubber','lining') and part!='eyestay': # what lies under another layer must not darken the open part beside it
            o=l['V']+l['N']*.12; ix=RA.intersects_first(o,l['N']); hid=np.zeros(len(o),bool); m_=ix>=0; t=allm.triangles[ix[m_]]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); den=(n*l['N'][m_]).sum(1); s=(n*(t[:,0]-o[m_])).sum(1)/np.where(np.abs(den)<1e-9,1e-9,den); hid[m_]=s<4.5
            if hid.any() and (~hid).sum()>20: d_,k_=cKDTree(l['V'][~hid]).query(l['V'][hid],k=6); w_=1/(d_+.5); l['a1'][hid]=(l['a1'][~hid][k_]*w_).sum(1)/w_.sum(1)
C=np.array([145.,0,60.]); S=200.; blob=b''; H=[]
def pad(b): return b+b'\0'*(-len(b)%4)
for l in L:
    n=len(l['V']); t=l['T'].astype(np.uint16 if n<65536 else np.uint32); 
    q=dict(part=l['part'],mat=l['mat'],n=n,t=int(t.size),w=t.itemsize,at=len(blob),uv=l['U'] is not None)
    pos=np.round((l['V']-C)/S*32767).astype(np.int16); nor=np.round(l['N']*127).astype(np.int8); aa=np.round(np.stack([l['a0'],l['a1']],1)*255).astype(np.uint8)
    blob+=pad(pos.tobytes())+pad(nor.tobytes())+pad(aa.tobytes())
    if q['uv']: u=l['U'].copy(); sc=float(max(1,np.ceil(u.max()))); q['us']=sc; blob+=pad(np.round(u/sc*65535).astype(np.uint16).tobytes())
    blob+=pad(t.tobytes()); H.append(q)
open('site/sneaker.bin','wb').write(blob); json.dump(dict(scale=S/100,pieces=H),open('site/sneaker.json','w'),separators=(',',':'))
print(len(blob)/1e6,'MB',sum(len(l['T']) for l in L),'triangles',sum(len(l['V']) for l in L)); print({(l['part'],l['mat']):len(l['T']) for l in L})
