# story: python comp2.py frames_dir out.mp4 [cols t1,t2,...]
import sys; D_,OUT=sys.argv[1],sys.argv[2]
import cv2,numpy as np,subprocess
sys.argv=['x',D_,OUT]; exec(open('comp1.py').read().split("rng=np.random")[0].replace("A=json.load(open('anc.json'));",""))
ACC=(150,40,16)
a1=sprite(['What makes the sound?'],700,84); b1=sprite(['This thin membrane.'],700,84); b2=sprite(['What should I open next?'],600,60); T=6.4; B=T/16
rng=np.random.default_rng(3); GR=[cv2.resize(rng.normal(0,1,(1280,720)).astype(np.float32),(1080,1920)) for _ in range(12)]
def frame(f):
    im=cv2.imread(f'{D_}/{f:04d}.png').astype(np.float32); im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4); im=im+.45*(im-cv2.GaussianBlur(im,(0,0),1.3)); im=np.clip(im+GR[f%12][...,None]*1.5,0,255); b=f/30/B
    put(im,a1,540-a1.shape[1]/2,262,1-sm((b-7.0)/.5)); a=sm((b-8)/.6); put(im,b1,540-b1.shape[1]/2,262+16*(1-a),a); a=sm((b-10.75)/.7); put(im,b2,540-b2.shape[1]/2,372+14*(1-a),a); return np.clip(im+.5,0,255).astype(np.uint8)
AR=None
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
