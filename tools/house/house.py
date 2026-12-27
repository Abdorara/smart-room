# Scale model of a house in three layers that lift apart: geometry, textures, baked light. z is up, the front looks to -y (south-east).
import bpy, bmesh, math, random, sys, json, numpy as np
from mathutils import Vector, Matrix, noise
random.seed(4)
OUT='out/'; W,D=12.0,9.0; H=2.9; SL=.22; T=.22; TI=.13   # footprint, storey, slab, outer and inner wall
bpy.ops.wm.read_factory_settings(use_empty=True)
MATS={}
def hexc(h): h=h.lstrip('#'); return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)/255>.04045 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4)]
SPEC=dict(wall=('#f1ece1',.9),slab=('#dcd6c9',.9),frame=('#23272b',.45),oak=('#c99a63',.6),terra=('#c76f4a',.75),green=('#5c9a83',.35),blue=('#4d86b8',.3),terrazzo=('#d9cfc4',.5),
 grass=('#8fa556',1),cork=('#b98d5f',.95),paving=('#cfc7b8',.85),mustard=('#e2a21c',.95),red=('#c9452e',.95),pink=('#ea93a6',.95),navy=('#34598f',.95),linen=('#f6f1e6',.95),wood=('#a9743f',.55),dark=('#38332f',.6),
 leaf=('#66873f',1),leaf2=('#8a9a3c',1),bark=('#6d5238',1),steel=('#a7abb0',.35),kitchen=('#2d6a5c',.5),white=('#ffffff',.6),lamp=('#ffd79a',.8),water=('#2aa3b5',.08),solar=('#1d2c4c',.25),stripe=('#e9604a',.9),basin=('#fbfaf6',.25))
ORDER=list(SPEC)
for n,(c,r) in SPEC.items():
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*hexc(c),1); b.inputs['Roughness'].default_value=r; MATS[n]=m
class Layer:
    def __init__(s,name): s.name=name; s.objs=[]; s.glass=[]; s.lamps=[]
def new(L,bm,mat,name='o',bevel=0,seg=2,smooth=False,inside=0):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(MATS[mat])
    if bevel: md=o.modifiers.new('b','BEVEL'); md.width=bevel; md.segments=seg; md.limit_method='ANGLE'; md.harden_normals=True
    if smooth or bevel:
        for p in me.polygons: p.use_smooth=True
    o['inside']=inside; o['bev']=bevel; L.objs.append(o); return o
def box(L,x0,x1,y0,y1,z0,z1,mat,bevel=0,inside=0,rot=0,seg=2):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); 
    for v in bm.verts: v.co=Vector(((v.co.x)*(x1-x0),(v.co.y)*(y1-y0),(v.co.z)*(z1-z0)))
    M=Matrix.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))@Matrix.Rotation(rot,4,'Z'); bmesh.ops.transform(bm,matrix=M,verts=bm.verts); return new(L,bm,mat,bevel=bevel,seg=seg,inside=inside)
def cyl(L,x,y,z0,z1,r,mat,r2=None,n=28,bevel=0,inside=0):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=z1-z0); bmesh.ops.translate(bm,vec=(x,y,(z0+z1)/2),verts=bm.verts)
    o=new(L,bm,mat,bevel=bevel,inside=inside)
    for p in o.data.polygons: p.use_smooth=abs(p.normal.z)<.9
    return o
def foliage(L,x,y,z,r,mat='leaf',sq=1.,sub=3):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    s=random.random()*50
    for v in bm.verts:
        p=v.co.copy(); n=noise.noise(p*2.1+Vector((s,0,0)))*.22+noise.noise(p*6+Vector((0,s,0)))*.13+noise.noise(p*13+Vector((0,0,s)))*.07; v.co=p*(1+n)*r; v.co.z*=sq
    bmesh.ops.translate(bm,vec=(x,y,z),verts=bm.verts); return new(L,bm,mat,smooth=True)
