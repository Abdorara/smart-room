# python comp1.py frames_dir out.mp4 [sheet t1,t2,...]
import cv2,sys,json,numpy as np,subprocess,os,glob
from PIL import Image,ImageDraw,ImageFont
D,OUT=sys.argv[1],sys.argv[2]; A=json.load(open('anc.json')); B=.5; N=360; INK=(28,14,46)[::-1]; INK=(46,14,8)
F=lambda w,s:ImageFont.truetype(f'bg{w}.ttf',s)
def sprite(lines,w,s,gap=1.12,align='center'):
    f=F(w,s); W=int(max(f.getlength(l) for l in lines))+24; H=int(s*gap*len(lines))+int(s*.5); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines): x=12 if align=='left' else (W-12-f.getlength(l) if align=='right' else (W-f.getlength(l))/2); d.text((x,i*s*gap+4),l,font=f,fill=255)
    return np.asarray(im).astype(np.float32)/255
def put(im,sp,x,y,a,col=INK): # x,y: top left corner, may be fractions
    if a<=.003: return
    h,w=sp.shape; X,Y=int(np.floor(x)),int(np.floor(y)); m=cv2.warpAffine(sp,np.float32([[1,0,x-X],[0,1,y-Y]]),(w+1,h+1)); x0,y0,x1,y1=max(0,X),max(0,Y),min(1080,X+w+1),min(1920,Y+h+1)
    if x1<=x0 or y1<=y0: return
    m=m[y0-Y:y1-Y,x0-X:x1-X,None]*a; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-m)+np.float32(col[::-1])*m
sm=lambda x:(lambda x:x*x*(3-2*x))(max(0.,min(1.,x))); eo=lambda x:1-(1-max(0.,min(1.,x)))**3
hook=sprite(['What is inside your headphones?'],700,66); two=sprite(['The coil shakes, you hear music.'],700,64)
print('hook width',hook.shape[1],'two',two.shape)
# name, part, side, beat in, beat out, size, dy
LB=[('Outer shell','shell',1,1,4.8,40,0),('Circuit board','board',-1,1.5,4.9,40,0),('Battery','battery',1,2,5.,40,0),('Housing','housing',-1,2.5,5.1,40,0),('Driver','frame',-1,3,5.2,40,0),('Speaker grille','baffle',-1,3.5,5.2,40,-10),('Ear cushion','cushion',1,4,5.2,40,-70),
    ('Steel cup','yoke',1,8,12.6,44,0),('Magnet','mag',-1,8.5,12.5,44,0),('Frame','frame',1,9,12.4,44,0),('Voice coil','coil',-1,9.5,12.3,44,0),('Membrane','memb',1,10,12.2,44,0)]
SP={(l[0],l[5]):sprite([l[0]],600,l[5]) for l in LB}
def overlay(im,f):
    t=f/30; b=t/B
    h=1-sm((t-1.95)/.22) if t<4 else sm((t-8.05)/.25); put(im,hook,540-hook.shape[1]/2,258,h)
    a=sm((t-4.25)/.22)*(1-sm((t-5.72)/.2)); put(im,two,540-two.shape[1]/2,258+10*(1-a),a)
    for n,k,s,i,o,sz,dy in LB:
        if not i<=b<o+.4: continue
        q=eo((b-i)/.55); a=sm((b-i-.12)/.4)*(1-sm((b-o)/.35)); g=min(1,q*3)*(1-sm((b-o)/.35)); sp=SP[(n,sz)]; c=A[f][k]; y=c[0][1]+dy; edge=c[2][0] if s>0 else c[1][0]; ln=sp.shape[1]
        col=(edge+70 if edge+70+ln<1040 else 1040-ln) if s>0 else (edge-70 if edge-70-ln>40 else 40+ln)
        x0=edge+s*8; x1=x0+(col-s*6-x0)*q
        L=im.copy() if g<1 else im; cv2.line(L,(int(x0*16),int(y*16)),(int(x1*16),int(y*16)),INK[::-1],3,cv2.LINE_AA,4); cv2.circle(L,(int(x0*16),int(y*16)),int(7*16),INK[::-1],-1,cv2.LINE_AA,4)
        if g<1: im[:]=im*(1-g)+L*g
        put(im,sp,col-(0 if s>0 else ln)+s*12*(q-1),y-sz*.78,a)
rng=np.random.default_rng(3); GR=[cv2.resize(rng.normal(0,1,(1280,720)).astype(np.float32),(1080,1920),interpolation=cv2.INTER_LINEAR) for _ in range(12)]
def frame(f):
    im=cv2.imread(f'{D}/{f:04d}.png').astype(np.float32); im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4); im=im+.45*(im-cv2.GaussianBlur(im,(0,0),1.3)); im=np.clip(im+GR[f%12][...,None]*1.5,0,255); overlay(im,f); return np.clip(im+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    if len(sys.argv)>3:
        fs=[int(round(float(x)*30)) for x in sys.argv[4].split(',')]; c=int(sys.argv[3]); r=[cv2.resize(frame(f),(1920//c,1920//c*16//9),interpolation=cv2.INTER_AREA) for f in fs]
        while len(r)%c: r.append(np.zeros_like(r[0]))
        cv2.imwrite(OUT,np.vstack([np.hstack(r[i:i+c]) for i in range(0,len(r),c)]),[1,92]); sys.exit()
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','15','-maxrate','14M','-bufsize','20M','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',OUT],stdin=subprocess.PIPE)
    for f in range(N): ff.stdin.write(frame(f).tobytes())
    ff.stdin.close(); ff.wait()
