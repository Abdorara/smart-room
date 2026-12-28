# the same box as on the site, in Blender
import sys; sys.path.insert(0,'.')
from scene import *
import numpy as np
CELL,WALL,BH,LH=5.05,.42,3.35,2.65
def mesh(name,v,f,m=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in f]); me.update(); me.polygons.foreach_set('use_smooth',[smooth]*len(f)); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
_m={}
def M(k):
    if k in _m and k in bpy.data.materials: return bpy.data.materials[k]
    m,n,l,p=mat(k); _m[k]=1
    if k=='foil':
        st(p,Base_Color=(1,.60,.17,1),Metallic=1,Roughness=.30); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=9; t.inputs['Detail'].default_value=4; b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.10; b.inputs['Distance'].default_value=.05; l.new(t.outputs['Fac' if 'Fac' in t.outputs else 0],b.inputs['Height']); l.new(b.outputs[0],p.inputs['Normal'])
    if k=='card': st(p,Base_Color=(*lin((104,10,28)),1),Roughness=.42,Coat_Weight=.35,Coat_Roughness=.3)
    if k=='felt': st(p,Base_Color=(*lin((56,5,15)),1),Roughness=.95)
    if k=='satin': st(p,Base_Color=(*lin((242,178,58)),1),Metallic=.25,Roughness=.38,Sheen_Weight=.5)
    return m
