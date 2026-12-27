# python scene.py W SAMPLES OUTPREFIX [layers]   realistic laptop on a desk, one picture for each patch of the screen's light, plus one for the room
import bpy, sys, math, random
from mathutils import Vector, Matrix
W=int(sys.argv[1]); SPP=int(sys.argv[2]); OUT=sys.argv[3]; LAY=sys.argv[4].split(',') if len(sys.argv)>4 else ['room']+[f's{i}' for i in range(6)]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.04; cy.use_denoising=True; cy.max_bounces=6; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=4
cm=.1; rnd=random.Random(3)
def mat(name,col,rough=.5,metal=0,spec=.5,coat=0,nodes=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat
    if nodes: nodes(m.node_tree,b)
    return m
def noise_rough(sc_,lo,hi,bump=0,bs=None):
    def f(t,b):
        c=t.nodes.new('ShaderNodeTexCoord'); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=6; r=t.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=lo; r.inputs['To Max'].default_value=hi; t.links.new(c.outputs['Object'],n.inputs['Vector']); t.links.new(n.outputs['Fac'],r.inputs['Value']); t.links.new(r.outputs['Result'],b.inputs['Roughness'])
        if bump: n2=t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=bs or 400; bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.002; t.links.new(c.outputs['Object'],n2.inputs['Vector']); t.links.new(n2.outputs['Fac'],bp.inputs['Height']); t.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    return f
def wood(t,b):
    c=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35,5.5,5.5); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=9; n.inputs['Distortion'].default_value=1.1
    r=t.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.32; e[0].color=(.045,.020,.010,1); e[1].position=.72; e[1].color=(.17,.082,.040,1); g=t.nodes.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=9; g.inputs['Detail'].default_value=8; mp2=t.nodes.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(.4,14,14)
    bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.004; mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.36; mr.inputs['To Max'].default_value=.58
    L=t.links.new; L(c.outputs['Object'],mp.inputs['Vector']); L(mp.outputs['Vector'],n.inputs['Vector']); L(n.outputs['Fac'],r.inputs['Fac']); L(r.outputs['Color'],b.inputs['Base Color']); L(c.outputs['Object'],mp2.inputs['Vector']); L(mp2.outputs['Vector'],g.inputs['Vector']); L(g.outputs['Fac'],bp.inputs['Height']); L(bp.outputs['Normal'],b.inputs['Normal']); L(g.outputs['Fac'],mr.inputs['Value']); L(mr.outputs['Result'],b.inputs['Roughness'])
ALU=mat('alu',(.33,.335,.35),.38,1,nodes=noise_rough(30,.32,.44,.05,900)); WELL=mat('well',(.012,.012,.013),.6); KEY=mat('key',(.016,.016,.018),.5,nodes=noise_rough(60,.42,.6,.10,500)); LEG=mat('leg',(.62,.62,.64),.6); PAD=mat('pad',(.30,.305,.32),.3,1,nodes=noise_rough(18,.24,.36)); GLASS=mat('glass',(.004,.004,.005),.08,coat=.3); DESK=mat('desk',(.1,.05,.03),.45,nodes=wood); WALL=mat('wall',(.30,.29,.30),.9); CER=mat('cer',(.75,.73,.70),.25,coat=.4); PAPER=mat('paper',(.72,.70,.66),.85); RUB=mat('rub',(.02,.02,.02),.8)
def add(o,m,smooth=True):
    sc.collection.objects.link(o); o.data.materials.append(m)
    if smooth: 
        for p in o.data.polygons: p.use_smooth=True
    return o
