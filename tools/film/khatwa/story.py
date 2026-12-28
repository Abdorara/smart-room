# Story 4 of 100: four close shots, every second beat one part takes its colour, then the whole pair and a question. python story.py sheet 0,1.5 W out.jpg n spp | run f0 f1 W dir spp
import sys; sys.path.insert(0,'shoe'); import os; os.environ.setdefault('SHOE','shoe/parts_run.pkl')
from kit import *; from open import COL
FPS=30; NF=210; BT=NF/FPS/12
s=reset(); root,O,P=build(); root.location=(0,0,0)
G=dict(chalk='1430ff',volt='1b1d33',bubble='b8102f',tomato='ffd0db',mint='0c4f45',sky='0b2a70')
#        beats   part     colour   ground   camera from, to              looks at from, to               fov  f   touch point of the colour
SHOTS=[(0,2,'laces','volt',((3.55,1.15,2.75),(3.25,.75,2.95)),((1.80,.04,1.24),(1.64,.02,1.36)),23,.55,(.55,.05,.30)),
       (2,4,'toe','bubble',((4.75,1.75,1.75),(4.55,2.15,1.55)),((2.42,.12,.78),(2.40,.10,.84)),23,.6,(1.15,.10,-.05)),
       (4,6,'side','tomato',((1.75,4.05,1.25),(1.35,4.00,1.45)),((1.52,.42,.98),(1.40,.42,1.02)),25,.7,(.05,.50,.0)),
       (6,8,'heel','mint',((-2.35,2.05,1.45),(-2.55,1.55,1.35)),((.30,.10,1.0),(.26,.06,1.02)),25,.7,(-1.35,.1,-.05)),
       (8,12,'all','chalk',None,None,17.6,None,(0,0,0))]
