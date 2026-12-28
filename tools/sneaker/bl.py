import bpy,sys,math,numpy as np
from mathutils import Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def add(name,V,T,mat=None,col=None,S=.01):
    me=bpy.data.meshes.new(name); V=np.asarray(V,np.float32)*S; T=np.asarray(T,np.int32); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index',T.ravel()); k=T.shape[1]; me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,T.size,k,dtype=np.int32)); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if mat: me.materials.append(mat)
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def lin(h): h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in c)
def simple(name,hexc,rough=.5,metal=0,spec=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*lin(hexc),1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec; return m
def area(loc,sx,sy,col,p,look=(1.45,0,.5)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.color=col; l.energy=p; o=bpy.data.objects.new('a',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(pos,tgt,fov,asp=1.6):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); o.location=pos; o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); c.sensor_fit='HORIZONTAL'; c.lens=18/math.tan(math.radians(fov/2)); s.camera=o; return o
def world(col,st=.6):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*lin(col),1); w.node_tree.nodes['Background'].inputs[1].default_value=st
def cyc(W,H,spp):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=1; c.adaptive_min_samples=4; c.denoising_quality='BALANCED'; c.denoising_prefilter='FAST'; c.caustics_reflective=False; c.caustics_refractive=False; c.transmission_bounces=2; c.sample_clamp_indirect=4; s.render.resolution_x=W; s.render.resolution_y=H; s.render.use_persistent_data=True; s.view_settings.view_transform='Khronos PBR Neutral'; s.view_settings.look='None'
def shot(path): bpy.context.scene.render.filepath=path; bpy.context.scene.render.image_settings.file_format='JPEG' if path.endswith('jpg') else 'PNG'; bpy.ops.render.render(write_still=True)
VIEWS={'side':((1.45,9.5,1.6),(1.45,0,.55),19),'med':((1.45,-9.5,1.6),(1.45,0,.55),19),'q':((6.6,5.6,4.6),(1.5,0,.52),20),'top':((1.45,.01,10),(1.45,0,0),19),'front':((9.5,1.0,2.6),(1.6,0,.5),15),'back':((-6.6,3.6,3.2),(1.3,0,.55),20)}
