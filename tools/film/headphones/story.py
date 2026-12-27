# story: the same cup seen from the front, layer after layer flies past the lens until only the membrane moves
from scene import *
import numpy as np, json
from scipy.interpolate import PchipInterpolator
from bpy_extras.object_utils import world_to_camera_view as wv
T=6.4; B=T/16
cl=lambda x:max(0.,min(1.,x)); io=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(cl(x))
OFF=dict(band=1.5,shell=1.5,board=2.75,battery=4.,yoke=4.75,mag=5.5,pole=6.,frame=6.75)
DIR=dict(shell=(-9,9,46,(.5,-.9,.3)),board=(17,17,40,(-.7,.7,-.6)),battery=(-17,15,40,(.8,-.9,.9)),yoke=(13,21,36,(1.4,.6,0)),mag=(-13,21,36,(1.2,-.8,0)),pole=(14,17,36,(1.3,1.2,0)),frame=(-15,20,34,(.9,-1.2,.4)))
HITS=[0,1.5,2.75,4,4.75,6.5,8,9.5,10.75,12,12.75,14.5]
def kick(t):
    b=t/B; s=0
    for h in HITS:
        if b>=h: u=(b-h)*B; s=(.10+.20*io((b-6)/3))*math.exp(-5.0*u)*math.sin(TAU*8.*u+.2)
    return s
KC=[(0,-30,10,86,0,2.2,-.5,15.2),(1.5,-24,10,78,0,1.4,0,14.6),(4,-10,16,60,0,.5,.4,13.6),(7,8,30,46,0,.1,.3,13.0),(9.5,16,38,40,0,.1,.2,13.2),(13,24,42,38,0,.1,.2,13.0),(16,30,42,37,0,.1,.2,13.0)]
_a=np.array(KC,float); CS=PchipInterpolator(_a[:,0]*B,_a[:,1:])
R0=Matrix.Rotation(math.radians(90),4,'X')
def apply(t):
    b=t/B; q=kick(t)
    for k,z in PZ.items():
        o=G[k]; p=Vector((0,0,z)); rot=(0,0,0)
        if k in DIR:
            x=max(0,(b-OFF[k])/3.1); e=x*x*(1.6+2.2*x) ; w=min(1.6,x); d=DIR[k]; p+=Vector((d[0]*e*.75,d[1]*e*.75,d[2]*e+1.1*io(x*3))); rot=tuple(a*w*w for a in d[3])
        if k in ('memb','coil'): p.z+=q
        o.rotation_mode='XYZ'; o.location=p*cm; o.rotation_euler=rot
    x=max(0,(b-OFF['band'])/2.6); HB.location=Vector((0,1.0*io(x*3)+26*x*x*x,-5*x*x))*cm
    root.rotation_mode='QUATERNION'; root.rotation_quaternion=R0.to_quaternion()
    az,el,d,x,y,z,f=CS(t); a,e=math.radians(az),math.radians(el); lp=Vector((math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)))*d+Vector((x,y,z)); w=lambda v:(R0.to_3x3()@v)
    cam.shift_y=.10+.10*io((b-5)/4); look(w(lp),w(Vector((x,y,z))),f,0,w(Vector((0,0,1.6-1.4*io((b-4)/3)))),1.1-.25*io((b-6)/3))
OBJ=lambda: list(G.values())+[HB,root,co]
def bake(f):
    for q in (f-1,f,f+1):
        apply(max(0,q/30))
        for o in OBJ():
            o.keyframe_insert('location',frame=q); o.keyframe_insert('rotation_quaternion' if o in (root,co) else 'rotation_euler',frame=q)
        cam.keyframe_insert('lens',frame=q)
    sc.frame_set(f)
def clean():
    for o in OBJ(): o.animation_data_clear()
    cam.animation_data_clear()
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        from PIL import Image; W=int(sys.argv[2]); setup(W,6,.2); sc.render.use_motion_blur=len(sys.argv)>6; ts=[float(x) for x in sys.argv[3].split(',')]; cols=int(sys.argv[4]); im=[]
        for i,t in enumerate(ts): clean(); bake(int(t*30)); sc.render.image_settings.file_format='JPEG'; sc.render.filepath=f'/tmp/q{i}.jpg'; bpy.ops.render.render(write_still=True); im.append(Image.open(f'/tmp/q{i}.jpg').copy())
        w,h=im[0].size; S=Image.new('RGB',(w*cols,h*math.ceil(len(im)/cols)))
        for i,x in enumerate(im): S.paste(x,(i%cols*w,i//cols*h))
        S.save(sys.argv[5],quality=90)
    else:
        import time; OUT,N,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.makedirs(OUT,exist_ok=True); setup(W,8,.1); sc.render.use_motion_blur=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.compression=30
        T0=time.time(); d=0
        for f in list(range(0,N,8))+[f for f in range(N) if f%8]:
            p=f'{OUT}/{f:04d}.png'
            if os.path.exists(p): continue
            clean(); bake(f); sc.render.filepath=os.path.abspath(OUT+'/tmp.png'); bpy.ops.render.render(write_still=True); os.rename(OUT+'/tmp.png',p); d+=1; open(OUT+'/log','w').write(f'{d} done, {(time.time()-T0)/d:.1f}s each, last {f}')
        open(OUT+'/log','w').write('done')
