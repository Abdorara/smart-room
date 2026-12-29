# an enamel sign on a wall, for the film of the shop owners: python sign.py W H clay spec lamp [beauty]
import sys, os, json, time; sys.path.insert(0, 'car'); import scene as S, bpy, numpy as np, math
from bpy_extras.object_utils import world_to_camera_view; from mathutils import Vector
SW, SH = 1.12, 1.00 # size of the enamel face
def rr(w, h, r, n=14): # path of a rounded rectangle in the plane of the wall
    o = []
    for cx, cz, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for k in range(n): a = math.radians(a0+90*k/(n-1)); o.append((0, cx+r*math.cos(a), cz+r*math.sin(a)))
    return np.array(o)
def wallmat():
    m = bpy.data.materials.new('wall'); m.use_nodes = True; n = m.node_tree; N = n.nodes; N.clear(); L = n.links.new; out = N.new('ShaderNodeOutputMaterial'); aid = N.new('ShaderNodeOutputAOV'); aid.aov_name = 'pid'; aid.inputs[1].default_value = 7; at = N.new('ShaderNodeOutputAOV'); at.aov_name = 'tint'; at.inputs[0].default_value = (1, 1, 1, 1)
    tc = N.new('ShaderNodeTexCoord'); a = N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = 9; a.inputs['Detail'].default_value = 9; b = N.new('ShaderNodeTexNoise'); b.inputs['Scale'].default_value = 90; b.inputs['Detail'].default_value = 5; L(tc.outputs['Object'], a.inputs[0]); L(tc.outputs['Object'], b.inputs[0]); mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; L(a.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = 2.2; L(b.outputs[0], mx.inputs[2]); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .014; L(mx.outputs[0], bp.inputs['Height'])
    if S.MODE == 'clay': d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.8, .8, .8, 1)
    else: d = N.new('ShaderNodeBsdfPrincipled'); d.inputs['Base Color'].default_value = (0, 0, 0, 1) if S.MODE == 'spec' else (.02, .25, .17, 1); d.inputs['Roughness'].default_value = .55; d.inputs['Specular IOR Level'].default_value = .3
    L(bp.outputs[0], d.inputs['Normal']); L(d.outputs[0], out.inputs[0]); return m
def build(lamps):
    CH = S.mat('chrome', (.86, .87, .88), .06, 1, id='chrome'); EN = S.mat('enamel', (0, 0, 0) if S.MODE == 'spec' else (.8, .8, .78), .12, coat=1, id='paint'); BK = S.mat('steel', (.02, .02, .022), .35, coat=.4, id='other')
    S.mesh('wallp', [(-.0, -6, -4), (-.0, 6, -4), (-.0, 6, 5), (-.0, -6, 5)], np.array([[0, 1, 2, 3]]), wallmat(), smooth=False)
    # the face is a little convex: a grid that swells in the middle and turns back at the edge
    n = 90; u = np.linspace(-1, 1, n); Y, Z = np.meshgrid(u, u, indexing='ij'); r = .10
    qx = np.maximum(np.abs(Y)*SW/2-(SW/2-r), 0); qz = np.maximum(np.abs(Z)*SH/2-(SH/2-r), 0); d = r-np.hypot(qx, qz); out = d < 0; k = np.where(out, r/np.maximum(np.hypot(qx, qz), 1e-6), 1.); py = np.sign(Y)*(np.minimum(np.abs(Y)*SW/2, SW/2-r)+qx*k); pz = np.sign(Z)*(np.minimum(np.abs(Z)*SH/2, SH/2-r)+qz*k); e = np.minimum(np.minimum(SW/2-np.abs(py), SH/2-np.abs(pz)), np.where((qx > 0) & (qz > 0), np.maximum(d, 0), 9)); h = .030+.020*(1-(Y**2))*(1-(Z**2))+.016*np.sqrt(np.clip(1-(1-np.clip(e/.03, 0, 1))**2, 0, 1)); P = np.stack([h, py, pz], -1); v, f = S.grid(P); S.mesh('face', v, f, EN)
    path = rr(SW+.03, SH+.03, .115)+[.026, 0, 0]; S.sweep('frame', path, S.circ(.020, 20), CH, up=(1, 0, 0), closed=True); back = rr(SW+.02, SH+.02, .11)
    for y in (-1, 1):
        for z in (-1, 1): c = (.052, y*(SW/2-.075), z*(SH/2-.075)); S.lathe('screw', S.rnd([(.0145, -.012), (.0145, .001), (.011, .005), (.0005, .0065)]), c, (1, 0, .0001), CH, 40); S.rbox('slot', (c[0]+.0062, c[1], c[2]), (.002, .021, .0028), BK, .0006, (math.radians(30+50*y*z), 0, 0))
    # lamp on a bent arm above it
    zt = SH/2+.30; arm = S.rnd([(0, 0, zt-.02), (.10, 0, zt+.10), (.30, 0, zt+.15), (.46, 0, zt+.08), (.50, 0, zt-.03)], 12); S.sweep('arm', arm, S.circ(.0125, 18), BK, up=(0, 1, 0)); S.lathe('rose', S.rnd([(.055, 0), (.055, .012), (.03, .022), (.0005, .024)]), (0, 0, zt-.02), (1, 0, .0001), BK, 60)
    ax = np.array([-.42, 0, -.91]); c = np.array([.505, 0, zt-.03]); S.lathe('shade', S.rnd([(.030, -.03), (.036, .0), (.055, .035), (.105, .075), (.170, .118), (.176, .126), (.168, .124), (.100, .084), (.045, .045), (.02, .02)]), c, ax, BK, 120); S.lathe('bulb', S.rnd([(.0005, .125), (.022, .118), (.034, .096), (.030, .070), (.016, .045)]), c, ax, S.mat('bulb', (.8, .8, .8), .3, id='lamp', emit=(1, 0, 0, 60.) if lamps else None), 48)
