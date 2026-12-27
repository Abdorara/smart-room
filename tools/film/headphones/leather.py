# tileable leather grain: height map from a wrapped Voronoi + soft waves
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from PIL import Image
rng=np.random.default_rng(4); N=1024; n=34
g=np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1).reshape(-1,2)+.5+rng.uniform(-.42,.42,(n*n,2)); g/=n
P=np.concatenate([g+[i,j] for i in (-1,0,1) for j in (-1,0,1)]); y,x=np.mgrid[0:N,0:N]/N
def w(k,s): 
    r=np.zeros((N,N))
    for _ in range(7): a,b=rng.integers(1,k,2); r+=np.sin(2*np.pi*(a*x+b*y)+rng.uniform(0,6))*s
    return r
q=np.stack([(x+w(9,.0011)).ravel(),(y+w(9,.0011)).ravel()],-1); d,_=cKDTree(P).query(q,k=2); e=((d[:,1]-d[:,0]).reshape(N,N)*n)
h=np.clip(e/.30,0,1); h=h*h*(3-2*h); h=h*.8+.2*gaussian_filter(rng.random((N,N)),1.4,mode='wrap')*1.0
lo=gaussian_filter(rng.random((N,N)),40,mode='wrap'); lo=(lo-lo.min())/(lo.max()-lo.min())
Image.fromarray((np.clip(h,0,1)*255).astype('uint8')).save('lea.png'); Image.fromarray((lo*255).astype('uint8')).resize((256,256)).save('leal.png')
