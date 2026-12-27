# story: python comp2.py frames_dir out.mp4 [cols t1,t2,...]
import sys; D_,OUT=sys.argv[1],sys.argv[2]
import cv2,numpy as np,subprocess
sys.argv=['x',D_,OUT]; exec(open('comp1.py').read().split("rng=np.random")[0].replace("A=json.load(open('anc.json'));",""))
S=lambda t,z=84,w=700:sprite([t],w,z); T=6.4
# text, first frame, last frame, top edge, size   (low while the headband fills the top of the picture, then high)
TX=[(S('What makes the sound?'),-9,27,1454),(S('Not this.'),37,45,1456),(S('Not this.'),49,60,262),(S('The magnet helps.'),62,87,262),(S('This thin membrane.'),95,999,262),(S('What should I open next?',62,600),130,999,372)]
rng=np.random.default_rng(3); GR=[cv2.resize(rng.normal(0,1,(1280,720)).astype(np.float32),(1080,1920)) for _ in range(12)]
def frame(f):
    im=cv2.imread(f'{D_}/{f:04d}.png').astype(np.float32); im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4); im=im+.5*(im-cv2.GaussianBlur(im,(0,0),1.4)); im=np.clip(im+GR[f%12][...,None]*1.5,0,255)
    for sp,a,b,y in TX:
        k=sm((f-a+1)/5)*(1-sm((f-b)/4)); put(im,sp,540-sp.shape[1]/2,y+14*(1-sm((f-a+1)/6)),k)
    return np.clip(im+.5,0,255).astype(np.uint8)
import os
def main(sheet=None,cols=5):
    if sheet:
        r=[cv2.resize(frame(int(round(t*30))),(1920//cols,1920//cols*16//9),interpolation=cv2.INTER_AREA) for t in sheet]
        while len(r)%cols: r.append(np.zeros_like(r[0]))
        cv2.imwrite(OUT,np.vstack([np.hstack(r[i:i+cols]) for i in range(0,len(r),cols)]),[1,92]); return
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','15','-maxrate','16M','-bufsize','20M','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',OUT],stdin=subprocess.PIPE)
    for f in range(192): ff.stdin.write(frame(f).tobytes())
    ff.stdin.close(); ff.wait()
s=os.environ.get('SHEET'); main([float(x) for x in s.split(',')] if s else None)
