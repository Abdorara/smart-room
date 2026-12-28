# Six Algerian sweets as dense meshes with a colour and a gloss for every point.
# Sides of the baklawa, the almond and the pistachio come from photographs (Adobe Stock).
import numpy as np, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
S='/home/claude/work/sn/src/'; K=2.048
def lin(c): c=np.asarray(c,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def rgb(*c): return np.array(c)/255.
def photo(n): return cv2.cvtColor(cv2.imread(S+n),cv2.COLOR_BGR2RGB).astype(np.float32)/255
# ---------- noise
_r=np.random.default_rng(7); _P=np.concatenate([_r.permutation(512)]*3); _G=_r.normal(size=(512,3)); _G/=np.linalg.norm(_G,axis=1,keepdims=True)
def noise(p):
    i=np.floor(p).astype(int); f=p-i; i&=511; u=f*f*f*(f*(f*6-15)+10); o=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                h=_P[_P[_P[i[...,0]+a]%512+i[...,1]+b]%512+i[...,2]+c]%512; g=_G[h]
                d=g[...,0]*(f[...,0]-a)+g[...,1]*(f[...,1]-b)+g[...,2]*(f[...,2]-c)
                o=o+d*(u[...,0] if a else 1-u[...,0])*(u[...,1] if b else 1-u[...,1])*(u[...,2] if c else 1-u[...,2])
    return o*1.6
def fbm(p,o=5,g=.5,l=2.03):
    s=0;a=1
    for k in range(o): s=s+a*noise(p+k*17.3); p=p*l; a*=g
    return s
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): t=np.asarray(t)[...,None]; return a*(1-t)+b*t
# ---------- mesh helpers: grids of points
def grid(n,m,wrap=False):
    i=np.arange(n-1)[:,None]; j=np.arange(m if wrap else m-1)[None]; j2=(j+1)%m
    a=i*m+j; b=i*m+j2; return np.stack([a,b,b+m,a+m],-1).reshape(-1,4)
def nrm(P,wrap=False):
    if wrap: dv=np.roll(P,-1,1)-np.roll(P,1,1)
    else: dv=np.gradient(P,axis=1)
    du=np.gradient(P,axis=0); n=np.cross(dv,du); l=np.linalg.norm(n,axis=-1,keepdims=True); return n/np.maximum(l,1e-9)
class M:
    def __init__(s): s.v=[];s.f=[];s.c=[];s.g=[];s.n=0
    def add(s,P,C,G,wrap=False,flip=False):
        n,m=P.shape[:2]; f=grid(n,m,wrap); q=P.reshape(-1,3); a,b,c,d=(q[f[:,i]] for i in range(4)); o=q.mean(0) if (n<200 and wrap) else np.array([0,0,.6])
        up=np.cross(b-a,c-a)[:,2].sum()>0; vol=np.einsum('ij,ij->i',a-o,np.cross(b-o,c-o)).sum()+np.einsum('ij,ij->i',a-o,np.cross(c-o,d-o)).sum(); flip=vol<0 if wrap else up==flip; f=f+s.n; s.v.append(P.reshape(-1,3)); s.f.append(f[:,::-1] if flip else f); s.c.append(np.broadcast_to(C,P.shape).reshape(-1,3)); s.g.append(np.broadcast_to(G,P.shape[:2]).reshape(-1)); s.n+=n*m
    def out(s): return np.concatenate(s.v),np.concatenate(s.f),np.clip(np.concatenate(s.c),0,1),np.clip(np.concatenate(s.g),0,1)
def ball(n=40,m=60):
    t=np.linspace(0,np.pi,n)[:,None]; p=np.linspace(0,2*np.pi,m,endpoint=False)[None]
    return np.stack([np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)*np.ones_like(p)],-1)