def wall(L,a,b,z,h=H,t=T,op=(),mat='wall',inside=0,frame=True):
    # a, b: ends on the centre line (parallel to x or y). op: (from start, width, sill, head, kind) kind: w window, d door, g glass door
    ax=0 if abs(b[0]-a[0])>abs(b[1]-a[1]) else 1; s0=min(a[ax],b[ax]); s1=max(a[ax],b[ax]); c=a[1-ax]
    def B(u0,u1,z0,z1,m=mat,th=t,off=0,**k):
        if u1-u0<.004 or z1-z0<.004: return
        if ax==0: return box(L,u0,u1,c-th/2+off,c+th/2+off,z+z0,z+z1,m,inside=inside,**k)
        return box(L,c-th/2+off,c+th/2+off,u0,u1,z+z0,z+z1,m,inside=inside,**k)
    cur=s0
    for (o,w,si,he,kd) in sorted(op):
        u0=s0+o; u1=u0+w; B(cur,u0,0,h); B(u0,u1,0,si); B(u0,u1,he,h); cur=u1
        if kd in 'wg' and frame:
            f=.055; B(u0,u1,he-f,he,'frame',.09); B(u0,u1,si,si+f,'frame',.09); B(u0,u0+f,si+f,he-f,'frame',.09); B(u1-f,u1,si+f,he-f,'frame',.09)
            n=max(1,round(w/1.15)); 
            for i in range(1,n): q=u0+w*i/n; B(q-f/2,q+f/2,si+f,he-f,'frame',.07)
            L.glass.append((ax,u0+f,u1-f,c,z+si+f,z+he-f))
            if kd=='w': B(u0-.05,u1+.05,si-.06,si,'slab',t+.12)
        if kd=='d' and frame:
            f=.05; B(u0,u0+f,0,he,'wood',t+.04); B(u1-f,u1,0,he,'wood',t+.04); B(u0,u1,he-f,he,'wood',t+.04)
    B(cur,s1,0,h)
def lamp(L,x,y,z,cord=.7,r=.2,z1=None):
    cyl(L,x,y,z,z+cord,.012,'dark',n=8,inside=1); cyl(L,x,y,z-.2,z,r,'lamp',r2=r*.45,inside=1); L.lamps.append((x,y,z-.28))
def floorlamp(L,x,y,z): cyl(L,x,y,z,z+.03,.17,'dark',inside=1); cyl(L,x,y,z,z+1.35,.016,'dark',n=10,inside=1); cyl(L,x,y,z+1.32,z+1.62,.21,'lamp',r2=.15,inside=1); L.lamps.append((x,y,z+1.3))
def plant(L,x,y,z,s=1): cyl(L,x,y,z,z+.32*s,.13*s,'terra',r2=.17*s,inside=1); o=foliage(L,x,y,z+.62*s,.33*s,'leaf2',1.15,2); o['inside']=1
def chair(L,x,y,z,a,mat='wood'):
    c,s=math.cos(a),math.sin(a)
    def P(u,v): return x+u*c-v*s,y+u*s+v*c
    px,py=P(0,0); box(L,px-.21,px+.21,py-.21,py+.21,z+.40,z+.46,mat,.02,1,a)
    qx,qy=P(0,.2); box(L,qx-.21,qx+.21,qy-.02,qy+.02,z+.46,z+.86,mat,.015,1,a)
    for u in(-.17,.17):
        for v in(-.17,.17): lx,ly=P(u,v); cyl(L,lx,ly,z,z+.41,.018,mat,n=8,inside=1)
def table(L,x,y,z,w,d,mat='wood',h=.74):
    box(L,x-w/2,x+w/2,y-d/2,y+d/2,z+h-.05,z+h,mat,.02,1)
    for u in(-w/2+.09,w/2-.09):
        for v in(-d/2+.09,d/2-.09): cyl(L,x+u,y+v,z,z+h-.04,.03,mat,n=10,inside=1)
def bed(L,x,y,z,w,l,a,mat):
    c,s=math.cos(a),math.sin(a)
    def B(u0,u1,v0,v1,z0,z1,m,b):
        cx,cy=(u0+u1)/2,(v0+v1)/2; X=x+cx*c-cy*s; Y=y+cx*s+cy*c; w_,l_=u1-u0,v1-v0; box(L,X-w_/2,X+w_/2,Y-l_/2,Y+l_/2,z+z0,z+z1,m,b,1,a,3)
    B(-w/2-.04,w/2+.04,-l/2-.04,l/2+.04,.08,.28,'wood',.02); B(-w/2,w/2,-l/2,l/2,.26,.50,'linen',.07); B(-w/2-.05,w/2+.05,-l/2-.06,l/2-.62,.33,.56,mat,.07); B(-w/2-.04,w/2+.04,l/2+.02,l/2+.09,.1,1.0,'wood',.03)
    for u in((-w/4,w/4) if w>1.2 else (0,)): B(u-.31,u+.31,l/2-.45,l/2-.06,.48,.64,'white',.08)
