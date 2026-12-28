# Sneaker, materials and light in Blender. PARTS move with obj[part] (an empty), colours with paint(part, old, new, front)
import sys; sys.path.insert(0,'shoe')
import pickle; from bl import *
PARTS=['laces','eyestay','tongue','collar','insole','quarter','vamp','sideL','sideR','toe','heel','midsole','outsole']
def img(n):
    i=bpy.data.images.load(f'{ROOT}/tex/{n}'); i.colorspace_settings.name='Non-Color'; return i
import os; ROOT=os.getcwd(); IM={}; MATS={}; COLN={}
def nodes(m): m.use_nodes=True; return m.node_tree
def cover(name,tile,strength,dist,rough,spec=.45,uv=None,sheen=0,cavity=.12,coat=0,colour='ffffff',box=True,rv=.06):
    m=bpy.data.materials.new(name); t=nodes(m); N=lambda k:t.nodes.new('ShaderNode'+k); L=t.links.new; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.5; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.3
    A=N('RGB'); B=N('RGB'); mx=N('Mix'); mx.data_type='RGBA'; L(A.outputs[0],mx.inputs[6]); L(B.outputs[0],mx.inputs[7]); A.outputs[0].default_value=B.outputs[0].default_value=(*lin(colour),1)
    # the new colour spreads as a front from a point: distance in the coordinates of the part
    tc=N('TexCoord'); c=N('Combine XYZ'.replace(' ','')); ds=N('VectorMath'); ds.operation='DISTANCE'; L(tc.outputs['Object'],ds.inputs[0]); L(c.outputs[0],ds.inputs[1]); nz=N('TexNoise'); nz.inputs['Scale'].default_value=6; nz.inputs['Detail'].default_value=2; L(tc.outputs['Object'],nz.inputs['Vector']); ad=N('Math'); ad.operation='MULTIPLY_ADD'; L(nz.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.22; L(ds.outputs['Value'],ad.inputs[2]); mr=N('MapRange'); L(ad.outputs[0],mr.inputs['Value']); mr.inputs['From Min'].default_value=-1.; mr.inputs['From Max'].default_value=-.98; mr.inputs['To Min'].default_value=1; mr.inputs['To Max'].default_value=0; L(mr.outputs[0],mx.inputs[0])
    col=mx.outputs[2]; COLN[name]=(A,B,c,mr)
    if tile:
        im=N('TexImage'); im.image=IM.setdefault(tile[0],img(tile[0])); mp=N('Mapping'); mp.inputs['Scale'].default_value=(1/tile[1],)*3 if box else (*tile[1],1); L(tc.outputs['Object' if box else 'UV'],mp.inputs['Vector']); L(mp.outputs[0],im.inputs[0])
        if box: im.projection='BOX'; im.projection_blend=.25
        bp=N('Bump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist; L(im.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
        mu=N('Mix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; g=N('MapRange'); L(im.outputs[0],g.inputs['Value']); g.inputs['To Min'].default_value=1-cavity; g.inputs['To Max'].default_value=1; L(col,mu.inputs[6]); L(g.outputs[0],mu.inputs[7]); col=mu.outputs[2]
        r=N('MapRange'); L(im.outputs[0],r.inputs['Value']); r.inputs['To Min'].default_value=rough+rv; r.inputs['To Max'].default_value=rough-rv; L(r.outputs[0],b.inputs['Roughness'])
    L(col,b.inputs['Base Color']); return m
def paint(name,old,new=None,centre=(0,0,0),front=-1.): # front in units (1 = 100 mm)
    A,B,c,mr=COLN[name]; A.outputs[0].default_value=(*old,1); B.outputs[0].default_value=(*(new or old),1)
    for i,v in enumerate(centre): c.inputs[i].default_value=v
    mr.inputs['From Min'].default_value=front; mr.inputs['From Max'].default_value=front+.012
def picture(name,path,rough=.6):
    m=bpy.data.materials.new(name); t=nodes(m); b=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(path); t.links.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; return m
def build(fn=__import__('os').environ.get('SHOE','shoe/parts.pkl'),col=None,parent=None):
    P=pickle.load(open(fn,'rb')); O={}
    root=bpy.data.objects.new('shoe',None); bpy.context.scene.collection.objects.link(root)
    fixed={'back':cover('back',('grain.png',.2),.3,.004,.85,.2,colour='d6cfc3',cavity=.18),'dark':simple('dark','0b0c10',.8,0,.1),'foam':cover('foam',('grain.png',.12),.5,.006,.9,.2,colour='eceae2',cavity=.1)}
    for part in PARTS:
        e=bpy.data.objects.new('e_'+part,None); bpy.context.scene.collection.objects.link(e); e.parent=root; e.location=(1.45,0,.6); O[part]=e
        for i,o in enumerate(P[part]):
            k=o['mat']; nm=part+'_'+k
            if k in fixed: m=fixed[k]
            elif nm in MATS: m=MATS[nm]
            else:
                m={'main':lambda:cover(nm,('leather.png',.20),.42,.010,.43,.42,cavity=.10),'mesh':lambda:cover(nm,('mesh.png',.115),.9,.014,.82,.25,sheen=.25,cavity=.45),'lining':lambda:cover(nm,('mesh.png',.085),.7,.010,.85,.2,sheen=.3,cavity=.35),
                   'lace':lambda:cover(nm,('braid.png',(1,1)),.9,.016,.86,.2,sheen=.25,cavity=.32,box=False),'rubber':lambda:cover(nm,('grain.png',.16),.22,.004,.5,.38,cavity=.04),'sole':lambda:cover(nm,('grain.png',.16),.18,.004,.42,.45,cavity=.04),
                   'stitch':lambda:cover(nm,None,0,0,.6,.3,sheen=.2),'label':lambda:picture(nm,ROOT+'/tex/label.png',.7),'insole':lambda:picture(nm,ROOT+'/tex/insole.png',.85)}[k](); MATS[nm]=m
            ob=add(f'{part}{i}',o['V']-np.array([145,0,60],np.float32),o['T'],m); ob.parent=e; ob['kind']=k
            if o['uv'] is not None: uv=ob.data.uv_layers.new(name='UVMap'); idx=np.empty(len(ob.data.loops),np.int32); ob.data.loops.foreach_get('vertex_index',idx); uv.data.foreach_set('uv',o['uv'][idx].ravel())
    return root,O,P
MAIN={'laces':'laces_lace','eyestay':'eyestay_main','tongue':'tongue_mesh','collar':'collar_lining','quarter':'quarter_main','vamp':'vamp_main','sideL':'sideL_main','sideR':'sideR_main','toe':'toe_main','heel':'heel_main','midsole':'midsole_rubber','outsole':'outsole_sole'}
STI={'eyestay':'eyestay_stitch','sideL':'sideL_stitch','sideR':'sideR_stitch','toe':'toe_stitch','heel':'heel_stitch','midsole':'midsole_stitch'}
def dress(cols,thread='ffffff'):
    for p,n in MAIN.items(): paint(n,lin(cols.get(p,cols.get(p[:4],'ffffff'))))
    for p,n in STI.items(): paint(n,lin(thread if isinstance(thread,str) else thread.get(p,'ffffff')))
def neutral(exp=0.): v=bpy.context.scene.view_settings; v.view_transform='Khronos PBR Neutral'; v.look='None'; v.exposure=exp
