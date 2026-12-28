import sys; sys.path.insert(0,'shoe')
from kit import *; from open import *; import json,re,os
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image,ImageDraw,ImageFont
s=reset(); root,O,P=build(); root.rotation_euler=(0,0,math.pi-.46)
def light(k=1.):
    world('f2f4ff',.55); area((-4.2,-6,7.5),3.,3.,(1,.985,.96),560*k,look=(0,0,.5)); area((6,-3,4),1.2,5,(1,1,1),190*k,look=(0,0,.5)); area((0,4,6),6,1.6,(1,1,1),210*k,look=(0,0,.5)); area((-6.5,1,2),1.2,5,(1,1,1),120*k,look=(0,0,.5))
light(); el=.20; D=20.; aim=.55
def camera(w_units,cz,asp): 
    c=cam((0,-D*math.cos(el),cz+D*math.sin(el)),(0,0,cz),2*math.degrees(math.atan(w_units/2/D))); return c
fl=add('floor',[(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)],[(0,1,2,3)],simple('fl','ffffff',.8,0,.1)); fl.is_shadow_catcher=True
src=open('site/shop.js').read(); blk=src[src.index('const PAIRS'):src.index('const BASE')]
PAIRS=[(m[1],dict(re.findall(r"(\w+):'(\w+)'",m[2]))) for m in re.finditer(r"id:'(\w+)', world:\[[^\]]+\], d:\{([^}]*)\}",blk)]
def wear(d):
    g=lambda k:COL[d.get(k,'chalk')]; c={p:g({'collar':'lining','sideL':'saddle','sideR':'saddle'}.get(p,p)) for p in MAIN}; dress(c,'ffffff'); wh=lambda h:'171a33' if False else 'ffffff'
    for p,n in STI.items(): paint(n,lin('ffffff' if p!='midsole' else (g('outsole') if g('midsole')=='f4f4f1' else 'f4f4f1')))
    lc,ic=g('tongue'),g('insole'); lu=lambda h:sum(int(h[i:i+2],16)*w for i,w in ((0,.299),(2,.587),(4,.114)))/255
    F=ImageFont.truetype(ROOT+'/fonts/bs900.ttf',178); im=Image.new('RGB',(640,450),'#'+lc); d_=ImageDraw.Draw(im); i_='#0c1030' if lu(lc)>.59 else '#ffffff'; d_.rectangle((17,17,622,432),outline=i_,width=5); q=34; d_.polygon([(262+a*q,46+b*q) for a,b in ((0,3),(0,2),(1,2),(1,1),(2,1),(2,0),(3.4,0),(3.4,3))],fill=i_); d_.text((320,292),'Khatwa',font=F,fill=i_,anchor='mm'); im.save('/tmp/_l.png')
    F=ImageFont.truetype(ROOT+'/fonts/bs900.ttf',187); im=Image.new('RGB',(1450,550),'#'+ic); d_=ImageDraw.Draw(im); d_.text((793,275),'Khatwa',font=F,fill='#1430ff' if lu(ic)>.59 else '#ffffff',anchor='lm'); im.rotate(180).save('/tmp/_i.png')
    for n,f in (('tongue_label','/tmp/_l.png'),('insole_insole','/tmp/_i.png')):
        nd=[x for x in MATS[n].node_tree.nodes if x.type=='TEX_IMAGE'][0]; nd.image=bpy.data.images.load(f,check_existing=False)
def out(W,H,spp,path,q=86):
    cyc(W,H,spp); r=bpy.context.scene.render; r.film_transparent=True; r.image_settings.color_mode='RGBA'; bpy.context.scene.cycles.use_light_tree=False; shot('/tmp/_o.png'); Image.open('/tmp/_o.png').save(path,quality=q,method=6,alpha_quality=90); print('OUT',path,os.path.getsize(path),flush=True)
