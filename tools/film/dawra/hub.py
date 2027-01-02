# the inside of a freewheel: ring with teeth in the hub, body with three pawls on springs. Blender, Cycles.
# hub.py sheet frames out.jpg [cols] | run f0 f1 dir
import bpy, math, sys, os, random
from mathutils import Vector, Matrix
import numpy as np
D2=math.pi*2; FPS=30; NT=24; PIT=D2/NT
RM,DEP=1.66,.17                       # teeth: outer radius of the valley and height (cm)
RP,ARM=1.13,.66                       # pivot and length of a pawl
PAW=[math.radians(a) for a in (78,198,318)]   # where the tips are
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'
def mat(n,c,r,m=1,aniso=0,coat=0,bump=0,scale=1):
    M=bpy.data.materials.new(n); M.use_nodes=True; t=M.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; b.inputs['Anisotropic'].default_value=aniso; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
    if aniso:
        g=t.nodes.new('ShaderNodeTangent'); g.direction_type='RADIAL'; g.axis='Y'; t.links.new(g.outputs[0],b.inputs['Tangent'])
    if bump:   # fine marks of the lathe, rings around the axle, and a little oil
        co=t.nodes.new('ShaderNodeTexCoord'); se=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(co.outputs['Object'],se.inputs[0]); L=t.nodes.new('ShaderNodeVectorMath'); L.operation='LENGTH'; cx=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(se.outputs[0],cx.inputs[0]); t.links.new(se.outputs[2],cx.inputs[1]); t.links.new(cx.outputs[0],L.inputs[0])
        no=t.nodes.new('ShaderNodeTexNoise'); no.noise_dimensions='1D'; no.inputs['Scale'].default_value=46*scale; no.inputs['Detail'].default_value=3; t.links.new(L.outputs['Value'],no.inputs['W']); bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.004; t.links.new(no.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
        n2=t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=1.7; t.links.new(co.outputs['Object'],n2.inputs['Vector']); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.35; mr.inputs['From Max'].default_value=.65; mr.inputs['To Min'].default_value=r*.72; mr.inputs['To Max'].default_value=r*1.35; t.links.new(n2.outputs[0],mr.inputs[0]); t.links.new(mr.outputs[0],b.inputs['Roughness'])
    return M
STEEL=mat('steel',(.80,.82,.86),.24,1,.5,0,.5); ORANGE=mat('orange',(1.0,.165,.012),.30,1,.45,.25,.35); GREEN=mat('green',(.010,.36,.155),.30,1,.3,.25,.3); GOLD=mat('gold',(1.0,.64,.21),.20,1); BALL=mat('ball',(.9,.91,.93),.05,1); DARK=mat('dark',(.10,.105,.115),.34,1,.4,0,.4); SPR=mat('spring',(.86,.88,.92),.16,1); SPOKE=mat('spoke',(.82,.84,.88),.18,1); COG=mat('cog',(.42,.435,.46),.30,1,.4,0,.35)
def obj(n,me,m,par=None,bev=0,seg=3,smooth=True):
    o=bpy.data.objects.new(n,me); S.collection.objects.link(o); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(28); b.harden_normals=True
    else:
        pass
    if par: o.parent=par
    return o
def prism(n,outline,y0,y1,m,par=None,bev=.012,holes=()):
    # outline and holes: lists of (x,z); front is y0 (towards the camera)
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=(y1-y0)/2
    for pts in (outline,*holes):
        sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=True
        for p,(x,z) in zip(sp.points,pts): p.co=(x,z,0,1)
    t=bpy.data.objects.new('t',cu); S.collection.objects.link(t); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg)); bpy.data.objects.remove(t); me.transform(Matrix.Rotation(math.pi/2,4,'X')); me.transform(Matrix.Translation((0,(y0+y1)/2,0)))
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(1),verts=bm.verts,edges=bm.edges); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    return obj(n,me,m,par,bev)
def lathe(n,prof,m,par=None,N=160,sm=True):
    V=[];F=[]; k=len(prof)
    for i in range(N):
        a=i/N*D2
        for r,y in prof: V.append((r*math.cos(a),y,r*math.sin(a)))
    for i in range(N):
        for j in range(k-1): a=i*k+j; b=((i+1)%N)*k+j; F.append((a,a+1,b+1,b))
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],F); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=obj(n,me,m,par)
    e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=math.radians(40); return o
