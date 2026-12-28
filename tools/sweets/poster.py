# two open boxes, A or B: python3 poster.py samples percent [out.png]
import sys; sys.path.insert(0,'.')
from boxb import *
from PIL import Image,ImageDraw,ImageFont
from sweets import noise,fbm,ss
from scipy.ndimage import gaussian_filter
spp,pct=int(sys.argv[1]),int(sys.argv[2]); out=sys.argv[3] if len(sys.argv)>3 else W+'poster.png'
s=reset(spp,'Khronos PBR Neutral','None',-.12)
def sugar(txt,at,h,rz,seed=0,col=(244,236,226)):
    f=ImageFont.truetype(W+'rakkas-latin.ttf',1000); x0,y0,x1,y1=f.getbbox(txt); pad=120; im=Image.new('L',(x1-x0+2*pad,y1-y0+2*pad)); ImageDraw.Draw(im).text((pad-x0,pad-y0),txt,font=f,fill=255); k=h/(y1-y0); m=gaussian_filter(np.array(im)/255.,9); H_,W_=m.shape; n=2; m=m[::n,::n]; hh,ww=m.shape
    X,Y=np.meshgrid((np.arange(ww)*n-W_/2)*k,(H_/2-np.arange(hh)*n)*k); P=np.stack([X,Y,np.full_like(X,seed)],-1); g=.5+.5*np.clip(noise(P*4.2),-1,1); g2=.5+.5*np.clip(noise(P*9),-1,1); c=ss(-.10,.16,m*1.32-(.12+.88*(g*.6+g2*.4))); z=c*(.30+.26*ss(.35,1,m)+.10*fbm(P*.35,3)+.045*noise(P*2.6)+.03*g2)
    v=np.stack([X,Y,z-.012],-1).reshape(-1,3); i=np.arange(hh-1)[:,None]*ww+np.arange(ww-1)[None]; q=np.stack([i,i+ww,i+ww+1,i+1],-1).reshape(-1,4); keep=(c.reshape(-1)[q].max(1)>.03); q=q[keep]; u,inv=np.unique(q,return_inverse=True); v=v[u]; q=inv.reshape(-1,4)
    me=bpy.data.meshes.new('sugar'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index',q.astype(np.int32).ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool)); o=bpy.data.objects.new('sugar',me); bpy.context.collection.objects.link(o); m_,_,_,p=mat('sugar'); st(p,Base_Color=(*lin(col),1),Roughness=.95); me.materials.append(m_); o.location=at; o.rotation_euler=(0,0,rz)
    # grains around the letter
    r=np.random.default_rng(seed+3); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.045); b=bpy.context.object; b.data.materials.append(m_); b.location=(0,0,-9); R=math.cos(rz),math.sin(rz); far=gaussian_filter(m,22); n_=0
    while n_<420:
        a,c_=r.integers(0,hh),r.integers(0,ww)
        if r.random()<far[a,c_]*.9 and m[a,c_]<.3: x,y=X[a,c_],Y[a,c_]; d=bpy.data.objects.new('gr',b.data); bpy.context.collection.objects.link(d); d.location=(at[0]+x*R[0]-y*R[1],at[1]+x*R[1]+y*R[0],.03); d.scale=(r.uniform(.5,1.2),)*3; n_+=1
def cloth(col,y0,y1):
    o=mesh('cloth',[(-90,y0,0),(90,y0,0),(90,y1,0),(-90,y1,0)],[(0,1,2,3)]); m,n,l,p=mat('cloth'); st(p,Base_Color=(*lin(col),1),Roughness=.93); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=14; t.inputs['Detail'].default_value=8; g=n.new('ShaderNodeNewGeometry'); l.new(g.outputs['Position'],t.inputs['Vector']); b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.12; b.inputs['Distance'].default_value=.03; l.new(t.outputs[0],b.inputs['Height']); l.new(b.outputs[0],p.inputs['Normal']); o.data.materials.append(m)
Y=float(0)
cloth((150,12,44),Y,90); cloth((28,42,140),-90,Y)
B,M_,T_,K,D,G='baklawa','makroud','tcharek','mkhabez','dziriette','ghribia'
box([B,D,M_,B, M_,B,D,M_, D,M_,B,D],at=(4.6,12.2,0),rz=math.radians(-7)); box([K,T_,G,K, T_,K,T_,G, G,T_,K,T_],at=(-5.0,-12.2,0),rz=math.radians(6))
sugar('A',(-12.2,14.4,0),16.6,math.radians(5),1); sugar('B',(11.7,-10.6,0),15.6,math.radians(-6),2)
world((1,.93,.86),.50); d=bpy.data.lights.new('sun','SUN'); d.energy=4.6; d.angle=math.radians(2.2); d.color=(1,.94,.84); o=bpy.data.objects.new('sun',d); o.rotation_euler=(Vector((0,0,0))-Vector((-20,17,46))).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
area((0,46,20),(0,8,0),70,14,9000,(1,.93,.82)); area((-34,-6,24),(0,0,0),8,40,5000,(1,.96,.9))
cam((0,-62,104),(0,-1.6,0),86,2160,2700); render(out,pct)
