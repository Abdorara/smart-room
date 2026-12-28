# The last: the body on which every panel of the sneaker lies. One smooth implicit function, millimetres, x from heel to toe, y to the outer side, z up.
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d
def spl(pts, s=6.):
    x,y=np.array(pts,float).T; g=np.arange(x[0]-60,x[-1]+60.01,1.); v=PchipInterpolator(x,y)(np.clip(g,x[0],x[-1])); lo=(y[1]-y[0])/(x[1]-x[0]); hi=(y[-1]-y[-2])/(x[-1]-x[-2])
    v=np.where(g<x[0],y[0]+(g-x[0])*lo*.6,np.where(g>x[-1],y[-1]+(g-x[-1])*hi*.6,v)); v=gaussian_filter1d(v,s); c=CubicSpline(g[::2],v[::2]); return lambda t:c(np.clip(t,g[0],g[-1]))
L=290.
h=spl([(0,205),(60,205),(84,192),(98,165),(110,140),(122,126.5),(135,118.5),(150,109.5),(165,100),(180,90.5),(195,82),(210,75),(225,69.6),(240,66.6),(255,64.6),(270,62.6),(290,59)],4.)
b=spl([(0,36.5),(30,36.5),(60,36.6),(90,36.8),(120,38.2),(150,41.6),(180,46.5),(205,49.2),(225,49.2),(245,48),(265,46.4),(290,45)],7.)
cb=spl([(0,0),(30,.4),(60,1.4),(90,3.0),(120,5.0),(150,6.2),(180,5),(205,2.8),(225,.6),(245,-2.4),(265,-5.2),(290,-8)],7.)
cr=spl([(0,0),(60,.6),(100,.5),(130,-.5),(160,-1.8),(190,-3.2),(220,-4.6),(250,-6.2),(290,-8)],7.)
nz=spl([(0,2.0),(90,2.0),(120,1.95),(150,1.9),(180,2.0),(210,2.25),(240,2.5),(265,2.5),(290,2.4)],8.)
xb=spl([(0,6),(18,3.4),(32,.8),(50,.4),(66,3),(80,6.4),(94,8.2),(106,7.2),(130,6),(200,6)],4.)
Z0=31.
def F(p):
    x,y,z=p[...,0],p[...,1],p[...,2]
    r=np.clip(1-x/100.,0,1); r=r*r*(3-2*r); x=x-xb(z)*r
    H=h(x); B=b(x); Zu=np.clip((z-Z0)/(H-Z0),0,3); up=Zu**nz(x); dn=(np.clip(Z0-z,0,60)/46.)**2*.5
    Xt=np.clip((x-204)/(L-204),0,2)**2.35; Xh=np.clip((42-x)/42.,0,2)**2.15
    k=np.clip(Zu,0,1); k=k*k*(3-2*k); c=cb(x)*(1-k)+cr(x)*k
    return (B*B*(1-Xt-Xh-up-dn)-(y-c)**2)/(2*B)
def grad(p,e=.05):
    g=np.empty(p.shape)
    for i in range(3):
        d=np.zeros(3); d[i]=e; g[...,i]=(F(p+d)-F(p-d))/(2*e)
    return g
def nrm(p):
    g=-grad(p); return g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-9)
def proj(p,n=6):
    p=np.array(p,float)
    for _ in range(n):
        g=grad(p); f=F(p); g2=np.maximum((g*g).sum(-1),.02); st=(f/g2)[...,None]*g; l=np.linalg.norm(st,axis=-1,keepdims=True); p=p-st*np.minimum(1,4/np.maximum(l,1e-9))
    return p
def ridge(x): return cr(x)
def girth(p): # how far over the instep, from the middle line, in mm
    x,y,z=p[...,0],p[...,1],p[...,2]; k=np.clip((z-Z0)/(h(x)-Z0),0,1); k=k*k*(3-2*k); c=cb(x)*(1-k)+cr(x)*k
    return np.hypot(y-c,1.08*np.maximum(h(x)-z,0))
def mesh(st=1.):
    from skimage.measure import marching_cubes
    ax=[np.arange(-6,298,st),np.arange(-62,62,st),np.arange(14,176,st)]
    G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(float); V,T,_,_=marching_cubes(F(G),0.,spacing=(st,)*3,gradient_direction='descent'); V=V+[a[0] for a in ax]
    return proj(V,3),T
