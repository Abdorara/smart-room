import cv2,glob,sys,numpy as np
D=sys.argv[1]; fs=sorted(glob.glob(D+'/0*.png')); T={}
for f in fs: im=cv2.imread(f); T[int(f[-8:-4])]=cv2.resize(cv2.GaussianBlur(im,(0,0),6),(90,160),interpolation=cv2.INTER_AREA).astype(np.float32)
bad=[]
for k in sorted(T):
    if k-1 in T and k+1 in T:
        a,b,c=T[k-1],T[k],T[k+1]; lo=np.minimum(a,c)-12; hi=np.maximum(a,c)+12
        e=np.maximum(cv2.erode(lo,np.ones((5,5)))*0+lo-b,b-hi); lo2=cv2.erode(np.minimum(a,c),np.ones((5,5))); hi2=cv2.dilate(np.maximum(a,c),np.ones((5,5))); o=np.maximum(lo2-b,b-hi2).max(-1); n=(o>14).sum()
        if n>2: bad.append((k,int(n),round(float(o.max()))))
print(len(T),'frames, odd:',bad)
