import numpy as np
# the loaf as one smooth function. x along the axis (-1..1)*L, y width, z up. All sizes in units of the width W=1
ZC=.36; N1=2.15; N2=2.9
def prof(t,p,q):
    return np.clip(1-np.abs(t)**p,0,1)**(1/q)
def section(a):
    """a: angle 0..2pi, 0 = right (+y), pi/2 = top. returns unit (y,z) with half width 1 and height 1"""
    c,s=np.cos(a),np.sin(a)
    n=np.where(s>=0,N1,N2); 
    y=np.sign(c)*np.abs(c)**(2/n); z=np.sign(s)*np.abs(s)**(2/n)
    return y, np.where(s>=0, ZC+(1-ZC)*z, ZC+ZC*z)
def points(t,a,P):
    L,W,H,pw,qw,ph,qh=P
    y,z=section(a); w=prof(t,pw,qw); h=prof(t,ph,qh)
    lift=H*.30*(1-h)*0.55   # the ends rise a little from the table
    return np.stack([t*L, y*W*w, lift+z*H*h*1.0 - 0*t],-1)
def cam(th,az,D):
    # azimuth az: angle between the view and the axis of the loaf
    d=np.array([np.cos(th)*np.cos(az),np.cos(th)*np.sin(az),np.sin(th)])
    r=np.array([-np.sin(az),np.cos(az),0]); u=np.cross(d,r)
    return d*D, np.stack([r,u,-d])
def project(X,th,az,D,f,cx,cy,tgt=(0,0,.35)):
    C,R=cam(th,az,D); q=(X-np.array(tgt)-C)@R.T
    return np.stack([cx+f*q[...,0]/q[...,2], cy-f*q[...,1]/q[...,2]],-1), q[...,2]
