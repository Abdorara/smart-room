import cv2,numpy as np
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates
rng=np.random.default_rng(4)
trio=cv2.imread('src/trio.jpg'); blood=cv2.imread('src/blood.jpg'); lime=cv2.imread('src/lime.jpg')
def pick(img,x0,x1,name,S=1100,inset=.968,rot=0):
    im=img[:,x0:x1]; hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); m=((im.min(2)<236)|(hsv[...,1]>28)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8))
    n,l,st,ce=cv2.connectedComponentsWithStats(m); k=1+np.argmax(st[1:,4]); m=(l==k).astype(np.uint8)
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(c,key=len)[:,0].astype(float)
    (cx,cy)=(c[:,0].mean(),c[:,1].mean()); a=np.arctan2(c[:,1]-cy,c[:,0]-cx); r=np.hypot(c[:,1]-cy,c[:,0]-cx)
    A=np.linspace(-np.pi,np.pi,1441); o=np.argsort(a); R=np.interp(A,a[o],r[o],period=2*np.pi); R=gaussian_filter1d(R,7,mode='wrap')
    y,x=np.mgrid[0:S,0:S]; u=(x-S/2+.5)/(S/2*.97); v=(y-S/2+.5)/(S/2*.97); rr=np.minimum(np.hypot(u,v),1.0); th=np.arctan2(v,u); th2=np.angle(np.exp(1j*(th+rot)))
    q=np.interp(th2,A,R)*rr*inset; mx=(cx+q*np.cos(th2)).astype(np.float32); my=(cy+q*np.sin(th2)).astype(np.float32)
    sc=r.mean()*2/S; src=cv2.GaussianBlur(im,(0,0),max(.01,.35*sc)) if sc>1.2 else im
    out=cv2.remap(src,mx,my,cv2.INTER_CUBIC if sc<1.2 else cv2.INTER_AREA if False else cv2.INTER_LINEAR)
    print(name,'diam',round(r.mean()*2),'min/max',round(r.min()/r.mean(),3),round(r.max()/r.mean(),3)); return out
F={'orange':pick(trio,0,1430,'orange'),'lemon':pick(trio,1430,2640,'lemon'),'ruby':pick(trio,2640,4096,'ruby'),'moro':pick(blood,2630,4096,'moro',inset=.955),'lime':pick(lime,0,2600,'lime')}
def grade(im,sat=1,val=1,gam=1):
    h=cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(float); h[...,1]=np.clip(h[...,1]*sat,0,255); h[...,2]=np.clip(255*(h[...,2]/255)**gam*val,0,255); return cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR)
F['moro']=grade(F['moro'],1.05,1.12,.86)
S=1024
for k,im in F.items():
    im=cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA); cv2.imwrite(f'site/{k}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,84]); cv2.imwrite(f'src/face-{k}.png',im)
    g=im.astype(float).min(2) if k!='moro' else im.astype(float).max(2); hp=g-gaussian_filter(g,26); hp=np.clip(128+hp*1.1,0,255); hp=gaussian_filter(hp,1.0)
    cv2.imwrite(f'src/bump-{k}.png',hp.astype(np.uint8))
B=np.zeros((512,512*5),np.uint8)
for i,k in enumerate(['orange','moro','ruby','lemon','lime']): cv2.imwrite(f'site/{k}-b.webp',cv2.resize(cv2.imread(f'src/bump-{k}.png',0),(512,512),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,70])
# peel: tileable pores (glands), height map in one grey picture
N=512; pts=[]; 
def far(p,q,d): e=np.abs(p-q); e=np.minimum(e,N-e); return (e*e).sum(1).min()>d*d
P=np.empty((0,2)); tries=0
while len(P)<560 and tries<60000:
    tries+=1; c=rng.random(2)*N
    if len(P)==0 or far(P,c,14.5): P=np.vstack([P,c])
yy,xx=np.mgrid[0:N,0:N]; h=np.zeros((N,N)); 
for (px,py) in P:
    dx=np.abs(xx-px); dx=np.minimum(dx,N-dx); dy=np.abs(yy-py); dy=np.minimum(dy,N-dy); s=rng.uniform(3.6,6.2); h-=rng.uniform(.55,1)*np.exp(-(dx*dx+dy*dy)/(2*s*s))
f=np.fft.fftfreq(N); fx,fy=np.meshgrid(f,f); w=1/(1e-3+np.hypot(fx,fy)*60)**1.6; nz=np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(N,N)))*w)); nz=(nz-nz.mean())/nz.std()
h=gaussian_filter(h,1,mode='wrap')+nz*.11; h=(h-h.min())/(h.max()-h.min()); cv2.imwrite('site/peel.webp',(h*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82]); print('pores',len(P))
bl=np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(N,N)))*(1/(1e-3+np.hypot(fx,fy)*30)**2.2))); bl=(bl-bl.min())/(bl.max()-bl.min()); cv2.imwrite('site/blush.webp',cv2.resize((bl*255).astype(np.uint8),(256,256),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,75])
b=cv2.imread('src/basket.jpg'); b=cv2.resize(b,(1300,int(b.shape[0]*1300/b.shape[1])),interpolation=cv2.INTER_AREA); cv2.imwrite('site/basket.jpg',b,[cv2.IMWRITE_JPEG_QUALITY,80])
cv2.imwrite('out/faces.jpg',np.hstack([cv2.resize(cv2.imread(f'src/face-{k}.png'),(420,420)) for k in F]+[cv2.cvtColor(cv2.resize((h*255).astype(np.uint8),(420,420)),cv2.COLOR_GRAY2BGR)]))
