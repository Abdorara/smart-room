# Website Reel 4 of 100, form "Out of the screen": the sneaker leaves the phone, comes apart, takes colours, comes together and goes back in.
import sys; sys.path.insert(0,'shoe'); import os; os.environ.setdefault('SHOE','shoe/parts2.pkl')
from kit import *; from open import *; from mathutils import Matrix; import json,time
from bpy_extras.object_utils import world_to_camera_view as w2c
FPS=30; BT=.75; NB=16; NF=360
s=reset(); root,O,P=build(); px=lambda x,y,d=0:Vector(((x-540)/100,d,(960-y)/100))
D=46.; camo=cam((0,-D,0),(0,0,0),2*math.degrees(math.atan(5.4/D)))
# palette of the website
W_={'chalk':'1430ff','electric':'c9d5ff','tomato':'ffd0db','bubble':'b8102f','volt':'1b1d33','mint':'0c4f45','sky':'0b2a70','grape':'dccbff','gum':'fbe8c4','ink':'ff8a35'}
# ---- what happens, in beats
WORLD=[(1,'saddle','chalk'),(2,'saddle','tomato'),(3,'toe','chalk'),(4,'toe','bubble'),(5,'laces','chalk'),(6,'laces','volt'),(7,'outsole','chalk'),(8,'outsole','mint'),(9.55,'mark','tomato'),(11.5,'mark','grape'),(13,'mark','ink'),(14.35,'mark','chalk')]
D1=dict(saddle='tomato',toe='bubble',laces='volt',outsole='mint')
D2=dict(laces='chalk',eyestay='grape',tongue='volt',lining='volt',quarter='chalk',vamp='chalk',saddle='grape',toe='volt',heel='grape',insole='volt',midsole='chalk',outsole='volt')
D3=dict(laces='chalk',eyestay='ink',tongue='tomato',lining='tomato',quarter='bubble',vamp='bubble',saddle='ink',toe='tomato',heel='ink',insole='chalk',midsole='chalk',outsole='gum')
ID=['laces','eyestay','tongue','lining','quarter','vamp','saddle','toe','heel','insole','midsole','outsole']; g=lambda p:FROM.get(p,p)
DYE=[(2,dict(saddle='tomato')),(4,dict(toe='bubble')),(6,dict(laces='volt')),(8,dict(outsole='mint')),(11.5,D2),(13,D3),(14.35,{k:'chalk' for k in ID})]
def colour(k,b): # old colour, new colour, seconds since the change
    old=new='chalk'; t=9.
    for bb,d in DYE:
        if b>=bb and k in d and d[k]!=new: old,new,t=new,d[k],(b-bb)*BT
    return old,new,t
SEL=[(1,3,'saddle'),(3,5,'toe'),(5,7,'laces'),(7,9.2,'outsole')]
cl=lambda x:max(0.,min(1.,x)); ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(cl((x-a)/(b-a)))
WHEN=dict(outsole=0,midsole=.05,insole=.09,collar=.13,vamp=.17,quarter=.20,tongue=.24,sideL=.28,sideR=.28,toe=.33,heel=.36,eyestay=.40,laces=.46)
def opened(p,b): # 0 closed, 1 open
    if b>=15: u=(b-15.42)*BT-.02*(.46-WHEN[p]); return 0 if u<=0 else 1-math.exp(-u*7.0)*math.cos(u*5.2)
    if b<9: u=(b+16-15.42)*BT-.02*(.46-WHEN[p]); return 1-math.exp(-u*7.0)*math.cos(u*5.2)
    a=9.05+WHEN[p]*.95; u=cl((b-a)/.52); return 1-u**2.4
def lift(p,b): # the chosen part comes forward
    v=0
    for a,e,k in SEL:
        if g(p)==k: u=(b-a+.06)*BT; w=(b-e+.02)*BT; up=0 if u<0 else 1-math.exp(-u*9)*math.cos(u*8); dn=0 if w<0 else 1-math.exp(-w*9)*math.cos(w*6); v+=up-dn if w>=0 else up
    return v
stage=bpy.data.objects.new('stage',None); bpy.context.scene.collection.objects.link(stage); root.parent=stage
phone=bpy.data.objects.new('phone',None); bpy.context.scene.collection.objects.link(phone)
# ---- phone: our own plain slab, 100 px = 1 unit
PW,PH,PR,PD=6.0,12.55,.92,.60; SW,SH,SR=5.56,5.56*864/390,.74
def rrect(w,h,r,n=14):
    q=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)): q+=[(cx+r*math.cos(math.radians(a0+90*i/n)),cy+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return q
def loft(rings,mat,name,cap=True):
    n=len(rings[0]); V=[v for r in rings for v in r]; T=[]
    for i in range(len(rings)-1): T+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],T+([list(range(n))[::-1],[(len(rings)-1)*n+j for j in range(n)]] if cap else [])); me.materials.append(mat); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.parent=phone
    for f in me.polygons: f.use_smooth=len(f.vertices)==4
    return o
