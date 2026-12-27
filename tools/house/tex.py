import numpy as np, cv2, os
os.makedirs('site',exist_ok=True); rng=np.random.default_rng(3); N=512
def noise(s,seed=0,ax=(1,1)): # tileable
    r=np.random.default_rng(seed); g=r.normal(0,1,(N,N)); f=np.fft.fft2(g); y=np.fft.fftfreq(N)[:,None]*ax[0]*N; x=np.fft.fftfreq(N)[None]*ax[1]*N; k=np.exp(-(x*x+y*y)/(2*s*s)); o=np.fft.ifft2(f*k).real; return (o-o.mean())/o.std()
def hx(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def tiles(n,cols,grout,var,gw,seed):
    r=np.random.default_rng(seed); im=np.zeros((N,N,3)); c=N/n; yy,xx=np.mgrid[:N,:N]; i=(yy//c).astype(int)%n; j=(xx//c).astype(int)%n; pal=np.array([hx(q) for q in cols]); idx=r.integers(0,len(cols),(n,n)); t=r.normal(0,var,(n,n,1)); im=(pal[idx]+t*np.ones(3)*255)[i,j]
    im+=noise(30,seed)[...,None]*3+noise(120,seed+1)[...,None]*2.5; dx=np.minimum(xx%c,c-1-xx%c); dy=np.minimum(yy%c,c-1-yy%c); d=np.minimum(dx,dy); g=np.clip((gw-d)/1.2+.5,0,1)[...,None]; return im*(1-g)+hx(grout)*g
def oak():
    n=14; c=N/n; r=np.random.default_rng(8); yy,xx=np.mgrid[:N,:N]; j=(xx//c).astype(int)%n; off=r.integers(0,N,n)[j]; k=(((yy+off)%N)//(N/2)).astype(int); base=hx('#cda06a')+(r.normal(0,1,(n,2))[j,k])[...,None]*np.array([13,12,10]); gr=noise(60,4,(.05,1))*5+noise(140,5,(.04,1))*4; im=base+gr[...,None]*np.array([1,.95,.8]); d=np.minimum(xx%c,c-1-xx%c); e=((yy+off)%(N/2)); s=np.maximum(np.clip(1.1-d,0,1),np.clip(1.1-np.minimum(e,N/2-1-e),0,1))[...,None]; return im*(1-s*.45)
def terrazzo():
    im=np.ones((N,N,3))*hx('#e4dccf'); r=np.random.default_rng(6)
    for _ in range(900):
        x,y=r.integers(0,N,2); s=r.uniform(2.2,7); a=r.uniform(0,6.3); m=r.integers(4,7); p=np.array([[x+s*r.uniform(.6,1.1)*np.cos(a+6.283*i/m),y+s*r.uniform(.5,1)*np.sin(a+6.283*i/m)] for i in range(m)]); col=hx(['#c98b6b','#8f9a94','#f7f3ea','#b7a58d','#6f7d86','#d8b48a'][r.integers(6)])
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                if -9<x+ox<N+9 and -9<y+oy<N+9: cv2.fillPoly(im,[np.round((p+[ox,oy])*16).astype(np.int32)],col.tolist(),cv2.LINE_AA,4)
    return im+noise(100,2)[...,None]*2
def speck(b,c1,c2,seed): a=noise(14,seed); d=noise(90,seed+1); e=noise(220,seed+2); return hx(b)+(a*5+d*7)[...,None]+np.clip(e-1.3,0,2)[...,None]*(hx(c1)-hx(b))*.6+np.clip(-e-1.3,0,2)[...,None]*(hx(c2)-hx(b))*.6
T=[('oak',oak(),1.96),('terra',tiles(4,['#cf7a55','#c9704b','#d5835d','#c36845'],'#e6d5c1',.018,2.2,1),1.6),('green',tiles(8,['#5fa08a','#4f917b','#6dae97','#458571','#78b7a1'],'#e9efe6',.02,1.5,2),1.2),('blue',tiles(8,['#5b95c6','#4a84b8','#6fa6d2','#3f77aa'],'#eaf1f5',.02,1.5,3),1.0),('terrazzo',terrazzo(),1.3),('grass',speck('#8ea552','#b9c874','#66803a',21),1.7),('cork',speck('#bd9163','#e0bb8c','#7c5532',31),1.4),('paving',speck('#d2cabb','#e6e0d4','#b3a995',41),2.2)]
sh=np.vstack([np.clip(t[1],0,255) for t in T]).astype(np.uint8)
from PIL import Image
Image.fromarray(sh).save('site/floors.webp',quality=82,method=6); print(os.path.getsize('site/floors.webp'),[ (t[0],t[2]) for t in T])
Image.fromarray(np.hstack([np.clip(t[1],0,255) for t in T]).astype(np.uint8)).resize((2048,256)).save('tex.jpg')