def sofa(L,x,y,z,w,a,mat='mustard',chaise=False):
    c,s=math.cos(a),math.sin(a)
    def B(u0,u1,v0,v1,z0,z1,m=mat,b=.08):
        cx,cy=(u0+u1)/2,(v0+v1)/2; X=x+cx*c-cy*s; Y=y+cx*s+cy*c; w_,l_=u1-u0,v1-v0; box(L,X-w_/2,X+w_/2,Y-l_/2,Y+l_/2,z+z0,z+z1,m,b,1,a,3)
    B(-w/2,w/2,-.45,.45,.1,.30); B(-w/2,w/2,.25,.47,.1,.80); B(-w/2,-w/2+.2,-.45,.45,.1,.60); B(w/2-.2,w/2,-.45,.45,.1,.60); n=round((w-.4)/.85)
    for i in range(n): u0=-w/2+.2+(w-.4)*i/n; B(u0+.01,u0+(w-.4)/n-.01,-.44,.24,.29,.47,mat,.07)
    if chaise: B(w/2-1.1,w/2-.02,-1.5,-.4,.1,.44)
def stairs(L,x0,x1,y0,z0,z1,n=15,dirn=1,mat='oak'):
    r=(z1-z0)/n; g=.25
    for i in range(n): a=y0+dirn*i*g; b=a+dirn*g; box(L,x0,x1,min(a,b),max(a,b)+0,z0+r*i-(.12 if i else 0),z0+r*(i+1),mat,.01,1)