ring=lambda inset,y:[(x,y,z) for x,z in rrect(PW-2*inset,PH-2*inset,max(PR-inset,.05))]
frame=simple('frame','c9ccd6',.28,1,.5); glass=simple('glass','050609',.06,0,.5)
loft([ring(.10,PD),ring(.03,PD-.03),ring(0,PD-.10),ring(0,.10),ring(.03,.03),ring(.07,0)],frame,'body'); loft([ring(.05,.012),ring(.06,-.012),ring(.085,-.02)],glass,'front')
hold=bpy.data.materials.new('hold'); t=nodes(hold); t.nodes.clear(); h_=t.nodes.new('ShaderNodeHoldout'); o_=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(h_.outputs[0],o_.inputs[0])
me=bpy.data.meshes.new('scr'); q=[(x,-.024,z) for x,z in rrect(SW,SH,SR)]; me.from_pydata(q,[],[list(range(len(q)))]); me.materials.append(hold); scr=bpy.data.objects.new('scr',me); bpy.context.scene.collection.objects.link(scr); scr.parent=phone
for z,l in ((2.3,1.5),(3.6,.8)): b_=loft([[(PW/2+.03*k-.01,.18+.24*u,z+l*v) for u,v in ((0,0),(1,0),(1,1),(0,1))] for k in (0,1)],frame,'key')
# ---- wall that takes the colour of the page, as one circle with the page
wall=bpy.data.materials.new('wall'); t=nodes(wall); N=lambda k:t.nodes.new('ShaderNode'+k); L=t.links.new; bs=t.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=.85; bs.inputs['Specular IOR Level'].default_value=.1; tc=N('TexCoord'); sb=N('VectorMath'); sb.operation='SUBTRACT'; L(tc.outputs['Window'],sb.inputs[0]); mu=N('VectorMath'); mu.operation='MULTIPLY'; L(sb.outputs[0],mu.inputs[0]); mu.inputs[1].default_value=(10.8,19.2,0); ln=N('VectorMath'); ln.operation='LENGTH'; L(mu.outputs[0],ln.inputs[0]); lt=N('Math'); lt.operation='LESS_THAN'; L(ln.outputs['Value'],lt.inputs[0]); mx=N('Mix'); mx.data_type='RGBA'; L(lt.outputs[0],mx.inputs[0]); L(mx.outputs[2],bs.inputs['Base Color'])
w_=add('wall',[(-3000,520,-3000),(3000,520,-3000),(3000,520,3000),(-3000,520,3000)],[(0,1,2,3)],wall)
area((-9,-15,15),7,7,(1,.985,.96),4300,look=(0,0,0)); area((13,-9,3),3,14,(1,1,1),1500,look=(0,0,0)); area((0,-10,-14),10,4,(1,1,1),500,look=(0,0,0)); world('eef1ff',.44); neutral(0)
CEN={}
from PIL import Image as PI,ImageDraw,ImageFont
def lab(h,i,fn):
    F=ImageFont.truetype(ROOT+'/fonts/bs900.ttf',178); im=PI.new('RGB',(640,450),'#'+h); d_=ImageDraw.Draw(im); d_.rectangle((17,17,622,432),outline=i,width=5); q=34; d_.polygon([(262+a*q,46+b*q) for a,b in ((0,3),(0,2),(1,2),(1,1),(2,1),(2,0),(3.4,0),(3.4,3))],fill=i); d_.text((320,292),'Khatwa',font=F,fill=i,anchor='mm'); im.save(fn); return bpy.data.images.load(fn,check_existing=False)
