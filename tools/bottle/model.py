import bpy,math,random
from mathutils import Vector
W='/home/claude/work/'
JU={'orange':(1,.32,.005),'moro':(.42,.008,.018),'lime':(.50,.66,.045)}
PE={'orange':((.95,.27,.01),(1,.36,.02)),'moro':((.88,.17,.02),(.70,.035,.02)),'lime':((.09,.32,.015),(.20,.50,.035))}
LID={'orange':(.105,.004,.025),'moro':(.10,.004,.006),'lime':(.70,.42,1)}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=14; c.transmission_bounces=12; c.transparent_max_bounces=24; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.render.threads_mode='AUTO'; return s
def mat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links
def P(nodes): return next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
def out(nodes): return next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
def st(b,k,v):
    if k in b.inputs: b.inputs[k].default_value=v
def shadowmix(m,nodes,links,shader,col,amt):
    lp=nodes.new('ShaderNodeLightPath'); tr=nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*col,1); mx=nodes.new('ShaderNodeMixShader'); mu=nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=amt
    links.new(lp.outputs['Is Shadow Ray'],mu.inputs[0]); links.new(mu.outputs[0],mx.inputs[0]); links.new(shader.outputs[0],mx.inputs[1]); links.new(tr.outputs[0],mx.inputs[2]); links.new(mx.outputs[0],out(nodes).inputs[0])
def glass():
    m=bpy.data.materials.get('glass')
    if m: return m
    m,n,l=mat('glass'); b=P(n); st(b,'Base Color',(1,1,1,1)); st(b,'Transmission Weight',1); st(b,'Roughness',.0); st(b,'IOR',1.45); shadowmix(m,n,l,b,(.97,.97,.97),1); return m
def juice(k,amt=.86):
    m,n,l=mat('juice-'+k); b=P(n); c=JU[k]; st(b,'Base Color',(*c,1)); st(b,'Roughness',.28); st(b,'Subsurface Weight',.35); st(b,'Subsurface Radius',(1.0,.5,.2)); st(b,'Subsurface Scale',.6); st(b,'Emission Color',(*c,1)); st(b,'Emission Strength',.18)
    g=[min(1,x**.55*1.04+.02) for x in c]; shadowmix(m,n,l,b,g,amt); return m
def lathe(name,prof,seg=128,close=True):
    v=[];f=[]
    for r,z in prof:
        for j in range(seg): a=2*math.pi*j/seg; v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(len(prof)-1):
        for j in range(seg): a=i*seg+j; b=i*seg+(j+1)%seg; f.append((a,b,b+seg,a+seg))
    if close: f.append(tuple(reversed(range(seg)))); f.append(tuple((len(prof)-1)*seg+j for j in range(seg)))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); me.polygons.foreach_set('use_smooth',[len(p.vertices)==4 for p in me.polygons]); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def sm(a,b,n): return [a+(b-a)*(0.5-0.5*math.cos(math.pi*i/n)) for i in range(n+1)]
def profile(off=0,top=17.4,bot=0):
    R=3.12-off; r=1.62-off; p=[]
    for i in range(7): a=math.pi/2*i/6; p.append((R-.55+.55*math.sin(a),bot+.55-.55*math.cos(a)))
    p+=[(R,z) for z in (3,6,9,11.2)]
    for i in range(1,17): t=i/16; e=t*t*(3-2*t); p.append((R+(r-R)*e,11.2+3.7*t))
    p+=[(r,z) for z in (15.6,16.4,17.4)]; return [(x,z) for x,z in p if z<=top]
