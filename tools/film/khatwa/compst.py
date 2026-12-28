import sys,os,cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; NF=210; BT=7/12; BS=lambda s:ImageFont.truetype('fonts/bs900.ttf',s)
T=[(0,2,['LACES?'],215,'ffffff','ffffff'),(2,4,['TOE CAP?'],215,'ffffff','ffffff'),(4,6,['SADDLE?'],215,'ffffff','3a0710'),(6,8,['HEEL?'],215,'ffffff','ffffff'),(8,12,['WHICH PART','WOULD YOU','CHANGE FIRST?'],176,'ffffff','ffffff')]
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(4,2,0)],float)
def mask(l,z,k=1.):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); y=250+int(z*.735)
    for t in l: d.text((56,y),t,font=BS(int(z*k)),fill=255,anchor='ls'); y+=int(z*.93)
    return np.asarray(im,float)[...,None]/255
M={q[0]:mask(q[2],q[3]) for q in T}
def comp(f,d,out):
    b=f/30/BT%12; q=[t for t in T if t[0]<=b<t[1]][0]; a=cv2.imread(f'{d}/f{f:04d}.png').astype(np.float32); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); u=(b-q[0]-1)*BT; col=rgb(q[4]) if u<.16 else rgb(q[5]); m=M[q[0]]; a=a*(1-m)+col*m; cv2.imwrite(out,np.clip(a,0,255).astype(np.uint8))
if __name__=='__main__':
    if sys.argv[1]=='all':
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in range(NF): comp(f,sys.argv[2],f'{sys.argv[3]}/{f:04d}.png')