circ=lambda r,n=64,x=0,z=0,a0=0: [(x+r*math.cos(a0+i/n*D2),z+r*math.sin(a0+i/n*D2)) for i in range(n)]
# radius of the teeth at angle a of the ring: falls slowly, then steps out
def teeth(a):
    u=(a/PIT)%1.0
    return RM-DEP*min(1,max(0,(u-.16)/.84))**.92
def ringline():
    P=[]
    for i in range(NT):
        for u in (0.0,.05,.10,.16,.30,.45,.60,.75,.88,.96,.999): a=(i+u)*PIT; r=teeth(a); P.append((r*math.cos(a),r*math.sin(a)))
    return P
WHEEL=bpy.data.objects.new('wheel',None); BODY=bpy.data.objects.new('body',None); CAS=bpy.data.objects.new('cas',None)
for e in (WHEEL,BODY,CAS): S.collection.objects.link(e)
ring=prism('ring',circ(2.02,128),0,.95,STEEL,WHEEL,.014,[ringline()])
lathe('shell',[(2.02,.02),(2.05,-.05),(2.22,-.07),(2.30,-.05),(2.36,.03),(2.42,.10),(2.60,.16),(2.70,.15),(3.02,.13),(3.06,.16),(3.07,.20),(3.07,.34),(3.04,.38),(2.5,.50),(2.35,.8),(2.2,2.6)],ORANGE,WHEEL)
back=lathe('floor',[(2.1,.97),(1.2,.97),(.3,.97)],DARK,WHEEL)
# spokes: heads on the flange, going out
import itertools
def rod(n,a,b,r,m,par,N=10):
    a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=r,depth=(b-a).length); o=bpy.context.object; o.name=n; o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); o.location=(a+b)/2; o.data.materials.append(m); o.parent=par
    for p in o.data.polygons: p.use_smooth=True
    return o
for i in range(16):
    a=i/16*D2; lead=1 if i%2 else -1; x,z=2.84*math.cos(a),2.84*math.sin(a); b=a+lead*1.02; L=20
    dx,dz=math.cos(b)*L+x*0-x,math.sin(b)*L-z; y=.02 if lead>0 else .46
    rod('sp',(x,y,z),(x+dx,y+.5,z+dz),.055,SPOKE,WHEEL); bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=10,radius=.105,location=(x,.05,z)); h=bpy.context.object; h.scale=(1,.55,1); h.data.materials.append(SPOKE); h.parent=WHEEL
    for p in h.data.polygons: p.use_smooth=True
# body with three pockets
def pivot(tip): return tip+.345
def bodyline():
    P=[]; n=720
    for i in range(n):
        a=i/n*D2; r=1.40
        for t in PAW:
            p=pivot(t); d=(a-t+math.pi)%D2-math.pi   # 0 at the tip, .345 at the pivot
            if -.10<d<.52:
                f=1.02 if d<.24 else 1.02-.10*math.sin((d-.24)/.28*math.pi)**.5
                k=1
                if d<-.06: k=(d+.10)/.04
                if d>.49: k=(.52-d)/.03
                r=1.40+(f-1.40)*max(0,min(1,k))**.5
        P.append((r*math.cos(a),r*math.sin(a)))
    return P