def bottle(k,rot=0,drops=260,seed=1):
    e=bpy.data.objects.new('bottle-'+k,None); bpy.context.collection.objects.link(e); obs=[]
    o1=lathe('g-'+k,profile()+[(1.62-.24,17.4)]+[(x,z) for x,z in reversed(profile(.24,17.3,.42))]); o1.data.materials.append(glass()); obs.append(o1)
    j=profile(.235,14.9,.425); z=14.55; j=[q for q in j if q[1]<z]; rr=j[-1][0]-.03; j+=[(rr,z),(rr-.06,z+.012)]; o2=lathe('j-'+k,j); o2.data.materials.append(juice(k)); obs.append(o2)
    # label
    r=3.12+.025; A=math.radians(250); H=2*math.pi*r*250/360*2000/2700; n=120; v=[];f=[];uv=[]
    for i in range(n+1):
        a=-math.pi/2-A/2+A*i/n
        for h in (0,1): v.append((r*math.cos(a),r*math.sin(a),.95+h*H))
    for i in range(n): f.append((2*i,2*i+2,2*i+3,2*i+1)); uv+=[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)]
    me=bpy.data.meshes.new('l-'+k); me.from_pydata(v,[],f); ul=me.uv_layers.new(name='uv'); [setattr(ul.data[i],'uv',u) for i,u in enumerate(uv)]; me.polygons.foreach_set('use_smooth',[True]*len(f)); o3=bpy.data.objects.new('l-'+k,me); bpy.context.collection.objects.link(o3)
    m,no,li=mat('label-'+k); t=no.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{W}blend/label-{k}.png'); b=P(no); li.new(t.outputs[0],b.inputs['Base Color']); st(b,'Roughness',.5); st(b,'Coat Weight',.25); st(b,'Coat Roughness',.25); me.materials.append(m); obs.append(o3)
    # lid
    lp=[(1.60,15.75),(1.86,15.78),(1.90,15.9)]+[(1.90,16.0+i*.2) for i in range(7)]+[(1.88,17.42),(1.80,17.56),(1.62,17.62),(0.02,17.60)]; o4=lathe('lid-'+k,lp,160); m,no,li=mat('lid-'+k); b=P(no); st(b,'Base Color',(*LID[k],1)); st(b,'Metallic',.0); st(b,'Roughness',.28); st(b,'Coat Weight',.5); o4.data.materials.append(m); obs.append(o4)
    for i in range(48): # grip of the lid
        a=2*math.pi*i/48
    # cold drops on the glass, above and below the label
    rnd=random.Random(seed); bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=9,radius=1); base=bpy.context.object; base.data.polygons.foreach_set('use_smooth',[True]*len(base.data.polygons)); base.data.materials.append(glass()); base.name='dr0-'+k; pr=profile(0)
    for i in range(drops):
        zz=rnd.choice([rnd.uniform(11.35,15.4),rnd.uniform(11.35,15.4),rnd.uniform(.35,.85)]); a=rnd.uniform(0,2*math.pi); rad=1
        for (x0,z0),(x1,z1) in zip(pr,pr[1:]):
            if z0<=zz<=z1 and z1>z0: t=(zz-z0)/(z1-z0); rad=x0+(x1-x0)*t; sl=(x1-x0)/(z1-z0); break
        s=.035+.10*rnd.random()**3; d=base if i==0 else bpy.data.objects.new(f'dr-{k}-{i}',base.data)
        if i: bpy.context.collection.objects.link(d)
        nrm=Vector((math.cos(a),math.sin(a),-sl)).normalized(); d.location=Vector((rad*math.cos(a),rad*math.sin(a),zz)); d.rotation_mode='QUATERNION'; d.rotation_quaternion=nrm.to_track_quat('Z','Y'); d.scale=(s,s*rnd.uniform(1,1.35),s*.55); obs.append(d)
    for o in obs: o.parent=e
    e.rotation_euler=(0,0,rot); return e
