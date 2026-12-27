# headphones of our own design, every part modelled; cup axis = +Z (outward), headband = +Y. sizes in cm
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler
HERE=os.path.dirname(os.path.abspath(__file__)); cm=.1; PI=math.pi; TAU=2*PI
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(h): 
    h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4))
class N: # tiny node helper
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes['Principled BSDF']
    def n(s,k,**i):
        x=s.t.nodes.new('ShaderNode'+k)
        for a,v in i.items():
            if a in x.inputs: x.inputs[a].default_value=v
            else: setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def set(s,**k):
        for a,v in k.items(): s.b.inputs[a.replace('_',' ')].default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 else v
        return s
def P(name,col,rough,metal=0,**k): return N(name).set(Base_Color=col,Roughness=rough,Metallic=metal,**k)
def leather(name,col,scale=26,b=.35):
    s=P(name,col,.42); c=s.n('TexCoord'); rep=scale/26*1.55
    def I(f,k):
        mp=s.n('Mapping'); mp.inputs['Scale'].default_value=(k,k,k); s.l(c.outputs['Object'],mp.inputs['Vector']); i=s.n('TexImage'); i.image=bpy.data.images.load(os.path.join(HERE,f),check_existing=True); i.image.colorspace_settings.name='Non-Color'; i.projection='BOX'; i.projection_blend=.25; s.l(mp.outputs['Vector'],i.inputs['Vector']); return i
    g=I('lea.png',rep*2.0); bp=s.n('Bump',Strength=b,Distance=.0026); s.l(g.outputs['Color'],bp.inputs['Height']); s.l(bp.outputs['Normal'],s.b.inputs['Normal'])
    n2=I('leal.png',.8); r2=s.n('MapRange'); r2.inputs['To Min'].default_value=.34; r2.inputs['To Max'].default_value=.54; s.l(n2.outputs['Color'],r2.inputs['Value']); s.l(r2.outputs['Result'],s.b.inputs['Roughness'])
    return s.m
def brushed(name,col,rough=.27,aniso=.75,axis='Z'):
    s=P(name,col,rough,1); s.b.inputs['Anisotropic'].default_value=aniso; t=s.n('Tangent',direction_type='RADIAL',axis=axis); s.l(t.outputs[0],s.b.inputs['Tangent']); return s.m
CHEST=lin('6a2c1c'); CHAMP=(.80,.70,.57); 
M=dict(leather=leather('leather',lin('74301d')), pad=leather('pad',lin('5c2417'),30), alu=brushed('alu',CHAMP,.24,.7), aluS=P('aluS',CHAMP,.30,1).m, lacq=P('lacq',lin('4a1710'),.32,0,Coat_Weight=1.,Coat_Roughness=.03).m,
 dark=P('dark',(.018,.016,.016),.5).m, darkin=P('darkin',(.035,.030,.029),.62).m, frame=P('frame',(.030,.031,.034),.42).m, steel=brushed('steel',(.62,.62,.64),.22,.5), chrome=P('chrome',(.86,.87,.90),.09,1).m, stitch=P('stitch',lin('e8c9a0'),.7).m,
 gold=P('gold',(.95,.66,.30),.22,1).m, chip=P('chip',(.014,.014,.016),.38).m, tin=P('tin',(.72,.73,.75),.28,1).m, cer=P('cer',(.42,.27,.14),.4).m, red=P('red',lin('b3201a'),.35).m, blk=P('blk',(.012,.012,.012),.35).m, white=P('white',(.78,.76,.70),.4).m, kap=P('kap',lin('c9781c'),.18,0,Coat_Weight=.6).m, cloth=P('cloth',lin('8a4630'),.95).m)
