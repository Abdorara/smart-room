import bpy,sys,os,math,numpy as np; from mathutils import Vector
sys.path.insert(0,'/home/claude/w/loaf'); from shape import *
W,H_,SPP,OUT=int(sys.argv[1]),int(int(sys.argv[1])*1.25),int(sys.argv[2]),sys.argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles; c.samples=SPP; c.use_denoising=True; c.denoising_prefilter='ACCURATE'; c.max_bounces=6; c.diffuse_bounces=3; S.render.resolution_x=W; S.render.resolution_y=H_; S.view_settings.view_transform='Khronos PBR Neutral'; S.render.image_settings.file_format='PNG'; S.cycles.sample_clamp_indirect=5
def lin(h): h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in v)
def mesh(name,V,F,UV=None,mat=None,smooth=True):
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); F=np.asarray(F,np.int32); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,F.shape[1],dtype=np.int32)); me.update()
    if UV is not None: u=me.uv_layers.new(); u.data.foreach_set('uv',np.asarray(UV,np.float32)[F.ravel()].ravel())
    me.validate(); smooth and me.shade_smooth(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); mat and me.materials.append(mat); return o
def grid(nu,nv): i,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1)); a=(j*nu+i).ravel(); return np.stack([a,a+1,a+nu+1,a+nu],1)
def mat(name,img=None,col=None,rough=.8,bump=None,bs=.3,bd=.01,trans=0.,tint=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; L=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.3
    if col: b.inputs['Base Color'].default_value=(*lin(col),1)
    src=None
    if img:
        t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); t.extension='MIRROR' if 'crust' in img else 'EXTEND'; src=t.outputs[0]
        if tint: g=n.new('ShaderNodeMix'); g.data_type='RGBA'; g.blend_type='MULTIPLY'; g.inputs[0].default_value=1; L.new(src,g.inputs[6]); g.inputs[7].default_value=(*tint,1); src=g.outputs[2]
        L.new(src,b.inputs['Base Color'])
    if bump: t2=n.new('ShaderNodeTexImage'); t2.image=bpy.data.images.load(bump); t2.image.colorspace_settings.name='Non-Color'; t2.extension='MIRROR'; q=n.new('ShaderNodeBump'); q.inputs['Strength'].default_value=bs; q.inputs['Distance'].default_value=bd; L.new(t2.outputs[0],q.inputs['Height']); L.new(q.outputs[0],b.inputs['Normal'])
    if trans:
        tr=n.new('ShaderNodeBsdfTranslucent'); mx=n.new('ShaderNodeMixShader'); mx.inputs[0].default_value=trans; src and L.new(src,tr.inputs[0]); L.new(b.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],n['Material Output'].inputs[0])
    return m
# ---- the bag: a tube of paper, folded at the sides, teeth at the top
from scipy.ndimage import gaussian_filter as G, zoom
rs=np.random.default_rng(11); NU,NV=1500,620; A,B_,HT=1.20,.60,3.50
per=2*(2*A+2*B_); s=np.arange(NU)/(NU-1)*per  # starts at the middle of the left side
def rim(s):
    s=s%per; x=np.where(s<B_,-A,np.where(s<B_+2*A,-A+(s-B_),np.where(s<3*B_+2*A,A,np.where(s<3*B_+4*A,A-(s-3*B_-2*A),-A)))); y=np.where(s<B_,-s,np.where(s<B_+2*A,-B_,np.where(s<3*B_+2*A,-B_+(s-B_-2*A),np.where(s<3*B_+4*A,B_,B_-(s-3*B_-4*A))))); return x,y
x0,y0=rim(s); nx=np.where(np.abs(x0)>A-1e-6,np.sign(x0),0.); ny=np.where(np.abs(y0)>B_-1e-6,np.sign(y0),0.); nn=np.hypot(nx,ny)+1e-9; nx/=nn; ny/=nn; nx=G(nx,6,mode='wrap'); ny=G(ny,6,mode='wrap')
v=np.linspace(0,1,NV); U,Vv=np.meshgrid(np.arange(NU),v)
def ridged(cu,cv,seed):
    r=np.random.default_rng(seed); g=r.normal(size=(cv+3,cu)); g[:, -1]=g[:,0]; z=zoom(g,(NV/(cv+2),NU/(cu-1)),order=3)[:NV,:NU]; return -np.abs(z/z.std())