def half(k,R=3.6,long=.98,tip=0,whole=False):
    e=bpy.data.objects.new('half-'+k,None); bpy.context.collection.objects.link(e); seg=128; rg=48
    v=[];f=[]
    for i in range(rg+1):
        a=math.pi/2*i/rg
        for j in range(seg): b=2*math.pi*j/seg; r=math.cos(a); v.append((R*r*math.cos(b),R*r*math.sin(b),-R*math.sin(a)*long-tip*R*math.exp(-r*r*24)))
    for i in range(rg):
        for j in range(seg): a=i*seg+j; b=i*seg+(j+1)%seg; f.append((a,a+seg,b+seg,b))
    me=bpy.data.meshes.new('peel'); me.from_pydata(v,[],f); me.update(); me.polygons.foreach_set('use_smooth',[True]*len(f)); o=bpy.data.objects.new('peel',me); bpy.context.collection.objects.link(o); o.parent=e
    m,n,l=mat('peel-'+k); b=P(n); tc=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.35; cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(*PE[k][0],1); cr.color_ramp.elements[1].color=(*PE[k][1],1); cr.color_ramp.elements[0].position=.38; cr.color_ramp.elements[1].position=.62
    vo=n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=5.2; mr=n.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=.42; bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.32; bu.inputs['Distance'].default_value=.05
    l.new(tc.outputs['Object'],no.inputs['Vector']); l.new(tc.outputs['Object'],vo.inputs['Vector']); l.new(no.outputs[0],cr.inputs[0]); l.new(cr.outputs[0],b.inputs['Base Color']); l.new(vo.outputs['Distance'],mr.inputs['Value']); l.new(mr.outputs[0],bu.inputs['Height']); l.new(bu.outputs[0],b.inputs['Normal']); st(b,'Roughness',.36); st(b,'Coat Weight',.3); st(b,'Subsurface Weight',.15); st(b,'Subsurface Scale',.2); me.materials.append(m)
    if not whole:
        v=[(0,0,.10)];f=[];uv=[(.5,.5)]
        for i in range(1,33):
            r=i/32
            for j in range(seg): c=2*math.pi*j/seg; v.append((R*r*math.cos(c),R*r*math.sin(c),.10*(1-r*r))); uv.append((.5+.485*r*math.cos(c),.5+.485*r*math.sin(c)))
        for j in range(seg): f.append((0,1+j,1+(j+1)%seg))
        for i in range(31):
            for j in range(seg): a=1+i*seg+j; c=1+i*seg+(j+1)%seg; f.append((a,a+seg,c+seg,c))
        me=bpy.data.meshes.new('face'); me.from_pydata(v,[],f); me.update(); ul=me.uv_layers.new(name='uv')
        for lp in me.loops: ul.data[lp.index].uv=uv[lp.vertex_index]
        me.polygons.foreach_set('use_smooth',[True]*len(f)); o=bpy.data.objects.new('face',me); bpy.context.collection.objects.link(o); o.parent=e
        m,n,l=mat('face-'+k); b=P(n); t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{W}src/face-{k}.png'); h=n.new('ShaderNodeTexImage'); h.image=bpy.data.images.load(f'{W}src/bump-{k}.png'); h.image.colorspace_settings.name='Non-Color'; bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.45; bu.inputs['Distance'].default_value=.06
        hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value={'orange':.88,'moro':.95,'lime':.66}[k]; hs.inputs['Saturation'].default_value=1.08; l.new(t.outputs[0],hs.inputs['Color']); l.new(hs.outputs[0],b.inputs['Base Color']); l.new(h.outputs[0],bu.inputs['Height']); l.new(bu.outputs[0],b.inputs['Normal']); st(b,'Roughness',.34); st(b,'Coat Weight',.22); st(b,'Coat Roughness',.16); st(b,'Subsurface Weight',.25); st(b,'Subsurface Scale',.3); l.new(t.outputs[0],b.inputs['Emission Color']); st(b,'Emission Strength',.04); me.materials.append(m)
    return e
def area(loc,to,sx,sy,p,col=(1,1,1)):
    d=bpy.data.lights.new('a','AREA'); d.shape='RECTANGLE'; d.size=sx; d.size_y=sy; d.energy=p; d.color=col; o=bpy.data.objects.new('a',d); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def sun(frm,e,ang=1.2,col=(1,.95,.86)):
    d=bpy.data.lights.new('s','SUN'); d.energy=e; d.angle=math.radians(ang); d.color=col; o=bpy.data.objects.new('s',d); bpy.context.collection.objects.link(o); o.rotation_euler=(-Vector(frm)).to_track_quat('-Z','Y').to_euler(); return o
def world(col,s=1):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=s
def cam(loc,to,lens=70,rx=1080,ry=1350,shift=(0,0)):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.shift_x,c.shift_y=shift; s=bpy.context.scene; s.camera=o; s.render.resolution_x=rx; s.render.resolution_y=ry; return o
def render(path,spp,pct=100):
    s=bpy.context.scene; s.cycles.samples=spp; s.render.resolution_percentage=pct; s.render.image_settings.file_format='PNG'; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def plane(size,z=0,col=(1,1,1),rough=.6):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z)); o=bpy.context.object; m,n,l=mat('ground'); b=P(n); st(b,'Base Color',(*col,1)); st(b,'Roughness',rough); o.data.materials.append(m); return o
