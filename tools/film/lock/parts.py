# shapes of the lock (own design), in millimetres: axis along x, the key goes in from +x, pins stand along y
import bpy,bmesh,numpy as np,json,math,sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context; col=C.scene.collection
R=6.5; BX=[9.2,4.4,-.4,-5.2,-10.0]; L=[5.6,7.4,4.6,6.6,5.2]; FL=-2.0; TOP=3.4
def link(n,me): o=bpy.data.objects.new(n,me); col.objects.link(o); return o
def prism(n,pts,a,b,axis): # polygon (two coordinates) pushed along axis
    bm=bmesh.new(); f=(lambda p,t:(t,p[0],p[1])) if axis=='x' else (lambda p,t:(p[0],p[1],t)) if axis=='z' else (lambda p,t:(p[0],t,p[1]))
    A=[bm.verts.new(f(p,a)) for p in pts]; Bv=[bm.verts.new(f(p,b)) for p in pts]; bm.faces.new(A[::-1]); bm.faces.new(Bv); k=len(pts); [bm.faces.new((A[i],A[(i+1)%k],Bv[(i+1)%k],Bv[i])) for i in range(k)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); return link(n,me)
circ=lambda r,n=96,c=(0,0),a0=0:[(c[0]+r*math.cos(2*math.pi*i/n+a0),c[1]+r*math.sin(2*math.pi*i/n+a0)) for i in range(n)]
def cut(o,t,op='DIFFERENCE'):
    m=o.modifiers.new('b','BOOLEAN'); m.object=t; m.operation=op; m.solver='EXACT'; C.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(t)
def bevel(o,w,seg=3,ang=32):
    m=o.modifiers.new('v','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(ang); m.use_clamp_overlap=True; m.harden_normals=False; C.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='v')
def out(o,name,ang=30):
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(ang)); 
    m=o.modifiers.new('w','WEIGHTED_NORMAL'); m.keep_sharp=True; m.weight=100; C.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='w'); me=o.data; me.calc_loop_triangles()
    P=np.array([me.vertices[l.vertex_index].co[:] for l in me.loops],np.float32); N=np.array([c.vector[:] for c in me.corner_normals],np.float32); I=np.array([t.loops[:] for t in me.loop_triangles],np.int64).ravel()
    np.concatenate([P[I],N[I]],1).astype('<f4').tofile(f'site/{name}.bin'); print(name,len(I)//3)
# housing of clear plastic: round part and tower
a=math.asin(5.5/9.4); prof=[]; T=21.4
arc=[(9.4*math.cos(t),9.4*math.sin(t)) for t in np.linspace(math.pi/2-a,-math.pi*1.5+a,120)]  # (y,z) from +z side of the tower round the bottom
arc=[(9.4*math.cos(t),9.4*math.sin(t)) for t in np.linspace(a,2*math.pi-a,120)] # angle from +y
tw=[(T-1.8+1.8*math.cos(t),-5.5+1.8-1.8*math.sin(t)) for t in np.linspace(math.pi/2,0,9)]+[(T-1.8+1.8*math.cos(t),5.5-1.8+1.8*math.sin(t)) for t in np.linspace(0,math.pi/2,9)]
h=prism('housing',arc+tw,-15,13.4,'x'); cut(h,prism('c',circ(R+.06),-20,20,'x'))
for x in BX: cut(h,prism('c',circ(1.62,48,(x,0)),4,19.0,'y'))
bevel(h,.35,3,40); out(h,'housing',35)
# the cylinder that turns, open in front so that the pins can be seen, with a round face
p=prism('plug',circ(R),-15,13.5,'x'); cut(p,prism('c',[(-20,0),(20,0),(20,20),(-20,20)],-20,20,'y')); fl=prism('f',circ(8.0),13.55,15.3,'x'); cut(p,prism('c',[(-5.7,-1.2),(3.95,-1.2),(3.95,1.2),(-5.7,1.2)],-20,20,'x')); cut(fl,prism('c',[(-5.7,-1.2),(3.95,-1.2),(3.95,1.2),(-5.7,1.2)],-20,20,'x'))
for x in BX: cut(p,prism('c',circ(1.52,48,(x,0)),-2.2,20,'y'))
bevel(p,.16,2,40); bevel(fl,.3,3,40); out(p,'plug',35); out(fl,'face',35)
# keys: the depth of every cut is what makes the pin meet the line
def key(name,cuts,bow):
    e=[(-14.6,-1.9)]; xs=[]
    W=.62; pts=[(-14.6,-2.6),(-12.9,-.9)]
    for x,c in sorted(zip(BX,cuts)): xs.append((x-W,c)); xs.append((x+W,c))
    top=[]; prev=(-14.6,-2.7)
    for i,(x,c) in enumerate(xs):
        if i%2==0: # climb to the ridge between two cuts at 45 degrees and down again
            x0,c0=prev; r=(c0+c+(x-x0))/2; rx=x0+(r-c0)
            if r>TOP: top+= [(x0+(TOP-c0),TOP),(x-(TOP-c),TOP)]
            elif rx>x0+.02 and rx<x-.02: top.append((rx,r))
        top.append((x,c)); prev=(x,c)
    x0,c0=prev; top+= [(x0+(TOP-c0),TOP),(16.4,TOP)]
    poly=[(-14.6,-2.7)]+top+[(16.4,5.6),(19.5,5.6)]+bow+[(19.5,-7.2),(16.4,-7.2),(16.4,-5.2),(-13.0,-5.2)]
    k=prism(name,poly[::-1],-1.0,1.0,'z')
    for z in(1.0,-1.0): cut(k,prism('c',[(-20,-3.9),(16.0,-3.9),(16.0,-2.9),(-20,-2.9)],z-.32,z+.32,'z'))
    cut(k,prism('c',circ(2.1,48,(35.5,-.8)),-5,5,'z')); bevel(k,.1,2,25); out(k,name,28); return [q for q in poly if q[1]>-2.8 and q[0]<16.4]
ro=lambda cx,cy,r,a,b,n=12:[(cx+r*math.cos(t),cy+r*math.sin(t)) for t in np.linspace(math.radians(a),math.radians(b),n)]
good=[R-l for l in L]; bad=[good[0],good[1]+1.7,good[2],good[3]+1.25,good[4]]; bad[2]-=1.5
A=key('key',good,ro(23,4.7,6,120,60)+ro(34.5,4.5,6,60,0)+ro(34.5,-6.1,6,0,-60)+ro(23,-6.3,6,-60,-120))
B=key('wrong',bad,ro(29.5,-.8,11.2,140,-140,40))
json.dump(dict(R=R,BX=BX,L=L,FL=FL,good=A,bad=B),open('site/lock.json','w')); print(A)