# sharp folds: distance to random lines on each side
def folds(n,seed,sh=.035):
    r=np.random.default_rng(seed); h=np.zeros((NV,NU)); S_,V_=np.meshgrid(s,v*HT)
    for _ in range(n):
        cx=r.uniform(0,per); cy=r.uniform(0,HT); an=r.normal(0,.9)+ (np.pi/2 if r.random()<.35 else 0); ln=r.uniform(.25,1.1); dx=(S_-cx+per/2)%per-per/2; dy=V_-cy; u_=dx*np.cos(an)+dy*np.sin(an); w_=-dx*np.sin(an)+dy*np.cos(an); k=np.exp(-(u_/ln)**4); h+=r.choice([-1,1])*r.uniform(.4,1)*np.exp(-np.abs(w_)/sh)*k+r.uniform(-.5,.5)*np.tanh(w_/.10)*k*.6
    return h
wr=.010*ridged(26,18,1)+.006*ridged(60,40,2)+.014*folds(70,3)+.008*folds(120,4,.018); wr*= .55+.6*Vv**2+.5*np.exp(-Vv/.10)
bulge=.20*np.sin(np.pi*np.clip(Vv*1.05,0,1))**.7*(np.abs(ny)[None]>.5)*np.cos(np.clip(x0/A,-1,1)*np.pi/2)[None]**.8
gus=-(.30*Vv**1.3)*(np.abs(nx)[None]>.5)*(1-np.abs(y0/B_))[None]
d=wr+bulge+gus; squeeze=1+.035*np.sin(np.pi*Vv)
teeth=np.abs(((s/per*132)%1)-.5)*2*.055
X=(x0[None]*squeeze+nx[None]*d); Y=(y0[None]*(1+.10*Vv)+ny[None]*d); Z=Vv*HT+.02*ridged(12,6,7)*Vv+(Vv>.999)*0; Z=Z+teeth[None]*np.clip((Vv-.97)/.03,0,1); X+=.05*Vv**2; 
V=np.stack([X,Y,Z],-1).reshape(-1,3); UVb=np.stack([np.tile(s/per,(NV,1)),Vv],-1).reshape(-1,2)
paper=mat('paper','/home/claude/w/bag/print.png',rough=.62,trans=.16); bag=mesh('bag',V,grid(NU,NV),UVb,paper); sol=bag.modifiers.new('s','SOLIDIFY'); sol.thickness=.010; sol.offset=-1
inside=mat('in',col='#d8b98a',rough=.8); bag.data.materials.append(inside); sol.material_offset=1; sol.material_offset_rim=1
bag.rotation_euler=(0,0,math.radians(-17))
# ---- the loaf stands in it
fit=__import__('json').load(open('/home/claude/w/loaf/fit.json'))['P']; P=(1.66,1.,.945,2.4,2.95,3.35,2.3); nt,na=420,420; tt=np.sin(np.linspace(-np.pi/2,np.pi/2,nt))*.9995; aa=np.linspace(0,2*np.pi,na); T_,A_=np.meshgrid(tt,aa); Xp=points(T_,A_,P); h=np.load('/home/claude/w/loaf/crust_h.npy'); ih=h[(A_/(2*np.pi)*1023).astype(int),((T_/.985+1)/2*2047).clip(0,2047).astype(int)]
Nn=np.cross(np.gradient(Xp,axis=1),np.gradient(Xp,axis=0)); Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True)+1e-9; Nn*=np.sign((Nn*(Xp-np.array([0,0,.42]))).sum(-1,keepdims=True)); Xp=Xp+Nn*(G(ih,1.5)[...,None]*.05*(1-T_**8)[...,None])
crust=mat('crust','/home/claude/w/loaf/crust-s.png',rough=.62,bump='/home/claude/w/site/tarf/bump.webp',bs=.55,bd=.03,tint=(.93,.90,.84))
def loaf(loc,rot,sc=1.):
    o=mesh('loaf',Xp.reshape(-1,3),grid(nt,na),np.stack([(T_/.985+1)/2,1-A_/(2*np.pi)],-1).reshape(-1,2),crust); o.rotation_mode='XYZ'; o.location=loc; o.rotation_euler=rot; o.scale=(sc,)*3; return o