# ------------------------------------------------------------------ ground floor
G=Layer('ground'); z=0
def floor(L,x0,x1,y0,y1,z,mat): box(L,x0,x1,y0,y1,z,z+.03,mat,0,1)
box(G,-.1,W+.1,-.1,D+.1,-SL,0,'slab')
floor(G,T/2,6.5,T/2,5.2,0,'terra'); floor(G,6.5,W-T/2,T/2,4.6,0,'green'); floor(G,T/2,4.2,5.2,D-T/2,0,'oak'); floor(G,4.2,7.4,5.2,D-T/2,0,'terrazzo'); floor(G,7.4,9.6,4.6,D-T/2,0,'blue'); floor(G,9.6,W-T/2,4.6,D-T/2,0,'oak'); floor(G,6.5,7.4,4.6,5.2,0,'terrazzo')
wall(G,(0,0),(W,0),0,op=[(.9,4.6,0,2.45,'g'),(7.3,3.9,0,2.45,'g')]); wall(G,(0,D),(W,D),0,op=[(1.2,1.6,.9,2.3,'w'),(5.2,1.1,0,2.3,'d'),(8.0,.9,1.5,2.3,'w'),(10.1,1.2,.9,2.3,'w')])
wall(G,(0,0),(0,D),0,op=[(1.4,2.2,.5,2.3,'w'),(6.3,1.5,.9,2.3,'w')]); wall(G,(W,0),(W,D),0,op=[(1.0,2.0,1.0,2.3,'w'),(6.0,1.5,.9,2.3,'w')])
wall(G,(T/2,5.2),(7.4,5.2),0,t=TI,op=[(4.75,1.5,0,2.3,'d'),(2.9,.9,0,2.15,'d')],inside=1); wall(G,(7.4,4.6),(W-T/2,4.6),0,t=TI,op=[(3.0,.9,0,2.15,'d')],inside=1); wall(G,(4.2,5.2),(4.2,D-T/2),0,t=TI,inside=1); wall(G,(7.4,4.6),(7.4,D-T/2),0,t=TI,op=[(2.3,.85,0,2.15,'d')],inside=1); wall(G,(9.6,4.6),(9.6,D-T/2),0,t=TI,inside=1); wall(G,(6.5,T/2),(6.5,2.0),0,t=TI,inside=1)
z=.03
box(G,1.3,4.9,1.1,3.7,z,z+.02,'red',.005,1); sofa(G,3.1,3.85,z,2.9,0,'mustard',True); table(G,2.7,2.3,z,1.15,.65,'wood',.36); box(G,.45,.80,.5,.95,z,z+.0,'dark') if 0 else None
sofa(G,1.05,2.2,z,1.0,math.pi/2,'navy'); box(G,5.0,6.3,.22,.0+.62,z,z+.5,'wood',.02,1); box(G,5.1,6.2,.40,.44,z+.6,z+1.25,'dark',.02,1); floorlamp(G,.62,3.6,z); plant(G,.55,.62,z,1.25); plant(G,6.15,4.75,z,.9); box(G,5.6,6.42,2.5,4.4,z,z+2.1,'wood',.015,1)
for k in range(5): box(G,5.55,5.62,2.56+.36*k,2.88+.36*k,z+.3,z+.62,random.choice(['red','navy','linen','green']),.01,1); box(G,5.55,5.62,2.56+.36*k,2.80+.36*k,z+1.0,z+1.3,random.choice(['mustard','navy','linen','pink']),.01,1)
# kitchen
box(G,11.25,11.87,.35,4.45,z,z+.88,'kitchen',.01,1); box(G,11.22,11.89,.33,4.47,z+.88,z+.93,'white',.01,1); box(G,9.7,11.25,3.88,4.5,z,z+.88,'kitchen',.01,1); box(G,9.7,11.25,3.86,4.5,z+.88,z+.93,'white',.01,1); box(G,11.4,11.75,2.2,2.8,z+.925,z+.935,'steel',.01,1); box(G,11.38,11.78,3.2,3.75,z+.93,z+.94,'dark',.005,1); box(G,9.05,9.68,3.85,4.5,z,z+2.0,'steel',.02,1)
table(G,8.5,1.75,z,2.1,.95,'wood'); [chair(G,7.85+.65*i,2.45,z,0,'dark') for i in range(3)]; [chair(G,7.85+.65*i,1.05,z,math.pi,'dark') for i in range(3)]; lamp(G,8.1,1.75,1.75); lamp(G,8.9,1.75,1.75); cyl(G,8.5,1.75,z+.74,z+.80,.17,'linen',r2=.22,inside=1); foliage(G,8.5,1.75,z+.86,.10,'red',.7,2)['inside']=1
# guest room, bath, office, hall
bed(G,2.0,7.75,z,1.4,2.0,0,'pink'); box(G,.35,.95,8.3,8.75,z,z+.5,'wood',.02,1); box(G,3.45,4.08,5.6,7.6,z,z+2.1,'white',.02,1); lamp(G,2.0,6.6,2.05,.5); box(G,1.0,3.0,5.7,7.1,z,z+.02,'linen',.005,1)
box(G,7.55,8.35,8.0,8.8,z,z+.10,'basin',.03,1); box(G,8.75,9.5,6.4,8.5,z,z+.55,'basin',.09,1,seg=4); box(G,8.87,9.38,6.55,8.35,z+.50,z+.56,'water',.02,1); box(G,7.55,8.0,5.0,6.2,z+.5,z+.80,'wood',.02,1); box(G,7.58,7.97,5.3,5.9,z+.80,z+.92,'basin',.04,1); lamp(G,8.4,5.6,2.1,.45,.13)
table(G,11.35,7.2,z,.7,1.8,'wood'); chair(G,10.7,7.2,z,-math.pi/2,'red'); box(G,9.72,10.02,5.0,8.6,z,z+1.9,'wood',.015,1); box(G,11.45,11.5,6.8,7.6,z+.85,z+1.3,'dark',.01,1); lamp(G,10.8,6.9,2.0,.55)
stairs(G,4.35,5.35,8.75,0+.0,H+SL,14,-1); lamp(G,6.4,7.0,2.05,.5); plant(G,7.0,8.5,z,1.0); box(G,5.6,7.0,5.9,7.6,z,z+.015,'navy',.004,1)
# ------------------------------------------------------------------ first floor
F=Layer('first'); zf=H+SL
def slabhole(L,z): # slab with the opening of the stairs
    for a in((-.1,4.28,-.1,D+.1),(5.42,W+.1,-.1,D+.1),(4.28,5.42,-.1,5.35),(4.28,5.42,8.9,D+.1)): box(L,a[0],a[1],a[2],a[3],z-SL,z,'slab')
