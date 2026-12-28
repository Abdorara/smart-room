import sys; sys.path.insert(0,'/home/claude/work/blend')
from model import *
def srgb(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (1,3,5))
spp,pct,name,bg=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
s=reset(); world((1,.95,.90),.50); c=srgb(bg)
# ground that runs up into the wall
import math
v=[];f=[];N=24;Y0,Y1,R=-70,16,14
path=[(Y0,0),(Y1,0)]+[(Y1+R*math.sin(math.pi/2*i/N),R-R*math.cos(math.pi/2*i/N)) for i in range(1,N+1)]+[(Y1+R,90)]
for y,z in path: v+=[(-120,y,z),(120,y,z)]
for i in range(len(path)-1): f.append((2*i,2*i+1,2*i+3,2*i+2))
me=bpy.data.meshes.new('cyc'); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',[True]*len(f)); o=bpy.data.objects.new('cyc',me); bpy.context.collection.objects.link(o); m,n,l=mat('cyc'); b=P(n); st(b,'Base Color',(*c,1)); st(b,'Roughness',.7); me.materials.append(m)
b=bottle('orange',math.radians(7),seed=3); b.location=(-7.3,1.0,0)
b=bottle('moro',math.radians(0),seed=5); b.location=(0,-1.4,0)
b=bottle('lime',math.radians(-7),seed=8); b.location=(7.3,1.0,0)
def put(k,loc,rot,**a): e=half(k,**a); e.location=loc; e.rotation_euler=[math.radians(x) for x in rot]; return e
put('orange',(-5.3,-14.6,2.13),(58,0,16),R=2.15)
put('moro',(.9,-15.4,2.02),(16,-6,30),R=2.1,long=.96)
put('lime',(6.7,-14.2,1.78),(62,0,13),R=1.8,long=1.08,tip=.09)
a=put('orange',(-12.9,5.6,3.14),(160,20,40),R=3.2); c=put('orange',(-12.9,5.6,3.14),(160,20,40),R=3.2); c.scale=(1,1,-1)
sun((-7.5,-9.5,11),2.55,.8); area((-10,-26,20),(0,0,8),16,16,1200,(1,.98,.95)); area((26,-6,14),(4,0,8),4,18,1500)
cam((0,-62,15.0),(0,0,6.6),80,1080,1350,(0,-.012))
render(f'/home/claude/work/blend/{name}.png',spp,pct)