def cam(W, H): return S.camera((3.05, .80, -.10), (.05, .0, -.055), 24.5, W, H)
if __name__ == '__main__':
    W, H, a, b, c = map(int, sys.argv[1:6]); beauty = len(sys.argv) > 6; os.makedirs('plates', exist_ok=True)
    for job, spp in ([('beauty', a)] if beauty else [('data', 1), ('clay', a), ('spec', b), ('lamp', c)]):
        f = f'plates/sign_{job}.exr'; t = time.time()
        if os.path.exists(f) and not beauty: continue
        S.MATS.clear(); s = S.reset(); s = S.cycles(int(spp*.62) if job == 'spec' else spp, .012); S.MODE = dict(data='clay', clay='clay', spec='spec', lamp='clay', beauty='beauty')[job]; build(job in ('lamp', 'beauty')); k = 2 if job == 'data' else .5 if job == 'lamp' else 1; o = cam(int(W*k), int(H*k)); wh = beauty; R, G, B = ((1, 1, 1),)*3 if wh else ((1, 0, 0), (0, 1, 0), (0, 0, 1))
        if job != 'lamp': S.area('sun', (3.4, -3.2, 2.7), (0, 0, 0), (.5, .5), 330, R); S.area('soft', (3.2, 2.8, 1.2), (0, .1, 0), (1.2, 2.6), 90, G); S.area('low', (3.6, -.6, -2.6), (0, 0, -.1), (2.6, .5), 60, B)
        w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (.1, .6, .6, 1) if not wh else (1, 1, 1, 1); bg.inputs[1].default_value = .0 if job == 'lamp' else .10
        vl = s.view_layers[0]; vl.aovs.add().name = 'tint'; q = vl.aovs.add(); q.name = 'pid'; q.type = 'VALUE'
        if job == 'data': vl.use_pass_position = True; vl.use_pass_normal = True; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01; s.cycles.max_bounces = 0
        bpy.context.view_layer.update(); json.dump([list(world_to_camera_view(s, o, Vector((.05, y*SW/2, z*SH/2))))[:2] for y, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))], open('plates/sign_quad.json', 'w'))
        im = s.render.image_settings
        if beauty: s.render.filepath = os.path.abspath('pv_sign.png')
        else: im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32' if job == 'data' else '16'; im.exr_codec = 'ZIP'; s.render.filepath = os.path.abspath(f)
        bpy.ops.render.render(write_still=True); print('DONE sign', job, round(time.time()-t), flush=True)