s=P('copper',(.93,.46,.24),.17,1); M['copper']=s.m
# membrane: thin film, mother-of-pearl
s=P('memb',(.80,.78,.76),.20,.85); s.b.inputs['Thin Film Thickness'].default_value=390; s.b.inputs['Thin Film IOR'].default_value=1.45; M['memb']=s.m
def pcbm():
    s=P('pcb',(0,.1,.05),.32,0,Coat_Weight=.4); c=s.n('TexCoord'); mp=s.n('Mapping'); mp.inputs['Scale'].default_value=(1.02,1.02,1); mp.inputs['Location'].default_value=(.5,.5,0); s.l(c.outputs['Object'],mp.inputs['Vector'])
    def I(f,col=True):
        i=s.n('TexImage'); i.image=bpy.data.images.load(os.path.join(HERE,f)); i.extension='REPEAT'
        if not col: i.image.colorspace_settings.name='Non-Color'
        s.l(mp.outputs['Vector'],i.inputs['Vector']); return i
    a,h,m=I('pcb.png'),I('pcb_h.png',0),I('pcb_m.png',0); s.l(a.outputs['Color'],s.b.inputs['Base Color']); s.l(m.outputs['Color'],s.b.inputs['Metallic']); bp=s.n('Bump',Strength=.5,Distance=.003); s.l(h.outputs['Color'],bp.inputs['Height']); s.l(bp.outputs['Normal'],s.b.inputs['Normal']); return s.m
M['pcb']=pcbm()
def batm():
    s=P('bat',(.6,.6,.62),.34,.25); c=s.n('TexCoord'); mp=s.n('Mapping'); W,H=2.9*cm,4.02*cm; mp.inputs['Scale'].default_value=(1/W,1/H,1); mp.inputs['Location'].default_value=(.5,.5,0); i=s.n('TexImage'); i.image=bpy.data.images.load(os.path.join(HERE,'bat.png')); i.extension='EXTEND'; s.l(c.outputs['Object'],mp.inputs['Vector']); s.l(mp.outputs['Vector'],i.inputs['Vector']); s.l(i.outputs['Color'],s.b.inputs['Base Color']); return s.m
M['bat']=batm()
COL=sc.collection
def obj(name,me,mat,smooth=True,parent=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(name,me); COL.objects.link(o); 
    if mat: me.materials.append(M[mat] if isinstance(mat,str) else mat)
    if smooth and hasattr(me,'polygons'):
        for p in me.polygons: p.use_smooth=True
    o.location=Vector(loc)*cm; o.rotation_euler=rot
    if parent: o.parent=parent
    return o
def empty(name,parent=None):
    o=bpy.data.objects.new(name,None); COL.objects.link(o); o.parent=parent; return o
EX=2.35
def ov(t,a,b,ex=EX): c,s_=math.cos(t),math.sin(t); return a*math.copysign(abs(c)**(2/ex),c),b*math.copysign(abs(s_)**(2/ex),s_)
def lathe(name,prof,mat,parent,n=144,oval=True,closed=False,ex=EX,loc=(0,0,0),bump=None,sharp=None):
    """prof: (a,b,z) half axes. bump(theta,k)->dz"""
    vs=[];fs=[]
    for k,(a,b,z) in enumerate(prof):
        for i in range(n):
            t=TAU*i/n; x,y=ov(t,a,b,ex if oval and abs(a-b)>1e-6 else 2); vs.append((x*cm,y*cm,(z+(bump(t,k) if bump else 0))*cm))
    R=len(prof)
    for k in range(R if closed else R-1):
        q=(k+1)%R
        for i in range(n): j=(i+1)%n; fs.append((k*n+i,k*n+j,q*n+j,q*n+i))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=obj(name,me,mat,True,parent,loc); 
    sm=o.modifiers.new('es','EDGE_SPLIT'); sm.split_angle=math.radians(sharp or 32); return o
def rnd(pts,r=.06,seg=4):
    """round the corners of an open profile [(d,z)]"""
    out=[pts[0]]
    for i in range(1,len(pts)-1):
        p,a,b=Vector(pts[i]),Vector(pts[i-1]),Vector(pts[i+1]); ra=min(r,(a-p).length*.45,(b-p).length*.45); u=p+(a-p).normalized()*ra; v=p+(b-p).normalized()*ra
        for s_ in range(seg+1): t=s_/seg; out.append(tuple(u*(1-t)**2+p*2*t*(1-t)+v*t*t))
    out.append(pts[-1]); return out
def ring(A,B,prof): return [(A+d,B+d,z) for d,z in prof]
def box(name,w,d,h,mat,parent,loc=(0,0,0),r=.06,rot=0,bev=.03,seg=5):
    bm=bmesh.new(); vs=[]; r=min(r,w/2-.001,d/2-.001)
    for cx,cy,a0 in ((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
        for i in range(seg+1): a=math.radians(a0+90*i/seg); vs.append(bm.verts.new(((cx+r*math.cos(a))*cm,(cy+r*math.sin(a))*cm,0)))
    f=bm.faces.new(vs); e=bmesh.ops.extrude_face_region(bm,geom=[f]); up=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)]; bmesh.ops.translate(bm,verts=up,vec=(0,0,h*cm)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=obj(name,me,mat,True,parent,loc,(0,0,rot)); 
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev*cm; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=math.radians(40); b.harden_normals=True
    else: o.modifiers.new('es','EDGE_SPLIT')
    return o
def tube(name,pts,r,mat,parent,res=6,loc=(0,0,0)):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r*cm; cu.bevel_resolution=res; cu.resolution_u=10; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for bp,p in zip(sp.bezier_points,pts): bp.co=Vector(p)*cm; bp.handle_left_type=bp.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,cu); COL.objects.link(o); cu.materials.append(M[mat]); o.parent=parent; o.location=Vector(loc)*cm; return o
def scatter(name,tf,build,mat,parent): # many small copies in one mesh
    bm=bmesh.new()
    for m in tf: build(bm,m)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name,me,mat,True,parent)
