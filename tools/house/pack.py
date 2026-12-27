import numpy as np, json, cv2
from PIL import Image
m=json.load(open('out/meta.json')); order=m['order']; spec=m['spec']; TEX=['oak','terra','green','blue','terrazzo','grass','cork','paving']; EM=['lamp']
head={}; blob=b''
def den(a,med=False):
    a=np.maximum(a,0); g=np.sqrt(np.clip(a,0,4)/4)*255; u=g.astype(np.uint8)
    for _ in range(3): m=cv2.medianBlur(u,5); u=np.where(np.abs(u.astype(int)-m)>14,m,u).astype(np.uint8)
    u=cv2.fastNlMeansDenoising(u,None,6,5,13); u=cv2.medianBlur(u,5) if med else u; return cv2.bilateralFilter(u,5,14,2.2)
for k in('base','ground','first','roof'):
    z=np.load(f'out/{k}_geo.npz'); P=z['P']; N=z['N']; n=len(P)
    p3=np.stack([P[:,0]-6,P[:,2],-(P[:,1]-4.5)],1); n3=np.stack([N[:,0],N[:,2],-N[:,1]],1)
    pq=np.round(p3*1300).astype(np.int16); nq=np.zeros((n,4),np.int8); nq[:,:3]=np.round(n3*127); uq=np.round(np.stack([z['U1'][:,0],1-z['U1'][:,1]],1)*65535).clip(0,65535).astype(np.uint16)
    M=z['M']; col=np.array([[int(spec[o][0][i:i+2],16) for i in(1,3,5)] for o in order],np.uint8)[M]; pr=np.array([[round(spec[o][1]*255),TEX.index(o)+1 if o in TEX else 0,0,255 if o in EM else (128 if o=='water' else 0)] for o in order],np.uint8)[M]; pr[:,2]=(z['I']*255).astype(np.uint8)
    rec=np.zeros(n,dtype=[('p','<i2',3),('x','<i2'),('n','i1',4),('u','<u2',2),('c','u1',4),('r','u1',4)]); rec['p']=pq; rec['n']=nq; rec['u']=uq; rec['c'][:,:3]=col; rec['c'][:,3]=255; rec['r']=pr
    un,inv=np.unique(rec,return_inverse=True); idx=inv.astype(np.uint32); idx16=len(un)<65536; ib=(idx.astype('<u2') if idx16 else idx.astype('<u4')).tobytes(); ib+=b'\0'*(-len(ib)%4)
    head[k]=dict(v=len(blob),nv=len(un),i=len(blob)+len(un)*un.dtype.itemsize,ni=len(idx),w=2 if idx16 else 4); blob+=un.tobytes()+ib
    a=den(np.load(f'out/{k}_sky.npy'),k=='base'); 
    try: b=den(np.load(f'out/{k}_lamp.npy'),k=='base')
    except FileNotFoundError: b=np.zeros_like(a)
    Image.fromarray(np.dstack([a,b,np.zeros_like(a)])).save(f'site/{k}.webp',quality=88,method=6); print(k,head[k],un.dtype.itemsize,a.mean(),b.mean())
open('site/house.bin','wb').write(blob); gl=[]
for L,v in m['glass'].items():
    for (ax,u0,u1,c,z0,z1) in v: gl.append([L,ax,round(u0-6,3) if ax==0 else round(-(u1-4.5),3),round(u1-6,3) if ax==0 else round(-(u0-4.5),3),round(-(c-4.5),3) if ax==0 else round(c-6,3),round(z0,3),round(z1,3)])
json.dump(dict(parts=head,stride=24,glass=gl),open('site/house.json','w'),separators=(',',':')); print(len(blob)/1e6,'MB')
