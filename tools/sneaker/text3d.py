import bpy,numpy as np
from mathutils import Matrix
def word(txt,font,mat,box,thick=.0): # letters stretched to a box (x0,z0,x1,z1) on the plane y=0
    c=bpy.data.curves.new(txt,'FONT'); c.body=txt; c.font=font; c.extrude=thick; c.resolution_u=6; c.space_character=.985; o=bpy.data.objects.new('w_'+txt,c); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat); bpy.context.view_layer.update()
    c.body='H'; bpy.context.view_layer.update(); hb=[v[1] for v in o.bound_box]; c.body=txt; bpy.context.view_layer.update(); b=[v[:] for v in o.bound_box]; x0,x1=min(v[0] for v in b),max(v[0] for v in b); y0,y1=min(hb),max(hb); X0,Z0,X1,Z1=box; sx=(X1-X0)/(x1-x0); sz=(Z1-Z0)/(y1-y0); return o,(x0,y0,sx,sz)
