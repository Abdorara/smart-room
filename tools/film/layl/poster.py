# python poster.py scale samples out.png [box|both]
import bpy, sys, math, numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; SC,SMP,OUT=float(a[0]),int(a[1]),a[2]
lin=lambda h:[((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (1,3,5)]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.render.resolution_x=2160; S.render.resolution_y=2700; S.render.resolution_percentage=int(SC); S.view_settings.view_transform='Khronos PBR Neutral'
EL,AZ=math.radians(27),math.radians(24); BX,CX=1.02,-1.18
sun=Vector((math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL))); SUNP=4.4; SC_=(1.,.80,.56)
def mat(n,c,r=.5,m=0,**k):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    for q,v in k.items(): b.inputs[q.replace('_',' ')].default_value=v
    return M
def add(o,m,smooth=True):
    o.data.materials.append(m)
    if smooth: [setattr(p,'use_smooth',True) for p in o.data.polygons]
    return o
# ground: its sunlight is the map that light.py traced
bpy.ops.mesh.primitive_plane_add(size=1); G=bpy.context.object; G.scale=(60,60,1); G.location=(0,8,0)
m=bpy.data.materials.new('ground'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.85; L=n.links.new; N=n.nodes.new
g=np.load('ground.npy'); R=g.shape[0]; im=bpy.data.images.new('g',R,R,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'; px=np.ones((R,R,4),np.float32); px[...,:3]=g; im.pixels.foreach_set(px.ravel()); im.update()
geo=N('ShaderNodeNewGeometry'); mp=N('ShaderNodeMapping'); mp.inputs['Location'].default_value=(4.5/9,6.5/9,0); mp.inputs['Scale'].default_value=(1/9,1/9,1); L(geo.outputs['Position'],mp.inputs['Vector']); t=N('ShaderNodeTexImage'); t.image=im; t.extension='EXTEND'; t.interpolation='Cubic'; L(mp.outputs['Vector'],t.inputs['Vector'])
n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=.8; n1.inputs['Detail'].default_value=10; n1.inputs['Roughness'].default_value=.68; L(geo.outputs['Position'],n1.inputs['Vector']); n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=60; n2.inputs['Detail'].default_value=7; L(geo.outputs['Position'],n2.inputs['Vector'])
cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.30; cr.color_ramp.elements[1].position=.72; cr.color_ramp.elements[0].color=(*lin('#c9b0e2'),1); cr.color_ramp.elements[1].color=(*lin('#dcc9ee'),1); L(n1.outputs['Fac'],cr.inputs['Fac']); L(cr.outputs['Color'],b.inputs['Base Color'])
bm=N('ShaderNodeBump'); bm.inputs['Strength'].default_value=.30; bm.inputs['Distance'].default_value=.02; L(n2.outputs['Fac'],bm.inputs['Height']); L(bm.outputs['Normal'],b.inputs['Normal'])
# grazing light shows the grain: the sun is low
dp=N('ShaderNodeVectorMath'); dp.operation='DOT_PRODUCT'; L(bm.outputs['Normal'],dp.inputs[0]); dp.inputs[1].default_value=sun; mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=SUNP/math.pi; mu.use_clamp=False; mx=N('ShaderNodeMath'); mx.operation='MAXIMUM'; mx.inputs[1].default_value=.02; L(dp.outputs['Value'],mx.inputs[0]); L(mx.outputs[0],mu.inputs[0])
v1=N('ShaderNodeVectorMath'); v1.operation='MULTIPLY'; L(t.outputs['Color'],v1.inputs[0]); L(cr.outputs['Color'],v1.inputs[1]); v2=N('ShaderNodeVectorMath'); v2.operation='MULTIPLY'; L(v1.outputs[0],v2.inputs[0]); v2.inputs[1].default_value=SC_
sy=N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],sy.inputs[0]); mr=N('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHERSTEP'; mr.inputs['From Min'].default_value=.2; mr.inputs['From Max'].default_value=7.5; mr.inputs['To Min'].default_value=1; mr.inputs['To Max'].default_value=.10; L(sy.outputs['Y'],mr.inputs['Value']); v3=N('ShaderNodeVectorMath'); v3.operation='SCALE'; L(v2.outputs[0],v3.inputs[0]); L(mr.outputs[0],v3.inputs['Scale']); L(v3.outputs[0],b.inputs['Emission Color']); L(mu.outputs[0],b.inputs['Emission Strength']); G.data.materials.append(m)
# bottle
root=bpy.data.objects.new('r',None); S.collection.objects.link(root); root.location=(BX,0,0); root.rotation_euler=(0,0,math.radians(-22))
glass=lambda n,ior,c=(1,1,1):(lambda M:(M.node_tree.nodes.remove(M.node_tree.nodes['Principled BSDF']),(lambda g:(g.inputs['IOR'].__setattr__('default_value',ior),g.inputs['Roughness'].__setattr__('default_value',0),g.inputs['Color'].__setattr__('default_value',(*c,1)),M.node_tree.links.new(g.outputs[0],M.node_tree.nodes['Material Output'].inputs['Surface'])))(M.node_tree.nodes.new('ShaderNodeBsdfGlass')),M)[-1])((lambda M:(setattr(M,'use_nodes',True),M)[1])(bpy.data.materials.new(n)))
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.5)); o=bpy.context.object; md=o.modifiers.new('b','BEVEL'); md.width=.105; md.segments=14; bpy.ops.object.modifier_apply(modifier='b'); add(o,glass('glass',1.5,(.985,.98,.995))); o.parent=root
bpy.ops.mesh.primitive_uv_sphere_add(segments=160,ring_count=96,radius=.392,location=(0,0,.495)); o=bpy.context.object; liq=glass('perfume',1.365/1.5); va=liq.node_tree.nodes.new('ShaderNodeVolumeAbsorption'); va.inputs['Color'].default_value=(1.,.52,.04,1); va.inputs['Density'].default_value=2.5; liq.node_tree.links.new(va.outputs[0],liq.node_tree.nodes['Material Output'].inputs['Volume']); add(o,liq); o.parent=root
gold=mat('gold',(.95,.66,.38),.20,1)
def cyl(r,z0,z1,m,bev=.02,v=128):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=z1-z0,location=(0,0,(z0+z1)/2)); o=bpy.context.object; md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=5; md.limit_method='ANGLE'; md.angle_limit=.7; bpy.ops.object.modifier_apply(modifier='b'); add(o,m); o.parent=root
    bpy.context.view_layer.objects.active=o; md=o.modifiers.new('w','WEIGHTED_NORMAL'); return o