slabhole(F,zf); z=zf
floor(F,T/2,5.6,T/2+1.5,5.1,z,'oak'); floor(F,5.6,W-T/2,T/2,4.3,z,'oak'); floor(F,T/2,4.2,5.1,D-T/2,z,'blue'); floor(F,5.42,7.6,5.1,D-T/2,z,'terrazzo'); floor(F,4.2,5.42,5.1,5.35,z,'terrazzo'); floor(F,7.6,W-T/2,4.3,D-T/2,z,'oak'); floor(F,5.6,7.6,4.3,5.1,z,'terrazzo')
box(F,0,5.6,0,1.5,z,z+.03,'terra')
wall(F,(5.6,0),(W,0),z,op=[(.7,2.2,0,2.4,'g'),(3.9,1.6,.7,2.3,'w')]); wall(F,(0,1.5),(5.6,1.5),z,op=[(.8,3.9,0,2.45,'g')]); wall(F,(5.6,0),(5.6,1.5),z)
wall(F,(0,D),(W,D),z,op=[(1.3,1.2,1.3,2.3,'w'),(5.9,1.2,.9,2.3,'w'),(8.8,2.0,.9,2.3,'w')]); wall(F,(0,1.5),(0,D),z,op=[(1.0,1.6,.9,2.3,'w'),(5.2,.8,1.4,2.3,'w')]); wall(F,(W,0),(W,D),z,op=[(1.2,1.8,.9,2.3,'w'),(5.6,1.8,.9,2.3,'w')])
wall(F,(T/2,5.1),(5.6,5.1),z,t=TI,op=[(4.4,.9,0,2.15,'d')],inside=1); wall(F,(5.6,1.5),(5.6,5.1),z,t=TI,inside=1); wall(F,(5.6,4.3),(W-T/2,4.3),z,t=TI,op=[(.55,.9,0,2.15,'d')],inside=1); wall(F,(4.2,5.1),(4.2,D-T/2),z,t=TI,op=[(.35,.8,0,2.15,'d')],inside=1); wall(F,(7.6,4.3),(7.6,D-T/2),z,t=TI,op=[(1.6,.9,0,2.15,'d')],inside=1)
# balcony rail
for i in range(27): cyl(F,.12+i*.212,.1,z,z+.95,.014,'frame',n=8)
for i in range(6): cyl(F,.1,.3+i*.2,z,z+.95,.014,'frame',n=8)
box(F,.07,5.6,.07,.13,z+.95,z+1.0,'wood',.01); box(F,.07,.13,.07,1.4,z+.95,z+1.0,'wood',.01)
zi=z+.03
bed(F,2.6,3.95,zi,1.8,2.1,0,'navy'); box(F,1.0,1.5,4.4,4.85,zi,zi+.5,'wood',.02,1); box(F,3.7,4.2,4.4,4.85,zi,zi+.5,'wood',.02,1); box(F,1.0,4.3,2.0,3.9,zi,zi+.02,'mustard',.005,1); lamp(F,1.25,4.6,zi+1.35,.9,.13); lamp(F,3.95,4.6,zi+1.35,.9,.13); plant(F,.6,2.05,zi,1.3); sofa(F,4.9,2.35,zi,1.0,-math.pi*.75,'pink')
table(F,1.0,.75,zi,.7,.7,'dark',.7); chair(F,1.6,.75,zi,math.pi/2,'red'); chair(F,.45,.75,zi,-math.pi/2,'red') if 0 else None; plant(F,5.1,.6,zi,1.2)
bed(F,7.2,2.95,zi,1.0,2.0,0,'red'); bed(F,10.6,2.95,zi,1.0,2.0,0,'green' if 0 else 'mustard'); box(F,8.1,9.7,1.4,3.0,zi,zi+.02,'pink',.005,1); box(F,8.35,9.35,3.75,4.2,zi,zi+1.1,'white',.02,1); lamp(F,8.9,2.3,zi+1.75,.7,.24)
for i,(a,b,m) in enumerate(((8.6,1.9,'navy'),(9.0,2.2,'red'),(9.25,1.8,'mustard'))): box(F,a,a+.16,b,b+.16,zi+.02,zi+.18,m,.015,1,.3*i)
box(F,.35,1.2,5.5,7.6,zi,zi+.55,'basin',.10,1,seg=4); box(F,.47,1.08,5.65,7.45,zi+.5,zi+.56,'water',.02,1); box(F,1.7,3.2,8.35,8.8,zi+.45,zi+.8,'wood',.02,1); box(F,1.85,2.35,8.42,8.75,zi+.8,zi+.92,'basin',.04,1); box(F,2.55,3.05,8.42,8.75,zi+.8,zi+.92,'basin',.04,1); lamp(F,2.4,6.9,zi+2.0,.5,.15); box(F,3.55,4.05,7.7,8.4,zi,zi+.42,'basin',.08,1)
bed(F,10.4,7.6,zi,1.4,2.0,0,'kitchen'); table(F,8.35,8.4,zi,1.2,.6,'wood'); chair(F,8.35,7.75,zi,math.pi,'dark'); box(F,8.6,10.9,4.42,4.95,zi,zi+2.2,'white',.02,1); lamp(F,9.2,6.6,zi+1.85,.6,.2); box(F,8.6,10.6,5.6,7.0,zi,zi+.02,'red',.005,1)
plant(F,6.9,8.4,zi,1.1); lamp(F,6.5,6.8,zi+1.95,.55,.17); box(F,5.75,5.80,5.4,8.8,zi,zi+.95,'white',.01,1) if 0 else None
for i in range(17): cyl(F,5.46,5.45+i*.205,z,z+.92,.013,'frame',n=8,inside=1)
box(F,5.43,5.49,5.4,8.85,z+.92,z+.97,'wood',.01,1)
# ------------------------------------------------------------------ roof
R=Layer('roof'); zr=2*(H+SL); z=zr
box(R,-.1,W+.1,-.1,D+.1,z-SL,z,'slab'); box(R,T,W-T,T,D-T,z,z+.04,'terrazzo')
for a in((0,W,-.0,.0),): pass
wall(R,(-.0,0),(W,0),z,h=.55,t=.2); wall(R,(0,D),(W,D),z,h=.55,t=.2); wall(R,(0,0),(0,D),z,h=.55,t=.2); wall(R,(W,0),(W,D),z,h=.55,t=.2)
for a in((-.13,W+.13,-.14,.14),(-.13,W+.13,D-.14,D+.14),(-.14,.14,.14,D-.14),(W-.14,W+.14,.14,D-.14)): box(R,a[0],a[1],a[2],a[3],z+.55,z+.61,'slab',.01)
# stair house
wall(R,(4.2,5.3),(6.6,5.3),z,h=2.3,t=.18,op=[(1.35,.85,0,2.0,'d')]); wall(R,(4.2,8.6),(6.6,8.6),z,h=2.3,t=.18); wall(R,(4.2,5.3),(4.2,8.6),z,h=2.3,t=.18,op=[(1.0,1.2,1.0,1.9,'w')]); wall(R,(6.6,5.3),(6.6,8.6),z,h=2.3,t=.18); box(R,4.0,6.8,5.1,8.8,z+2.3,z+2.44,'slab',.01)
# solar panels (tilted), pergola, sofa, plants
for i in range(3):
    for j in range(2):
        o=box(R,-.82,.82,-.52,.52,-.02,.02,'solar',.004); fr=box(R,-.85,.85,-.55,.55,-.03,.0,'steel',.004)
        for q in(o,fr): q.data.transform(Matrix.Translation((8.0+i*1.75,6.35+j*1.55,z+.42))@Matrix.Rotation(math.radians(24),4,'X'))
        box(R,8.0+i*1.75-.7,8.0+i*1.75+.7,6.75+j*1.55,6.80+j*1.55,z+.04,z+.60,'steel')
