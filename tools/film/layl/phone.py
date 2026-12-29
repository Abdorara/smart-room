# the phone in a dark room: one picture of the room, one of the light that the screen gives (white)
import bpy, sys, math
OUT=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'
S.render.resolution_x=1080; S.render.resolution_y=1920; S.view_settings.view_transform='Standard'
# camera looks straight at the phone: 1 unit = 1 cm, 560 px of screen width = 7.0 cm
PX=80.0 # px per cm
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; D=60; co.location=(0,-D,0); co.rotation_euler=(math.pi/2,0,0); cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.lens=24*D/(1920/PX)
def y2z(y): return (960-y)/PX
W,H=7.0,7.0*844/390; top=560; zc=y2z(top)-H/2; print('screen px',540-W*PX/2,top,W*PX,H*PX)
def mat(n,c,r,m=0,e=None,es=0,coat=0,ior=1.5):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; b.inputs['Coat Weight'].default_value=coat; b.inputs['IOR'].default_value=ior
    if e: b.inputs['Emission Color'].default_value=(*e,1); b.inputs['Emission Strength'].default_value=es
    return M
def rrect(w,h,r,n=24):
    p=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1): a=math.radians(a0+90*i/n); p.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return p
def slab(name,w,h,r,y0,y1,m,bev=0):
    P=rrect(w,h,r); n=len(P); L=[]; V=[]; F=[]
    rings=[(0,y0+0)] if not bev else []
    prof=[(-bev*(1-math.sin(t*math.pi/2/8)), y0+bev*(1-math.cos(t*math.pi/2/8))) for t in range(9)]+[(-bev*(1-math.cos(t*math.pi/2/8)), y1-bev*(1-math.sin(t*math.pi/2/8))) for t in range(9)] if bev else [(0,y0),(0,y1)]
    for d,y in prof:
        Q=rrect(w+2*d,h+2*d,max(.01,r+d)); V+=[(a,y,b+zc) for a,b in Q]
    for k in range(len(prof)-1):
        for i in range(n): j=(i+1)%n; F.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    F.append(tuple(range(n))[::-1]); F.append(tuple(range((len(prof)-1)*n,len(prof)*n)))
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.validate(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); return o
metal=mat('metal',(.30,.27,.36),.22,1); black=mat('black',(.004,.004,.006),.05,0,coat=.5)
slab('body',W+.62,H+.62,1.12,0,.82,metal,.20); slab('glass',W+.40,H+.40,1.02,-.03,.10,black,.03)
scr=slab('screen',W,H,.86,-.035,-.03,mat('scr',(0,0,0),.1,0,(1,1,1),0),0)
bt=slab('btn',.12,1.5,.05,.28,.56,metal,.02); bt.location=(W/2+.33,0,2.0)
zf=zc-(H+.62)/2
bpy.ops.mesh.primitive_plane_add(size=1); fl=bpy.context.object; fl.scale=(160,120,1); fl.location=(0,20,zf); 
stone=mat('stone',(.020,.017,.028),.16,0,coat=0); nt=stone.node_tree; no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=9; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],no.inputs['Vector']); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.10; mr.inputs['To Max'].default_value=.30; nt.links.new(no.outputs['Fac'],mr.inputs['Value']); nt.links.new(mr.outputs['Result'],nt.nodes['Principled BSDF'].inputs['Roughness']); fl.data.materials.append(stone)
bpy.ops.mesh.primitive_plane_add(size=1); wl=bpy.context.object; wl.scale=(200,120,1); wl.rotation_euler=(math.pi/2,0,0); wl.location=(0,26,zf+50); wl.data.materials.append(mat('wall',(.16,.13,.20),.9))
def area(loc,rot,sx,sy,p,c=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=c; o=bpy.data.objects.new('a',l); S.collection.objects.link(o); o.location=loc; d=__import__('mathutils').Vector(rot)-__import__('mathutils').Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
A=[area((-16,6,6),(0,0,zc),3,22,2600,(1,.78,.60)),area((17,5,2),(0,0,zc),2,20,1700,(.72,.62,1)),area((0,14,16),(0,26,2),16,6,3400,(.62,.48,1))]
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.015,.04,1); w.node_tree.nodes['Background'].inputs[1].default_value=.25
S.cycles.samples=160; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_depth='16'
S.render.filepath=OUT+'/roomA.png'; bpy.ops.render.render(write_still=True)
for o in A: o.hide_render=True
w.node_tree.nodes['Background'].inputs[1].default_value=0
scr.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.0
# the room light of the screen: stronger than the picture of the screen itself
scr.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5.0
S.render.filepath=OUT+'/roomB.png'; bpy.ops.render.render(write_still=True)