LAB={'chalk':lab('f4f4f1','#1430ff','/tmp/_l0.png'),'volt':lab('d6fb2c','#0c1030','/tmp/_l1.png'),'tomato':lab('ff4318','#ffffff','/tmp/_l2.png')}
im=PI.new('RGB',(1450,550),'#f4f4f1'); ImageDraw.Draw(im).text((793,275),'Khatwa',font=ImageFont.truetype(ROOT+'/fonts/bs900.ttf',187),fill='#1430ff',anchor='lm'); im.rotate(180).save('/tmp/_i0.png'); tex=lambda n:[x for x in MATS[n].node_tree.nodes if x.type=='TEX_IMAGE'][0]; tex('insole_insole').image=bpy.data.images.load('/tmp/_i0.png')
for p in PARTS: V=np.concatenate([o['V'] for o in P[p] if o['mat'] in('main','lining','mesh','lace','rubber','sole','insole')]); CEN[p]=Vector(((V.min(0)+V.max(0))/2-np.array([145,0,60]))*.01)
def pose(f):
    b=(f/FPS/BT)%NB; 
    inn=ss(b,14.35,14.95)*(1-ss(b,15.42,15.72)) # 1 while the shoe is a picture in the phone
    out=1-inn; ph=2*math.pi*b/16
    phone.location=px(735,1130,1.6)+Vector((0,0,.05*math.sin(ph*2))); phone.rotation_euler=(math.radians(1.2*math.sin(ph)),math.radians(2.0),math.radians(-9+2.2*math.sin(ph+1)))
    op=sum(opened(p,b) for p in PARTS)/13; full=1-cl(op)
    # one turn when the shoe is closed, another half beat of swing with every new dress
    turn=2*math.pi*(ss(b,10.1,12.4)); yaw=math.pi-.46+turn+.10*math.sin(ph*2)*(1-inn); hop=0
    for a in (10.02,): u=(b-a)*BT; hop+=0 if u<0 else -.16*math.exp(-u*9)*math.sin(u*26)
    jump=.55*math.sin(math.pi*cl((b-10.1)/2.3)); sc=2.26*cl(op)+3.02*(1-cl(op)); sc=sc*out+1.72*inn; pop=1+.05*sum(math.exp(-max(0,(b-a)*BT)*9)*(b>=a) for a in (11.5,13)); sc*=pop
    A=px(480-10*(1-cl(op)),940+65*(1-cl(op)),-2.4)+Vector((0,0,jump+hop+.05*math.sin(ph*4))); B_=phone.location+Vector((0,-.42,.95)); pos=A*out+B_*inn; flat=1-.68*inn
    stage.rotation_mode='XYZ'; stage.location=pos; stage.rotation_euler=(0,0,phone.rotation_euler[2]*inn); stage.scale=(sc,sc*flat,sc)
    pit=.20*(1-inn)+.16*inn; M=Matrix.Rotation(pit,4,'X')@Matrix.Rotation(yaw,4,'Z')@Matrix.Translation((0,0,-.6)); root.matrix_basis=M; 
    fwd=(M.to_3x3().inverted()@Vector((0,-1,0)))
    for p,e in O.items():
        x=opened(p,b); l=lift(p,b); a_,w2=OPEN[p]; wd=.16; v=[(a_[i]*(1-wd)+w2[i]*wd)*x for i in range(6)]; bob=.03*x*math.sin(ph*4+PARTS.index(p)*1.7); k=1-.30*l; rot=Euler((v[3]+bob,-v[5],v[4]+bob*.6)); sc_=1+.06*l
        e.location=Vector((0,0,.6))+Vector((v[0],-v[2],v[1]))*k+Vector((0,0,bob))+fwd*1.15*l; e.rotation_euler=rot; e.scale=(sc_,)*3
def wear(f):
    b=(f/FPS/BT)%NB; col={}
    for p,n in MAIN.items():
        o,c,t=colour(g(p),b); fr=1.09*(math.exp(2.2*t)-1); fr=9 if fr>4 else fr; paint(n,lin(COL[o]),lin(COL[c]),CEN[p],fr); col[p]=(o,c,fr)
    for p,n in STI.items(): o,c,fr=col[p]; q='171a33' if False else 'ffffff'; paint(n,lin(q))
    o,c,fr=col['outsole']; paint('midsole_stitch',lin(COL[o] if o!='chalk' else 'dfe2ee'),lin(COL[c] if c!='chalk' else 'dfe2ee'),(0,0,0),fr)
    o,c,t=colour('tongue',b); tex('tongue_label').image=LAB[c if t>.16 else o]
    tgt=[(bb,w,c) for bb,w,c in WORLD if b>=bb]; new=tgt[-1] if tgt else (-9,'mark','chalk'); old=tgt[-2] if len(tgt)>1 else (-9,'mark','chalk'); t=(b-new[0])*BT; e=1-(1-cl(t/.82))**2.6; X,Y=FLO.get(new[0],(.5,.5)); R=e*21.5
    mx.inputs[6].default_value=(*lin(W_[old[2]]),1); mx.inputs[7].default_value=(*lin(W_[new[2]]),1); sb.inputs[1].default_value=(X,Y,0); lt.inputs[1].default_value=R if t<.82 else 99
