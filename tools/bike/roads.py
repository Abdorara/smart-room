# photos of the ground -> square pictures without a seam (the cut follows the path where both sides differ least)
import numpy as np, cv2, sys
def seam(im, ov):  # makes the picture repeat in x
    h,w,_=im.shape; a=im[:,:ov].astype(np.float32); b=im[:,w-ov:].astype(np.float32); e=((cv2.GaussianBlur(a,(0,0),2)-cv2.GaussianBlur(b,(0,0),2))**2).sum(2)
    c=e.copy()
    for y in range(1,h):
        p=np.pad(c[y-1],1,constant_values=1e18); c[y]+=np.minimum(np.minimum(p[:-2],p[1:-1]),p[2:])
    x=int(c[-1,20:-20].argmin())+20; m=np.zeros((h,ov),np.float32)
    for y in range(h-1,-1,-1):
        m[y,x:]=1
        if y: lo=max(8,x-1); hi=min(ov-8,x+2); x=lo+int(c[y-1,lo:hi].argmin())
    m=cv2.GaussianBlur(m,(0,0),1.6)[...,None]; out=im[:,ov:].astype(np.float32).copy() if 0 else im[:,:w-ov].astype(np.float32).copy()
    out[:,:ov]=b*(1-m)+a*m   # left edge continues the right edge
    return np.clip(out,0,255).astype(np.uint8)
def even(im,k=.8):  # takes large shades of light out
    f=im.astype(np.float32); g=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(260,int(260*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA),(0,0),29,borderType=cv2.BORDER_REFLECT),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC); return np.clip(f*(1-k+k*f.mean((0,1))/g),0,255).astype(np.uint8)
S=1536
def done(n,im):
    im=cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA); cv2.imwrite(f'tile_{n}.png',im); t=np.tile(cv2.resize(im,(400,400),interpolation=cv2.INTER_AREA),(2,2,1)); return t
R=lambda n: cv2.imread(f'src/{n}.jpg')
T=[]
p=even(R('pavers'),.5); p=p[172:1538]; h=p.shape[0]           # five rows of stones
# rows: cut in y on a joint, then a seam in x
p=p[:, :1366+260]; p=seam(p,260); T.append(done('pavers',p))
a=even(R('asphalt')); a=a[:1732,:1732]; a=seam(a,200); a=seam(a.transpose(1,0,2),200).transpose(1,0,2); T.append(done('asphalt',a))
l=even(R('leaves'),.5); l=l[:1732,:1732]; l=seam(l,240); l=seam(l.transpose(1,0,2),240).transpose(1,0,2); T.append(done('leaves',l))
s=even(R('stones'),.6); s=s[:1150,1620:2960]; s=seam(s,190); s=seam(s.transpose(1,0,2),190).transpose(1,0,2); s=s[:,:] ; T.append(done('stones',s))
w=even(R('planks'),.5); w=w[:1404, 1130:1130+1404+166] ; w=seam(w,83) ; w=w[:,:]; T.append(done('planks',w))
cv2.imwrite('tiles.jpg',np.hstack(T)[:, :],[1,82])