cyl(.172,1.0,1.10,gold); cyl(.062,1.09,1.18,gold,.004); cyl(.128,1.162,1.44,gold,.022)
import bmesh
o=cyl(.034,0,.012,mat('ring',(.75,.72,.80),.4),.004,48); o.rotation_euler=(math.pi/2,0,0); o.location=(0,-.124,1.335); o2=cyl(.0085,0,.014,mat('hole',(.004,.004,.004),.6),.001,24); o2.rotation_euler=(math.pi/2,0,0); o2.location=(0,-.128,1.335)
f=bpy.data.fonts.load('grenze.ttf'); c=bpy.data.curves.new('t','FONT'); c.body='Layl Abyad'; c.font=f; c.size=.150; c.align_x='CENTER'; c.extrude=.0006; o=bpy.data.objects.new('t',c); S.collection.objects.link(o); c.materials.append(mat('print',(.02,.004,.05),.5)); o.rotation_euler=(math.pi/2,0,0); o.location=(0,-.5012,.455); o.parent=root
def card_(loc,rot,sx,sy,p,c):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc); o=bpy.context.object; o.scale=(sx,sy,1); o.rotation_euler=rot; cm=mat('cardlight',(0,0,0),1); q=cm.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(*c,1); q.inputs['Emission Strength'].default_value=p; add(o,cm,False); o.visible_camera=False; o.visible_diffuse=False; o.visible_glossy=False; o.visible_shadow=False
card_((BX+.5,3.2,1.6),(math.radians(90),0,-AZ),6,3.2,.95,(1.,.90,.80)); card_((BX+.3,1.9,.004),(0,0,0),6,2.6,.72,(1.,.86,.80))
# carton: plain, closed, a little flap line
card=mat('card',lin('#d9d2c6'),.8); 
bpy.ops.mesh.primitive_cube_add(size=1,location=(CX,0,.71)); o=bpy.context.object; o.scale=(.92,.92,1.42); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.rotation_euler=(0,0,math.radians(14)); md=o.modifiers.new('b','BEVEL'); md.width=.008; md.segments=3; bpy.ops.object.modifier_apply(modifier='b'); add(o,card,False); box=o
bpy.ops.mesh.primitive_cube_add(size=1,location=(CX,0,1.424)); o=bpy.context.object; o.scale=(.915,.905,.010); o.rotation_euler=(math.radians(.7),0,math.radians(14)); add(o,card,False)
# light
s=bpy.data.lights.new('sun','SUN'); s.energy=SUNP; s.color=SC_; s.angle=.02; so=bpy.data.objects.new('sun',s); S.collection.objects.link(so); so.rotation_euler=sun.to_track_quat('Z','Y').to_euler()
rc=bpy.data.collections.new('lit'); [rc.objects.link(o) for o in S.collection.all_objects if o.type in('MESH','FONT') and o is not G and o.visible_camera]; so.light_linking.receiver_collection=rc
def area(loc,to,sx,sy,p,c):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=c; o=bpy.data.objects.new('a',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
area((-4.5,-5.5,4.6),(0,0,.7),2.2,4.5,95,(.80,.74,1.)); area((3.6,-3.4,2.4),(1,0,.6),.8,3.2,26,(1.,.86,.74))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],rp.inputs['Fac'])
e=rp.color_ramp.elements; e[0].position=0; e[0].color=(*lin('#ffb27a'),1); e[1].position=.55; e[1].color=(*lin('#3a1a86'),1); k=e.new(.10); k.color=(*lin('#d77fb0'),1); k=e.new(.26); k.color=(*lin('#7a49c4'),1); nt.links.new(rp.outputs['Color'],bg.inputs['Color']); bg.inputs['Strength'].default_value=.55
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; co.location=(-.10,-9.6,5.0); co.rotation_euler=(Vector((-.10,-.28,.78))-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=74; cam.sensor_fit='VERTICAL'; cam.sensor_height=36
S.cycles.samples=SMP; S.cycles.use_denoising=True; S.cycles.denoising_prefilter='ACCURATE'; S.cycles.max_bounces=14; S.cycles.transmission_bounces=14; S.cycles.glossy_bounces=6; S.cycles.diffuse_bounces=2; S.cycles.sample_clamp_indirect=12; S.cycles.caustics_refractive=False; S.cycles.caustics_reflective=False; S.render.image_settings.file_format='PNG'; S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
