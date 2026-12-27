from scene import *
import numpy as np, json
from scipy.interpolate import CubicSpline
from bpy_extras.object_utils import world_to_camera_view as wv
B=.5; T=12.
cl=lambda x:max(0.,min(1.,x))
def io(x): x=cl(x); return x*x*x*(x*(6*x-15)+10)
def io3(x): x=cl(x); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
def out(x,p=4): x=cl(x); return 1-(1-x)**p
def back(x,s=1.2): x=cl(x)-1; return x*x*((s+1)*x+s)+1
E1=dict(shell=12.6,board=9.7,battery=7.3,housing=4.1,yoke=3.0,mag=1.8,pole=.85,frame=-.75,coil=-2.3,memb=-3.75,baffle=-6.1,cushion=-8.7)
E2=dict(shell=21,board=17.5,battery=14.3,housing=9.2,yoke=3.75,mag=2.55,pole=1.0,frame=-1.0,coil=-3.1,memb=-5.1,baffle=-9.4,cushion=-12.4)
# closing: moment (in beats) at which each part clicks in, and how long it travels
CL=dict(coil=(13.5,1.4),memb=(13.75,1.5),pole=(13.5,1.4),mag=(13.75,1.4),yoke=(14.0,1.5),frame=(14.0,1.4),baffle=(14.5,1.6),cushion=(15.0,1.8),housing=(14.75,1.7),battery=(15.25,1.9),board=(15.5,2.0),shell=(16.0,2.2),band=(15.75,2.9))
OP=dict(shell=21.0,band=20.9,board=21.6,battery=21.9,housing=22.1,cushion=22.1,baffle=22.3,yoke=22.5,mag=22.6,pole=22.7,frame=22.75,memb=22.75,coil=22.85) # opening: start in beats
def amount(k,t):
    b=(t%T)/B; c,L=CL[k]; o=OP[k]
    if b>=o: x=(b-o)/(24-o+1.2); return out(x,3.2)
    if b<1.2: x=(b+24-o)/(24-o+1.2); return out(x,3.2)
    if b>=c: return 0.
    if b>c-L: x=(b-(c-L))/L; return 1-cl(x)**2.4*(1.0) if x<1 else 0.
    return 1.
def wide2(t): # second opening for the close view of the driver
    b=t/B; return io((b-5.0)/3.2)*(1-io((b-11.6)/2.6))
def kick(t):
    b=(t%T)/B
    a=(.10+.26*io((b-5.5)/2.5))*(1-io((b-12.2)/.8)) if b<13 else (0 if b<22.8 else .10*cl((b-22.8)/1.2))
    u=(b%1)*B; return a*math.exp(-6.2*u)*math.sin(TAU*8.5*u+.15)
RC=(Matrix.Rotation(math.radians(-36),4,'Z')@Matrix.Rotation(math.radians(8),4,'Y')@Matrix.Rotation(math.radians(90),4,'X')).to_quaternion(); RO=Matrix.Rotation(math.radians(0),4,'Z').to_quaternion()
def tip(t): # 0 = tower, 1 = headphones upright
    b=(t%T)/B; return io((b-12.6)/4.2)*(1-io((b-20.2)/3.3))
KC=[ # beat, azimuth, elevation, distance, target x y z, fov, shift of the picture downwards
 (0,17,31,104,0,0,2.0,12.2,.115),(3,9,30,101,0,0,1.8,11.9,.105),(5.5,1,29,90,0,0,1.0,11.7,.05),(8.2,-13,27,58,0,0,.35,11.7,0),(11.2,-27,25,54,0,0,-.35,11.4,0),(13.5,-21,24,84,0,0,.5,12.8,.03),(16.2,-5,12,98,0,0,.6,13.2,.085),(18.5,7,9,90,0,0,.6,13.2,.085),(20.6,18,12,96,0,0,.6,13.2,.085),(22.3,22,24,116,0,0,1.7,13.5,.10),(24,17,31,104,0,0,2.0,12.2,.115)]
