# python3 laptop/comp.py F0 F1 OUT.mp4 [step]   (run it from the scratch folder: cap/ holds the filmed site at 60 pictures a second, text.png and cur.png come from laptop/text.js)
#   puts the filmed site on the laptop, lets its light fall on the desk, adds the hand-held movement
import cv2,sys,json,numpy as np,subprocess,math
sys.path.insert(0,'laptop'); from exr import rd
F0,F1,OUT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; ST=int(sys.argv[4]) if len(sys.argv)>4 else 1; cv2.setNumThreads(1)
q=json.load(open('laptop/full_cam.json')); W,H=q['W'],q['H']; Q=np.float32([[a*W,b*H] for a,b in q['quad']])
room=rd('laptop/full_room.exr'); LS=[rd(f'laptop/full_s{i}.exr') for i in range(6)]
# the glass of the screen must not add its own glow twice
lut=(np.where(np.arange(256)/255<=.04045,np.arange(256)/255/12.92,((np.arange(256)/255+.055)/1.055)**2.4)).astype(np.float32)
SW,SH=1100,688; M=cv2.getPerspectiveTransform(np.float32([[0,0],[SW,0],[SW,SH],[0,SH]]),Q)
m=np.zeros((SH*2,SW*2),np.uint8); r=22; cv2.rectangle(m,(r,0),(SW*2-r,SH*2),255,-1); cv2.rectangle(m,(0,r),(SW*2,SH*2-r),255,-1); [cv2.circle(m,c,r,255,-1,cv2.LINE_AA) for c in ((r,r),(SW*2-r,r),(r,SH*2-r),(SW*2-r,SH*2-r))]; m=cv2.resize(m,(SW,SH),interpolation=cv2.INTER_AREA)
pad=2; ms=cv2.warpPerspective(m,M@np.float32([[1,0,0],[0,1,0],[0,0,1]]),(W,H),flags=cv2.INTER_AREA)[...,None].astype(np.float32)/255
bez=1-ms
cur=cv2.imread('cur.png',-1).astype(np.float32); C=json.load(open('cap/cursor.json')); N=len(C); OFF=120; C=C[OFF:]+C[:OFF]
def put(im,f):
    x,y,p=C[f][:3]; k=1.5; s=(.58 if p else .64); c=cv2.resize(cur,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); h,w=c.shape[:2]; ox,oy=x*k-15*s,y*k-10*s; T=np.float32([[1,0,ox-int(ox)],[0,1,oy-int(oy)]]); c=cv2.warpAffine(c,T,(w+1,h+1)); X,Y=int(ox),int(oy); H_,W_=im.shape[:2]; x0,y0,x1,y1=max(0,X),max(0,Y),min(W_,X+w+1),min(H_,Y+h+1)
    if x1<=x0 or y1<=y0: return im
    a=c[y0-Y:y1-Y,x0-X:x1-X,3:4]/255; sh=cv2.GaussianBlur(a,(0,0),5)[...,None]*.35; R=im[y0:y1,x0:x1].astype(np.float32); R=R*(1-sh)*(1-a)+c[y0-Y:y1-Y,x0-X:x1-X,:3]*a; im[y0:y1,x0:x1]=np.clip(R,0,255).astype(np.uint8); return im
tx=cv2.imread('text.png',-1).astype(np.float32); ta=tx[...,3:4]/255; tsh=cv2.GaussianBlur(ta,(0,0),14)[...,None]*.55
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32); vig=(1-.30*np.clip((((xx-540)/760)**2+((yy-900)/1250)**2),0,1.4))[...,None]
ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(30/ST),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',OUT],stdin=subprocess.PIPE) if OUT.endswith('.mp4') else None
def tone(x): # soft shoulder, the look of a phone camera
    x=np.maximum(x,0); a=.72; hi=a+(1-a)*(1-np.exp(-(x-a)/(1-a))); y=np.where(x<a,x,hi); return np.where(y<=.0031308,y*12.92,1.055*np.power(np.maximum(y,1e-6),1/2.4)-.055)
T=2*math.pi; out=[];
scr=lambda f:C[min(f,N-1)][3] if len(C[0])>3 else 0
def shutter(a,b,d): # the page moves by d pixels between the two pictures: fill the way between them
    n=int(min(24,max(4,abs(d)/2))); acc=np.zeros(a.shape,np.float32); h=a.shape[0]
    for s in range(n):
        k=(s+.5)/n; src,sh=(a,-d*k) if k<.5 else (b,d*(1-k)); acc+=cv2.warpAffine(src,np.float32([[1,0,0],[0,1,sh]]),(a.shape[1],h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return acc/n
for i in range(F0,F1,ST):
    a,b=cv2.imread(f'cap/{(2*i+OFF)%N:04d}.jpg'),cv2.imread(f'cap/{(2*i+1+OFF)%N:04d}.jpg'); d=(scr(2*i+1)-scr(2*i))*1.25
    if abs(d)>1.2: ab=(a.astype(np.float32)+b)*.5; bl=shutter(a.astype(np.float32),b.astype(np.float32),d); k_=np.clip((np.arange(bl.shape[0])-62)/24,0,1)[:,None,None].astype(np.float32); A=lut[put(np.clip(bl*k_+ab*(1-k_),0,255).astype(np.uint8),2*i)]
    else: A=(lut[put(a,2*i)]+lut[put(b,2*i+1)])*.5
    A=cv2.resize(A,(SW,SH),interpolation=cv2.INTER_AREA); u=i/(N/2)
    e=room[...,::-1]*1.35
    for k in range(6): j,l=divmod(k,3); c=A[j*SH//2:(j+1)*SH//2,l*SW//3:(l+1)*SW//3].reshape(-1,3).mean(0); e=e+LS[k][...,::-1]*(c*2.1)
    s=cv2.warpPerspective(A,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); f=e*bez+s*ms*.98
    g=cv2.resize(s*ms,(W//4,H//4),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(g,(0,0),5)*.030+cv2.GaussianBlur(g,(0,0),24)*.045; f=f+cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
    # breathing hands: whole cycles, so that the film loops
    dx=7*math.sin(T*u*2+.6)+3.4*math.sin(T*u*5+2)+1.1*math.sin(T*u*13); dy=6*math.sin(T*u*3+1.2)+3*math.sin(T*u*4)+1.0*math.sin(T*u*11+1); ro=.22*math.sin(T*u*2+2.2)+.10*math.sin(T*u*5+.4); z=1.035+.035*math.sin(T*u-1.2)
    R=cv2.getRotationMatrix2D((W/2,H/2),ro,z); R[0,2]+=540-W/2+dx; R[1,2]+=960-H/2+dy; o=cv2.warpAffine(f.astype(np.float32),R,(1080,1920),flags=cv2.INTER_CUBIC)
    o=tone(o*vig*1.04); rng=np.random.default_rng(i); n=rng.normal(0,1,(960,540)).astype(np.float32); n=cv2.resize(n,(1080,1920),interpolation=cv2.INTER_LINEAR)*.55+rng.normal(0,1,(1920,1080)).astype(np.float32)*.6; o=o+n[...,None]*(.0085*(1-.55*np.clip(o,0,1)))
    o=o*(1-tsh); o=o*(1-ta)+tx[...,:3]/255*ta; o=(np.clip(o,0,1)*255+.5).astype(np.uint8)
    if ff: ff.stdin.write(o.tobytes())
    else: out.append(cv2.resize(o,(540,960),interpolation=cv2.INTER_AREA))
if ff: ff.stdin.close(); ff.wait()
else: cv2.imwrite(OUT,np.hstack(out),[1,92])