def capsule(L,r): return lambda bm,m: bmesh.ops.create_uvsphere(bm,u_segments=8,v_segments=6,radius=1,matrix=m@Matrix.Diagonal((L*cm,r*cm,r*cm,1)))
A,B=4.1,4.75 # half axes of the cup
def cushion(p,k=''):
    prof=[]; ca,cb,hw,hh=A-1.02,B-1.02,1.10,1.12
    for i in range(44):
        t=TAU*i/44; c,s_=math.cos(t),math.sin(t); e=2/2.7; x=hw*math.copysign(abs(c)**e,c); z=hh*math.copysign(abs(s_)**e,s_); prof.append((ca+x,cb+x,-1.12+z))
    lathe('cush'+k,prof,'leather',p,192,closed=True,sharp=80,bump=lambda t,q:.012*math.sin(t*23+1.3*math.sin(t*5))*(1 if 24<=q<=42 else 0))
    lathe('cushrim'+k,ring(A,B,[(-.25,-.02),(.02,-.02),(.05,-.1),(.02,-.17),(-.25,-.17)]),'pad',p,144)
    tf=[]; n=132
    for i in range(n):
        t=TAU*i/n; x,y=ov(t,ca+.78,cb+.78); x2,y2=ov(t+.01,ca+.78,cb+.78); tf.append(Matrix.Translation(Vector((x,y,-1.985))*cm)@Matrix.Rotation(math.atan2(y2-y,x2-x)+.18,4,'Z'))
    scatter('st'+k,tf,capsule(.062,.017),'stitch',p)
    lathe('cloth'+k,[(ca-hw+.12,cb-hw+.12,-.42),(.01,.01,-.42)],'cloth',p,96)
def hexgrille(name,R,pitch,hole,mat,parent,z,th,inside=None):
    vs=[];fs=[]; idx={}
    def v(x,y):
        q=(round(x,3),round(y,3)); 
        if q not in idx: idx[q]=len(vs); vs.append((x*cm,y*cm,0))
        return idx[q]
    n=int(R/pitch)+3
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            x=pitch*(i+j/2); y=pitch*j*math.sqrt(3)/2
            if (inside(x,y) if inside else math.hypot(x,y)<R): 
                h=[(x+pitch/math.sqrt(3)*math.cos(TAU*(k/6+1/12)),y+pitch/math.sqrt(3)*math.sin(TAU*(k/6+1/12))) for k in range(6)]
                H=[]
                for k in range(6): a,b=h[k],h[(k+1)%6]; H+=[a,((a[0]+b[0])/2,(a[1]+b[1])/2)]
                C=[(x+hole*math.cos(TAU*(k/12+1/12)),y+hole*math.sin(TAU*(k/12+1/12))) for k in range(12)]; hi=[v(*q) for q in H]; ci=[v(*q) for q in C]
                for k in range(12): fs.append((hi[k],hi[(k+1)%12],ci[(k+1)%12],ci[k]))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); o=obj(name,me,mat,False,parent,(0,0,z)); s_=o.modifiers.new('s','SOLIDIFY'); s_.thickness=th*cm; return o