def rbox(name,w,d,h,r,m,bev=.08,loc=(0,0,0),seg=8,bseg=3):
    # rounded slab, sizes in cm, centre of the base at loc
    import bmesh
    bm=bmesh.new(); vs=[]
    for cx,cy_,a0 in ((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
        for i in range(seg+1): a=math.radians(a0+90*i/seg); vs.append(bm.verts.new(((cx+r*math.cos(a))*cm,(cy_+r*math.sin(a))*cm,0)))
    f=bm.faces.new(vs); ex=bmesh.ops.extrude_face_region(bm,geom=[f]); up=[v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)]; bmesh.ops.translate(bm,verts=up,vec=(0,0,h*cm)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); add(o,m); o.location=Vector(loc)*cm
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev*cm; b.segments=bseg; b.limit_method='ANGLE'; b.angle_limit=math.radians(40); b.harden_normals=True
    return o
BW,BD,BH=31.2,21.8,1.05
base=rbox('base',BW,BD,BH,1.1,ALU,.10); 
# keyboard, y=0 is the middle of the base, the hinge is at y=+BD/2
KY=3.0; well=rbox('well',27.9,11.0,.02,.5,WELL,0,(0,KY,BH)); P=1.9
rows=[(.92,[('esc',1.0)]+[(f'F{i}',1) for i in range(1,13)]+[('',1.0)],.5),(1,[(c,1) for c in '`1234567890-=']+[('delete',1.5)],1),(1,[('tab',1.5)]+[(c,1) for c in 'QWERTYUIOP[]\\'],1),(1,[('caps lock',1.75)]+[(c,1) for c in "ASDFGHJKL;'"]+[('return',1.75)],1),(1,[('shift',2.25)]+[(c,1) for c in 'ZXCVBNM,./']+[('shift',2.25)],1),(1,[('fn',1),('control',1),('option',1),('command',1.25),('',5),('command',1.25),('option',1),('',1),('',1),('',1)],1)]
y=KY+5.5-.35; keyset=[]
for h,ks,hh in rows:
    tot=sum(k for _,k in ks); sx=(27.9-.5)/tot; kh=1.78*hh; x=-(27.9-.5)/2; 
    for t,k in ks:
        w=k*sx; o=rbox('k',w-.26,kh-.26,.13,.16,KEY,.035,(x+w/2,y-kh/2,BH+.02),4,2); o.rotation_euler=(rnd.uniform(-.004,.004),rnd.uniform(-.004,.004),0)
        if t:
            cu=bpy.data.curves.new('t','FONT'); cu.body=t; big=len(t)==1; cu.size=(.62 if big else .33 if hh==1 else .26)*cm; cu.align_x='CENTER' if big or hh<1 else ('RIGHT' if x>0 else 'LEFT'); cu.align_y='CENTER'; tx=bpy.data.objects.new('t',cu); sc.collection.objects.link(tx); cu.materials.append(LEG); ox=0 if big or hh<1 else ((w/2-.32) if x>0 else -(w/2-.32)); tx.location=Vector((x+w/2+ox,y-kh/2-(0 if big or hh<1 else .42),BH+.02+.132))*cm
        x+=w
    y-=kh
pad=rbox('pad',12.6,7.6,.015,.5,PAD,0,(0,-6.4,BH)); groove=rbox('gr',12.72,7.72,.008,.54,WELL,0,(0,-6.4,BH))
# lid, built flat and then turned around the hinge
TILT=math.radians(float(20)); hinge=Vector((0,BD/2-.35,BH-.1))*cm
lid=bpy.data.objects.new('lid',None); sc.collection.objects.link(lid); lid.location=hinge; lid.rotation_euler=(math.radians(90)-TILT,0,0)
LH=20.9; body=rbox('lb',BW,LH,.42,1.1,ALU,.10); body.parent=lid; body.location=(0,(LH/2+.25)*cm,-.42*cm)
gl=rbox('gl',BW-.24,LH-.24,.02,1.0,GLASS,0); gl.parent=lid; gl.location=(0,(LH/2+.25)*cm,0)
SW,SH=30.1,30.1*10/16; SC=(0,(.25+LH/2+.28)*cm,.03*cm)
bar=rbox('bar',24,1.0,.7,.35,RUB,.1); bar.location=hinge+Vector((0,.1*cm,-.55*cm))
EM=bpy.data.materials.new('em'); EM.use_nodes=True; nt=EM.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); o_=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],o_.inputs[0]); e.inputs['Strength'].default_value=1
patch=[]
for j in range(2):
    for i in range(3):
        me=bpy.data.meshes.new('p'); w=SW/3*cm; h=SH/2*cm; x0=-SW/2*cm+i*w; y0=SH/2*cm-(j+1)*h; me.from_pydata([(x0,y0,0),(x0+w,y0,0),(x0+w,y0+h,0),(x0,y0+h,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('p',me); sc.collection.objects.link(o); me.materials.append(EM); o.parent=lid; o.location=SC; o.visible_camera=False; patch.append(o)
# desk and room
me=bpy.data.meshes.new('d'); d=22; me.from_pydata([(-d,-6,0),(d,-6,0),(d,6.2,0),(-d,6.2,0)],[],[(0,1,2,3)]); desk=bpy.data.objects.new('desk',me); add(desk,DESK,False)
me=bpy.data.meshes.new('d2'); me.from_pydata([(-d,6.2,0),(d,6.2,0),(d,6.2,-3),(-d,6.2,-3)],[],[(0,1,2,3)]); add(bpy.data.objects.new('dk',me),DESK,False)
me=bpy.data.meshes.new('w'); me.from_pydata([(-40,21,-12),(40,21,-12),(40,21,30),(-40,21,30)],[],[(0,1,2,3)]); add(bpy.data.objects.new('wall',me),WALL,False)
def lathe(name,pts,m,loc,n=64):
    vs=[];fs=[]
    for r,z in pts:
        for i in range(n): a=2*math.pi*i/n; vs.append((r*math.cos(a)*cm,r*math.sin(a)*cm,z*cm))
    for k in range(len(pts)-1):
        for i in range(n): fs.append((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); o=bpy.data.objects.new(name,me); add(o,m); o.location=Vector(loc)*cm; return o
mug=lathe('mug',[(0,.0),(3.6,.0),(3.95,.35),(4.1,1.5),(4.15,8.6),(4.05,8.85),(3.85,8.75),(3.8,1.2),(3.4,.7),(0,.6)],CER,(20.6,3.5,0))
lathe('coffee',[(0,7.4),(3.8,7.4)],mat('cof',(.03,.012,.005),.12),(20.6,3.5,0))
nb=rbox('nb',14,20,1.1,.4,mat('nbc',(.05,.045,.09),.7),.05,(-25.2,-3,0)); nb.rotation_euler=(0,0,.10); pg=rbox('pg',13.5,19.4,.75,.2,PAPER,.02,(-25.05,-3,.17)); pg.rotation_euler=(0,0,.10)
# lights of the room: a warm lamp behind on the right, a cold window on the left, small far lights
lights=[]
def area(loc,size,col,p,look):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.color=col; l.energy=p; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); lights.append(o); return o
area((8.5,19.0,6.5),1.6,(1,.50,.20),120,(5,21,1.5)); area((-15,8,14),5,(.38,.52,1),120,(0,0,0)); area((3,-12,20),6,(1,.75,.55),24,(0,0,0))
bulbs=[]
for i,(x,z,r,c,s) in enumerate([(x,z,.13,(1,.5,.2),4) for x,z in ((-6.3,3.0),(-5.0,2.35),(-3.5,2.0),(4.9,2.2),(6.2,2.85))]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=(x,20.2,z)); o=bpy.context.object; m=bpy.data.materials.new('b'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=s; o.data.materials.append(m); bulbs.append(o)
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.55,.6,1,1); bg.inputs[1].default_value=.004
# the eyes of the user
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=Vector((1.2,-41,35))*cm; tgt=Vector((0,7.0,6.3))*cm; co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=W; sc.render.resolution_y=round(W*16/9); sc.render.resolution_percentage=100; cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=18/math.tan(math.radians(33.9/2)); cam.clip_end=200; cam.shift_y=.112
cam.dof.use_dof=True; cam.dof.focus_distance=(Vector((0,15,10))*cm-co.location).length; cam.dof.aperture_fstop=2.0*0.1*10/ (1) ; cam.dof.aperture_fstop=.5
bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as wv
pts=[]; 
for x,y_ in ((-SW/2,SH/2),(SW/2,SH/2),(SW/2,-SH/2),(-SW/2,-SH/2)): p=lid.matrix_world@(Vector(SC)+Vector((x*cm,y_*cm,.002))); v=wv(sc,co,p); pts.append((v.x,1-v.y))
import json; json.dump({'quad':pts,'W':W,'H':sc.render.resolution_y},open(OUT+'cam.json','w')); print('QUAD',pts)
for o in bulbs: v=wv(sc,co,o.location); print('B',round(v.x,3),round(1-v.y,3))
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.view_settings.view_transform='Raw'
for L in LAY:
    room=L=='room'
    for o in lights+bulbs: o.hide_render=not room
    bg.inputs[1].default_value=.004 if room else 0
    for i,o in enumerate(patch): o.hide_render=L!=f's{i}'
    sc.render.filepath=OUT+L+'.exr'; bpy.ops.render.render(write_still=True); print('DONE',L,flush=True)
