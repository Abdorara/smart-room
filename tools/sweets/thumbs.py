# pictures of the sweets for the tiles and the picker, on a clear background: python3 thumbs.py 48 720
import sys; sys.path.insert(0,'.')
from scene import *
spp,px=int(sys.argv[1]),int(sys.argv[2])
Z=dict(baklawa=(32,1.0,.9),makroud=(-24,1.0,.9),tcharek=(8,1.06,.6),mkhabez=(12,1,.9),dziriette=(0,1,1.1),ghribia=(0,1.04,.8))
from PIL import Image
for k in sys.argv[3:] or Z:
    s=reset(spp,'Khronos PBR Neutral','None',-.1); o=sweet(k); r,z,h=Z[k]; o.rotation_euler=(0,0,math.radians(r)); o.scale=(z,)*3; world((1,.95,.9),.5); area((-12,11,20),(0,0,0),7,7,6200,(1,.95,.86)); area((14,-8,14),(0,0,0),6,12,1100,(1,.9,.8)); area((0,18,9),(0,0,1),18,5,1500)
    bpy.ops.mesh.primitive_plane_add(size=60); g=bpy.context.object; g.is_shadow_catcher=True
    cam((0,-15.5,21.5),(0,0,h),158,px,px); render(W+f't-{k}.png',100,True)
    im=Image.open(W+f't-{k}.png'); a=np.array(im).astype(np.float32); y,x=np.mgrid[0:px,0:px]/(px-1)*2-1; q=np.clip((1-np.sqrt(x*x+y*y))/.42,0,1); q=q*q*(3-2*q); so=np.maximum(np.clip((a[...,3]-236)/18,0,1),np.clip((a[...,:3].max(-1)-14)/20,0,1)); a[...,3]*=so+(1-so)*q; im=Image.fromarray(a.round().astype(np.uint8)); im.save(W+f'site/sniwa/{k}-t.webp',quality=84,method=6); print('THUMB',k,im.getbbox())