OPEN={k:([*v],[*v]) for k,v in dict(laces=(.50,1.20,0,.05,.10,.16),eyestay=(.38,.86,0,.03,-.05,.06),tongue=(-.34,.94,0,0,.12,-.10),collar=(-.46,.74,0,.02,.06,-.05),quarter=(-.44,.30,0,0,-.05,.02),vamp=(.44,.40,0,0,.06,-.05),sideL=(-.02,-.02,-.92,.06,.03,.02),sideR=(.02,.10,.86,-.06,0,0),toe=(.50,-.10,0,0,.10,-.10),heel=(-.52,-.06,0,0,-.12,.08),insole=(0,-.43,0,.02,0,.05),midsole=(0,-.75,0,0,0,.02),outsole=(0,-1.08,0,-.02,0,-.02)).items()}
FLO={}; KEY={'saddle':'sideL','lining':'collar'}
def track():
    # where the chosen part stands when it is touched (for the floods and the pointer) and the corners of the screen in every picture
    c=camo; J=dict(corners=[],parts={},shoe=[])
    r=bpy.context.scene.render; r.resolution_x,r.resolution_y=1080,1920
    for bb,w,_ in WORLD:
        pose(bb*BT*FPS+(1 if w!='mark' else 0)); bpy.context.view_layer.update(); v=O[KEY.get(w,w)].matrix_world@CEN[KEY.get(w,w)] if w!='mark' else stage.location; q=w2c(bpy.context.scene,c,v); FLO[bb]=(q.x,q.y); J['parts'][str(bb)]=[q.x*1080,(1-q.y)*1920]
    for f in range(NF):
        pose(f); bpy.context.view_layer.update(); J['corners'].append([[q.x*1080,(1-q.y)*1920] for q in (w2c(bpy.context.scene,c,phone.matrix_world@Vector(v)) for v in ((-SW/2,-.024,SH/2),(SW/2,-.024,SH/2),(SW/2,-.024,-SH/2),(-SW/2,-.024,-SH/2)))])
    json.dump(J,open('reel1.json','w'))
def bake():
    act=list(O.values())+[stage,phone]; M=[]
    root.rotation_mode='QUATERNION'
    for f in range(-1,NF+2):
        pose(f%NF)
        l,r_,_=root.matrix_basis.decompose(); root.location=l; root.rotation_quaternion=r_
        for o in act: o.keyframe_insert('location',frame=f+10); o.keyframe_insert('rotation_euler',frame=f+10); o.keyframe_insert('scale',frame=f+10)
        root.keyframe_insert('location',frame=f+10); root.keyframe_insert('rotation_quaternion',frame=f+10)
    for o in act+[root]:
        ad=o.animation_data.action
        for fc in (ad.fcurves if hasattr(ad,'fcurves') else ad.layers[0].strips[0].channelbags[0].fcurves):
            for k in fc.keyframe_points: k.interpolation='LINEAR'
def setup(W,spp,blur=True):
    track(); cyc(W,W*16//9,spp); r=bpy.context.scene.render; r.use_motion_blur=blur; r.motion_blur_shutter=.45; r.motion_blur_position='CENTER'; r.film_transparent=True; r.image_settings.color_mode='RGBA'; c=bpy.context.scene.cycles; c.use_light_tree=False; c.adaptive_min_samples=4; c.diffuse_bounces=1; c.denoising_prefilter='ACCURATE'; bake()
def frame(f,path): bpy.context.scene.frame_set(f+10); wear(f); shot(path)
if __name__=='__main__':
    m=sys.argv[1]; W=int(sys.argv[3 if m=='sheet' else 4])
    if m=='sheet':
        from PIL import Image as I; setup(W,int(sys.argv[5]),False); ims=[]
        for b in sys.argv[2].split(','): frame(round(float(b)*BT*FPS)%NF,'/tmp/_r1.png'); a=I.open('/tmp/_r1.png').convert('RGBA'); k=I.new('RGBA',a.size,(255,255,255,255)); k.alpha_composite(a); ims.append(k.convert('RGB'))
        n=min(len(ims),7); im=I.new('RGB',(W*n,W*16//9*math.ceil(len(ims)/n)))
        for i,a in enumerate(ims): im.paste(a,(W*(i%n),W*16//9*(i//n)))
        im.save(sys.argv[4],quality=88)
    if m=='run':
        a,b_,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[5]; os.makedirs(d,exist_ok=True); setup(W,int(sys.argv[6]))
        for f in range(a,b_):
            q=f'{ROOT}/{d}/f{f:04d}.png'
            if not os.path.exists(q): frame(f,q); print('F',f,flush=True)
