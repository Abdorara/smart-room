# one closed box in a parallel view, so that boxes can be piled up on the page
import sys,json; sys.path.insert(0,'.')
from boxb import *
from PIL import Image
s=reset(40,'Khronos PBR Neutral','None',0); e,W_,D_=box([],4,3,cups=False); l=lid(4,3,tex='lid'); W2,D2=W_+.55,D_+.55; HH=BH+.02+.32
world((1,.93,.86),.55); d=bpy.data.lights.new('sun','SUN'); d.energy=4.0; d.angle=math.radians(6); d.color=(1,.94,.84); o=bpy.data.objects.new('sun',d); o.rotation_euler=(Vector((0,0,0))-Vector((-22,4,40))).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); area((0,46,30),(0,0,0),70,20,9000,(1,.93,.82)); area((40,-30,16),(0,0,0),30,12,4000,(1,.9,.78))
c=cam((-60,-84,72),(0,0,HH/2),50,900,780); c.data.type='ORTHO'; c.data.ortho_scale=36; bpy.context.view_layer.update(); render(W+'boxs.png',100,True)
from bpy_extras.object_utils import world_to_camera_view as wv
sc=bpy.context.scene; f=lambda x,y,z:(lambda v:(v.x*900,(1-v.y)*780))(wv(sc,c,Vector((x,y,z)))); im=Image.open(W+'boxs.png'); bb=im.getbbox(); im=im.crop(bb); o0=f(0,0,0); ax=f(W2+.25,0,0); by=f(0,D2+.25,0); up=f(0,0,HH); w=im.width
j=dict(w=1,ih=im.height/w,cx=(o0[0]-bb[0])/w,cy=(o0[1]-bb[1])/w,ex=[(ax[0]-o0[0])/w,(ax[1]-o0[1])/w],ey=[(by[0]-o0[0])/w,(by[1]-o0[1])/w],h=(o0[1]-up[1])/w); im.resize((460,round(460*im.height/w)),Image.LANCZOS).save(W+'site/sniwa/box.webp',quality=86,method=6); json.dump(j,open(W+'site/sniwa/box.json','w')); print(j,bb)
