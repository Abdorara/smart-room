# the odd pictures out of their neighbours (optical flow both ways)
import cv2,os,numpy as np
D='fa/'; d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
for f in range(1,211,2):
    q=f'{D}{f:04d}.jpg'
    if os.path.exists(q): continue
    a,b=cv2.imread(f'{D}{f-1:04d}.jpg'),cv2.imread(f'{D}{f+1:04d}.jpg')
    if a is None or b is None: print('no',f); continue
    ga,gb=cv2.cvtColor(a,6),cv2.cvtColor(b,6); F=d.calc(ga,gb,None); B=d.calc(gb,ga,None); h,w=ga.shape; x,y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    A=cv2.remap(a,x-F[...,0]*.5,y-F[...,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); C=cv2.remap(b,x-B[...,0]*.5,y-B[...,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); cv2.imwrite(q,cv2.addWeighted(A,.5,C,.5,0),[1,95])