o=loaf((.10,-.02,2.62),(0,0,0),.98); import mathutils
# axis of the loaf upwards, its bottom to the back
R=mathutils.Matrix(((0,1,0),(0,0,-1),(1,0,0))).transposed(); 
M=mathutils.Matrix.Rotation(math.radians(-17),4,'Z')@mathutils.Matrix.Translation((.04,.42,2.92))@mathutils.Matrix.Rotation(math.radians(7),4,'Y')@mathutils.Matrix.Rotation(math.radians(90),4,'X')@mathutils.Matrix.Rotation(math.radians(90),4,'Z'); o.matrix_world=M@mathutils.Matrix.Scale(.98,4)
# ---- a corner of a room early in the morning: the sun comes through a window
wall=mat('wall',col='#f0c56c',rough=.95); mesh('floor',[(-30,-30,0),(30,-30,0),(30,3.2,0),(-30,3.2,0)],[(0,1,2,3)],None,wall,False)
n=24; cv=[]; 
for i in range(n+1): a=i/n*math.pi/2; cv.append((3.2+.8*math.sin(a),.8-.8*math.cos(a)))
cv.append((4.0,30)); VV=[(x,y,z) for y,z in cv for x in(-30,30)]; FF=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(cv)-1)]; mesh('wall',VV,FF,None,wall,True)
sun=bpy.data.lights.new('sun','SUN'); sun.energy=5.2; sun.angle=math.radians(.7); sun.color=(1,.86,.66); so=bpy.data.objects.new('sun',sun); S.collection.objects.link(so); sd=Vector((.80,.52,-.50)).normalized(); so.rotation_euler=sd.to_track_quat('-Z','Y').to_euler()
W_=bpy.data.worlds.new('w'); S.world=W_; W_.use_nodes=True; W_.node_tree.nodes['Background'].inputs[0].default_value=(.78,.80,.92,1); W_.node_tree.nodes['Background'].inputs[1].default_value=.86
# the window: bars between the sun and the room
gob=mat('g',col='#111111'); ctr=Vector((0,0,1.9))-sd*12; rt=sd.cross(Vector((0,0,1))).normalized(); up=rt.cross(sd).normalized()
def bar(x0_,x1_,y0_,y1_): q=[ctr+rt*x+up*y for x,y in((x0_,y0_),(x1_,y0_),(x1_,y1_),(x0_,y1_))]; ob=mesh('b',[tuple(p) for p in q],[(0,1,2,3)],None,gob,False); ob.visible_camera=False; ob.visible_diffuse=False; ob.visible_glossy=False
L_,R_,Bt,Tp=-2.9,3.9,-4.2,4.6
bar(-30,L_,-30,30); bar(R_,30,-30,30); bar(L_,R_,Tp,30); bar(L_,R_,-30,Bt); bar(-1.75,-1.59,Bt,Tp); bar(2.30,2.46,Bt,Tp); bar(L_,R_,2.62,2.78) if 0 else None
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.sensor_fit='HORIZONTAL'; cam.lens=94; cam.sensor_width=36; co.location=(0,-15.2,3.0); co.rotation_euler=(Vector((.10,0,2.45))-co.location).to_track_quat('-Z','Y').to_euler(); cam.shift_y=.10
if os.environ.get('ROOM'): bag.hide_render=True; o.hide_render=True
S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
