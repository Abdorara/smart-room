# Tileable height pictures: pebbled leather, spacer mesh of the tongue, braid of the laces, rubber grain
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter; from scipy.spatial import cKDTree
rg=np.random.default_rng(7)
def save(a,n): a=(a-np.percentile(a,.3))/(np.percentile(a,99.7)-np.percentile(a,.3)); Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(n)
def leather(N=1024,cells=1500): # cells of the grain with soft valleys, different sizes
    p=rg.random((cells,2)); 
    for _ in range(3): # a little relaxation
        q=np.concatenate([p+[i,j] for i in(-1,0,1) for j in(-1,0,1)]); d,k=cKDTree(q).query(p,k=4); v=p-q[k[:,1]]; p=(p+v/np.maximum(d[:,1:2],1e-6)*.12/np.sqrt(cells))%1
    q=np.concatenate([p+[i,j] for i in(-1,0,1) for j in(-1,0,1)]); w=np.tile(rg.normal(0,.16/np.sqrt(cells),cells),9); y,x=np.mgrid[0:N,0:N]/N; wx=gaussian_filter(rg.normal(size=(N,N)),14,mode='wrap'); wy=gaussian_filter(rg.normal(size=(N,N)),14,mode='wrap'); wx/=wx.std(); wy/=wy.std(); g=np.stack([x+wx*.0035,y+wy*.0035],-1).reshape(-1,2)
    d,k=cKDTree(q).query(g,k=5); e=np.sort(d+w[k],1); r=(e[:,1]-e[:,0])*np.sqrt(cells); h=1-np.exp(-(r/.20)**1.15); h=h.reshape(N,N); big=gaussian_filter(rg.normal(size=(N,N)),26,mode='wrap'); fine=gaussian_filter(rg.normal(size=(N,N)),1.6,mode='wrap')
    return gaussian_filter(h,1.6,mode='wrap')+.10*big/big.std()+.035*fine/fine.std()
save(leather(),'tex/leather.png')
def mesh(N=512,n=8): # knitted spacer fabric: oval holes in staggered rows, threads around them
    y,x=np.mgrid[0:N,0:N]/N*n; r=np.floor(y); fx=(x+.5*(r%2))%1-.5; fy=y%1-.5; hole=((fx/.36)**2+(fy/.30)**2); h=np.clip(hole,0,2.2)**.5; th=.12*np.sin((x*9+y*2)*2*np.pi)*(hole>1); return gaussian_filter(h+th,2,mode='wrap')
save(mesh(),'tex/mesh.png')
def braid(W=256,H=512,n=6): # flat braid: V shaped threads, across 1, along one repeat
    y,x=np.mgrid[0:H,0:W]; u=x/W; v=y/H; k=n; c=np.floor(u*k); f=(u*k)%1; s=np.where(c%2==0,1,-1); t=(v*14+s*f*.8)%1; h=np.sqrt(np.clip(1-((t-.5)/.5)**2,0,1))*np.sqrt(np.clip(1-((f-.5)/.56)**2,0,1)); return gaussian_filter(h,(2,1.5),mode='wrap')
save(braid(),'tex/braid.png')
def grain(N=512): a=gaussian_filter(rg.normal(size=(N,N)),1.5,mode='wrap'); b=gaussian_filter(rg.normal(size=(N,N)),5,mode='wrap'); return a/a.std()+.7*b/b.std()
save(grain(),'tex/grain.png')