def rot(ax,ang):
    ax=np.asarray(ax,float); ax/=np.linalg.norm(ax); c,s=np.cos(ang),np.sin(ang); x,y,z=ax
    return np.array([[c+x*x*(1-c),x*y*(1-c)-z*s,x*z*(1-c)+y*s],[y*x*(1-c)+z*s,c+y*y*(1-c),y*z*(1-c)-x*s],[z*x*(1-c)-y*s,z*y*(1-c)+x*s,c+z*z*(1-c)]])
def samp(img,u,v):
    h,w=img.shape[:2]; return cv2.remap(img,(np.clip(u,0,1)*(w-1)).astype(np.float32),(np.clip(v,0,1)*(h-1)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def quad(img,q,w,h):
    H=cv2.getPerspectiveTransform(np.float32([[x*K,y*K] for x,y in q]),np.float32([[0,0],[w,0],[w,h],[0,h]])); return cv2.warpPerspective(img,H,(w,h),flags=cv2.INTER_AREA)
_c={}
def tex(k):
    if k in _c: return _c[k]
    if k=='bak':
        im=photo('bak.jpg'); f=lambda o,s,pts:[(o[0]+x/s,o[1]+y/s) for x,y in pts]
        qs=[f((380,520),2,[(85,165),(600,185),(690,445),(112,476)]),f((1390,460),2.54,[(240,140),(862,100),(845,380),(195,452)]),f((420,820),2.368,[(118,322),(478,570),(503,872),(48,600)]),f((460,310),2.474,[(22,205),(565,300),(552,650),(36,478)])]
        r=[quad(im,q,760,420) for q in qs]; top=quad(im,f((460,310),2.474,[(232,62),(645,62),(560,262),(60,200)]),700,700); _c[k]=(r,top)
    if k=='alm':
        im=photo('almond.jpg'); a=np.array([650,708.]);b=np.array([938,1140.]); d=b-a; L=np.linalg.norm(d); d/=L; n=np.array([-d[1],d[0]]); w=150; c0=a+d*10; c1=b-d*14
        o=n*42; _c[k]=quad(im,[c0-n*w+o,c1-n*w+o,c1+n*w+o,c0+n*w+o],900,440)
    if k=='pist': _c[k]=photo('pist.jpg')[int(330*K):int(1050*K),int(620*K):int(1480*K)]
    if k=='blanch': _c[k]=photo('blanch.jpg')
    return _c[k]
def almond(m,at,R,L=2.0,W=1.22,T=.62,blan=False):
    n1,n2=130,170; t=np.linspace(-1,1,n1)[:,None]; p=np.linspace(0,2*np.pi,n2,endpoint=False)[None]; q=(t+1)/2
    w=np.sqrt(np.clip(1-np.abs(t)**2.2,0,1))*(1-.30*ss(.1,1,t))*(1+.0*t); w=w*(1-.10*ss(.6,1,t)); y=w*np.cos(p); z=w*np.sin(p); x=t*np.ones_like(p)
    P=np.stack([x*L/2,y*W/2,z*T/2],-1); C=samp(tex('alm'),(x*.95+1)/2,((np.sign(np.cos(p))*np.abs(np.cos(p))**1.0*np.clip(w,.0,1)*.86*np.where(np.abs(t)>.8,.92,1))+1)/2); lum=C.mean(-1); lum=lum-gaussian_filter(lum,(6,6)); N=nrm(P,True); P=P+N*(lum*.10+.012*noise(P*5))[...,None]
    if blan: g=C.mean(-1,keepdims=True); C=np.clip(rgb(240,205,150)*(.55+.9*(g-g.mean())+.42),0,1)
    m.add(P@np.asarray(R).T+at,C,.30,True)
def chips(m,pts,nrmv,size,seed=0,tall=.8):
    r=np.random.default_rng(seed); im=tex('pist'); b=ball(9,12)
    for p,n,s in zip(pts,nrmv,size):
        q=b*np.array([1,r.uniform(.55,.95),r.uniform(.45,tall)]); 
        for _ in range(5):
            a=r.normal(size=3); a/=np.linalg.norm(a); d=r.uniform(.42,.75); h=(q@a)-d; q=q-np.maximum(h,0)[...,None]*a
        q=q+.05*noise(q*2.4+r.uniform(0,99))[...,None]*b; A=rot(r.normal(size=3),r.uniform(0,6.28)); u,v=r.uniform(.03,.92),r.uniform(.03,.92); C=samp(im,u+.03*(b[...,0]+1),v+.03*(b[...,1]+1)); C=C*(.80+.3*r.random())
        C=mix(C,rgb(112,160,48),np.full(C.shape[:2],r.uniform(.0,.45))); m.add((q*s)@A.T+p+n*s*.32,C,.55,True)
def outline(pts,n=1200,rad=.25):
    # closed polygon with round corners, points at equal distances
    pts=np.asarray(pts,float); out=[]; k=len(pts)
    for i in range(k):
        a,b,c=pts[i-1],pts[i],pts[(i+1)%k]; d1=(a-b)/np.linalg.norm(a-b); d2=(c-b)/np.linalg.norm(c-b); t=np.linspace(0,1,24)[:,None]; p0=b+d1*rad; p2=b+d2*rad; out.append((1-t)**2*p0+2*t*(1-t)*b+t*t*p2)
    o=np.concatenate(out); o=np.vstack([o,o[:1]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; u=np.linspace(0,s[-1],n,endpoint=False); return np.stack([np.interp(u,s,o[:,0]),np.interp(u,s,o[:,1])],-1),u/s[-1]
def arc(pr,n):
    pr=np.asarray(pr,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; u=np.linspace(0,s[-1],n); return np.stack([np.interp(u,s,pr[:,0]),np.interp(u,s,pr[:,1])],-1)
# ---------- the sweets (centimetres, standing on z=0)
def baklawa():
    m=M(); A,B,H=2.42,1.62,1.95; O,u=outline([(A,0),(0,B),(-A,0),(0,-B)],1100,.22); T,top=tex('bak')
    pr=[(.0,0),(.97,0),(1,.05),(1,H-.28),(.985,H-.12),(.94,H-.02),(.86,H+.02),(0,H+.10)]; Q=arc(pr,560); f,z=Q[:,0:1],Q[:,1:2]
    P=np.stack([O[None,:,0]*f,O[None,:,1]*f,z*np.ones((1,len(O)))],-1); 
    k=(np.floor(((np.arctan2(O[:,1],O[:,0])/(2*np.pi))%1)*4)).astype(int)%4; e=((np.arctan2(O[:,1],O[:,0])/(np.pi/2))%1); 
    # distance along each side
    ends=[np.array([A,0]),np.array([0,B]),np.array([-A,0]),np.array([0,-B])]; al=np.zeros(len(O))
    for i in range(4): a,b=ends[i],ends[(i+1)%4]; d=b-a; s=k==i; al[s]=((O[s]-a)@d)/(d@d)
    side=np.zeros(P.shape); vv=np.broadcast_to(1-z/(H+.02),P.shape[:2])
    for i in range(4): s=k==i; side[:,s]=samp(T[i],np.broadcast_to(1-al[s],(P.shape[0],s.sum()))*.96+.02,vv[:,s]*.97+.02)
    uv=np.stack([P[...,0]/A*.5+P[...,1]/B*.5,P[...,1]/B*.5-P[...,0]/A*.5],-1)*.96/2*1.0+.5; tp=samp(top,uv[...,0],uv[...,1])
    w=ss(H-.20,H-.03,P[...,2])*1.0; C=mix(side,tp,w); g=C.mean(-1); hp=g-gaussian_filter(g,(14,14),mode=('nearest','wrap')); N=nrm(P,True)
    sd=(1-w)*ss(.02,.12,P[...,2]); lay=np.sin(P[...,2]*46+3.2*fbm(P*np.array([1.3,1.3,.4]),3))*ss(.62,.80,P[...,2]); lf=P[...,2]*17+2.6*fbm(P*np.array([.8,.8,.35]),4)+.9*np.sin(P[...,2]*9); lv=(lf%1); leaf=np.where(lv<.72,lv/.72,(1-lv)/.28); nut=np.exp(-((P[...,2]-.62)/.20)**2); d=gaussian_filter(hp,1.2)*.10*sd+sd*((.10*(leaf-.5)*(1-nut))*(.75+.9*noise(np.stack([P[...,0]*1.1,P[...,1]*1.1,np.floor(lf)*3.7],-1)))+.05*fbm(P*1.1,3)+nut*(.07*fbm(P*5,3,.6)-.05))+w*(.05*fbm(P*1.7+9,4)+.03*np.abs(noise(P*np.array([2.2,.8,1])+3))+.008*fbm(P*9,3))
    # leaves that stand out at the top edge
    d+=.07*sd*ss(H-.55,H-.2,P[...,2])*np.maximum(0,fbm(P*np.array([1.6,1.6,9]),3)); P=P+N*d[...,None]; P[...,2]=np.maximum(P[...,2],0)
    L=np.clip((g-.16)/.55+.10*noise(P*np.array([2,2,20])),0,1)*(1-.45*nut); pal=np.stack([np.interp(L,[0,.35,.7,1],[v/255 for v in x]) for x in ([88,186,232,252],[40,104,160,216],[14,34,72,146])],-1); C=mix(C,pal,(1-w)*.86); C=C*(1-sd*.42*(1-leaf)*(1-nut))[...,None]; tv=np.clip(.5+1.1*(g-.68)+.42*fbm(P*1.5+4,5,.6)-.28*ss(.78,1.02,np.abs(P[...,0])/A+np.abs(P[...,1])/B),0,1); tp2=np.stack([np.interp(tv,[0,.4,.75,1],[v/255 for v in x]) for x in ([150,206,232,248],[66,122,166,204],[18,38,74,122])],-1); C=mix(C,tp2,w*.85); C=mix(C,rgb(150,70,18),w*.35*ss(.1,.8,fbm(P*1.5+4,4)+.5*ss(.8,1.05,np.abs(P[...,0])/A+np.abs(P[...,1])/B))); C=mix(C,C*np.array([1.0,.90,.70]),(1-w)*.6); m.add(P,C,np.clip(.34-.12*w+.25*sd*(hp<-.02),.1,1),True)
    almond(m,np.array([0,0,H+.26]),rot([0,0,1],.0)@rot([1,0,0],.06),1.95,1.10,.66)
    r=np.random.default_rng(3); n=70; a=r.uniform(0,6.28,n); q=r.uniform(.50,.93,n); th=np.stack([np.cos(a),np.sin(a)],-1); R=1/(np.abs(th[:,0])/A+np.abs(th[:,1])/B); p=np.concatenate([th*(R*q)[:,None],np.full((n,1),H+.03)],1); chips(m,p,np.tile([0,0,1.],(n,1)),r.uniform(.035,.085,n),4)
    return m.out()
def makroud():
    m=M(); L,W,H=4.25,2.55,1.95; nt,np_=520,760; a=np.linspace(0,2*np.pi,np_,endpoint=False); ex=2.9; c,s=np.cos(a),np.sin(a); y=np.sign(c)*np.abs(c)**(2/ex)*W/2; z=np.sign(s)*np.abs(s)**(2/(2.5))*H/2; z=np.where(z<0,np.maximum(z*1.25,-H/2),z)
    sh=.42; t=np.linspace(-1,1,nt)[:,None]; tt=np.sign(t)*(1-(1-np.abs(t))**1.0); e=1-.10*ss(.86,1.0,np.abs(t))**2
    Y=y[None]*e; Z=z[None]*e; X=tt*L/2+sh*Y*1.0; P=np.stack([X,Y,Z+H/2],-1); N=nrm(P,True); N=N if (N[nt//2,np_//4,2]>0) else -N
    up=ss(.15,.7,N[...,2]); lx=P[...,0]-sh*P[...,1]; g1=np.abs(((lx+P[...,1]*1.15)/.92+.25)%1-.5)*.92; g2=np.abs(((lx-P[...,1]*1.15)/.92+.05)%1-.5)*.92; wob=.03*noise(P*3); gr=np.maximum(np.exp(-((g1+wob)/.055)**2),np.exp(-((g2-wob)/.055)**2))*up
    big=fbm(P*.9+3,3); gn=fbm(P*7,4,.62); fine=noise(P*22); pit=ss(.42,.75,noise(P*6.5+31)); d=.07*big-.085*gr+.020*gn+.008*fine-.035*pit; P=P+N*d[...,None]
    base,dk,lt=rgb(204,98,26),rgb(138,48,12),rgb(232,150,58); C=mix(np.broadcast_to(base,P.shape),dk,ss(-.1,.75,fbm(P*1.6+8,4)*1.2+.25*up)*.75); C=mix(C,lt,ss(.18,.7,gn+.5*fine)*.62); C=mix(C,rgb(92,30,8),np.clip(gr*.75+pit*.6,0,1)); C=mix(C,rgb(236,176,84),ss(.55,.8,noise(P*15+5))*.7)
    m.add(P,C,.26+.16*ss(-.2,.5,gn),True)
    for sg in (-1,1):
        nr=170; q=np.linspace(1,0,nr)[:,None]; i=0 if sg<0 else nt-1; ring=P[i]; cen=np.array([sg*L/2,0,H/2]); E=cen+(ring[None]-cen)*q[...,None]; E[...,0]=E[...,0]*1.0; n=np.array([sg*1.,-sh*sg,0]); n/=np.linalg.norm(n)
        ry=(E[...,1])/(W*.31); rz=(E[...,2]-H*.49)/(H*.27); r=np.sqrt(ry**2+rz**2)+.20*fbm(E*2.2+sg*5,3); da=1-ss(.93,1.06,r); gn=fbm(E*7+2,4,.62); d=.022*gn+.05*fbm(E*1.6,2)*(1-da)+da*(.05+.045*fbm(E*3.4+7,3))-.05*np.exp(-((r-1)/.07)**2); d=d*ss(0,.05,1-q); E=E+n*d[...,None]
        C=mix(np.broadcast_to(rgb(214,120,42),E.shape),dk,ss(.0,.8,fbm(E*2+1,3))*.55); C=mix(C,lt,ss(.15,.7,gn)*.6); C=mix(C,np.clip(rgb(44,22,12)*(1+.9*np.maximum(0,fbm(E*6,3)))[...,None],0,1),da); m.add(E,C,.36-.20*da,True,flip=sg<0)
    r=np.random.default_rng(8)
    return m.out()
def tcharek():
    m=M(); n1,n2=700,420; t=np.linspace(-1,1,n1)[:,None]; a=np.linspace(0,2*np.pi,n2,endpoint=False)[None]; ang=t*np.radians(118)+np.pi/2; Rc=1.38+.10*np.abs(t); w=.80*np.sqrt(np.clip(1-np.abs(t)**2.7,0,1))*(1-.28*np.abs(t)**1.5)+.02
    dr=np.cos(a); dz=np.sin(a); rr=Rc+w*dr; z=w*1.02*np.where(dz<0,dz*.80,dz); P=np.stack([rr*np.cos(ang),rr*np.sin(ang)-.42,z*np.ones_like(ang)],-1); P[...,2]+=.62; N=nrm(P,True); N=N if N[n1//2,n2//4,2]>0 else -N
    lum=fbm(P*2.1,4); cl=fbm(P*6.5+4,4,.6); fi=fbm(P*17,3,.7); 
    r=np.random.default_rng(5); V=cKDTree(r.uniform(-3,3,(420,3))); dd,_=V.query((P+.22*np.stack([noise(P*1.7),noise(P*1.7+20),noise(P*1.7+40)],-1)).reshape(-1,3),k=2); cr=(dd[:,1]-dd[:,0]).reshape(P.shape[:2]); ck=(1-ss(.012,.055,cr))*ss(.1,.5,fbm(P*1.0+12,2)+.18)
    d=.05*lum+.030*np.maximum(cl,-.2)+.014*fi-.07*ck; P=P+N*d[...,None]; P[...,2]=np.maximum(P[...,2],0)
    su=np.clip(1-ck*.85-ss(.35,-.35,N[...,2])*ss(-.35,.4,cl+.2)*.75-ss(.5,.9,-lum+.25*cl)*.45,0,1); C=mix(np.broadcast_to(rgb(214,164,100),P.shape),rgb(250,246,240),su); C=C*(1-.05*np.clip(fi,0,1))[...,None]; m.add(P,C,.92,True); return m.out()
def scallop(n,R,a,k,sharp=1.): th=np.linspace(0,2*np.pi,n,endpoint=False); s=np.abs(np.cos(k*th/2))**sharp; r=R-a+a*s; return np.stack([r*np.cos(th),r*np.sin(th)],-1),th,s
def petals(m,at,n,L,W,col,tilt=.45,ph=0,cup=.28,gl=.45):
    for i in range(n):
        t=np.linspace(0,1,46)[:,None]; s=np.linspace(-1,1,40)[None]; w=np.sin(np.pi*np.clip(t,0,1)**.72)**.75*W/2+.02; x=t*L*np.ones_like(s); y=s*w; z=cup*L*(t**1.6)+.22*W*s*s*np.sin(np.pi*t)-.05*W*np.exp(-(s*5)**2)*np.sin(np.pi*t); P=np.stack([x,y,z],-1); P=P+.012*noise(P*5+i)[...,None]; A=rot([0,0,1],ph+2*np.pi*i/n); C=mix(np.broadcast_to(col,P.shape),col*np.array([.96,.82,.84]),(1-ss(.0,.45,t))*np.ones_like(s))
        for off,fl in ((0,False),(-.035,True)): m.add((P+[0,0,off])@A.T+at,C,gl,flip=fl)
def pearl(m,at,r,col,g=.12): m.add(ball(20,30)*r+at,np.broadcast_to(col,(20,30,3)),g,True)
def mkhabez():
    m=M(); O,th,s=scallop(1100,2.12,.20,8,.62); H=1.62; pr=[(0,0),(.93,0),(.965,.05),(.97,.28),(1.0,.36),(1.025,.55),(1.02,.95),(.975,1.24),(.87,1.46),(.70,1.58),(.45,1.64),(0,1.67)]
    from scipy.interpolate import PchipInterpolator; q=np.array(pr); si=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; uu=np.linspace(0,si[-1],600); Q=arc(np.stack([PchipInterpolator(si,q[:,0])(uu),PchipInterpolator(si,q[:,1])(uu)],-1),560); f,z=Q[:,0:1],Q[:,1:2]
    kk=ss(.55,.97,f); sc=O[None]*kk[...,None]+(1-kk[...,None])*np.stack([np.cos(th),np.sin(th)],-1)[None]*2.0; P=np.stack([sc[...,0]*f,sc[...,1]*f,z*np.ones((1,len(O)))],-1); N=nrm(P,True)
    N=N if N[-40,0,2]>0 else -N; ed=.33+.09*fbm(np.stack([np.cos(th),np.sin(th),th*0],-1)*2.4,3)[None]; ic=ss(-.02,.05,z-ed); soft=.028*fbm(P*1.1,2)+.004*noise(P*7); bis=.03*fbm(P*6,4,.6); d=ic*(.035+soft)+(1-ic)*bis; P=P+N*d[...,None]; P[...,2]=np.maximum(P[...,2],0)
    C=mix(np.broadcast_to(rgb(224,170,104),P.shape)*(1+.35*fbm(P*6,4))[...,None],rgb(238,120,146),ic); C=mix(C,rgb(246,150,172),ic*ss(1.2,1.7,P[...,2])*.4); m.add(P,C,.17*ic+.8*(1-ic),True)
    top=np.array([0,0,1.70]); petals(m,top,6,1.02,.80,rgb(252,246,240),cup=.30); petals(m,top+[0,0,.05],5,.66,.55,rgb(255,250,244),ph=.4,cup=.62)
    r=np.random.default_rng(2)
    for i in range(9): a=i*2.4; q=.052*np.sqrt(i); pearl(m,top+[q*np.cos(a)*1.5,q*np.sin(a)*1.5,.22-.01*i],.062,rgb(222,164,58),.2)
    for i in range(8):
        a=2*np.pi*i/8; R=1.56; pearl(m,np.array([R*np.cos(a),R*np.sin(a),1.56]),.095,rgb(226,226,230),.10)
        a+=np.pi/8
        for j in range(3): pearl(m,np.array([(1.38+.13*j)*np.cos(a),(1.38+.13*j)*np.sin(a),1.655-.045*j]),.055-.006*j,rgb(255,250,246),.3)
    return m.out()
def dziriette():
    m=M(); n=1200; k=9; th=np.linspace(0,2*np.pi,n,endpoint=False); s=np.cos(k*th); wob=.05*np.sin(2*th+1)+.03*np.sin(5*th)
    pr=[(0,0),(1.20,0),(1.36,.06),(1.55,.45),(1.80,1.0),(2.05,1.52),(2.12,1.66),(2.09,1.735),(1.99,1.72),(1.86,1.45),(1.72,1.22),(1.4,1.18),(0,1.20)]; Q=arc(pr,620); rr,z=Q[:,0:1],Q[:,1:2]; idx=np.linspace(0,1,len(Q))[:,None]
    am=ss(.35,1.7,z)*ss(.9,1.5,rr); pin=np.sign(s)*np.abs(s)**.8; R=rr*(1+am*(.105*pin+wob*.5)); Z=z*(1+am*(.045*np.cos(k*th+.2)+.035*np.sin(3*th))); P=np.stack([R*np.cos(th),R*np.sin(th),Z*np.ones_like(R)],-1); N=nrm(P,True); gn=fbm(P*5,4,.6); bl=ss(.35,.7,noise(P*2.6+7)); P=P+N*(.02*gn+.035*bl)[...,None]; P[...,2]=np.maximum(P[...,2],0)
    C=mix(np.broadcast_to(rgb(238,203,146),P.shape),rgb(206,132,58),ss(1.35,1.74,P[...,2])*(.45+.5*ss(-.3,.4,gn))); C=mix(C,rgb(188,118,54),bl*.35); C=mix(C,rgb(250,226,178),ss(.2,.8,gn)*.35); m.add(P,C,.46,True)
    # almond filling with honey
    q=np.linspace(0,1,260)[:,None]; F=1.93*q; F=F*(1+q*(.07*np.cos(k*th)+wob*.4)); z=1.72+.34*(1-q**2.2)-.22*ss(.86,1,q); P=np.stack([F*np.cos(th),F*np.sin(th),z*np.ones_like(F)],-1); N=nrm(P,True); N=N if N[100,0,2]>0 else -N; gn=fbm(P*5.5+3,4,.62); P=P+N*(.05*fbm(P*1.5,2)+.035*gn)[...,None]; C=mix(np.broadcast_to(rgb(222,150,56),P.shape),rgb(246,196,104),ss(-.2,.6,gn)); C=mix(C,rgb(160,88,24),ss(.25,.8,-gn)*.6); m.add(P,C,.24,True,flip=True)
    r=np.random.default_rng(11); n=560; a=r.uniform(0,6.28,n); q=np.sqrt(r.uniform(.05,.80,n)); p=np.stack([1.85*q*np.cos(a),1.85*q*np.sin(a),1.75+.34*(1-q**2.2)],-1); chips(m,p,np.tile([0,0,1.],(n,1)),r.uniform(.06,.145,n),12)
    almond(m,np.array([0,0,2.36]),rot([0,0,1],.5)@rot([0,1,0],-.10),1.62,.96,.56); return m.out()
def ghribia():
    m=M(); n=1100; th=np.linspace(0,2*np.pi,n,endpoint=False); pr=[(0,0),(1.55,0),(1.86,.08),(2.03,.30),(2.08,.55),(2.0,.86),(1.78,1.18),(1.42,1.46),(.95,1.64),(.45,1.73),(0,1.75)]
    from scipy.interpolate import PchipInterpolator; q=np.array(pr); si=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; uu=np.linspace(0,si[-1],600); Q=arc(np.stack([PchipInterpolator(si,q[:,0])(uu),PchipInterpolator(si,q[:,1])(uu)],-1),560); rr,z=Q[:,0:1],Q[:,1:2]; w=1+.03*np.sin(3*th+.4)+.02*np.sin(5*th+2)
    P=np.stack([rr*np.cos(th)*w,rr*np.sin(th)*w,z*np.ones_like(th)[None]],-1); N=nrm(P,True); N=N if N[-40,0,2]>0 else -N
    r=np.random.default_rng(21); pts=r.normal(size=(34,3)); pts[:,2]=np.abs(pts[:,2]); pts/=np.linalg.norm(pts,axis=1,keepdims=True); V=cKDTree(pts*2); W=P*np.array([1,1,1.15]); W=W/np.maximum(np.linalg.norm(W,axis=-1,keepdims=True),.3)*2; W=W+.30*np.stack([noise(P*1.3),noise(P*1.3+20),noise(P*1.3+40)],-1)+.07*np.stack([noise(P*5),noise(P*5+20),noise(P*5+40)],-1); dd,ix=V.query(W.reshape(-1,3),k=2); cr=(dd[:,1]-dd[:,0]).reshape(P.shape[:2]); wd=.055+.10*np.maximum(0,noise(P*.9+3)+.1); ck=(1-ss(wd*.25,wd+.05,cr))*ss(.45,.95,P[...,2]); lift=(ix[:,0].reshape(cr.shape)*37%11)/11
    gn=fbm(P*8,4,.65); d=.04*fbm(P*1.1,2)+.010*gn+.004*noise(P*26)-.17*ck+.05*ss(0,.22,cr)*ss(.4,1,P[...,2])+.02*lift; P=P+N*d[...,None]; P[...,2]=np.maximum(P[...,2],0)
    C=mix(np.broadcast_to(rgb(226,180,112),P.shape),rgb(242,208,150),ss(-.3,.6,gn)); C=mix(C,rgb(196,130,62),ss(.35,.0,P[...,2])*.7+.0*gn); C=mix(C,rgb(250,226,176),ck*.55); C=mix(C,rgb(206,146,78),ss(.3,.8,fbm(P*1.8+5,3))*.45)
    cz=np.sqrt(P[...,0]**2+P[...,1]**2); ci=ss(.62,.18,cz+.22*fbm(P*3+9,4,.6))*ss(-.5,.3,noise(P*20)+.35*fbm(P*9,3)+.25-.5*ss(.2,.7,cz)); C=mix(C,rgb(120,58,20),ci*.92); m.add(P,C,.80,True); return m.out()
ALL=dict(baklawa=baklawa,makroud=makroud,tcharek=tcharek,mkhabez=mkhabez,dziriette=dziriette,ghribia=ghribia)
if __name__=='__main__':
    import sys,time
    for k in (sys.argv[1:] or ALL):
        t=time.time(); v,f,c,g=ALL[k](); np.savez(f'm-{k}.npz',v=v.astype(np.float32),f=f.astype(np.int32),c=lin(c).astype(np.float32),g=g.astype(np.float32)); print(k,len(v),len(f),v.min(0).round(2),v.max(0).round(2),round(time.time()-t,1))