def baffle(p,k=''):
    a,b=A-.35,B-.35
    o=lathe('baf'+k,[(2.05,2.05,.0)]+[(2.12,2.12,-.1),(2.3,2.3,-.12)]+[(a-.12,b-.12,.0),(a-.02,b-.02,.04),(a,b,.12),(a-.02,b-.02,.2),(a-.12,b-.12,.24),(2.35,2.35,.24),(2.3,2.3,.42),(2.12,2.12,.42),(2.05,2.05,.0)],'darkin',p,144,ex=EX)
    # the hole is round, the plate is oval
    me=o.data; n=144
    hexgrille('grl'+k,2.1,.27,.092,'aluS',p,-.03,.05)
    lathe('grr'+k,[(2.02,2.02,-.08),(2.02,2.02,-.15),(2.2,2.2,-.17),(2.27,2.27,-.12),(2.27,2.27,-.05)],'alu',p,120,oval=False)
    for i in range(6):
        t=TAU*(i+.5)/6; x,y=ov(t,a-.42,b-.42); screw('sb%s%d'%(k,i),x,y,.20,p,.13)
        x,y=ov(t+.5,a-.75,b-.75); lathe('pt%s%d'%(k,i),[(.17,.17,.23),(.17,.17,.27),(.10,.10,.27),(.10,.10,.2),(.01,.01,.2)],'dark',p,20,False,loc=(x,y,0))
def screw(name,x,y,z,p,r=.12):
    lathe(name,[(r,r,0),(r,r,.05),(r*.8,r*.8,.09),(r*.45,r*.45,.095),(r*.45,r*.45,.03),(.004,.004,.03)],'steel',p,24,False,loc=(x,y,z),sharp=25)
def membrane(p):
    R=1.86; r0=.90; prof=[]; K=54
    for i in range(K+1):
        r=.004+(R-.004)*i/K
        if r<r0: z=-.30*math.sqrt(max(0,1-(r/1.06)**2))+.30*math.sqrt(1-(r0/1.06)**2)
        else: u=(r-r0)/(R-r0); z=-.17*math.sin(PI*min(1,u*1.04))**.8 if u*1.04<1 else 0
        prof.append((r,r,z))
    def bump(t,k):
        r=prof[k][0]
        if r<r0+.03: return 0
        u=(r-r0)/(R-r0); w=math.sin(PI*min(1,max(0,u)))**1.0; return .030*w*math.sin(48*t+5.2*u)
    o=lathe('memb',prof,'memb',p,480,False,sharp=120,bump=bump); lathe('membring',[(1.80,1.80,-.03),(1.94,1.94,-.03),(1.94,1.94,.04),(1.80,1.80,.04)],'copper',p,120,False,closed=True); return o
def coil(p):
    prof=[]; n=13; h=.44; r=.865
    for i in range(n):
        for q in range(5): t=-PI/2+PI*q/4; prof.append((r+.045+.021*math.cos(t),)*2+(-h/2+h*(i+.5)/n+h/n/2*math.sin(t),))
    prof=[(r,r,-h/2)]+prof+[(r,r,h/2)]
    lathe('coil',prof,'copper',p,120,False,closed=True,sharp=60); lathe('former',[(r-.012,r-.012,-h/2-.09),(r-.012,r-.012,h/2+.05),(r+.012,r+.012,h/2+.05),(r+.012,r+.012,-h/2-.09)],'kap',p,96,False,closed=True)
    for s_ in (1,-1): tube('lead',[(r*s_+.05*s_,.02,h/2-.02),(1.12*s_,.10,h/2+.05),(1.42*s_,.42,h/2-.05),(1.62*s_,.72,h/2-.22)],.013,'copper',p,3)
def frame(p):
    lathe('fr',[(1.03,1.03,.62),(1.03,1.03,.34),(1.10,1.10,.30),(1.62,1.62,.27),(1.74,1.74,.10),(1.74,1.74,.0),(1.98,1.98,.0),(2.02,2.02,.04),(2.02,2.02,.16),(1.98,1.98,.20),(1.86,1.86,.20),(1.72,1.72,.42),(1.36,1.36,.46),(1.33,1.33,.62)],'frame',p,144,False,closed=True,sharp=28)
    for i in range(8):
        t=TAU*(i+.5)/8; o=lathe('vent%d'%i,[(.155,.155,.0),(.155,.155,.03),(.125,.125,.035),(.115,.115,.012),(.002,.002,.012)],'aluS',p,20,False,loc=(1.56*math.cos(t),1.56*math.sin(t),.435)); o.rotation_euler=(0,0,0)
        q=lathe('ventf%d'%i,[(.112,.112,.02),(.002,.002,.02)],'white',p,16,False,loc=(1.56*math.cos(t),1.56*math.sin(t),.435))
    b=box('tb',.9,.34,.05,'pcb',p,(0,1.80,.21),.05); 
    for s_ in (1,-1): lathe('sold',[(.10,.10,0),(.085,.085,.045),(.05,.05,.075),(.002,.002,.082)],'tin',p,16,False,loc=(.24*s_,1.80,.26),sharp=80)
