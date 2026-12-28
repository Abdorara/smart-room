import numpy as np,cv2,struct,sys,os
from PIL import Image
O='/home/claude/work/sn/site/sniwa/'; os.makedirs(O,exist_ok=True); KS=['baklawa','makroud','tcharek','mkhabez','dziriette','ghribia']
CS=int(sys.argv[1]) if len(sys.argv)>1 else 1536; NS=int(sys.argv[2]) if len(sys.argv)>2 else 1024
def srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
tot=0
for k in KS:
    if not os.path.exists(f'b-{k}.npz'): continue
    d=np.load(f'b-{k}.npz'); c=d['c']; g=float(os.environ.get('G','1')); c=cv2.resize(c,(CS,CS),interpolation=cv2.INTER_AREA) if c.shape[0]!=CS else c
    if k in('mkhabez','ghribia','dziriette'): c=cv2.bilateralFilter(c.astype(np.float32),5,.05,1.6)
    Image.fromarray((srgb(c)*255+.5).astype(np.uint8)).save(O+k+'.webp',quality=80,method=6)
    n=cv2.resize(d['n'],(NS,NS),interpolation=cv2.INTER_AREA); v=n*2-1; v/=np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6); r=cv2.resize(d['r'],(NS,NS),interpolation=cv2.INTER_LINEAR)
    # red and green hold the relief, blue the gloss
    Image.fromarray((np.stack([v[...,0]*.5+.5,v[...,1]*.5+.5,r],-1).clip(0,1)*255+.5).astype(np.uint8)).save(O+k+'-n.webp',quality=78,method=6)
    # join corners that share point and picture place
    lv,uv,tri=d['lv'],d['uv'],d['tri']; key=np.concatenate([lv[:,None].astype(np.int64),np.round(uv*8192).astype(np.int64)],1); _,idx,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); co=d['co'][lv[idx]]; vn=d['vn'][lv[idx]]; u=uv[idx]; T=inv[tri]
    # order the corners as they are used
    o=[];seen={}
    for i in T.ravel():
        if i not in seen: seen[i]=len(o); o.append(i)
    o=np.array(o); T=np.array([seen[i] for i in T.ravel()],np.uint16); co,vn,u=co[o],vn[o],u[o]
    co=np.stack([co[:,0],co[:,2],-co[:,1]],1); vn=np.stack([vn[:,0],vn[:,2],-vn[:,1]],1)
    P=np.round(co/4*32767).astype(np.int16); Nn=np.round(vn*127).astype(np.int8); U=np.round(np.clip(u,0,1)*65535).astype(np.uint16); b=struct.pack('<II',len(P),len(T))+P.tobytes()+U.tobytes()+T.tobytes()+Nn.tobytes(); open(O+k+'.bin','wb').write(b)
    z=[os.path.getsize(O+k+e) for e in ('.webp','-n.webp','.bin')]; tot+=sum(z); print(k,len(P),len(T)//3,[x//1024 for x in z])
print('total KB',tot//1024)
