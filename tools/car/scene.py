# The whole car in Blender. MODE: beauty (white light, blue paint, to look at), clay (everything white: the light on dust and paint),
# spec (real materials, paint black: chrome, glass, reflections), lamp (its own lamps). In clay and spec the three lamps are pure red, green and blue: one picture holds three lights.
import bpy, sys, numpy as np, math, os
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__)); import body as B
from PIL import Image, ImageDraw, ImageFont
MODE = 'beauty'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
MATS = {}
def rgb(h): h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; return [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c]
ID = dict(paint=1, glass=2, wheel=3, lamp=4, chrome=5, other=6, ground=7, roof=8, rubber=9, plate=10)
def mat(name, col=(.5, .5, .5), rough=.5, metal=0, coat=0, coatr=.02, id='other', tint=(1, 1, 1), spec=.5, bump=None, trans=None, emit=None, img=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; N = n.nodes; N.clear(); L = n.links.new; out = N.new('ShaderNodeOutputMaterial'); MATS[name] = m
    aov = N.new('ShaderNodeOutputAOV'); aov.aov_name = 'tint'; aov.inputs[0].default_value = (*tint, 1); aid = N.new('ShaderNodeOutputAOV'); aid.aov_name = 'pid'; aid.inputs[1].default_value = ID[id]
    if MODE == 'clay' and emit is None:
        d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.8, .8, .8, 1); L(d.outputs[0], out.inputs[0]); return m
    p = N.new('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = coatr; p.inputs['Specular IOR Level'].default_value = spec
    if img is not None:
        t = N.new('ShaderNodeTexImage'); im = bpy.data.images.get(img) or bpy.data.images.load(img); im.colorspace_settings.name = 'sRGB'; t.image = im; L(t.outputs[0], p.inputs['Base Color'])
    if bump: bump(N, L, p)
    s = p.outputs[0]
    if trans is not None:
        tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*trans, 1); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .0; gl.inputs[0].default_value = (1, 1, 1, 1); fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.55; mx = N.new('ShaderNodeMixShader'); L(fr.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); s = mx.outputs[0]
        if bump: bump(N, L, gl); bump(N, L, fr)
    if emit is not None: e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*emit[:3], 1); e.inputs[1].default_value = emit[3]; s = e.outputs[0]
    L(s, out.inputs[0]); return m
def mesh(name, v, f, m, smooth=True, normals=None, attrs=None, uv=None):
    me = bpy.data.meshes.new(name); v = np.asarray(v, np.float32); f = [np.asarray(q) for q in (f if isinstance(f, list) else [f])]
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); nl = sum(q.size for q in f); np_ = sum(len(q) for q in f); me.loops.add(nl); me.loops.foreach_set('vertex_index', np.concatenate([q.ravel() for q in f]).astype(np.int32)); me.polygons.add(np_)
    st = np.concatenate([[0], np.cumsum(np.concatenate([np.full(len(q), q.shape[1]) for q in f]))[:-1]]).astype(np.int32); me.polygons.foreach_set('loop_start', st); me.polygons.foreach_set('use_smooth', np.full(np_, smooth)); 
    if uv is not None: u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.asarray(uv, np.float32)[np.concatenate([q.ravel() for q in f])].ravel())
    me.update(calc_edges=True)
    for k, a in (attrs or {}).items(): t = me.attributes.new(k, 'FLOAT', 'POINT'); t.data.foreach_set('value', np.asarray(a, np.float32))
    if normals is not None: me.normals_split_custom_set_from_vertices(np.asarray(normals, np.float32))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o
def grid(P, cu=False, cv=False): # P[i,j,3] -> quads
    a, b = P.shape[:2]; I = np.arange(a*b).reshape(a, b); I = np.vstack([I, I[:1]]) if cu else I; I = np.hstack([I, I[:, :1]]) if cv else I
    return P.reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
def frame(ax):
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); u = np.cross([0, 0, 1], ax); u = u/np.linalg.norm(u) if np.linalg.norm(u) > .01 else np.array([1., 0, 0]); return ax, u, np.cross(ax, u)
def lathe(name, prof, c, ax, m, n=96, sx=1, sy=1, fn=None):
    ax, u, w = frame(ax); prof = np.array(prof, float); th = np.linspace(0, 2*np.pi, n, endpoint=False); r, a = prof[:, 0][:, None], prof[:, 1][:, None]
    if fn is not None: r, a = fn(np.broadcast_to(r, (len(prof), n)), np.broadcast_to(a, (len(prof), n)), th)
    P = np.array(c)+ax*np.broadcast_to(a, (len(prof), n))[..., None]+u*(r*np.cos(th)*sx)[..., None]+w*(r*np.sin(th)*sy)[..., None]; v, f = grid(P, cv=True); return mesh(name, v, f, m)
