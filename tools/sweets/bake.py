# dense sweet -> light mesh with three pictures (colour under an even sky, relief, gloss)
import sys,time; sys.path.insert(0,'.')
from scene import *
k=sys.argv[1]; N=int(sys.argv[2]); spp=int(sys.argv[3]); TRI=dict(mkhabez=9000,dziriette=9000,baklawa=6000).get(k,5200); VX=dict(mkhabez=.030,dziriette=.034).get(k,.04)
s=reset(spp); world((1,1,1),1.0); SSS.update({q:0 for q in SSS}); hi=sweet(k); t=time.time()
lo=hi.copy(); lo.data=hi.data.copy(); lo.name='low'; bpy.context.collection.objects.link(lo); lo.data.materials.clear()
bpy.context.view_layer.objects.active=lo; hi.select_set(False); lo.select_set(True)
r=lo.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=VX; r.adaptivity=0; bpy.ops.object.modifier_apply(modifier='r')
n=len(lo.data.polygons)*2; d=lo.modifiers.new('d','DECIMATE'); d.ratio=TRI/n; bpy.ops.object.modifier_apply(modifier='d'); lo.data.polygons.foreach_set('use_smooth',[True]*len(lo.data.polygons))
# the part that lies on the paper is never seen
import bmesh; bm=bmesh.new(); bm.from_mesh(lo.data); bmesh.ops.triangulate(bm,faces=bm.faces[:]); dl=[f for f in bm.faces if f.normal.z<-.8 and f.calc_center_median().z<.18]; bmesh.ops.delete(bm,geom=dl,context='FACES'); bm.to_mesh(lo.data); bm.free()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.006,area_weight=.3,scale_to_bounds=False); bpy.ops.uv.pack_islands(margin=.005,rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.02)); g=bpy.context.object; m,no,l,p=mat('g'); st(p,Base_Color=(.5,.36,.26,1),Roughness=1); g.data.materials.append(m)
m,no,l,p=mat('low'); lo.data.materials.append(m); im=no.new('ShaderNodeTexImage'); no.active=im
bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo; b=s.render.bake; b.use_selected_to_active=True; b.cage_extrusion=.10; b.max_ray_distance=.24; b.margin=10
def bake(tp,size,cs,**kw):
    i=bpy.data.images.new(tp,size,size,float_buffer=tp=='DIFFUSE'); i.colorspace_settings.name=cs; im.image=i; bpy.ops.object.bake(type=tp,**kw); a=np.empty(size*size*4,np.float32); i.pixels.foreach_get(a); return a.reshape(size,size,4)[::-1]
c=bake('DIFFUSE',N,'Linear Rec.709',pass_filter={'DIRECT','INDIRECT','COLOR'}); s.cycles.samples=8; nn=bake('NORMAL',N,'Non-Color'); rr=bake('ROUGHNESS',512,'Non-Color')
me=lo.data; me.calc_loop_triangles(); co=np.array([v.co for v in me.vertices],np.float32); vn=np.array([v.normal for v in me.vertices],np.float32); L=np.array([q.loops for q in me.loop_triangles]); lv=np.array([q.vertex_index for q in me.loops]); uv=np.array([q.uv for q in me.uv_layers.active.data],np.float32)
np.savez(W+f'b-{k}.npz',c=c[...,:3],n=nn[...,:3],r=rr[...,0],co=co,vn=vn,tri=L,lv=lv,uv=uv); print('BAKED',k,len(me.vertices),len(L),round(time.time()-t))
