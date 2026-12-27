import sys,os,time; exec(open('house.py').read())
os.makedirs('out',exist_ok=True); S=int(sys.argv[1]) if len(sys.argv)>1 else 64; NAMES=dict(base=1024,ground=1536,first=1536,roof=768)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=4
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(1,1,1,1)
J={}
for L in LAYERS:
    bpy.ops.object.select_all(action='DESELECT')
    for o in L.objs: o.select_set(True)
    bpy.context.view_layer.objects.active=L.objs[0]; bpy.ops.object.convert(target='MESH')
    objs=[o for o in bpy.context.selected_objects]
    for o in objs:
        me=o.data; at=me.attributes.new('ins','FLOAT','FACE'); v=np.zeros(len(me.polygons),np.float32)
        for i,p in enumerate(me.polygons):
            if o.get('inside'): v[i]=1
            elif L.name in('ground','first'):
                c=p.center; n=p.normal; m=.075
                inb=m<c.x<W-m and m<c.y<D-m and not (L.name=='first' and c.x<5.66 and c.y<1.56)
                q=c+n*.3
                if inb and 0<q.x<W and 0<q.y<D and n.z<.5 and c.z>(.0 if L.name=='ground' else H+SL): v[i]=1
        at.data.foreach_set('value',v)
        uv=me.uv_layers.new(name='uv0') if 'uv0' not in me.uv_layers else me.uv_layers['uv0']
        co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); U=np.empty((len(me.loops),2))
        for p in me.polygons:
            n=p.normal; ax=max(range(3),key=lambda k:abs(n[k])); a,b={0:(1,2),1:(0,2),2:(0,1)}[ax]
            for li in p.loop_indices: vi=me.loops[li].vertex_index; U[li]=(co[vi][a],co[vi][b])
        uv.data.foreach_set('uv',U.ravel())
        for l in list(me.uv_layers):
            if l.name!='uv0': me.uv_layers.remove(l)
    bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name='J_'+L.name; J[L.name]=o
    me=o.data; me.uv_layers.new(name='lm'); me.uv_layers.active=me.uv_layers['lm']
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=1.6/NAMES[L.name],area_weight=0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    print(L.name,len(me.polygons),[m.name for m in me.materials])
lampo=[]
for L in LAYERS:
    for (x,y,z) in L.lamps: l=bpy.data.lights.new('l','POINT'); l.energy=55; l.shadow_soft_size=.12; lo=bpy.data.objects.new('l',l); lo.location=(x,y,z); lo['L']=L.name; bpy.context.collection.objects.link(lo); lampo.append(lo)
sc.cycles.use_adaptive_sampling=False
def bake(name,kind,vis):
    n=NAMES[name]; o=J[name]; img=bpy.data.images.new(f'{name}_{kind}',n,n,float_buffer=True,is_data=True)
    for m in o.data.materials:
        nt=m.node_tree; nd=nt.nodes.get('BK') or nt.nodes.new('ShaderNodeTexImage'); nd.name='BK'; nd.image=img; nt.nodes.active=nd
    for k,q in J.items(): q.hide_render=k not in vis
    for l in lampo: l.hide_render=not(kind=='lamp' and l['L'] in vis)
    bg.inputs[1].default_value=1 if kind=='sky' else 0
    bpy.ops.object.select_all(action='DESELECT'); o.hide_render=False; o.select_set(True); bpy.context.view_layer.objects.active=o
    sc.cycles.samples=S if kind=='sky' else S//2; sc.render.bake.margin=6; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False
    t=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); a=np.empty(n*n*4,np.float32); img.pixels.foreach_get(a); np.save(f'out/{name}_{kind}.npy',a.reshape(n,n,4)[...,:3].mean(2)[::-1].astype(np.float32)); print('baked',name,kind,round(time.time()-t),'s',flush=True)
# geometry
meta={}
for k,o in J.items():
    me=o.data; me.calc_loop_triangles(); nt=len(me.loop_triangles); lp=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('loops',lp); pi=np.empty(nt,np.int32); me.loop_triangles.foreach_get('polygon_index',pi)
    vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); nr=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',nr); nr=nr.reshape(-1,3)
    g=lambda n:(lambda a:(me.uv_layers[n].data.foreach_get('uv',a),a.reshape(-1,2))[1])(np.empty(len(me.loops)*2,np.float32)); u0,u1=g('uv0'),g('lm'); ins=np.empty(len(me.polygons),np.float32); me.attributes['ins'].data.foreach_get('value',ins); mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi)
    mats=[m.name for m in me.materials]; tm=np.array([ORDER.index(m) for m in mats])[mi[pi]]
    np.savez(f'out/{k}_geo.npz',P=co[vi[lp]],N=nr[lp],U0=u0[lp],U1=u1[lp],I=np.repeat(ins[pi],3),M=np.repeat(tm,3))
json.dump(dict(glass={L.name:L.glass for L in LAYERS},order=ORDER,spec=SPEC,lamps={L.name:L.lamps for L in LAYERS}),open('out/meta.json','w'))
for name,vis in (('ground',('base','ground')),('first',('first',)),('roof',('roof',)),('base',('base','ground','first','roof'))):
    bake(name,'sky',vis); 
    if name!='roof' : bake(name,'lamp',vis if name!='base' else ('base','ground','first','roof'))
