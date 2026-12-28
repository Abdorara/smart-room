import numpy as np; from PIL import Image
def nm(src,out,size,k):
    a=np.asarray(Image.open(src).convert('L').resize(size,Image.LANCZOS),float)/255; gx=(np.roll(a,-1,1)-np.roll(a,1,1))*k; gy=(np.roll(a,-1,0)-np.roll(a,1,0))*k; z=1/np.sqrt(gx*gx+gy*gy+1); im=np.stack([-gx*z*.5+.5,gy*z*.5+.5,a],-1); Image.fromarray((np.clip(im,0,1)*255).astype('uint8')).save(out,quality=84,method=6)
nm('tex/leather.png','site/leather.webp',(512,512),1.6); nm('tex/mesh.png','site/mesh.webp',(256,256),2.2); nm('tex/braid.png','site/braid.webp',(128,256),1.5)
