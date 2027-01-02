import numpy as np, cv2, sys
from scipy.optimize import least_squares
sys.path.insert(0,'loaf'); from shape import *
def mask(f):
    im=cv2.imread(f); im=cv2.resize(im,(2000,1333),interpolation=cv2.INTER_AREA)
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); m=((hsv[...,1]>70)|(hsv[...,2]<110)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    n,l,s,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(s[1:,4]); return (l==k).astype(np.uint8)
m=mask('src/whole.jpg'); print('mask box',cv2.boundingRect(m))
ys,xs=np.nonzero(m); pts=np.stack([xs,ys],-1)[::7].astype(float)
A=np.linspace(0,2*np.pi,72,endpoint=False); dirs=np.stack([np.cos(A),np.sin(A)],-1); sup=(pts@dirs.T).max(0)
face=np.array([(760,895),(880,860),(1100,785),(1330,695),(1385,640),(1405,545),(1390,500),(1330,455),(1230,432),(1130,428),(1040,455),(960,510),(880,590),(820,690),(770,790),(745,860)],float)
supf=(face@dirs.T).max(0)
t,a=np.meshgrid(np.linspace(-1,1,61)**1,np.linspace(0,2*np.pi,64,endpoint=False)); t=np.sin(t*np.pi/2)
def unpack(v):
    P=(v[0],1.,v[1],v[2],v[3],v[4],v[5]); return P
def res(v):
    P=unpack(v); X=points(t,a,P).reshape(-1,3)
    p,_=project(X,v[6],v[7],v[8],v[9]*v[8],v[10],v[11]); r=(p@dirs.T).max(0)-sup
    # the cut picture: another position, the same camera height
    Xf=points(np.full(64,v[12]),np.linspace(0,2*np.pi,64,endpoint=False),P)
    q,_=project(Xf,v[6],v[13],v[8],v[9]*v[8],v[14],v[15]); r2=(q@dirs.T).max(0)-supf
    pri=np.array([(v[1]-1.08)*300,(v[2]-2.3)*25,(v[3]-2)*25,(v[4]-2.6)*25,(v[5]-2.2)*25,(v[8]-9)*6,(v[6]-.52)*150])
    return np.concatenate([r,r2*.7,pri])
best=None
for az in (-.5,-.7,-.9):
    v0=[1.45,1.08,2.3,2,2.6,2.2,.52,az,9,370,1000,680,.5,az,900,600]
    lo=[1.0,.8,1.6,1.3,1.6,1.3,.3,-1.3,5,200,700,300,.0,-1.3,300,100]; hi=[2.4,1.4,4,4,5,4,.9,-.2,20,800,1300,1000,.95,-.2,1300,1000]
    o=least_squares(res,v0,bounds=(lo,hi),x_scale=np.abs(v0),loss='soft_l1',f_scale=6)
    print(az,round(o.cost,1),np.round(o.x,3), 'mean err',np.abs(o.fun[:72]).mean().round(1),np.abs(o.fun[72:144]).mean().round(1))
    if best is None or o.cost<best.cost: best=o
np.save('loaf/fit.npy',best.x)
im=cv2.resize(cv2.imread('src/whole.jpg'),(2000,1333)); v=best.x; P=unpack(v)
def line(im,X,ca,col):
    p,_=project(X,*ca); cv2.polylines(im,[p.astype(int).reshape(-1,1,2)],False,col,2,cv2.LINE_AA)
ca=(v[6],v[7],v[8],v[9]*v[8],v[10],v[11]); aa=np.linspace(0,2*np.pi,100)
for tt in np.linspace(-.98,.98,13): line(im,points(np.full(100,tt),aa,P),ca,(255,80,0))
for aaa in np.linspace(0,np.pi,7): line(im,points(np.linspace(-1,1,100),np.full(100,aaa),P),ca,(0,200,0))
im2=cv2.resize(cv2.imread('src/cut.jpg'),(2000,1333)); line(im2,points(np.full(100,v[12]),aa,P),(v[6],v[13],v[8],v[9]*v[8],v[14],v[15]),(255,80,0))
cv2.imwrite('loaf/fit.jpg',cv2.resize(np.hstack([im,im2]),(1400,467)))