prism('core',bodyline(),.10,.95,GREEN,BODY,.016,[circ(1.00-.14,96)])
lathe('race',[(.90,.08),(.865,.02),(.82,.015),(.79,.04),(.775,.14),(.76,.30),(.775,.46),(.90,.50)],STEEL,BODY,128)
lathe('lip',[(.905,.10),(.91,.055),(.98,.05),(1.0,.10)],GREEN,BODY,128)
AX=bpy.data.objects.new('ax',None); S.collection.objects.link(AX)
lathe('inner',[(.30,-.10),(.315,-.13),(.44,-.13),(.47,-.10),(.475,.02),(.50,.06),(.515,.15),(.53,.30),(.50,.45),(.3,.5)],STEEL,AX,128)
prism('axle',circ(.305,64),-.06,.5,DARK,AX,.02,[[(.17*math.cos(i*D2/6+.2),.17*math.sin(i*D2/6+.2)) for i in range(6)]]); lathe('deep',[(.25,.45),(0,.45)],DARK,AX,32)
CAGE=bpy.data.objects.new('cage',None); S.collection.objects.link(CAGE)
for i in range(11):
    a=i/11*D2; bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=.118,location=(.645*math.cos(a),.20,.645*math.sin(a))); o=bpy.context.object; o.data.materials.append(BALL); o.parent=CAGE
    for p in o.data.polygons: p.use_smooth=True
lathe('bfloor',[(.50,.42),(.80,.42)],DARK,AX,96)
# pawls: drawn with the pivot at 0 and the tip at +x
def pawlline():
    w=.155; P=[(w*math.cos(a),w*math.sin(a)) for a in np.linspace(math.pi*.5,math.pi*1.5,18)]; P+=[(.18,-.150),(.36,-.120),(.52,-.085),(ARM-.045,-.055),(ARM-.012,-.030),(ARM,0),(ARM-.006,.052),(ARM-.035,.085),(ARM-.09,.098),(.40,.135),(.2,.155)]; return P
PL=[]
for k,t in enumerate(PAW):
    o=prism('pawl%d'%k,pawlline(),.14,.80,GOLD,BODY,.018); p=pivot(t); o.location=(RP*math.cos(p),0,RP*math.sin(p)); PL.append(o)
    pin=lathe('pin%d'%k,[(0,.06),(.045,.06),(.06,.075),(.06,.9)],BALL,o,40)
# coil spring: length 1 along z
def coil(n,m,par,r=.072,w=.017,turns=4.6):
    V=[];F=[];N=150;K=10
    for i in range(N):
        u=i/(N-1); a=u*turns*D2; c=Vector((r*math.cos(a),r*math.sin(a),u)); tx=Vector((-math.sin(a),math.cos(a),.15)).normalized(); n1=Vector((math.cos(a),math.sin(a),0)); n2=tx.cross(n1)
        for j in range(K): b=j/K*D2; q=n1*math.cos(b)*w+n2*math.sin(b)*w; V.append((c.x+q.x,c.y+q.y,c.z+q.z*3.2))
    for i in range(N-1):
        for j in range(K): a=i*K+j; b=i*K+(j+1)%K; F.append((a,b,b+K,a+K))
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],F); return obj(n,me,m,par)
SP=[coil('coil%d'%k,SPR,BODY) for k in range(3)]
# cassette that closes over it at the end (same numbers as the page)
def cogline(t,r):
    P=[]
    for i in range(t):
        for u,d in ((0,-.24),(.16,-.24),(.36,.34),(.62,.34),(.84,-.24)): a=(i+u)/t*D2; P.append(((r+d)*math.cos(a),(r+d)*math.sin(a)))
    return P
for j,t in enumerate((11,12,13,15,17,19,22,25,28)):
    r=t*1.27/D2; prism('cog%d'%t,cogline(t,r),j*.36-3.3,j*.36-3.3+.18,COG,CAS,.02,[circ(1.55 if t>13 else .9,48)]+([circ(.28,20,(r-.95)*math.cos(q/9*D2+j*.2),(r-.95)*math.sin(q/9*D2+j*.2)) for q in range(9)] if t>21 else []))
