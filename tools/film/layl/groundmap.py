import numpy as np, cv2
from scipy.ndimage import gaussian_filter as gf, map_coordinates
X0,X1,Y0,Y1=-4.5,4.5,-6.5,2.5; R=1800; E=np.load('ground_d.npy'); C=np.load('ground_c.npy'); s=lambda x,y:((x-X0)/(X1-X0)*R,(y-Y0)/(Y1-Y0)*R)
EL,AZ=np.radians(27),np.radians(24); BX,CX=1.02,-1.18
yy,xx=np.mgrid[0:R,0:R]; gx=(xx+.5)/R*(X1-X0)+X0; gy=(yy+.5)/R*(Y1-Y0)+Y0
bottle=((gx-BX)*np.cos(AZ)-gy*np.sin(AZ)>-1.0) # the part of the picture that belongs to the bottle
S=(1-E[...,0])*bottle
# along the shadow: u runs away from the bottle, v across
u=-(gx-BX)*np.sin(AZ)-gy*np.cos(AZ); v=(gx-BX)*np.cos(AZ)-gy*np.sin(AZ)
amber=np.array([1.25,.50,.03]); hot=np.array([1.4,.80,.12])
rng=np.random.default_rng(4)
def noise(k,sd): return gf(rng.normal(0,1,(R,R)),k)*k*3.5*sd
wob=noise(26,1.); rip=noise(9,1.)
caus=np.abs(np.sin((u*3.1+wob*1.5+v*1.2)))**7*.9+np.abs(np.sin((v*4.2-wob*1.9+u*.7)))**9*.7 # threads of light, as in water
fall=np.exp(-np.clip(u-.5,0,9)*.23)
A=S[...,None]*(amber*(1.05*fall)[...,None]+hot*(caus*.75*fall)[...,None])
stem=(u>2.42) # head and ring stay dark, only a little warm light
A*=np.where(stem,.10,1.)[...,None]
C2=np.clip(C,0,3.2)*bottle[...,None]*np.array([1.05,.92,.75])
# the word, written by the light: lies in the shadow, readable from the front
w=cv2.imread('word.png',0).astype(np.float32)/255; ys,xs=np.where(w>.5); w=w[ys.min():ys.max()+1,xs.min():xs.max()+1]; H,W=w.shape
np.save('w.npy',w); wd=.93; hg=1.34; uc=1.60
px=(v+wd/2)/wd*W+rip*3.; py=(u-(uc-hg/2))/hg*H+wob*2.5; m=map_coordinates(w,[py,px],order=1,mode='constant'); m1=gf(m,2.0); m2=gf(m,14)
WL=(m1[...,None]*np.array([1.9,1.55,.80])*1.5+m2[...,None]*amber*.5)
G=E+A+C2*.75+WL; G=G.astype(np.float32); np.save('ground.npy',G); T=(np.clip(G[::-1]*.5,0,1)**(1/2.2)*255).astype(np.uint8); cv2.imwrite('ground.png',T[300:1300,300:1500,::-1]); cv2.imwrite('ground.exr',G[...,::-1]) if 0 else None