END=dict(laces='volt',toe='bubble',side='tomato',heel='mint',collar='sky',outsole='sky')
wall=bpy.data.materials.new('wall'); t=nodes(wall); N=lambda k:t.nodes.new('ShaderNode'+k); L=t.links.new; t.nodes.clear(); em=N('Emission'); ot=N('OutputMaterial'); L(em.outputs[0],ot.inputs[0]); tc=N('TexCoord'); sb=N('VectorMath'); sb.operation='SUBTRACT'; L(tc.outputs['Window'],sb.inputs[0]); mu=N('VectorMath'); mu.operation='MULTIPLY'; L(sb.outputs[0],mu.inputs[0]); mu.inputs[1].default_value=(10.8,19.2,0); ln=N('VectorMath'); ln.operation='LENGTH'; L(mu.outputs[0],ln.inputs[0]); lt=N('Math'); lt.operation='LESS_THAN'; L(ln.outputs['Value'],lt.inputs[0]); mx=N('Mix'); mx.data_type='RGBA'; L(lt.outputs[0],mx.inputs[0])
# a soft light in the middle of the ground
m2=N('Mix'); m2.data_type='RGBA'; m2.blend_type='MULTIPLY'; m2.inputs[0].default_value=1; L(mx.outputs[2],m2.inputs[6]); s2=N('VectorMath'); s2.operation='DISTANCE'; s2.inputs[1].default_value=(.42,.62,0); L(tc.outputs['Window'],s2.inputs[0]); mr=N('MapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Max'].default_value=.75; mr.inputs['To Min'].default_value=1.06; mr.inputs['To Max'].default_value=.74; L(s2.outputs['Value'],mr.inputs['Value']); L(mr.outputs[0],m2.inputs[7]); L(m2.outputs[2],em.inputs['Color']); sb.inputs[1].default_value=(.5,.42,0)
camo=cam((0,-10,0),(0,0,0),24); cd=camo.data; w_=add('wall',[(-9000,-9000,-1400),(9000,-9000,-1400),(9000,9000,-1400),(-9000,9000,-1400)],[(0,1,2,3)],wall); w_.parent=camo
LI=[]
def al(loc,sx,sy,p,far,col=(1,1,1)): l=area(loc,sx,sy,col,p,look=(0,0,-3.)); l.parent=camo; LI.append((l,p,far))
al((-3.2,3.6,1.2),2.2,2.2,300,4.4,(1,.985,.96)); al((3.6,1.0,-2.6),.9,4.,150,3.4); al((0,4.2,-6.5),5,1.4,240,1.7); al((-3.5,-1.5,-5.5),1.2,3.,90,2.6)
world('eef1ff',.46); neutral(0)
from PIL import Image as PI,ImageDraw,ImageFont
im=PI.new('RGB',(640,450),'#f4f4f1'); d_=ImageDraw.Draw(im); d_.rectangle((17,17,622,432),outline='#1430ff',width=5); q=34; d_.polygon([(262+a*q,46+b*q) for a,b in ((0,3),(0,2),(1,2),(1,1),(2,1),(2,0),(3.4,0),(3.4,3))],fill='#1430ff'); d_.text((320,292),'Khatwa',font=ImageFont.truetype(ROOT+'/fonts/bs900.ttf',178),fill='#1430ff',anchor='mm'); im.save('/tmp/_ls.png'); [x for x in MATS['tongue_label'].node_tree.nodes if x.type=='TEX_IMAGE'][0].image=bpy.data.images.load('/tmp/_ls.png')
cl=lambda x:max(0.,min(1.,x)); g=lambda p:p[:4] if p[:4]=='side' else p
def pose(f):
    b=(f/FPS/BT)%12; S=[q for q in SHOTS if q[0]<=b<q[1]][0]; u=(b-S[0])/(S[1]-S[0]); t=(b-S[0]-1)*BT # the colour comes on the second beat of a shot
    if S[4]:
        k=u*u*(3-2*u)*.35+u*.65; p,v=(Vector(q[0]).lerp(Vector(q[1]),k) for q in (S[4],S[5]))
    else:
        a=math.radians(28+46*(1-(1-u)**2.2)); r=10.6-.5*u; v=Vector((1.45,0,1.16)); p=v+Vector((math.cos(a)*r*.93,math.sin(a)*r*.93,r*.37))
    camo.location=p; camo.rotation_euler=(v-p).to_track_quat('-Z','Y').to_euler(); cd.lens=18/math.tan(math.radians(S[6]/2)); cd.dof.use_dof=S[7] is not None
    if S[7]: fo=Vector({'laces':(1.74,.08,1.02),'toe':(2.52,.22,.50),'side':(1.45,.47,.55),'heel':(.06,.24,.64)}[S[2]]); cd.dof.focus_distance=(fo-p).dot((v-p).normalized()); cd.dof.aperture_fstop=S[7]
    for l_,p_,fa in LI: l_.data.energy=p_*(fa if S[2]=='all' else 1)
    fr=-1. if t<0 else .95*(math.exp(2.6*t)-1); fr=9 if fr>3.4 else fr
    for p_,n in MAIN.items():
        k=g(p_)
        if S[2]=='all': c=COL[END.get(k,'chalk')]; paint(n,lin(c))
        elif k==S[2]: paint(n,lin(COL['chalk']),lin(COL[S[3]]),S[8] if p_!='sideR' else (S[8][0],-S[8][1],S[8][2]),fr)
        else: done=[q[2] for q in SHOTS if q[1]<=S[0]]; paint(n,lin(COL[END[k] if k in done else 'chalk']))
    for p_,n in STI.items(): paint(n,lin('ffffff' if p_!='midsole' else ('86c5ff' if S[2]=='all' else 'dfe2ee')))
    if S[2]=='all': mx.inputs[6].default_value=mx.inputs[7].default_value=(*lin(G['chalk']),1); lt.inputs[1].default_value=99
    else: mx.inputs[6].default_value=(*lin(G['chalk']),1); mx.inputs[7].default_value=(*lin(G[S[3]]),1); lt.inputs[1].default_value=0 if t<0 else (1-(1-cl(t/.55))**2.4)*22
def setup(W,spp): cyc(W,W*16//9,spp); c=bpy.context.scene.cycles; c.use_light_tree=False; c.adaptive_min_samples=4; c.diffuse_bounces=1; c.denoising_prefilter='ACCURATE'
def frame(f,path): pose(f); shot(path)
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        W=int(sys.argv[3]); setup(W,int(sys.argv[6])); ims=[]
        for b in sys.argv[2].split(','): t0=__import__('time').time(); frame(round(float(b)*BT*FPS)%NF,'/tmp/_st.png'); ims.append(PI.open('/tmp/_st.png').convert('RGB').copy()); print('T',b,round(__import__('time').time()-t0,1),flush=True)
        n=int(sys.argv[5]); im=PI.new('RGB',(W*n,W*16//9*math.ceil(len(ims)/n)))
        for i,a in enumerate(ims): im.paste(a,(W*(i%n),W*16//9*(i//n)))
        im.save(sys.argv[4],quality=90)
    else:
        a,b_,W,d=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; os.makedirs(d,exist_ok=True); setup(W,int(sys.argv[6]))
        for f in range(a,b_):
            q=f'{ROOT}/{d}/f{f:04d}.png'
            if not os.path.exists(q): frame(f,q); print('F',f,flush=True)