def magnet(p):
    # outer side up: steel cup, inside it the neodymium magnet and the pole plate that look at the ear side
    lathe('yk',[(.22,.22,.62),(.80,.80,.62),(.95,.95,.58),(1.01,1.01,.50),(1.01,1.01,.0),(.985,.985,-.02),(.93,.93,-.02),(.92,.92,.02),(.92,.92,.48),(.22,.22,.48)],'steel',p,120,False,closed=True,sharp=30)
def magdisc(p):
    lathe('mg',rn(.18,.78,-.20,.20,.05),'chrome',p,120,False,closed=True,sharp=30)
def pole(p):
    lathe('pp',rn(.18,.80,-.06,.06,.02),'steel',p,120,False,closed=True,sharp=30)
def rn(r0,r1,z0,z1,b): return [(r,r,z) for r,z in ((r0+b,z0),(r1-b,z0),(r1-b*.3,z0+b*.3),(r1,z0+b),(r1,z1-b),(r1-b*.3,z1-b*.3),(r1-b,z1),(r0+b,z1),(r0,z1-b),(r0,z0+b))]
def housing(p,k='',inside=True):
    w=ring(A,B,rnd([(-.28,.02),(-.10,.02),(.0,.10),(.03,.6),(.03,1.7),(-.04,2.02),(-.10,2.05),(-.16,2.0),(-.17,1.8),(-.20,.30)],.07))
    if inside: w+=[(A-.35,B-.35,.22),(2.48,2.48,.22),(2.42,2.42,.16),(2.42,2.42,.08),(2.48,2.48,.02),(A-.4,B-.4,.02)]
    lathe('hs'+k,w,'lacq',p,160,closed=inside,sharp=34)
    lathe('hsr'+k,ring(A,B,[(.02,.98),(.075,1.0),(.085,1.06),(.085,1.24),(.075,1.30),(.02,1.32)]),'alu',p,160,sharp=30)
    for s_ in (1,-1): # pivots for the fork
        o=lathe('pv%s%d'%(k,s_),[(.34,.34,-.1),(.34,.34,.10),(.30,.30,.14),(.004,.004,.14)],'alu',p,40,False,loc=((A+.03)*s_,0,1.15)); o.rotation_euler=(0,PI/2*s_,0)
    if inside:
        for i,t in enumerate((.72,PI-.72,PI+.72,TAU-.72)):
            x,y=ov(t,A-.62,B-.62); lathe('bs%d'%i,[(.26,.26,.2),(.22,.22,1.0),(.20,.20,1.05),(.10,.10,1.05),(.10,.10,.7),(.002,.002,.7)],'dark',p,28,False,loc=(x,y,0),sharp=35)
        for i in range(20):
            t=TAU*(i+.5)/20; x,y=ov(t,A-.27,B-.27); b=box('rb%d'%i,.09,.30,1.3,'lacq',p,(x,y,.2),.03,math.atan2(y,x)+PI/2,0)
        lathe('foam',[(2.5,2.5,.23),(2.5,2.5,.36),(2.58,2.58,.42),(2.82,2.82,.42),(2.9,2.9,.36),(2.9,2.9,.23)],'cloth',p,72,False,sharp=60)
def wire(name,a,b,c,mat,p): tube(name,[a,b,c],.05,mat,p,4)
def battery(p):
    box('btb',2.9,4.0,.5,'bat',p,(0,0,-.25),.12,0,.10); box('btf',3.05,.34,.05,'tin',p,(0,2.10,-.02),.02,0,0); box('btk',3.0,.62,.03,'kap',p,(0,1.72,.245),.02,0,0); box('btk2',3.0,.03,.44,'kap',p,(0,2.02,-.2),.01,0,0)
    tube('wr',[(.35,2.0,.1),(.5,2.5,.25),(1.1,2.7,.4),(1.55,2.3,.5),(1.5,1.6,.42)],.058,'red',p,4); tube('wb',[(.12,2.0,.1),(.3,2.65,.3),(1.15,2.9,.45),(1.75,2.35,.55),(1.68,1.6,.42)],.058,'blk',p,4)
    box('jst',.52,.46,.30,'white',p,(1.59,1.36,.27),.04,0,.03)