what=sys.argv[1]
if what in('pairs','one'):
    for i,(k,d) in enumerate(PAIRS):
        if what=='one' and i: break
        wear(d); fl.hide_render=False; place(O,0,0); camera(3.55,.62,1000/760); out(1000,760,20,f'site/pair-{k}.webp'); fl.hide_render=True; place(O,1.,.12); camera(4.25,.78,1000/1200); out(1000,1200,20,f'site/pair-{k}-open.webp')
if what=='parts':
    wear(dict(saddle='electric',heel='electric',lining='electric',outsole='electric',laces='chalk',toe='chalk',tongue='electric',insole='chalk')); fl.hide_render=True; place(O,1.08,.30); c=camera(4.75,.80,1500/1700); cyc(1500,1700,8); bpy.context.view_layer.update(); pins={}
    from open import FROM
    for p,e in O.items():
        k=FROM.get(p,p)
        if k in pins: continue
        V=np.concatenate([o['V'] for o in P[p] if o['mat'] in('main','lining','mesh','lace','rubber','sole','insole')]); off={'laces':(170,0,100),'eyestay':(200,16,81),'tongue':(95,0,128),'collar':(60,40,78),'quarter':(70,38,52),'vamp':(222,20,60),'sideL':(150,44,46),'toe':(262,24,48),'heel':(26,30,50),'insole':(230,30,24),'midsole':(60,42,18),'outsole':(230,48,3)}[p]; v=e.matrix_world@(Vector(off)-Vector((145,0,60)))*1 if False else e.matrix_world@((Vector(off)-Vector((145,0,60)))*.01); q=world_to_camera_view(bpy.context.scene,c,v); pins[k]=(round(q.x,4),round(1-q.y,4))
    json.dump(pins,open('site/pins.json','w')); out(1500,1700,20,'site/parts.webp',84)
if what=='sole':
    wear(dict(outsole='chalk')); fl.hide_render=True
    for p,e in O.items(): e.hide_render=True; [setattr(c,'hide_render',p!='outsole') for c in e.children]
    root.rotation_euler=(0,0,0); place(O,0,0); c=cam((0,0,-20),(0,0,0),2*math.degrees(math.atan(3.06/2/20))); c.rotation_euler=(math.pi,0,0); 
    for l in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(l)
    area((-4,-3,-5),2,2,(1,1,1),420,look=(0,0,0)); area((5,4,-3),1,5,(1,1,1),150,look=(0,0,0)); world('ffffff',.42); c.location=(0,.02,-20); out(1500,560,24,'site/sole.webp',86)
if what=='flat':
    wear({}); fl.hide_render=False; place(O,0,0); camera(3.5,.66,1000/640); out(1000,640,24,'site/flat.webp',86); fl.hide_render=True
    on=bpy.data.materials.new('on'); on.use_nodes=True; t=on.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); off=bpy.data.materials.new('off'); off.use_nodes=True; t=off.node_tree; t.nodes.clear(); h=t.nodes.new('ShaderNodeHoldout'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(h.outputs[0],o.inputs[0])
    obs=[c for e_ in O.values() for c in e_.children]
    for p,e_ in O.items():
        k=FROM.get(p,p)
        if p=='sideR': continue
        for c in obs: c.data.materials[0]=on if (FROM.get(c.parent.name[2:],c.parent.name[2:])==k and not any(z in c['kind'] for z in ('stitch','dark','back','foam'))) else off
        cyc(1000,640,6); r=bpy.context.scene.render; r.film_transparent=True; bpy.context.scene.cycles.use_denoising=False; r.image_settings.color_mode='RGBA'; shot('/tmp/_o.png'); a=Image.open('/tmp/_o.png').split()[3]; im=Image.new('RGBA',a.size,(0,0,0,0)); im.putalpha(a); im.save(f'site/m-{k}.webp',quality=70,method=6); print('OUT',k,os.path.getsize(f'site/m-{k}.webp'),flush=True)