def rnd(P, n=12): # smooth a polyline profile by Catmull-Rom
    P = np.array(P, float); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); o = []
    for i in range(1, len(Q)-2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])
def sweep(name, path, prof, m, up=(0, 0, 1), closed=False, scale=None, cap=True):
    path = np.array(path, float); T = np.gradient(path, axis=0) if not closed else (np.roll(path, -1, 0)-np.roll(path, 1, 0)); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.broadcast_to(np.array(up, float), path.shape); A = np.cross(up, T); A /= np.linalg.norm(A, axis=1, keepdims=True); U = np.cross(T, A); prof = np.array(prof, float); s = np.ones(len(path)) if scale is None else np.array(scale)
    P = path[:, None]+A[:, None]*prof[None, :, :1]*s[:, None, None]+U[:, None]*prof[None, :, 1:]*s[:, None, None]; v, f = grid(P, cu=closed, cv=True); return mesh(name, v, f, m)
def circ(r, n=16, ry=None): t = np.linspace(0, 2*np.pi, n, endpoint=False); return np.stack([np.cos(t)*r, np.sin(t)*(ry or r)], 1)
def sup(a, b, n=40, p=4): t = np.linspace(0, 2*np.pi, n, endpoint=False); c, s = np.cos(t), np.sin(t); return np.stack([a*np.sign(c)*np.abs(c)**(2/p), b*np.sign(s)*np.abs(s)**(2/p)], 1)
def rbox(name, c, s, m, bevel=.02, rot=(0, 0, 0), seg=5, sub=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.name = name; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'NONE'
    if sub: q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = sub
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(m); return o
def ring(z, x0, th): # outline of the body at one height
    o = []
    for t in th:
        d = np.array([np.cos(t), np.sin(t), 0]); r = np.linspace(.2, 2.2, 1200); q = np.array([x0, 0, z])+r[:, None]*d; g = B.base(q); k = np.where((g[:-1] < 0) & (g[1:] >= 0))[0][-1]; o.append(q[k]+(q[k+1]-q[k])*(-g[k]/(g[k+1]-g[k])))
    return np.array(o)
ROOF = B.F2(np.vstack([B.spline([(.175, 1.284), (.10, 1.303), (-.30, 1.318), (-.70, 1.272), (-.80, 1.225)], 200, closed=False), [(-.86, 1.50), (.215, 1.50)]]), B.SB, .003)
def body_mat(paint, roofc):
    name = 'body'; m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; N = n.nodes; N.clear(); L = n.links.new; out = N.new('ShaderNodeOutputMaterial'); MATS[name] = m
    A = {}
    for k in ('win', 'st', 'drip', 'gr', 'roof', 'arch', 'inn'): a = N.new('ShaderNodeAttribute'); a.attribute_name = k; A[k] = a.outputs['Fac']
    def M(op, a, b=None, c=None):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: L(x, q.inputs[i])
        return q.outputs[0]
    lt = lambda a, b: M('LESS_THAN', a, b); gt = lambda a, b: M('GREATER_THAN', a, b); AND = lambda a, b: M('MULTIPLY', a, b); OR = lambda a, b: M('MAXIMUM', a, b)
    glass = lt(A['win'], .0012); seal = AND(gt(A['win'], .0012), lt(A['win'], .0178)); chrm = lt(M('ABSOLUTE', M('SUBTRACT', A['win'], .0100)), .0048); chrm = OR(chrm, OR(AND(lt(A['st'], .0078), gt(A['win'], .05)), AND(lt(A['drip'], .0072), gt(A['win'], .017)))); chrm = OR(chrm, AND(gt(A['gr'], .0005), lt(A['gr'], .0275)))
    dark = gt(A['inn'], .5); roof = lt(A['roof'], 0)
    def mixv(f, a, b): q = N.new('ShaderNodeMix'); q.data_type = 'FLOAT'; L(f, q.inputs[0]); [L(x, q.inputs[i]) if not isinstance(x, (int, float)) else setattr(q.inputs[i], 'default_value', x) for i, x in ((2, a), (3, b))]; return q.outputs[0]
    pid = mixv(roof, 1, 8); pid = mixv(seal, pid, 9); pid = mixv(chrm, pid, 5); pid = mixv(glass, pid, 2); pid = mixv(dark, pid, 6)
    aid = N.new('ShaderNodeOutputAOV'); aid.aov_name = 'pid'; L(pid, aid.inputs[1]); at = N.new('ShaderNodeOutputAOV'); at.aov_name = 'tint'; at.inputs[0].default_value = (1, 1, 1, 1)
    if MODE == 'clay': d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.8, .8, .8, 1); L(d.outputs[0], out.inputs[0]); return m
    def pr(col, rough, metal=0, coat=0, spec=.5):
        p = N.new('ShaderNodeBsdfPrincipled'); p.inputs['Coat Roughness'].default_value = .015
        for k, x in (('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat), ('Specular IOR Level', spec)):
            if isinstance(x, (int, float)): p.inputs[k].default_value = x
            else: L(x, p.inputs[k])
        if isinstance(col, tuple) or isinstance(col, list): p.inputs['Base Color'].default_value = (*col, 1)
        else: L(col, p.inputs['Base Color'])
        return p.outputs[0]
    def mx(f, a, b): q = N.new('ShaderNodeMixShader'); L(f, q.inputs[0]); L(a, q.inputs[1]); L(b, q.inputs[2]); return q.outputs[0]
    def mc(f, a, b):
        q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; L(f, q.inputs[0])
        for i, x in ((6, a), (7, b)):
            if isinstance(x, (tuple, list)): q.inputs[i].default_value = (*x, 1)
            else: L(x, q.inputs[i])
        return q.outputs[2]
    bl = (0, 0, 0); layers = [(roof, bl if MODE == 'spec' else tuple(roofc), .35, 0, 1, .3), (seal, (.012, .012, .013), .42, 0, 0, .4), (chrm, (.86, .87, .88), .035, 1, 0, .5), (dark, (.018, .018, .02), .8, 0, 0, .2), (bf_ := N.new('ShaderNodeNewGeometry').outputs['Backfacing'], (.05, .05, .055), .9, 0, 0, .1)]
    c, r, me_, co, sp = tuple(bl if MODE == 'spec' else paint), .35, 0, 1, .3
    for f, c2, r2, m2, o2, s2 in layers: c = mc(f, c, c2); r = mixv(f, r, r2); me_ = mixv(f, me_, m2); co = mixv(f, co, o2); sp = mixv(f, sp, s2)
    s = pr(c, r, me_, co, sp)
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.80, .86, .85, 1); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0; gl.inputs[0].default_value = (1, 1, 1, 1); fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.6; s = mx(AND(glass, M('SUBTRACT', 1, dark)), s, mx(fr.outputs[0], tr.outputs[0], gl.outputs[0])); L(s, out.inputs[0]); return m
FONT = None
def label(path, text, size=(1040, 300), fg=(20, 24, 30), bg=(236, 238, 240), font=None, fs=220):
    im = Image.new('RGB', size, bg); d = ImageDraw.Draw(im); d.rounded_rectangle([14, 14, size[0]-14, size[1]-14], 36, outline=fg, width=9); f = ImageFont.truetype(font, fs); d.text((size[0]/2, size[1]/2), text, font=f, fill=fg, anchor='mm'); im.save(path)
def flute(N, L, p):
    t = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Y'; w.inputs['Scale'].default_value = 26; L(t.outputs['Object'], w.inputs[0]); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .004; L(w.outputs[1], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
def car(npz, paint=rgb('#0a5fd0'), roofc=rgb('#eef0ee'), plate='LAMAA', lamps=False, fonts='fonts'):
    d = np.load(npz); v, t, n, fe = d['v'], d['t'], d['n'], d['fe']; y = np.abs(v[:, 1]); arch = fe[:, 3]
    cav = (v[:, 0] > 1.595) & (fe[:, 2] < .0) & (np.abs(B.base(v)) > .012); well = (arch < -.004) & (y > .41) | (arch < .0) & (y < .43) & (y > .40); low = v[:, 2] < .235
    lampin = (np.hypot(y-B.LY, v[:, 2]-B.LZ) < .0985) & (v[:, 0] > 1.4); inn = (cav | well | lampin | low).astype(np.float32)
    CH = mat('chrome', (.86, .87, .88), .035, 1, id='chrome'); RB = mat('rubber', (.014, .014, .015), .5, id='rubber'); BK = mat('black', (.012, .012, .014), .7, id='other', spec=.2)
    o = mesh('body', v, t, body_mat(paint, roofc), normals=n, attrs=dict(win=fe[:, 0], shut=fe[:, 1], gr=np.where(v[:, 0] > 1.4, fe[:, 2], 9), arch=arch, drip=fe[:, 4], st=fe[:, 5], roof=np.where(v[:, 2] > 1.19, ROOF(v[:, 0], v[:, 2]), 9), inn=inn))
    # floor under the car, dark
    rbox('floor', (0, 0, .24), (3.0, 1.0, .05), BK, .01)
    # lamps
    LENS = mat('lens', trans=(.97, .98, .98), id='lamp', bump=flute); BOWL = mat('bowl', (.9, .9, .9), .10, 1, id='lamp', bump=flute); BULB = mat('bulb', (.9, .9, .85), .3, id='lamp', emit=(1, 0, 0, 260.) if lamps else None)
    for s in (-1, 1):
        c = np.array([B.LX+.004, s*B.LY, B.LZ]); ax = np.array([1, .06*s, .015])
        lathe('ring', rnd([(.094, -.02), (.0955, .012), (.101, .027), (.112, .030), (.1215, .020), (.125, .0), (.124, -.03), (.120, -.055)]), c, ax, CH, 160)
        lathe('lens', rnd([(.0965, .010), (.090, .024), (.070, .036), (.045, .0435), (.02, .047), (.0005, .048)]), c, ax, LENS, 160)
        lathe('bowl', rnd([(.0955, .008), (.085, -.020), (.066, -.048), (.040, -.066), (.016, -.074), (.0005, -.075)]), c, ax, BOWL, 160); lathe('bulb', rnd([(.0005, -.018), (.010, -.022), (.0135, -.034), (.010, -.050), (.009, -.075)]), c, ax, BULB, 40); lathe('cup', rnd([(.0005, -.004), (.012, -.008), (.0165, -.020)]), c, ax, CH, 40)
        # small orange lamp under it
        p = B.project(np.array([[1.66, s*.555, .488]]), 12)[0]; q = B.grad(p[None])[0]; q /= np.linalg.norm(q); AMB = mat('amber', (.8, .8, .8), .12, coat=1, id='lamp', tint=rgb('#ff8a00'), bump=flute); lathe('ind', rnd([(.0405, -.012), (.042, .006), (.038, .011), (.0345, .009)]), p, q, CH, 72); lathe('inl', rnd([(.0352, .006), (.033, .019), (.024, .028), (.011, .0325), (.0005, .0335)]), p, q, AMB, 72)
        # back lamps: tall oval
        p = B.project(np.array([[-1.73, s*.560, .600]]), 12)[0]; q = B.grad(p[None])[0]; q /= np.linalg.norm(q); q = q*np.array([1, 1, .25]); RED = mat('red', (.8, .8, .8), .10, coat=1, id='lamp', tint=rgb('#e00a0a'), bump=flute, emit=(0, 0, 1, 6.) if lamps else None); lathe('tr', rnd([(.056, -.02), (.058, .010), (.052, .018), (.0465, .014)]), p, q, CH, 96, sx=.80, sy=1.55); lathe('tl', rnd([(.0475, .010), (.044, .026), (.032, .038), (.015, .044), (.0005, .0455)]), p, q, RED, 96, sx=.80, sy=1.55)
        ORG = AMB; lathe('tl2', rnd([(.018, .040), (.0165, .049), (.009, .053), (.0005, .054)]), p+np.array([0, 0, .035]), q, mat('white2', (.8, .8, .8), .1, coat=1, id='lamp', tint=(1, .45, .02)), 40)
    # grille: five bars, dark behind, badge
    for z in (.462, .494, .526, .558, .590):
        yy = np.linspace(-.315, .315, 60); yy = yy[B.GR(yy, np.full(60, z)) < -.002]; P = np.array([[1.75, a, z] for a in yy]); q = []
        for a in P:
            xs = np.linspace(1.75, 1.45, 300); g = B.base(np.stack([xs, np.full(300, a[1]), np.full(300, z)], 1)); k = np.where(g < 0)[0][0]; q.append([xs[k]-.022, a[1], z])
        sweep('bar', q, sup(.009, .0068, 24, 3), CH)
    p = np.array([1.698, 0, .528]); lathe('badge', rnd([(.062, -.03), (.0635, .004), (.058, .012), (.052, .009), (.050, .006)]), p, (1, 0, .02), CH, 120); lathe('badge2', rnd([(.0505, .005), (.03, .010), (.0005, .012)]), p, (1, 0, .02), mat('enamel', (.0, .0, .0) if MODE == 'spec' else paint, .2, coat=1, id='paint'), 120)
    th = np.linspace(0, 2*np.pi, 90); dr = np.stack([.018*np.sin(th)*np.sin(th/2)**1.4, .031*np.cos(th)-.002], 1)*1.05; P = np.array([[p[0]+.0135, a, p[2]-b] for a, b in dr]); f = [np.array([[0, i, i+1] for i in range(1, 88)])]; mesh('drop', np.vstack([P, P-[.006, 0, 0]]), f, CH, smooth=False)
    # bumpers
    pf = rnd([(-.021, -.040), (-.004, -.043), (.012, -.030), (.021, -.004), (.018, .022), (.004, .038), (-.014, .041), (-.022, .036), (-.013, .024), (-.004, .0), (-.012, -.026)], 6)
    for s, z, path in ((1, .365, [(1.795, 0), (1.782, .26), (1.745, .48), (1.665, .655), (1.545, .752), (1.44, .782)]), (-1, .375, [(-1.835, 0), (-1.822, .26), (-1.785, .48), (-1.70, .650), (-1.575, .745), (-1.47, .775)])):
        q = [(a, -b) for a, b in path[::-1]]+path[1:]; R = B.spline(q, 140, closed=False); R = np.column_stack([R, np.full(140, z)]); R = R if s > 0 else R[::-1]; w = np.minimum(1, np.minimum(np.arange(140), np.arange(140)[::-1])/5+.12)**.5
        sweep('bumper', R[::-1], pf, CH, scale=w)
        for yy in (-.255, .255): j = np.argmin(np.abs(R[:, 1]-yy)); q = R[j]; lathe('horn', rnd([(.0005, -.090), (.013, -.084), (.0215, -.055), (.0235, .0), (.0215, .055), (.013, .084), (.0005, .090)]), q+np.array([s*.020, 0, .010]), (0.0001, 0, 1), CH, 48, sx=1, sy=.95)
        for yy in (-.40, .40): rbox('arm', (R[70][0]-s*.13, yy, z), (.16, .035, .04), BK, .008)
        xp = R[70][0]+s*(.030 if s > 0 else .012); zp = z-.082 if s > 0 else z+.0; w_, h_ = (.36, .098) if s > 0 else (.40, .105)
        if s < 0: zp = z+.125; xp = B.project(np.array([[-1.75, 0, zp]]), 12)[0][0]-.018
        P = np.array([[xp, -s*w_/2, zp-h_/2], [xp, s*w_/2, zp-h_/2], [xp, s*w_/2, zp+h_/2], [xp, -s*w_/2, zp+h_/2]]) * 1.0
        fn = f'{fonts}/plate.png'; mesh('plate', P, np.array([[0, 1, 2, 3]]), mat('platem', (.8, .8, .8), .35, coat=.6, id='plate', img=fn), smooth=False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); rbox('plateb', (xp-s*.006, 0, zp), (.009, w_+.008, h_+.008), CH, .003)
        if s < 0: rbox('plamp', (xp-.012, 0, zp+h_/2+.022), (.045, .17, .022), CH, .009)
    # wheels
    TY = mat('tyre', (.022, .022, .024), .62, id='wheel', spec=.35); RM = mat('rim', (.60, .61, .63) if MODE != 'spec' else (.60, .61, .63), .28, .85, coat=.5, id='wheel'); HC = mat('hub', (.86, .87, .88), .03, 1, id='wheel')
    for x, z, r in B.AX:
        for s in (-1, 1):
            yc = s*.632; W = .078; R0 = .290; r0 = .190
            prof = rnd([(r0-.012, -W*.86), (r0+.004, -W*.98), (r0+.040, -W*1.06), (R0-.030, -W*1.0), (R0-.008, -W*.86), (R0, -W*.62), (R0+.002, 0), (R0, W*.62), (R0-.008, W*.86), (R0-.030, W*1.0), (r0+.040, W*1.06), (r0+.004, W*.98), (r0-.012, W*.86)], 14)
            def tread(rr, aa, th, W=W):
                k = np.abs(aa) < W*.92; big = rr > R0-.012; g = np.where(np.abs(np.abs(aa)-W*.30) < .0035, -.006, 0.)+np.where(np.abs(aa) < .003, -.006, 0.); lug = np.sin(th[None]*62+np.sign(aa)*np.abs(aa)*46) > .62; g = np.where(lug & (np.abs(aa) > W*.36), -.0055, g); rib = np.where((np.abs(rr-(r0+.052)) < .0035) & ~big, .0022, 0); return rr+np.where(k & big, g, 0), aa+np.sign(aa)*rib
            lathe('tyre', prof, (x, yc, R0), (0, s, .0001), TY, 720, fn=tread)
            lathe('rim', rnd([(r0-.010, W*.80), (r0-.004, W*.98), (r0-.012, W*1.0), (r0-.020, W*.80), (r0-.030, W*.52), (r0-.055, W*.44), (.118, W*.60), (.100, W*.74), (.085, W*.76)]), (x, yc, R0), (0, s, .0001), RM, 180)
            lathe('trimring', rnd([(r0-.004, W*.99), (r0-.008, W*1.05), (r0-.020, W*1.02), (r0-.027, W*.84)]), (x, yc, R0), (0, s, .0001), HC, 180)
            lathe('cap', rnd([(.106, W*.70), (.108, W*.80), (.100, W*.98), (.082, W*1.16), (.052, W*1.30), (.034, W*1.335), (.030, W*1.40), (.018, W*1.44), (.0005, W*1.45)]), (x, yc, R0), (0, s, .0001), HC, 160)
            for k in range(10): a = k*math.pi/5; q = (x+math.cos(a)*.140, yc+s*W*.475, R0+math.sin(a)*.140); lathe('slot', [(.0115, .0015), (.0005, .0016)], q, (0, s, .0001), BK, 24, sx=1.0, sy=1.0)
    # door handle, mirror, wipers
    for s in (-1, 1):
        p = B.project(np.array([[-.225, s*.75, .815]]), 12)[0]; h = p+np.array([0, s*.020, 0]); sweep('handle', rnd([h+[.062, -s*.018, 0], h+[.050, 0, 0], h+[0, s*.004, 0], h+[-.050, 0, 0], h+[-.062, -s*.018, 0]], 8), sup(.0075, .0105, 20, 3), CH)
    for s in (-1, 1):
        p = B.project(np.array([[.40, s*.72, .895]]), 12)[0]; c = p+np.array([.03, s*.105, .085]); sweep('stalk', rnd([p-[0, s*.004, 0], p+[.004, s*.045, .035], c-[.01, s*.02, .02]], 10), circ(.0065, 16), CH); lathe('mir', rnd([(.0005, .050), (.026, .042), (.046, .022), (.053, .0), (.0515, -.012), (.047, -.014)]), c, (1, .12*s, 0), CH, 80); lathe('mirg', [(.0475, -.012), (.0005, -.0125)], c, (1, .12*s, 0), mat('mirror', (.9, .9, .9), .0, 1, id='glass'), 80)
    for y0, y1, u0, u1 in ((.20, .47, .012, .150), (-.36, -.07, .012, .150)):
        f3 = lambda yy, u: B.project(np.array([[B.A0[0]+B.TA[0]*u+.02, yy, B.A0[1]+B.TA[1]*u+.02]]), 14)[0]; q0 = f3(y0-.02, -.012); nrm = np.array([.70, 0, .71]); a = np.array([q0+nrm*.004, q0+nrm*.022, f3((y0+y1)/2, (u0+u1)/2+.01)+nrm*.018]); sweep('warm', rnd(a, 12), sup(.0045, .003, 16, 2.5), CH); bl = np.array([f3(y0+(y1-y0)*k-.10*(1-k)*0, .035+(u1-.04)*k*.55)+nrm*.0105 for k in np.linspace(-.15, 1.15, 16)]); sweep('blade', bl, sup(.0032, .006, 12, 3), RB)
    # cabin
    tan = rgb('#b5651f'); LT = mat('leather', (.55, .55, .55) if MODE == 'spec' else tan, .45, id='other', tint=[min(1, c*1.8) for c in tan]); DK = mat('cabin', (.03, .03, .034), .75, id='other')
    for s in (-1, 1): rbox('seat', (-.10, s*.30, .50), (.50, .46, .17), LT, .065); rbox('back', (-.385, s*.30, .80), (.15, .45, .60), LT, .065, (0, -.22, 0)); rbox('head', (-.475, s*.30, 1.125), (.085, .23, .13), LT, .04, (0, -.18, 0)); 
    for s in (-1, 1):
        for k in range(5): sweep('pipe', rnd([(-.305-.0*k, s*.30-.15+k*.075, .56), (-.330, s*.30-.15+k*.075, .80), (-.40, s*.30-.15+k*.075, 1.05)], 8), circ(.006, 10), LT)
    rbox('bench', (-.86, 0, .52), (.42, 1.02, .18), LT, .06); rbox('bback', (-1.09, 0, .78), (.14, 1.02, .46), LT, .06, (0, -.30, 0)); rbox('dash', (.52, 0, .84), (.16, 1.12, .13), DK, .05); rbox('dashc', (.445, 0, .845), (.012, 1.06, .012), CH, .005); rbox('shelf', (-1.16, 0, .885), (.16, .82, .02), DK, .008); rbox('cab', (-.3, 0, .33), (1.7, 1.1, .05), DK, .02)
    c = np.array([.285, .30, .905]); ax, u, w = frame((-.80, 0, .60)); th = np.linspace(0, 2*np.pi, 90, endpoint=False); sweep('wheel', c+(u*np.cos(th)[:, None]+w*np.sin(th)[:, None])*.178, circ(.0115, 16), mat('ivory', (.62, .60, .55), .25, coat=.6, id='other'), up=ax, closed=True); [sweep('spoke', [c-ax*.03, c-ax*.012+(u*math.cos(a)+w*math.sin(a))*.09, c+(u*math.cos(a)+w*math.sin(a))*.175], circ(.0065, 12), CH, up=ax) for a in (0, math.pi, -math.pi/2)]; lathe('boss', rnd([(.034, -.03), (.033, -.004), (.02, .006), (.0005, .009)]), c, ax, CH, 48); sweep('column', [c-ax*.03, c-ax*.25], circ(.016, 14), DK, up=(0, 1, 0))
    lathe('mirin', rnd([(.0005, .018), (.05, .010), (.075, 0), (.07, -.006), (.0005, -.007)]), (.235, 0, 1.235), (-1, .0, -.05), DK, 60, sx=1.25, sy=.42)
    if lamps: k = bpy.data.lights.new('cabinl', 'POINT'); k.energy = 9; k.color = (0, 1, 0); k.shadow_soft_size = .05; q = bpy.data.objects.new('cabinl', k); q.location = (-.15, 0, 1.26); bpy.context.scene.collection.objects.link(q)
    return o
def ground(floor_rough=.16, wall=3.0, back=(-1, 0)):
    # what the camera sees: a wet floor in spec, white in clay; what the car sees: grey floor
    m = bpy.data.materials.new('ground'); m.use_nodes = True; n = m.node_tree; N = n.nodes; N.clear(); L = n.links.new; out = N.new('ShaderNodeOutputMaterial'); aid = N.new('ShaderNodeOutputAOV'); aid.aov_name = 'pid'; aid.inputs[1].default_value = 7; at = N.new('ShaderNodeOutputAOV'); at.aov_name = 'tint'; at.inputs[0].default_value = (1, 1, 1, 1)
    lp = N.new('ShaderNodeLightPath'); d = N.new('ShaderNodeBsdfDiffuse'); g = .8 if MODE == 'clay' else .34; d.inputs[0].default_value = (g, g, g, 1)
    if MODE == 'clay': L(d.outputs[0], out.inputs[0])
    else:
        gl = N.new('ShaderNodeBsdfPrincipled'); gl.inputs['Base Color'].default_value = (0, 0, 0, 1) if MODE != 'beauty' else (.45, .48, .52, 1); gl.inputs['Roughness'].default_value = floor_rough; gl.inputs['Specular IOR Level'].default_value = .55; mx = N.new('ShaderNodeMixShader'); L(lp.outputs['Is Camera Ray'], mx.inputs[0]); L(d.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    return m
def cyc(m, c, dirn, dist=2.6, w=16, r=1.2, front=9, h=7): # floor that turns up into a wall behind the car
    d = np.array([dirn[0], dirn[1], 0.]); d /= np.linalg.norm(d); s = np.array([-d[1], d[0], 0]); a = np.linspace(0, np.pi/2, 40); pr = [(-front, 0), (dist-r, 0)]+[(dist-r+r*np.sin(t), r-r*np.cos(t)) for t in a[1:]]+[(dist, h)]; P = np.array([[np.array(c)+d*p+s*q+np.array([0, 0, z]) for q in np.linspace(-w, w, 3)] for p, z in pr]); v, f = grid(P); return mesh('cyc', v, f[:, ::-1], m)
def area(name, loc, to, size, power, col, spread=180, shape='RECTANGLE', cam=False):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = shape; l.size, l.size_y = size; l.energy = power; l.color = col; l.spread = math.radians(spread); o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = (Vector(to)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; bpy.context.scene.collection.objects.link(o); return o
def camera(loc, to, fov, W, H, shift=(0, 0), dof=None):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(to)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'HORIZONTAL'; c.angle = math.radians(fov); c.shift_x, c.shift_y = shift; s = bpy.context.scene; s.camera = o; s.render.resolution_x, s.render.resolution_y = W, H; s.render.resolution_percentage = 100
    if dof: c.dof.use_dof = True; c.dof.focus_distance = dof[0]; c.dof.aperture_fstop = dof[1]
    return o
def cycles(spp, noise=.01, threads=2):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = noise; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'ACCURATE'; c.max_bounces = 8; c.diffuse_bounces = 2; c.glossy_bounces = 5; c.transparent_max_bounces = 10; c.transmission_bounces = 4; c.sample_clamp_indirect = 6; c.sample_clamp_direct = 0; c.caustics_reflective = False; c.caustics_refractive = False; s.render.threads_mode = 'FIXED'; s.render.threads = threads; s.view_settings.view_transform = 'Standard'; s.render.film_transparent = False; return s
def lights(k=1.0):
    white = MODE == 'beauty'; R, G_, Bl = ((1, 1, 1),)*3 if white else ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    area('top', (2.35, .3, 3.0), (.9, 0, .4), (3.0, 1.7), 190*k, R); area('top2', (-1.15, .1, 3.0), (-.6, 0, .6), (.75, 3.0), 95*k, R)
    area('left', (1.6, 3.6, 1.55), (.2, 0, .6), (4.4, .75), 150*k, G_); 
    area('front', (4.4, -2.2, 1.35), (.8, 0, .6), (.9, 1.7), 90*k, Bl); area('back', (-3.4, -2.6, 2.0), (-.4, 0, .7), (3.2, .5), 110*k, Bl)
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background'); b.inputs[0].default_value = (1, 1, 1, 1) if white else (.12, .12, 1, 1); b.inputs[1].default_value = .10*k if MODE != 'lamp' else 0

def lights2(front=False): # for the close shots: R low sun across the dust, G soft light from above, B strip on the other side
    area('sun', (2.25, -3.2, 1.35) if front else (-1.2, -3.6, 1.75), (1.55, .2, .6) if front else (1.2, .2, .75), (.5, .35), 260 if front else 420, (1, 0, 0)); area('top', (1.6, .2, 2.8), (1.3, .1, .6), (1.8, 1.8), 120, (0, 1, 0)); area('strip', (3.3, 2.6, 1.3), (1.4, .4, .7), (.35, 2.4), 70, (0, 0, 1)); area('rim', (3.0, -2.4, .5), (1.6, 0, .55), (.3, 1.6), 25, (0, 0, 1))
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background'); b.inputs[0].default_value = (.0, .6, .6, 1); b.inputs[1].default_value = .05

def lights3(): # hills: the sun stands low behind them, R sun, G sky, B a little from the camera
    area('sun', (2.55, -1.95, 1.22), (1.2, .3, .80), (.22, .22), 95, (1, 0, 0)); area('sky', (1.2, -.4, 3.2), (1.2, 0, .8), (3.5, 3.0), 130, (0, 1, 0)); area('cam', (.2, 2.6, 2.0), (1.2, 0, .8), (1.5, 1.0), 45, (0, 0, 1))
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background'); b.inputs[0].default_value = (.0, 1, .3, 1); b.inputs[1].default_value = .06
