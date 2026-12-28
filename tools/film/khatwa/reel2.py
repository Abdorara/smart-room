# Second Reel: twelve parts fall, one sneaker lands. python reel2.py sheet 0,1.5,3 W out.jpg | run f0 f1 W dir
import sys; sys.path.insert(0,'shoe')
from kit import *; from text3d import word; from mathutils import Euler; import time,random
FPS=30; BF=16; NB=16; NF=BF*NB
s=reset(); root,O,P=build()
BLUE,RED,PINK,ICE='1430ff','ff4318','ff9fcd','e4e9f4'
dress(dict(laces='ffffff',eyestay='ffffff',tongue=BLUE,collar=PINK,quarter=ICE,vamp='ffffff',side=BLUE,toe=RED,heel=RED,midsole='fbfbf8',outsole=RED),thread=dict(sideL='ffffff',sideR='ffffff',heel='ffffff',toe='ffffff',eyestay='c9d0e4',midsole=RED))
neutral(.0)
from PIL import Image as PI,ImageDraw,ImageFont
im=PI.new('RGB',(1450,550),'#1430ff'); ImageDraw.Draw(im).text((793,275),'Khatwa',font=ImageFont.truetype(ROOT+'/fonts/bs900.ttf',187),fill='#ffffff',anchor='lm'); im.rotate(180).save('/tmp/_i2.png'); [x for x in MATS['insole_insole'].node_tree.nodes if x.type=='TEX_IMAGE'][0].image=bpy.data.images.load('/tmp/_i2.png'); world('eef2ff',.50)
YAW=math.radians(208); root.location=(0,0,0)
# the shoe stands with its outer side to the camera, toe to the left and a little forward
area((-4.5,-6.5,8.5),3.4,3.4,(1,.985,.96),600); area((6.5,-3.5,4),1.2,5,(1,1,1),200); area((0,-3,9),7,2,(1,1,1),160)
paper=simple('paper','dfe5f6',.9,0,.1)
def sweep(z=3.4,r=2.6):
    pts=[(-14,0)]+[(z-r+math.sin(a)*r,r-math.cos(a)*r) for a in np.linspace(0,math.pi/2,24)]+[(z,18)]; V=[(x*100,y*100,h_*100) for y,h_ in pts for x in(-16,16)]; T=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pts)-1)]; return add('sweep',V,T,paper)