for x in(.9,5.3):
    for y in(.9,3.9): box(R,x-.06,x+.06,y-.06,y+.06,z+.04,z+2.35,'wood',.01)
for y in(.9,3.9): box(R,.6,5.6,y-.05,y+.05,z+2.35,z+2.5,'wood',.01)
for i in range(15): box(R,.72+i*.335,.78+i*.335,.55,4.25,z+2.5,z+2.62,'wood',.008)
sofa(R,3.1,3.35,z+.04,2.6,0,'linen'); table(R,3.1,2.1,z+.04,1.1,.7,'wood',.38); box(R,1.6,4.6,1.4,2.9,z+.04,z+.055,'navy',.004)
for x,y,s in((.7,4.7,1.5),(11.2,.8,1.6),(10.3,.75,1.2),(7.2,.75,1.4),(6.2,4.6,1.1)): plant(R,x,y,z+.04,s)
for i in range(3): box(R,7.6+i*1.15,8.2+i*1.15,1.7,3.5,z+.25,z+.36,'white',.03); box(R,7.62+i*1.15,8.18+i*1.15,1.72,3.48,z+.36,z+.43,('red','mustard','navy')[i],.03); [cyl(R,7.68+i*1.15+a,1.85+b,z+.04,z+.26,.03,'wood',n=8) for a in(0,.44) for b in(0,1.5)]
# ------------------------------------------------------------------ garden and base
B=Layer('base'); X0,X1,Y0,Y1=-4.6,16.6,-8.2,12.6; g0=-SL
box(B,X0,X1,Y0,Y1,g0-1.0,g0-.10,'cork',.05); px0,px1,py0,py1=1.0,8.4,-6.5,-3.0
for a in((X0+.25,X1-.25,py1,Y1-.25),(X0+.25,X1-.25,Y0+.25,py0),(X0+.25,px0,py0,py1),(px1,X1-.25,py0,py1)): box(B,a[0],a[1],a[2],a[3],g0-.10,g0-.02,'grass')
box(B,-.6,W+.6,-2.5,0,g0-.06,g0+.02,'paving',.01); 
for a in((px0-.45,px1+.45,py0-.45,py0),(px0-.45,px1+.45,py1,py1+.45),(px0-.45,px0,py0,py1),(px1,px1+.45,py0,py1)): box(B,a[0],a[1],a[2],a[3],g0-.10,g0+.03,'paving',.012)
box(B,px0,px1,py0,py1,g0-.12,g0-.045,'water')
for i in range(6): box(B,13.0,15.6,-7.2+i*3.05,-4.4+i*3.05,g0-.06,g0+.0,'paving',.02)
for i in range(4): box(B,5.0,6.5,9.3+i*.75,9.9+i*.75,g0-.06,g0+.01,'paving',.02)
for i in range(3): bx=9.6+i*1.2; box(B,bx,bx+.65,-6.2,-4.3,g0+.22,g0+.32,'white',.03); box(B,bx+.02,bx+.63,-6.18,-4.32,g0+.32,g0+.40,'stripe',.03)
cyl(B,9.3,-5.1,g0,g0+2.3,.03,'wood',n=10); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=False,segments=16,radius1=1.35,radius2=.02,depth=.5); bmesh.ops.translate(bm,vec=(9.3,-5.1,g0+2.35),verts=bm.verts); um=new(B,bm,'linen'); um.data.materials.append(MATS['stripe']); 
for i,p in enumerate(um.data.polygons): p.material_index=i%2
sd=um.modifiers.new('s','SOLIDIFY'); sd.thickness=.03
def tree(x,y,h,r,m='leaf'):
    cyl(B,x,y,g0-.02,g0+h,.07,'bark',r2=.045,n=10); foliage(B,x,y,g0+h+r*.5,r,m,1.05,4); foliage(B,x+r*.6,y+r*.2,g0+h+r*.1,r*.62,m,1,3); foliage(B,x-r*.55,y-r*.35,g0+h+r*.15,r*.58,m,1,3)
for a in((-3.0,-5.6,2.4,1.35),(-3.1,3.5,2.9,1.5),(-2.4,10.6,2.2,1.3,'leaf2'),(2.2,11.2,2.6,1.25),(9.6,11.2,2.5,1.45),(14.6,11.0,2.8,1.35,'leaf2'),(12.2,-6.9,1.7,.9,'leaf2')): tree(*a)
for i in range(14): foliage(B,X0+.75+random.uniform(-.08,.08),-2.6+i*.95 if i<5 else 5.0+(i-5)*.8,g0+.38,.55,'leaf',.95,3) if i!=6 else None
for i in range(17): foliage(B,X0+1.6+i*1.18,Y0+.8+random.uniform(-.06,.06),g0+.36,.55,('leaf','leaf2')[i%3==0],.9,3) if not 9<i<12 else None
for i in range(7): foliage(B,.4+i*.55+random.uniform(-.1,.1),-.35 if i<0 else 9.75,g0+.25,.32,('leaf2','leaf')[i%2],.9,2)
LAYERS=[B,G,F,R]