def rrect(w,d,r,n=8):
    p=[]
    for cx,cy,a0 in ((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
        for i in range(n+1): a=math.radians(a0+90*i/n); p.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return np.array(p)
def frame(w,d,t,z0,z1,r,m):
    A=rrect(w,d,r); B=rrect(w-2*t,d-2*t,max(.05,r-t)); k=len(A); v=[(*p,z0) for p in A]+[(*p,z1) for p in A]+[(*p,z1) for p in B]+[(*p,z0) for p in B]; f=[]
    for i in range(k):
        j=(i+1)%k
        for a in range(4): b=(a+1)%4; f.append((a*k+i,a*k+j,b*k+j,b*k+i))
    o=mesh('frame',v,f,m,False); bv=o.modifiers.new('b','BEVEL'); bv.width=.035; bv.segments=2; bv.limit_method='ANGLE'; return o
def cup():
    if 'cup' in bpy.data.meshes: o=bpy.data.objects.new('cup',bpy.data.meshes['cup']); bpy.context.collection.objects.link(o); return o
    A=44*8; R=12; v=[];f=[]
    for i in range(R+1):
        t=i/R
        for j in range(A): a=j/A*2*math.pi; q=math.cos(a*44); r=1.80+.62*t**.9+q*(.035+.075*t); v.append((r*math.cos(a),r*math.sin(a),.06+1.55*t+(.05*math.cos(a*5+1)+.03*math.cos(a*11) if i==R else 0)))
    for i in range(R):
        for j in range(A): a=i*A+j; b=i*A+(j+1)%A; f.append((a,b,b+A,a+A))
    v.append((0,0,.06)); f+=[(len(v)-1,(j+1)%A,j) for j in range(A)]; o=mesh('cup',v,f,M('foil')); o.data.name='cup'; s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.02; return o
def turn(i): return ((i*2654435761)%2**32%1000)/1000-.5
FIT=dict(baklawa=(1.06,.5,.35),makroud=(.94,.62,.2),tcharek=(1.12,0,6.2),mkhabez=(1.05,0,6.2),dziriette=(1.02,0,6.2),ghribia=(1.08,0,6.2))
def box(kinds,cols=4,rows=3,at=(0,0,0),rz=0,cups=True):
    e=bpy.data.objects.new('box',None); bpy.context.collection.objects.link(e); W_,D_=cols*CELL+.35+2*WALL,rows*CELL+.35+2*WALL; obs=[frame(W_,D_,WALL,0,BH,.5,M('card')),frame(W_+.02,D_+.02,WALL+.02,BH,BH+.05,.5,M('foil'))]; p=rrect(W_-.2,D_-.2,.3); obs.append(mesh('floor',[(*q,.14) for q in p],[tuple(range(len(p)))],M('felt'),False))
    for i in range(cols*rows):
        r,c=divmod(i,cols); x,y=(c-(cols-1)/2)*CELL,((rows-1)/2-r)*CELL
        if cups: o=cup(); o.location=(x,y,.12); o.rotation_euler=(0,0,turn(i)*2); obs.append(o)
        if i<len(kinds) and kinds[i]: k=kinds[i]; s,yw,lo=FIT[k]; o=sweet(k,'p'); o.location=(x,y,.42); o.rotation_euler=(0,0,yw+turn(i+3)*lo); o.scale=(s,)*3; obs.append(o)
    for o in obs: o.parent=e
    e.location=at; e.rotation_euler=(0,0,rz); return e,W_,D_
def lid(cols=4,rows=3,z=BH+.02,tex=None,ribbon=True):
    W_,D_=cols*CELL+.35+2*WALL+.55,rows*CELL+.35+2*WALL+.55; y0=z-LH+.2; e=bpy.data.objects.new('lid',None); bpy.context.collection.objects.link(e); obs=[frame(W_,D_,.24,y0,z+.2,.62,M('card'))]; p=rrect(W_-.02,D_-.02,.6); t=z+.30; v=[(*q,z+.05) for q in p]+[(*q,t) for q in p]; k=len(p); f=[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]+[tuple(range(k,2*k))]; o=mesh('top',v,f,None,False); b=o.modifiers.new('b','BEVEL'); b.width=.07; b.segments=3; b.limit_method='ANGLE'
    uv=o.data.uv_layers.new(); [setattr(uv.data[l.index],'uv',(o.data.vertices[l.vertex_index].co.x/W_+.5,o.data.vertices[l.vertex_index].co.y/D_+.5)) for l in o.data.loops]
    if tex:
        m,n,l,pr=mat('lidtop'); a=n.new('ShaderNodeTexImage'); a.image=bpy.data.images.load(W+tex+'-c.png'); c=n.new('ShaderNodeTexImage'); c.image=bpy.data.images.load(W+tex+'-m.png'); c.image.colorspace_settings.name='Non-Color'; sp=n.new('ShaderNodeSeparateColor'); l.new(a.outputs[0],pr.inputs['Base Color']); l.new(c.outputs[0],sp.inputs[0]); l.new(sp.outputs[1],pr.inputs['Roughness']); l.new(sp.outputs[2],pr.inputs['Metallic']); bu=n.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=.03; bu.inputs['Strength'].default_value=.6; l.new(sp.outputs[0],bu.inputs['Height']); l.new(bu.outputs[0],pr.inputs['Normal']); st(pr,Coat_Weight=.2,Coat_Roughness=.3); o.data.materials.append(m)
    else: o.data.materials.append(M('card'))
    obs+=[o,frame(W_+.03,D_+.03,.05,y0,y0+.1,.62,M('foil'))]
    if ribbon:
        X=-W_*(.29 if cols>rows else .24); Y=-D_*.19; w=1.0
        for ax in (0,1):
            a=(W_ if ax==0 else D_)/2+.05; L=[(-a,-.02),(-a,t-.18),(-a+.05,t-.04),(-a+.2,t+.02+ax*.02),(a-.2,t+.02+ax*.02),(a-.05,t-.04),(a,t-.18),(a,-.02)]; v=[];f=[]
            for q,(s,h) in enumerate(L):
                for sg in (-w,w): v.append((s,Y+sg,h) if ax==0 else (X+sg,s,h))
            for q in range(len(L)-1): f.append((2*q,2*q+2,2*q+3,2*q+1))
            r=mesh('rib',v,f,M('satin'),False); sd=r.modifiers.new('s','SOLIDIFY'); sd.thickness=.03; obs.append(r)
    for q in obs: q.parent=e
    return e
