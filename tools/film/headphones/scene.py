import sys; sys.path.insert(0,'.')
from model import *
root=empty('root'); PZ=dict(shell=2.05,board=1.70,battery=1.25,housing=0,yoke=.32,mag=.60,pole=.34,frame=.14,coil=.40,memb=.12,baffle=-.24,cushion=-.24)
G={k:empty('g_'+k,root) for k in PZ}
shell(G['shell']); board(G['board']); battery(G['battery']); housing(G['housing']); magnet(G['yoke']); magdisc(G['mag']); pole(G['pole']); frame(G['frame']); coil(G['coil']); membrane(G['memb']); baffle(G['baffle']); cushion(G['cushion'])
D=13.; HB=empty('g_band',root); band(HB,D)
oc=empty('other',HB); oc.location=(0,0,-D*cm); oc.scale=(1,1,-1)
for f,z in ((shell,2.05),(lambda p,k:housing(p,k,False),0),(baffle,-.24),(cushion,-.24)): e=empty('oc',oc); e.location=(0,0,z*cm); f(e,'2')
# light
def area(loc,sx,sy,col,p,look=(0,0,0),shape='RECTANGLE',spread=180):
    l=bpy.data.lights.new('a','AREA'); l.shape=shape; l.size=sx; l.size_y=sy; l.color=col; l.energy=p; l.spread=math.radians(spread); o=bpy.data.objects.new('a',l); COL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
LK=area((-6,-5.5,8.5),4.5,4.5,(1,.94,.86),900); LR=area((7.5,3.5,2.0),1.2,9,(1,.98,.95),470); LT=area((1.5,5.5,9),7,2.2,(1,.98,.94),330); LF=area((4,-9,-2.5),5,5,(.86,1,.95),90); LB=area((-6.5,4.5,-3),1.4,7,(1,.93,.85),240)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); nn=lambda k: t.nodes.new('ShaderNode'+k); L=t.links.new
BG0,BG1=lin('b4ead2'),lin('62bd9b') # centre and edge of the background
tc=nn('TexCoord'); mp=nn('Mapping'); mp.inputs['Location'].default_value=(-.5,-.56,0); mp.inputs['Scale'].default_value=(1,1,0); L(tc.outputs['Window'],mp.inputs['Vector']); ln=nn('VectorMath'); ln.operation='LENGTH'; L(mp.outputs['Vector'],ln.inputs[0]); mr=nn('MapRange'); mr.interpolation_type='SMOOTHERSTEP'; mr.inputs['From Min'].default_value=.0; mr.inputs['From Max'].default_value=.78; L(ln.outputs['Value'],mr.inputs['Value'])
mx=nn('Mix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*BG0,1); mx.inputs[7].default_value=(*BG1,1); L(mr.outputs['Result'],mx.inputs[0]); bg1=nn('Background'); L(mx.outputs[2],bg1.inputs['Color']); BGN=bg1
# what the metal sees: a light room, darker below
g=nn('TexCoord'); sp=nn('SeparateXYZ'); L(g.outputs['Generated'],sp.inputs[0]); m2=nn('MapRange'); m2.inputs['From Min'].default_value=-.5; m2.inputs['From Max'].default_value=.7; L(sp.outputs['Z'],m2.inputs['Value']); m3=nn('Mix'); m3.data_type='RGBA'; m3.inputs[6].default_value=(.13,.15,.14,1); m3.inputs[7].default_value=(.84,.90,.86,1); L(m2.outputs['Result'],m3.inputs[0]); bg2=nn('Background'); bg2.inputs[1].default_value=.60; L(m3.outputs[2],bg2.inputs['Color'])
lp=nn('LightPath'); ms=nn('MixShader'); ot=nn('OutputWorld'); L(lp.outputs['Is Camera Ray'],ms.inputs[0]); L(bg2.outputs[0],ms.inputs[1]); L(bg1.outputs[0],ms.inputs[2]); L(ms.outputs[0],ot.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); COL.objects.link(co); sc.camera=co; cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.clip_end=300
def setup(W,spp,thr=.05,engine_blur=False):
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=thr; c.adaptive_min_samples=8; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=4; c.transmission_bounces=2; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.sample_clamp_direct=30; c.blur_glossy=.4
    sc.render.resolution_x=W; sc.render.resolution_y=round(W*16/9); sc.render.resolution_percentage=100; sc.render.use_persistent_data=True; sc.render.use_motion_blur=engine_blur; sc.render.motion_blur_shutter=.45; sc.render.fps=30; c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=3; c.adaptive_min_samples=5; c.denoising_quality='BALANCED'; c.denoising_prefilter='FAST'; sc.render.use_border=False
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=.12
def look(pos,tgt,fov,roll=0,f=None,fst=None):
    p,t_=Vector(pos)*cm,Vector(tgt)*cm; co.location=p; q=(t_-p).to_track_quat('-Z','Y'); co.rotation_mode='QUATERNION'; co.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion(); cam.lens=18/math.tan(math.radians(fov/2)); cam.dof.use_dof=bool(fst)
    if fst: cam.dof.focus_distance=(Vector(f if f is not None else tgt)*cm-p).length; cam.dof.aperture_fstop=fst