lathe('lock',[(.62,-3.52),(.66,-3.58),(1.2,-3.58),(1.32,-3.5),(1.36,-3.4),(1.36,-3.3)],DARK,CAS,96)
# ---------- movement ----------
W1=PIT/.5; A0,TA=58,.33   # one tooth for each beat in the end
T_PUSH=4.0; BITE=4.25
def phi(t):  # how far the wheel has turned clockwise
    f=lambda t: W1*t+A0*2/5*(1-max(0,1-t/2)**5)
    if t<=3.55: return f(t)
    base=f(3.55); u=t-3.55; stop=base+W1*.16*(1-math.exp(-u/.16))
    if t<=BITE: return stop
    return base+W1*.16*(1-math.exp(-(BITE-3.55)/.16))+push(t)-push(BITE)
def push(t):  # how far the body has turned clockwise
    if t<T_PUSH: return 0
    return SLACK*min(1,((t-T_PUSH)/(BITE-T_PUSH)))**2.2 if t<BITE else SLACK+gear(t-BITE)
def gear(u): return .18*u+.9*u*u
SLACK=.1
def arm(rt,tip):  # where the tip is when it stands at the radius rt: angle of the tip in the frame of the body
    return pivot(tip)-math.acos(max(-1,min(1,(RP*RP+rt*rt-ARM*ARM)/(2*RP*rt))))
LOW=RM-DEP-.010
def wall(rt,ph,b): return teeth(arm(rt,PAW[0])-b+ph)-.010
# the tip falls over the edge exactly at the second beat of the slow part
_ph=phi; OFF=(-(arm(LOW,PAW[0])+_ph(2.0)))%PIT
def phi(t): return _ph(t)+OFF
LAST=6.9; DT=1/(FPS*8); ts=np.arange(-.1,LAST,DT); tl=[float(t) for t in ts]
def track(slack):  # all three pawls move alike. The spring pushes the tip out, the ramp pushes it in
    global SLACK
    SLACK=slack; rt=LOW; R_=[]
    for t in tl:
        ph,b=phi(t),push(t); w=(phi(t+.002)-phi(t-.002))/.004
        if t>=BITE: R_.append(rt); continue
        if rt>wall(rt,ph,b)+1e-6:
            while rt>LOW and rt>wall(rt,ph,b): rt-=.002
            rt=max(rt,LOW)
        else:
            lim=rt+(.030 if w<14 else .004)
            while rt<min(lim,RM-.010) and rt+.002<=wall(rt+.002,ph,b): rt+=.002
        R_.append(rt)
    return R_
SLACK=0; R0=track(0); i4=next(i for i,t in enumerate(tl) if t>=T_PUSH); rr=R0[i4]
b_=0
while True:   # the body turns until the tip stands against the step
    while rr<RM-.010 and rr+.001<=wall(rr+.001,phi(T_PUSH),b_): rr+=.001
    u=((arm(rr,PAW[0])-b_-.0005+phi(T_PUSH))/PIT)%1
    if u<.03 or b_>PIT: break
    b_+=.001
RT=track(b_)
if __name__=='__main__':
    print('OFF',round(OFF,4),'SLACK',round(b_,4)); J=[(round(tl[i],3),round(RT[i+2]-RT[i],3)) for i in range(len(tl)-2) if 1.4<tl[i]<4.3 and RT[i+2]-RT[i]>.03]; print('falls',J); print('bite',[round(RT[i],3) for i in range(i4,i4+70,8)])
