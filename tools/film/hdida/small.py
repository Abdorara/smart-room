import numpy as np, math
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G
rng=np.random.default_rng(4)
def per(n,s,o=5,p=.6):  # noise that repeats
    a=0
    f=np.fft.fftfreq(n)*n; k=np.hypot(*np.meshgrid(f,f)); z=np.fft.fft2(rng.standard_normal((n,n))); return z,k
def band(n,lo,b): z,k=per(n,0); w=np.where(k<lo,0,1/np.maximum(k,1)**b); a=np.real(np.fft.ifft2(z*w)); return a/a.std()
def nrm(h,f,scale): gy,gx=np.gradient(np.pad(h,2,mode='wrap')); gx=gx[2:-2,2:-2]*scale; gy=gy[2:-2,2:-2]*scale; l=np.sqrt(gx*gx+gy*gy+1); Image.fromarray((np.stack([-gx/l,gy/l,1/l],-1)*127.5+127.5).astype(np.uint8)).save(f,quality=92)
# knurling: small pyramids
n=128; y,x=np.mgrid[0:n,0:n]/n; a=(x+y)%1; b=(x-y)%1; h=np.minimum(np.minimum(a,1-a)*2,np.minimum(b,1-b)*2); h=np.minimum(h*1.35,1); nrm(G(h,1,mode='wrap')*n*.16,'site/hdida/knurl.webp',1)
nrm(band(256,3,.9)*.35+band(256,20,.3)*.35,'site/hdida/grain.webp',1)
# four puffs of chalk
N=256; out=np.zeros((512,512),np.float32); Y,X=np.mgrid[0:N,0:N]/N-.5; r=np.hypot(X,Y)*2
for i in range(4):
    q=band(N,1,1.55)*.62+band(N,6,1.0)*.38; e=r+.20*band(N,1,1.8); a=np.clip(1-e,0,1)**1.15*np.clip(.62+.42*q,0,1.4); a*=np.clip((1-r)*4,0,1); a=a/a.max()*.95; a*=1+.10*rng.standard_normal((N,N)); out[(i//2)*N:(i//2+1)*N,(i%2)*N:(i%2+1)*N]=np.clip(a,0,1)
Image.fromarray((out*255).astype(np.uint8)).convert('RGB').save('site/hdida/puff.webp',quality=88)
# the end of the bar
M=512; im=Image.new('RGB',(M,M),(14,14,15)); d=ImageDraw.Draw(im); d.ellipse([10,10,M-10,M-10],outline=(255,200,0),width=20); f=ImageFont.truetype('tex/any-900-150.ttf',76); d.text((M/2,M/2-6),'HDIDA',font=f,fill=(255,200,0),anchor='ms'); f=ImageFont.truetype('tex/any-700-120.ttf',54); d.text((M/2,M/2+66),'2.2 M',font=f,fill=(230,228,220),anchor='ms'); im.save('site/hdida/cap.webp',quality=88)
