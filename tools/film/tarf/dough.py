import bpy,sys,os,math,time,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from foam import *
from mathutils import Vector
def sm(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,k): return a+(b-a)*k
def setup(w=720,h=1280,spp=20):
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='ACCURATE'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.use_light_tree=False; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4; c.use_fast_gi=False
    S.render.resolution_x=w; S.render.resolution_y=h; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - High Contrast'; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95; S.render.threads_mode='AUTO'; S.render.use_persistent_data=False
    W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; 
    me=bpy.data.meshes.new('d'); ob=bpy.data.objects.new('d',me); S.collection.objects.link(ob)
    m=bpy.data.materials.new('dough'); m.use_nodes=True; N=m.node_tree; n=N.nodes; L=N.links; b=n['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.0; b.inputs['IOR'].default_value=1.42
    tr=n.new('ShaderNodeBsdfTranslucent'); mx=n.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.34; L.new(b.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],n['Material Output'].inputs[0])
    tc=n.new('ShaderNodeTexCoord'); n1=n.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=9; n1.inputs['Detail'].default_value=6; L.new(tc.outputs['Object'],n1.inputs['Vector']); n2=n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=46; n2.inputs['Detail'].default_value=4; L.new(tc.outputs['Object'],n2.inputs['Vector'])
    rp=n.new('ShaderNodeMix'); rp.data_type='RGBA'; L.new(n1.outputs['Fac'],rp.inputs[0]); L.new(rp.outputs[2],b.inputs['Base Color']); L.new(rp.outputs[2],tr.inputs['Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.02; L.new(n2.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    ob.data.materials.append(m)
    def lamp(name,kind,loc,size=1.,rot=None):
        l=bpy.data.lights.new(name,kind); o=bpy.data.objects.new(name,l); o.location=loc; S.collection.objects.link(o)
        if kind=='AREA': l.size=size; d=Vector((0,0,0))-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
        else: l.shadow_soft_size=size
        return o
    Q={'ob':ob,'mat':b,'tr':tr,'mx':mx,'rp':rp,'bp':bp,'S':S,'key':lamp('key','AREA',(-2.6,5.2,1.5),1.6),'rim':lamp('rim','AREA',(4.6,-1.0,1.3),1.6),'under':lamp('under','AREA',(0,0,-4.2),7.),'day':lamp('day','AREA',(-3,5,5),4.)}
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.lens=40; cam.dof.use_dof=True; Q['cam']=co; Q['F']=Foam(float(os.environ.get('H',.026))); return Q
def col(c): return (*c,1)
def put(Q,g,wall,tear,breath,heat,cam,look,fstop,focus,roll=0.,key=1.,day=0.,under=1.):
    v,t=Q['F'].mesh(g,wall,tear,breath); me=Q['ob'].data; me.clear_geometry(); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',t.ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3,dtype=np.int32)); me.update(); me.validate(); me.shade_smooth()
    if not me.materials: me.materials.append(bpy.data.materials['dough'])
    b=Q['mat']; A=np.array([.76,.66,.40]); B=np.array([.85,.77,.52]); A2=np.array([.72,.47,.22]); B2=np.array([.88,.70,.44]); Q['rp'].inputs[6].default_value=col(lerp(A,A2,heat)); Q['rp'].inputs[7].default_value=col(lerp(B,B2,heat)); b.inputs['Roughness'].default_value=lerp(.30,.78,heat); b.inputs['Specular IOR Level'].default_value=lerp(.6,.25,heat); Q['mx'].inputs[0].default_value=lerp(.30,.42,sm(.07,.03,wall) if 0 else g)
    Q['key'].data.energy=key*lerp(95,300,heat); Q['key'].data.color=tuple(lerp(np.array([.45,.62,1.]),np.array([1.,.80,.60]),heat)); Q['rim'].data.energy=key*lerp(120,210,heat); Q['rim'].data.color=tuple(lerp(np.array([.55,.6,1.]),np.array([1.,.66,.40]),heat))
    Q['under'].data.energy=under*lerp(330,560,heat); Q['under'].data.color=(1.,lerp(.46,.34,heat),lerp(.16,.07,heat)); Q['day'].data.energy=day*900; Q['day'].data.color=(1,.96,.9)
    bg=Q['S'].world.node_tree.nodes['Background']; bg.inputs[0].default_value=col(lerp(np.array([.10,.14,.26]),np.array([.30,.14,.05]),heat)); bg.inputs[1].default_value=lerp(.22,.18,heat)+day*1.2
    c=Q['cam']; c.location=cam; d=Vector(look)-Vector(cam); q=d.to_track_quat('-Z','Y'); c.rotation_euler=q.to_euler(); c.rotation_euler.rotate_axis('Z',roll); c.data.dof.focus_distance=focus if focus else d.length; c.data.dof.aperture_fstop=fstop
def shot(Q,path): Q['S'].render.filepath=path; bpy.ops.render.render(write_still=True)
def L3(a,b,k): return tuple(lerp(np.array(a,float),np.array(b,float),k))
def path(pts,t): # smooth way through (time, place, look)
    import bisect; T=[p[0] for p in pts]; i=max(0,min(len(T)-2,bisect.bisect_right(T,t)-1)); u=min(1,max(0,(t-T[i])/(T[i+1]-T[i]))); o=[]
    for c in (1,2):
        P=[np.array(pts[max(0,min(len(pts)-1,i+k))][c],float) for k in(-1,0,1,2)]; TT=[T[max(0,min(len(T)-1,i+k))] for k in(-1,0,1,2)]; m1=(P[2]-P[0])/max(.01,TT[2]-TT[0])*(T[i+1]-T[i]); m2=(P[3]-P[1])/max(.01,TT[3]-TT[1])*(T[i+1]-T[i]); o.append(tuple((2*u**3-3*u*u+1)*P[1]+(u**3-2*u*u+u)*m1+(-2*u**3+3*u*u)*P[2]+(u**3-u*u)*m2))
    return o
WAY=[(0,(.62,-3.05,.52),(.15,-.9,-.10)),(1.6,(.42,-2.75,.78),(.12,-.7,-.15)),(3.2,(.25,-2.1,1.55),(.1,-.25,-.25)),(4.8,(.08,-1.05,2.75),(.08,-.02,-.3)),(5.9,(.06,-.35,3.15),(.1,.05,-.4)),(6.45,(.09,-.10,2.1),(.1,.05,-.45)),(7.0,(.10,.04,-.28),(.1,.05,-1.2))]
def at(t):
    g=sm(.9,5.3,t); beat=t/.5; puls=.045*math.exp(-3.2*(beat%1))*(1 if t<5.6 else 0)*(1-.5*g); g=min(1,g+puls*.6); heat=sm(3.4,5.5,t); tear=sm(4.9,6.1,t); cam,look=path(WAY,t); dark=1-sm(6.35,6.95,t)
    return dict(g=g,wall=lerp(.12,.055,g),tear=tear,breath=puls*.5,heat=heat,cam=cam,look=look,fstop=lerp(2.0,2.8,sm(1,5,t)),focus=None,key=dark,under=dark*(.55+.45*sm(.5,3,t)+.6*math.exp(-3*(beat%1))*(1-heat)),roll=lerp(.10,0,sm(0,4,t)))
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='sheet':
        Q=setup(int(a[2]),int(int(a[2])*16/9),int(a[3]))
        for i,t in enumerate(map(float,a[1].split(','))): t0=time.time(); put(Q,**at(t)); shot(Q,f'/home/claude/w/film/k{i}.jpg'); print(t,round(time.time()-t0,1),flush=True)
    else: # run fps from to dir
        Q=setup(576,1024,10); fps=int(a[1]); os.makedirs(a[4],exist_ok=True)
        for f in list(range(int(a[2]),int(a[3]),2))+list(range(int(a[2])+1,int(a[3]),2)):
            q=f'{a[4]}/{f:04d}.jpg'
            if os.path.exists(q): continue
            t0=time.time(); put(Q,**at(f/fps)); Q['S'].cycles.seed=f; shot(Q,q); print('f',f,round(time.time()-t0,1),flush=True)