def key(o,path,idx,ts,vs):
    o.animation_data_create(); o.animation_data.action=o.animation_data.action or bpy.data.actions.new(o.name); ac=o.animation_data.action
    fc=ac.fcurve_ensure_for_datablock(o,path,index=idx) if hasattr(ac,'fcurve_ensure_for_datablock') else ac.fcurves.new(path,index=idx)
    fc.keyframe_points.add(len(ts)); co=np.empty(len(ts)*2); co[::2]=np.array(ts)*FPS; co[1::2]=vs; fc.keyframe_points.foreach_set('co',co)
    for k in fc.keyframe_points: k.interpolation='LINEAR'
    fc.update()
key(WHEEL,'rotation_euler',1,tl,[phi(t) for t in tl]); key(BODY,'rotation_euler',1,tl,[push(t) for t in tl]); key(CAGE,'rotation_euler',1,tl,[(phi(t)*0+push(t)*.55) for t in tl]); key(CAS,'rotation_euler',1,tl,[push(t) for t in tl])
T_CAS=5.72
ease=lambda u: 1 if u>=1 else (0 if u<=0 else u*u*(3-2*u))
key(CAS,'location',1,tl,[-(1-ease((t-(T_CAS-.42))/.42)**1.0)*30-.0 for t in tl])
for k,tip in enumerate(PAW):
    an=[];sl=[];sx=[];sz=[];sr=[]; q=pivot(tip); P=(RP*math.cos(q),RP*math.sin(q)); last=None
    for t,rt in zip(tl,RT):
        at=arm(rt,tip); cur=math.atan2(rt*math.sin(at)-P[1],rt*math.cos(at)-P[0])
        if last is not None:
            while cur-last>math.pi: cur-=D2
            while cur-last<-math.pi: cur+=D2
        last=cur; an.append(-cur)
        # spring from the floor of the pocket to the under side of the arm
        g=(P[0]+math.cos(cur)*.40+math.sin(cur)*.10,P[1]+math.sin(cur)*.40-math.cos(cur)*.10); f=q-.235; fl=(.985*math.cos(f),.985*math.sin(f)); dx,dz=g[0]-fl[0],g[1]-fl[1]; sl.append(math.hypot(dx,dz)); sx.append(fl[0]); sz.append(fl[1]); sr.append(math.atan2(dx,dz))
    key(PL[k],'rotation_euler',1,tl,an); o=SP[k]; o.location.y=.47; key(o,'location',0,tl,sx); key(o,'location',2,tl,sz); key(o,'rotation_euler',1,tl,sr); key(o,'scale',2,tl,sl)
for o in bpy.data.objects:
    if o.type=='MESH': o.cycles.use_motion_blur=True; o.cycles.motion_steps=4