sweep(); fnt=bpy.data.fonts.load(ROOT+'/fonts/bs900.ttf'); ink=simple('ink',BLUE,.75,0,.15)
ORDER=[('outsole','OUTSOLE'),('midsole','MIDSOLE'),('insole','INSOLE'),('collar','LINING'),('vamp','VAMP'),('quarter','QUARTER'),('tongue','TONGUE'),('side','SADDLE'),('toe','TOE CAP'),('heel','HEEL'),('eyestay','EYESTAY'),('laces','LACES')]
WX,WZ0,WZ1,WY=1.98,1.70,4.02,2.9; WD={}
for k,t in ORDER+[('all','KHATWA')]: o,(x0,y0,sx,sz)=word(t,fnt,ink,(-WX,WZ0,WX,WZ1),.012); o.rotation_euler=(math.pi/2,0,0); WD[k]=(o,x0,y0,sx,sz)
camo=cam((0,-11.2,2.5),(0,0,1.80),18.2); C0=camo.location.copy(); R0=camo.rotation_euler.copy(); bpy.context.scene.camera.data.sensor_fit='HORIZONTAL'
LAND={k:2+i for i,(k,_) in enumerate(ORDER)}; rnd=random.Random(5); TW={k:(rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(-1,1)) for k in PARTS}
FROM={'outsole':(0,0,6.4),'midsole':(0,0,6.4),'insole':(0,0,6.2),'collar':(-.3,0,6),'vamp':(.4,0,6),'quarter':(-.3,0,6),'tongue':(-3.2,0,5.2),'sideL':(0,2.2,5.8),'sideR':(0,-2.2,5.8),'toe':(2.0,0,5.8),'heel':(-2.0,0,5.8),'eyestay':(-.8,0,5.8),'laces':(-.7,0,5.6)}
HOVER={'outsole':(0,0,1.55),'midsole':(0,0,1.75),'insole':(0,0,1.75),'collar':(-.1,0,1.75),'vamp':(.05,0,1.7),'quarter':(0,0,1.7),'tongue':(-.85,0,1.25),'sideL':(0,.95,1.5),'sideR':(0,-.95,1.5),'toe':(.12,0,1.45),'heel':(-.14,0,1.5),'eyestay':(-.15,0,1.5),'laces':(-.15,0,1.4)}
BURST={'outsole':(.1,0,.15),'midsole':(-.05,0,.55),'insole':(.2,.35,.95),'collar':(-.75,-.2,1.75),'vamp':(.95,.1,1.35),'quarter':(-.85,.1,1.1),'tongue':(-.35,.25,2.55),'sideL':(.1,1.15,1.05),'sideR':(.1,-1.25,1.2),'toe':(1.75,-.1,.75),'heel':(-1.65,0,.75),'eyestay':(.45,-.1,2.05),'laces':(.9,.1,2.75)}
cl=lambda x:max(0.,min(1.,x)); io=lambda x:(lambda t:t*t*(3-2*t))(cl(x))
def pose(f):
    b=(f/BF)%NB; full=b>=13; 
    # every landing pushes the shoe down a little
    dip=0; 
    for i in range(12):
        a=(b-(2+i))*BF/FPS
        if a>=0: dip-=(.030 if i>1 else .018)*math.exp(-a*13)*math.cos(a*34)
    jump=0; yaw=YAW; tilt=0
    if b>=14: # crouch, then up
        u=(b-14.4); dip-=.055*math.sin(math.pi*cl(u/.8))*(0<u<.8)
        if u>.7: v=(u-.7)/.9; jump=1.05*(1-(1-v)**2); tilt=-.07*v
    if b<2: v=1+b; jump=1.05; 
    root.location=(0.04,0,0); root.rotation_euler=(0,0,yaw)
    for p in PARTS:
        k='side' if p[:4]=='side' else p; e=O[p]; base=Vector((1.45-1.45,0,.6)); L=LAND[k]; rot=Vector((0,0,0)); T=TW[p]
        if b<1.0 or b>15.56: # the burst: out and up, then away over the frame
            v=(b-16 if b>8 else b)+.44; b_=v-.44; jz=jump; q=1-math.exp(-v*2.1); d=Vector(BURST[p])*q*1.0; d.z+=jz; up=max(0,b_-.28); d.z+=8.5*up*up; pos=base+d; rot=Vector(T)*(.95*(1-math.exp(-v*.9)))+Vector((0,tilt,0))
        elif b<L:
            u=cl(b-L+1.0); F_=Vector(FROM[p]); Hv=Vector(HOVER[p]); q=1-(1-cl(u/.52))**3; g=cl((u-.60)/.40)**2.3 # comes in, waits in front of its name, then lands on the beat
            d=F_*(1-q)+Hv*q; d=d*(1-g); pos=base+d; spin=Vector(T)*.40; rot=(spin*(1.5-q*.9+.25*u))*(1-g)
            if u<=0: pos=pos+Vector((0,0,40))
        else:
            pos=base+Vector((0,0,dip+jump)); rot=Vector((0,tilt,0))
        e.location=pos; e.rotation_euler=Euler(rot)
    w='all' if b<1 or b>=13 else ORDER[int(b-1)][0]; a=(b%1)*BF/FPS; z=1+.05*math.exp(-a*16)
    for k,(o,x0,y0,sx,sz) in WD.items():
        on=k==w; o.hide_render=not on
        if on: o.scale=(sx*z,sz*z,1); cx=x0*sx*z; ww=WX*2*z; o.location=(-ww/2-cx,WY,(WZ0+WZ1)/2-(WZ1-WZ0)*z/2-y0*sz*z)
    sh=sum(math.exp(-max(0,(b-l)*BF/FPS)*11)*(b>=l) for l in range(2,14)); r=random.Random(f); camo.location=C0+Vector((.010*sh*math.sin(f*2.1),0,-.022*sh*math.cos(f*1.7))); camo.rotation_euler=R0
def bake():
    act=[O[p] for p in PARTS]+[root]
    for f in range(-1,NF+2):
        pose(f%NF)
        for o in act: o.keyframe_insert('location',frame=f+10); o.keyframe_insert('rotation_euler',frame=f+10)
    for o in act:
        ad=o.animation_data.action
        for fc in (ad.fcurves if hasattr(ad,'fcurves') else ad.layers[0].strips[0].channelbags[0].fcurves):
            for k in fc.keyframe_points: k.interpolation='LINEAR'
def setup(W,spp,blur=True): cyc(W,W*16//9,spp); r=bpy.context.scene.render; r.use_motion_blur=True; r.motion_blur_shutter=.42; r.motion_blur_position='CENTER'; bpy.context.scene.cycles.use_light_tree=False; bpy.context.scene.cycles.adaptive_min_samples=3; bpy.context.scene.cycles.denoising_prefilter='ACCURATE'; bake()
def frame(f,path): pose(f); bpy.context.scene.frame_set(f+10); shot(path)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='sheet':
        import PIL.Image as I; W=int(sys.argv[3]); setup(W,int(sys.argv[6]) if len(sys.argv)>6 else 8); ims=[]
        for b in sys.argv[2].split(','): t=time.time(); frame(round(float(b)*BF),'/tmp/_s.png'); ims.append(I.open('/tmp/_s.png').convert('RGB').copy()); print('TIME',b,round(time.time()-t,1),flush=True)
        n=min(len(ims),int(sys.argv[5]) if len(sys.argv)>5 else 6); im=I.new('RGB',(W*n,W*16//9*math.ceil(len(ims)/n)))
        for i,a in enumerate(ims): im.paste(a,(W*(i%n),W*16//9*(i//n)))
        im.save(sys.argv[4],quality=88)
    if m=='run':
        import os; a,b_,W,d=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; os.makedirs(d,exist_ok=True); setup(W,int(sys.argv[6]) if len(sys.argv)>6 else 9); step=int(sys.argv[7]) if len(sys.argv)>7 else 1
        for f in range(a,b_,step):
            q=f'{ROOT}/{d}/f{f:04d}.png'
            if not os.path.exists(q): frame(f,q); print('F',f,flush=True)