_k=np.array([k[0]*B for k in KC]); _v=np.array([k[1:] for k in KC],float); CS=CubicSpline(_k,_v,bc_type='periodic')
FC=CubicSpline(np.array([0,5.5,8.2,9.8,11.3,13.4,16,20.8,24])*B,np.array([[2,1.2],[1,1.2],[2.4,.8],[-1.2,.75],[-3.4,.7],[-1,1.1],[0,1.6],[0,1.6],[2,1.2]]),bc_type='periodic')
AX=dict(shell=(A,.45),board=(A-.42,.06),battery=(1.45,0),housing=(A+.08,1.1),yoke=(1.01,.25),mag=(.78,0),pole=(.8,0),frame=(2.02,.1),coil=(.93,0),memb=(1.94,0),baffle=(A-.35,.12),cushion=(A+.08,-1.1))
def parts(t):
    w=wide2(t); r={}
    for k,z in PZ.items():
        a=amount(k,t); r[k]=z+(E1[k]+(E2[k]-E1[k])*w)*a*(1+.035*io3((t%T)/3.5) if t%T<6.5 else 1)
    q=kick(t)*min(1,amount('memb',t)); r['memb']+=q; r['coil']+=q; return r
def apply(t):
    for k,z in parts(t).items(): G[k].location=(0,0,z*cm)
    a=amount('band',t); y=16.5*io(min(1,a*1.25)) if False else 16.5*a; z=-13.5*io((a-.45)/.55); HB.location=Vector((1.5*a,y,z))*cm
    s=tip(t); q=RO.slerp(RC,s); root.rotation_mode='QUATERNION'; root.rotation_quaternion=q; root.location=(RC.to_matrix()@Vector((0,-5.6,6.5)))*s*cm
    az,el,d,x,y_,z_,f,sh=CS(t%T); cam.shift_y=float(sh); fz,fs=FC(t%T); az,el=math.radians(az),math.radians(el); tg=Vector((x,y_,z_)); pos=tg+Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*d
    look(pos,tg,f,0,(0,-1.0*(1-s)-2*s,fz),max(.2,fs))
def bake(f):
    # keys around the frame, so that fast parts get real motion blur
    for q in (f-1,f,f+1):
        apply((q/30)%T)
        for o in list(G.values())+[HB,root,co]:
            o.keyframe_insert('location',frame=q); 
            if o in (root,co): o.keyframe_insert('rotation_quaternion',frame=q)
        cam.keyframe_insert('lens',frame=q)
    sc.frame_set(f); cam.dof.focus_distance=cam.dof.focus_distance
def clean():
    for o in list(G.values())+[HB,root,co]: o.animation_data_clear()
    cam.animation_data_clear()
def anchors(t):
    bpy.context.view_layer.update(); r={}; M_=root.matrix_world; p=parts(t); R3=co.matrix_world.to_3x3(); right=R3@Vector((1,0,0))
    ctr=lambda v: (lambda q:(q.x*1080,(1-q.y)*1920))(wv(sc,co,v))
    for k,(a,dz) in AX.items():
        c=M_@(Vector((0,0,p[k]+dz))*cm); r[k]=[ctr(c),ctr(c-right*a*cm),ctr(c+right*a*cm)]
    return r
def bbox(t,pad=.03):
    bpy.context.view_layer.update(); lo=[9,9]; hi=[-9,-9]
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        for c in o.bound_box:
            q=wv(sc,co,o.matrix_world@Vector(c)); 
            for i in (0,1): lo[i]=min(lo[i],q[i]); hi[i]=max(hi[i],q[i])
    return [cl(lo[0]-pad),cl(lo[1]-pad*.6),cl(hi[0]+pad),cl(hi[1]+pad*.6)]
if __name__=='__main__':
    m=sys.argv[1]
    if m=='sheet':
        from PIL import Image; W=int(sys.argv[2]); setup(W,6,.2); sc.cycles.max_bounces=3; ts=[float(x) for x in sys.argv[3].split(',')]; cols=int(sys.argv[4]); im=[]
        for i,t in enumerate(ts): apply(t); sc.render.image_settings.file_format='JPEG'; sc.render.filepath=f'/tmp/s{i}.jpg'; bpy.ops.render.render(write_still=True); im.append(Image.open(f'/tmp/s{i}.jpg').copy())
        w,h=im[0].size; S=Image.new('RGB',(w*cols,h*math.ceil(len(im)/cols)))
        for i,x in enumerate(im): S.paste(x,(i%cols*w,i//cols*h))
        S.save(sys.argv[5],quality=90)