def board(p):
    r=random.Random(11); a,b=A-.42,B-.42
    pr=ring(a,b,[(-3.6,0),(0,0),(.0,.12),(-3.6,.12)]); pr[0]=(.004,.004,0); pr[3]=(.004,.004,.12)
    lathe('pc',[(.004,.004,0),(a,b,0),(a,b,.12),(.004,.004,.12)],'pcb',p,128,sharp=30); z=.12
    lathe('pcs',[(a+.004,b+.004,.015),(a+.004,b+.004,.105)],P('fr4',lin('9c9a4e'),.6).m,p,128)
    def chip(x,y,w,d,h=.13,pins=True):
        box('ic',w,d,h,'chip',p,(x,y,z+.015),.03,0,.02); lathe('dot',[(.035,.035,h+.0155),(.002,.002,h+.0155)],'tin',p,12,False,loc=(x-w/2+.1,y+d/2-.1,z))
        if pins:
            tf=[]; n=int((w-.12)/.085)
            for q in range(n):
                for s_ in (1,-1): tf.append((x-(n-1)*.0425+q*.085,y+s_*(d/2+.045),0)); 
            n2=int((d-.12)/.085)
            for q in range(n2):
                for s_ in (1,-1): tf.append((x+s_*(w/2+.045),y-(n2-1)*.0425+q*.085,1))
            def b_(bm,m): bmesh.ops.create_cube(bm,size=1,matrix=m)
            scatter('pins',[Matrix.Translation(Vector((X,Y,z+.02))*cm)@Matrix.Diagonal(((.045 if not o_ else .10)*cm,(.10 if not o_ else .045)*cm,.035*cm,1)) for X,Y,o_ in tf],b_,'tin',p)
    chip(-.55,.75,1.15,1.15); chip(1.35,-1.35,.8,.62,.11); chip(-1.7,-1.55,.72,.72,.11); chip(.2,-2.65,.6,.45,.10)
    # metal shield of the radio with its small aerial
    box('shield',1.25,1.0,.22,'tin',p,(1.35,1.45,z),.06,0,.035); box('shl',1.12,.87,.012,'aluS',p,(1.35,1.45,z+.218),.05,0,0)
    ant=[]; x0=-.9
    for q in range(6): ant.append((x0+q*.30+.15,3.55 if q%2==0 else 3.22,0))
    for q in range(7): box('an',.045,.42,.012,'gold',p,(x0+q*.30,3.40,z),.01,0,0)
    for q in range(6): box('an2',.34,.045,.012,'gold',p,(x0+q*.30+.15,3.60 if q%2==0 else 3.20,z),.01,0,0)
    # USB-C socket at the lower edge
    us=box('usb',.90,.72,.32,'tin',p,(-.55,-b+.42,z),.05,0,.10); 
    lathe('xt',[(.30,.14,0),(.30,.14,.16),(.27,.115,.19),(.01,.01,.19)],'tin',p,40,True,ex=5,loc=(-1.9,.95,z))
    for x,y in ((.55,-.35),(-2.15,-.35)): box('ind',.52,.52,.26,'chip',p,(x,y,z),.10,0,.05); lathe('indc',[(.2,.2,.262),(.002,.002,.262)],'cer',p,24,False,loc=(x,y,z))
    for x,y in ((2.45,.2),(2.6,-.35)): lathe('cap',[(.2,.2,0),(.2,.2,.36),(.17,.17,.39),(.002,.002,.39)],'tin',p,28,False,loc=(x,y,z)); lathe('capb',[(.235,.235,0),(.235,.235,.06),(.2,.2,.06)],'blk',p,4,False,loc=(x,y,z))
    bod=[];end=[]; tries=0
    occ=[(-.55,.75,.85),(1.35,-1.35,.65),(-1.7,-1.55,.62),(.2,-2.65,.5),(1.35,1.45,.88),(0,3.4,1.1),(-.55,-b+.42,.7),(-1.9,.95,.42),(.55,-.35,.45),(-2.15,-.35,.45),(2.45,.2,.35),(2.6,-.35,.35),(1.6,1.0,.0)]
    while len(bod)<74 and tries<4000:
        tries+=1; x,y=r.uniform(-a,a),r.uniform(-b,b)
        if (abs(x)/(a-.28))**EX+(abs(y)/(b-.28))**EX>1 or any(math.hypot(x-X,y-Y)<R+.12 for X,Y,R in occ): continue
        occ.append((x,y,.10)); w,d,h=r.choice([(.20,.11,.08),(.26,.14,.10),(.15,.08,.06)]); ro=r.choice([0,PI/2]); T=Matrix.Translation(Vector((x,y,z+h/2))*cm)@Matrix.Rotation(ro,4,'Z'); bod.append(T@Matrix.Diagonal((w*.62*cm,d*cm,h*cm,1))); 
        for s_ in (1,-1): end.append(T@Matrix.Translation(Vector((s_*w*.40,0,0))*cm)@Matrix.Diagonal((w*.22*cm,d*1.02*cm,h*1.02*cm,1)))
    c_=lambda bm,m: bmesh.ops.create_cube(bm,size=1,matrix=m)
    scatter('sm1',bod[::2],c_,'cer',p); scatter('sm2',bod[1::2],c_,'chip',p); scatter('sm3',end,c_,'tin',p)
    for t in (.72,PI-.72,PI+.72,TAU-.72): x,y=ov(t,A-.62,B-.62); lathe('hol',[(.12,.12,.004),(.26,.26,.004)],'gold',p,28,False,loc=(x,y,z)); screw('sc',x,y,z+.005,p,.19)
