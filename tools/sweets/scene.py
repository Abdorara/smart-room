import bpy,math,sys,numpy as np
from mathutils import Vector
W='/home/claude/work/sn/'
def lin(c): return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in [v/255 for v in c])
def reset(spp=32,view='AgX',look='AgX - Medium High Contrast',exp=0):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
    s.view_settings.view_transform=view; s.view_settings.look=look; s.view_settings.exposure=exp; return s
def mat(n): m=bpy.data.materials.new(n); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links,next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
def st(b,**k):
    for a,v in k.items():
        a=a.replace('_',' ')
        if a in b.inputs: b.inputs[a].default_value=v
SSS=dict(baklawa=.12,makroud=.10,tcharek=.35,mkhabez=.12,dziriette=.15,ghribia=.2)
def sweet(k,name=None):
    if k in bpy.data.meshes: o=bpy.data.objects.new(name or k,bpy.data.meshes[k]); bpy.context.collection.objects.link(o); return o
    d=np.load(W+f'm-{k}.npz'); v,f,c,g=d['v'],d['f'],d['c'],d['g']; me=bpy.data.meshes.new(k); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    a=me.attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([c,g[:,None]],1).ravel()); b=me.attributes.new('Gl','FLOAT','POINT'); b.data.foreach_set('value',g)
    o=bpy.data.objects.new(name or k,me); bpy.context.collection.objects.link(o); m,n,l,p=mat('s-'+k); t=n.new('ShaderNodeAttribute'); t.attribute_name='Col'; r=n.new('ShaderNodeAttribute'); r.attribute_name='Gl'; l.new(t.outputs['Color'],p.inputs['Base Color']); l.new(r.outputs['Fac'],p.inputs['Roughness']); st(p,Subsurface_Weight=SSS[k],Subsurface_Radius=(1,.45,.2),Subsurface_Scale=.16)
    if k in('baklawa','makroud'): st(p,Coat_Weight=.8 if k=='makroud' else .45,Coat_Roughness=.1 if k=='makroud' else .2,Coat_IOR=1.45)
    if k=='dziriette': st(p,Coat_Weight=.25,Coat_Roughness=.15)
    me.materials.append(m); return o
def area(at,to,w,h,e,col=(1,1,1)):
    d=bpy.data.lights.new('a','AREA'); d.shape='RECTANGLE'; d.size=w; d.size_y=h; d.energy=e; d.color=col; o=bpy.data.objects.new('a',d); o.location=at; o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); return o
def world(c,e):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=e
def cam(at,to,mm,w,h,f=None,dist=None):
    c=bpy.data.cameras.new('c'); c.lens=mm; o=bpy.data.objects.new('c',c); o.location=at; o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); s=bpy.context.scene; s.camera=o; s.render.resolution_x=w; s.render.resolution_y=h; c.clip_end=1000
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=dist or (Vector(to)-Vector(at)).length
    return o
def plane(col,rough=.6,size=200,z=0):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z)); o=bpy.context.object; m,n,l,p=mat('g'); st(p,Base_Color=(*lin(col),1),Roughness=rough); o.data.materials.append(m); return o
def render(path,pct=100,transparent=False):
    s=bpy.context.scene; s.render.resolution_percentage=pct; s.render.film_transparent=transparent; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA' if transparent else 'RGB'; s.render.filepath=path; bpy.ops.render.render(write_still=True)