# ---------- light ----------
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.7,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.035
def area(loc,to,sx,sy,p,c=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=c; o=bpy.data.objects.new('a',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
K=area((-7,-9,9),(0,0,.3),3.2,11,3000,(1,.93,.82)); R=area((10,-4.5,-1),(0,0,0),1.6,12,1500,(.72,.86,1)); B=area((1,-3,-10),(0,0,0),9,1.6,800,(1,.55,.25)); F=area((1.5,-13,4),(0,0,0),5,5,420,(.9,.96,1)); G_=area((5.5,-12,-5.5),(0,0,.6),6,5,480,(1,.95,.86))
# ---------- camera: place, look, width of the picture in cm ----------
cam=bpy.data.cameras.new('c'); CO=bpy.data.objects.new('c',cam); S.collection.objects.link(CO); S.camera=CO; cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=85; cam.dof.use_dof=True; FO=bpy.data.objects.new('f',None); S.collection.objects.link(FO); cam.dof.focus_object=FO
KEYS=[ # second, direction (x,y,z), target, width, f-stop
 (0.0,(.12,-1,.08),(0,0,0),4.35,1.6),(1.2,(.02,-1,.16),(0,0,.03),3.75,1.4),(2.1,(-.34,-1,.42),(.18,.10,1.33),1.95,.62),(3.9,(-.10,-1,.50),(.22,.10,1.36),1.72,.60),(4.9,(.30,-1,.34),(.1,.1,.75),3.3,.9),(5.7,(.27,-1,.10),(0,-1.2,0),6.3,2.0),(6.4,(.27,-1,.09),(0,-2.2,0),7.2,2.4),(6.9,(.27,-1,.09),(0,-2.2,0),8.2,2.6)]
def spline(i,t):
    T_=[k[0] for k in KEYS]; j=max(0,min(len(KEYS)-2,sum(1 for x in T_ if x<=t)-1)); u=max(0,min(1,(t-T_[j])/(T_[j+1]-T_[j]))); g=lambda n: np.array(KEYS[max(0,min(len(KEYS)-1,n))][i],float)
    p0,p1,p2,p3=g(j-1),g(j),g(j+1),g(j+2); h=T_[j+1]-T_[j]; m1=(p2-p0)/(T_[min(j+1,len(T_)-1)]-T_[max(j-1,0)]+1e-9)*h; m2=(p3-p1)/(T_[min(j+2,len(T_)-1)]-T_[j]+1e-9)*h; a=u*u; b=a*u; return (2*b-3*a+1)*p1+(b-2*a+u)*m1+(-2*b+3*a)*p2+(b-a)*m2
def pose(t):
    d=Vector(spline(1,t)).normalized(); to=Vector(spline(2,t)); wd=float(spline(3,t)); dist=wd*cam.lens/36; return to+d*dist,(-d).to_track_quat('-Z','Z').to_euler(),to,float(spline(4,t))
tc=np.arange(-.1,LAST,1/FPS/2); L_=[[] for _ in range(10)]
prev=None
for t in tc:
    p,e,f,fs=pose(float(t))
    if prev: e.make_compatible(prev)
    prev=e.copy()
    for i,v in enumerate((*p,*e,*f,fs)): L_[i].append(v)
tc=[float(x) for x in tc]
for i in range(3): key(CO,'location',i,tc,L_[i]); key(CO,'rotation_euler',i,tc,L_[3+i]); key(FO,'location',i,tc,L_[6+i])
def setf(t): cam.dof.aperture_fstop=pose(t)[3]
S.render.use_motion_blur=True; S.render.motion_blur_shutter=.55; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.denoising_prefilter='ACCURATE'; S.cycles.max_bounces=5; S.cycles.glossy_bounces=4; S.cycles.diffuse_bounces=1; S.cycles.transmission_bounces=0; S.cycles.use_light_tree=False; S.cycles.caustics_reflective=False; S.cycles.sample_clamp_indirect=6
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95; S.render.use_persistent_data=True; S.render.resolution_percentage=100
def shot(f,path):
    S.frame_set(int(f)); setf(f/FPS); S.render.filepath=path; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a=sys.argv[1:]; W=int(os.environ.get('W','720')); S.render.resolution_x=W; S.render.resolution_y=W*16//9; S.cycles.samples=int(os.environ.get('N','20'))
    import time
    if a[0]=='sheet':
        from PIL import Image
        fr=[int(x) for x in a[1].split(',')]; ims=[]
        for f in fr: t=time.time(); shot(f,'/tmp/h.jpg'); ims.append(Image.open('/tmp/h.jpg').convert('RGB')); print(f,round(time.time()-t,1),flush=True)
        c=int(a[3]) if len(a)>3 else 4; w_,h_=ims[0].size; Z=Image.new('RGB',(w_*c,h_*((len(ims)+c-1)//c)))
        for i,m in enumerate(ims): Z.paste(m,(i%c*w_,i//c*h_))
        Z.save(a[2],quality=90)
    else:
        os.makedirs(a[3],exist_ok=True)
        for f in range(int(a[1]),int(a[2])):
            p=f'{a[3]}/{f:04d}.jpg'
            if os.path.exists(p): continue
            t=time.time(); shot(f,p); print('F',f,round(time.time()-t,1),flush=True)