def shell(p,k=''):
    # turned cap: lacquer rim, metal ring with fine teeth, hollow dish with turned grooves
    a,b=A,B
    lathe('sh'+k,ring(a,b,rnd([(-.30,.05),(-.12,.0),(.0,.05),(.02,.2),(-.10,.50),(-.55,.74),(-.98,.80)],.12,5)),'lacq',p,160,sharp=50)
    lathe('shr'+k,ring(a,b,[(-.98,.70),(-.98,.84),(-1.02,.89),(-1.12,.91),(-1.20,.89),(-1.26,.80),(-1.28,.62)]),'alu',p,160,sharp=30)
    # the dial in the middle is round
    lathe('shd'+k,ring(a-1.27,b-1.27,[(0,.64),(-.1,.62)])+[(1.98,1.98,.58)],'lacq',p,160,sharp=30)
    g=[(1.98,1.98,.56),(1.98,1.98,.92),(1.93,1.93,.98),(1.86,1.86,1.0),(1.80,1.80,.98)]
    q=1.78
    while q>.12: d=.80+.10*(q/1.8)**2; g+=[(q,q,d+.012),(q-.022,q-.022,d-.010),(q-.044,q-.044,d+.010)]; q-=.052
    g+=[(.1,.1,.80),(.002,.002,.80)]
    lathe('dial'+k,g,'alu',p,160,False,sharp=60)
    tf=[Matrix.Rotation(TAU*i/120,4,'Z')@Matrix.Translation(Vector((1.985,0,.74))*cm)@Matrix.Diagonal((.055*cm,.045*cm,.24*cm,1)) for i in range(120)]
    scatter('teeth'+k,tf,lambda bm,m: bmesh.ops.create_cube(bm,size=1,matrix=m),'aluS',p)
def sweep(name,path,sec,mat,p,closed_ends=True):
    """path: list of (pos, side, up) in cm; sec(u)->list of (s,t)"""
    vs=[];fs=[]; n=None
    for i,(o,sd,up) in enumerate(path):
        S=sec(i/(len(path)-1)); n=len(S)
        for s_,t in S: vs.append(tuple((Vector(o)+Vector(sd)*s_+Vector(up)*t)*cm))
    for i in range(len(path)-1):
        for j in range(n): q=(j+1)%n; fs.append((i*n+j,i*n+q,(i+1)*n+q,(i+1)*n+j))
    if closed_ends: fs.append(tuple(range(n))[::-1]); fs.append(tuple((len(path)-1)*n+j for j in range(n)))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=obj(name,me,mat,True,p); o.modifiers.new('es','EDGE_SPLIT').split_angle=math.radians(50); return o
def sq(w,h,e=3.2,n=28,c=0): 
    L=[]
    for i in range(n): t=TAU*i/n; x,y=ov(t,w,h,e); L.append((x,y+c))
    return L
