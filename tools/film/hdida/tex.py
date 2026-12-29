# pictures for the plates of Hdida: colour, relief and roughness of the face, drawn in numpy from our own lettering
import numpy as np, math, sys, os
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G, map_coordinates, distance_transform_edt as edt
N=int(os.environ.get('N','3072')); R=.225; PX=N/(2*R)            # pixels for one metre
rng=np.random.default_rng(6)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32); X=(xx+.5)/PX-R; Y=R-(yy+.5)/PX; r=np.hypot(X,Y); th=np.arctan2(Y,X)
def noise(sc,o=4,p=.55,seed=0):
    g=np.random.default_rng(seed); a=0; k=1; t=0
    for i in range(o):
        m=max(2,int(N/(sc*PX))*2**i+2)
        if m>N: break
        z=g.standard_normal((m,m)).astype(np.float32); c=np.linspace(0,m-1.001,N,dtype=np.float32); u=np.array(Image.fromarray(z).resize((N,N),Image.BICUBIC)); a=a+u*k; t+=k*k; k*=p
    return a/math.sqrt(t)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def arc(text,mid,rad,h,font,track=.0,up=True,stretch=1.0):
    """mask of a word that follows a circle: drawn straight, then bent. mid = angle of its middle"""
    H=int(h*PX*1.6); f=ImageFont.truetype(font,int(h*PX/.70)); w=sum(f.getlength(c) for c in text)+track*PX*(len(text)-1); W=int(w)+8
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); x=4
    for c in text: d.text((x,H*.8),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)+track*PX
    a=np.asarray(im,np.float32)/255; da=np.angle(np.exp(1j*(th-mid)))
    s=(-da if up else da)*rad*PX/stretch+W/2; v=H*.8-h*PX*.5-((r-rad)*PX if up else (rad-r)*PX)
    return map_coordinates(a,[v,s],order=1,mode='constant')
F='tex/any-900-150.ttf'; F2='tex/any-700-120.ttf'
grain=noise(.0012,3,.6,1); soft=noise(.03,5,.55,2); smear=noise(.012,5,.6,3)
def plate(name,num,col,ink,small=False):
    if small:   # disc of 5 kg, 228 mm across: the picture covers 450 mm all the same
        L=np.maximum(arc('HDIDA',math.pi/2,.0815,.0215,F,.0015),arc(num+' KG',-math.pi/2,.0815,.0215,F,.0015,up=False))
        ticks=0
    else:
        L=arc('HDIDA',math.pi/2,.1455,.050,F,.0035)
        L=np.maximum(L,arc(num+' KG',-math.pi/2,.1455,.050,F,.0035,up=False))
        n=60; a=(th*n/(2*math.pi))%1; a=np.minimum(a,1-a)*2*math.pi/n*r; i=np.round(th*n/(2*math.pi))%5==0
        side=(np.abs(np.cos(th))>.885); ticks=((a<np.where(i,.0016,.0009))&(r>np.where(i,.128,.143))&(r<.165)&side).astype(np.float32); ticks=G(ticks,PX*.0002)
        L=np.maximum(L,ticks)
    wear=np.clip(soft*.5+smear*.5+.05,-2,2)
    # height in metres
    dist=np.clip(edt(L>.5)/PX/.0011,0,1); h=.0013*(1-(1-dist)**2)+G(grain,.6)*.000045+G(noise(.004,3,.6,7),1)*.00003
    # scratches: short arcs from other plates
    sc=np.zeros((N,N),np.float32); im=Image.new('L',(N,N)); d=ImageDraw.Draw(im); q=np.random.default_rng(int(num)+3)
    for _ in range(150):
        rr=q.uniform(.17,.222)*PX if not small else q.uniform(.06,.112)*PX; a0=q.uniform(0,360); l=q.uniform(2,14); ox,oy=q.normal(0,.006*PX,2); d.arc([N/2-rr+ox,N/2-rr+oy,N/2+rr+ox,N/2+rr+oy],a0,a0+l,fill=int(q.uniform(40,170)),width=max(1,int(PX*q.uniform(.0002,.0007))))
    sc=G(np.asarray(im,np.float32)/255,PX*.00012); h-=sc*.00012
    # chalk: in the corners of the letters, and a hand that has wiped over it
    cor=np.clip(G(L,PX*.0022)-L*.9,0,1); hand=sm(-.3,2.6,noise(.07,3,.5,int(num)+20)+.25*smear)
    dust=np.clip(cor*.34*sm(-.2,1.6,smear)+hand*(.045 if sum(c0:=col)<1.6 else .02)*(.75+.25*np.clip(grain,-1,1))+sc*.20,0,.6)
    c=np.array(col,np.float32); k=np.array(ink,np.float32); worn=np.clip(1-sm(1.7,2.4,smear+.25*grain)*.5,0,1)
    A=(L*worn)[...,None]; tone=(1+(.03 if sum(col)<1.6 else .012)*np.clip(soft,-2,2)+.02*grain)[...,None]
    C=c*tone*(1-A)+k*(1-.05*np.clip(soft,-1,1)[...,None])*A; C=C*(1-dust[...,None])+np.array([.80,.79,.76])*dust[...,None]
    C=np.clip(C,0,1); s=np.where(C<=.0031308,C*12.92,1.055*C**(1/2.4)-.055)
    Image.fromarray((s*255+.5).astype(np.uint8)).save(f'tex/{name}-c.png')
    gy,gx=np.gradient(h*PX); k=1.0; nx,ny,nz=-gx*k,gy*k,np.ones_like(gx); l=np.sqrt(nx*nx+ny*ny+1); Nn=np.stack([nx/l,ny/l,nz/l],-1)
    Image.fromarray(((Nn*.5+.5)*255+.5).astype(np.uint8)).save(f'tex/{name}-n.png')
    ro=np.clip(.56+.05*soft*.5+dust*.4-sc*.12-L*.06+.03*grain,.3,1); Image.fromarray((ro*255).astype(np.uint8)).save(f'tex/{name}-r.png'); print(name,flush=True)
W=[.86,.85,.81]
P=dict(p2=('2.5',[.012,.012,.013],[.95,.62,.0]),p20=('20',[.010,.045,.42],W),p25=('25',[.50,.012,.010],W),p15=('15',[.93,.50,.0],[.012,.012,.012]),p10=('10',[.004,.19,.045],W),p5=('5',[.72,.70,.65],[.012,.012,.012]))
for k in (sys.argv[1:] or P):
    n,c,i=P[k]
    if k=='p2':   # the black disc that always stays on the bar carries only the name
        import types; _arc=arc
        def arc(text,mid,*a,**q): return _arc('HDIDA' if 'KG' in text else text,mid,*a,**q)
        plate(k,'2',c,i); arc=_arc
    else: plate(k,n,c,i,small=(k=='p5'))