def band(p,D):
    """D: distance between the two cups along z. arc in the plane x=0"""
    zc=-D/2; hw=D/2+.85; y0=8.2; H=9.6; path=[]; K=90; pts=[]
    def pos(u): t=PI*u; c,s_=math.cos(t),math.sin(t); e=2/2.25; return Vector((0,y0+H*abs(s_)**e,zc+hw*math.copysign(abs(c)**e,c)))
    us=[.5-.5*math.cos(PI*i/K) for i in range(K+1)]; us=[.5*u+.5*(i/K) for i,u in enumerate(us)]
    for i,u in enumerate(us):
        o=pos(u); d=(pos(min(1,u+.004))-pos(max(0,u-.004))).normalized(); 
        if u in (0,1) or i in (0,K): d=Vector((0,1 if i==0 else -1,0))
        side=Vector((1,0,0)); up=d.cross(side); up=-up if up.y<0 or (abs(up.y)<.02 and up.z*(o.z-zc)<0) else up; path.append((o,side,up.normalized()))
    g=lambda u: min(1,min(u,1-u)/.10)**.5 if min(u,1-u)>0 else 0
    sweep('bd',path,lambda u: sq(1.55-.25*(1-g(u)),.17,3.4,36,.30),'leather',p); 
    sub=[q for q,u in zip(path,us) if .13<u<.87]
    sweep('bpad',sub,lambda u: [(s_,t) for s_,t in sq(1.42,.10+.42*min(1,math.sin(PI*u)*2.6)**.6*(1+.07*math.cos(TAU*9*u)),2.6,36,-.22)],'pad',p)
    tf=[]
    for i in range(2,K*3-2):
        u=i/(K*3); u=.5*(.5-.5*math.cos(PI*u))+.5*u
        if not .03<u<.97: continue
        o=pos(u); d=(pos(u+.004)-pos(u-.004)).normalized(); up=d.cross(Vector((1,0,0))); up=-up if up.y<0 or (abs(up.y)<.02 and up.z*(o.z-zc)<0) else up
        for s_ in (1,-1): q=o+Vector((1.28*s_,0,0))+up*.475; m=Matrix((Vector(d),Vector((1,0,0)),d.cross(Vector((1,0,0))))).transposed().to_4x4(); tf.append(Matrix.Translation(q*cm)@m)
    scatter('bst',tf,capsule(.055,.018),'stitch',p)
    for zz,sg in ((zc+hw,1),(zc-hw,-1)): # end cap, steel arm, fork
        c=box('ecap',2.9,.95,1.5,'aluS',p,(0,y0+.95,zz+.30*sg),.42,0,.06,8); c.rotation_euler=(PI/2,0,0)
        cz=0+1.15 if sg>0 else -D-1.15; e=zz+.30*sg
        arm=box('arm',1.05,.26,2.6,'steel',p,(0,y0+.4,e),.12,0,.03); arm.rotation_euler=(PI/2,0,0)
        # fork: half oval around the cup
        F=[]; a,b=A+.52,B+.55; m=60
        for i in range(m+1):
            t=PI*i/m; x,y=ov(t,a,b); x1,y1=ov(max(0,t-.02),a,b); x2,y2=ov(min(PI,t+.02),a,b); d=Vector((x2-x1,y2-y1,0)).normalized(); F.append((Vector((x,y,cz)),Vector((0,0,1)),Vector((d.y,-d.x,0))))
        ext=[(Vector((a,-.42,cz)),Vector((0,0,1)),Vector((1,0,0))),(Vector((a,-.25,cz)),Vector((0,0,1)),Vector((1,0,0)))]; ex2=[(Vector((-a,-.25,cz)),Vector((0,0,1)),Vector((-1,0,0))),(Vector((-a,-.42,cz)),Vector((0,0,1)),Vector((-1,0,0)))]
        sweep('fork',ext+F+ex2,lambda u: sq(.46-.10*math.sin(PI*u)*0,.15,3.5,24),'aluS',p)
        hub=box('hub',1.5,1.5,.62,'aluS',p,(0,b+.55,cz-.31),.30,0,.08,8)
        if abs(e-cz)>.01: 
            pass
        for s_ in (1,-1): o=lathe('fs',[(.28,.28,0),(.28,.28,.05),(.23,.23,.08),(.002,.002,.08)],'steel',p,32,False,loc=((a+.14)*s_,0,cz)); o.rotation_euler=(0,PI/2*s_,0)
