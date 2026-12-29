# python plates.py name W H spp_clay spp_spec spp_lamp : all layers of one picture as EXR
import sys, time, os; sys.path.insert(0, 'car'); import scene as S, bpy
V = dict(phone=((6.1, 1.75, 1.10), (.9, .02, .74), 18.8, (-1, -.28), (-.075, -.01)), desk=((5.0, 3.35, 1.15), (.10, .02, .70), 32.6, (-1, -.67), (.0, .0)), rear=((-4.6, .55, 1.62), (-1.1, .02, .98), 22, (1, -.1), (0, 0)), rearp=((-4.55, .72, 1.52), (-1.05, .03, 1.00), 17.2, (1, -.15), (0, 0)),
  eye=((3.35, 1.10, .80), (1.66, .553, .665), 12.0, (-1, -.4), (0, 0)), dune=((1.75, 1.60, 1.30), (1.265, .10, .80), 18, (-.2, -1), (0, 0)), teeth=((3.25, -.62, .60), (1.69, -.175, .530), 8.4, (-1, .4), (0, 0)))
def run(name, W, H, jobs):
    for job, spp in jobs:
        f = f'plates/{name}_{job}.exr'
        if spp == 0 or os.path.exists(f): continue
        t = time.time(); S.MATS.clear(); s = S.reset(); s = S.cycles(int(spp*.62) if job == 'spec' else spp, .012); S.MODE = dict(data='clay', clay='clay', spec='spec', lamp='spec')[job]; S.label('fonts/plate.png', 'LAMAA', font='fonts/shrikhand.ttf', fs=190); S.car('car/body.npz', lamps=job == 'lamp'); loc, to, fov, d, sh = V[name]
        if job == 'lamp': S.MODE = 'lamp'
        (S.lights3() if name == 'dune' else S.lights2(True) if name in ('eye', 'teeth') else S.lights()) if job != 'lamp' else None; S.MODE = 'clay' if job in ('data', 'clay') else 'spec'; S.cyc(S.ground(.10), (0, 0, 0), d); k = 2 if job == 'data' else .5 if job == 'lamp' else 1; S.camera(loc, to, fov, int(W*k), int(H*k), sh)
        vl = s.view_layers[0]; vl.aovs.add().name = 'tint'; a = vl.aovs.add(); a.name = 'pid'; a.type = 'VALUE'
        if job == 'data': vl.use_pass_position = True; vl.use_pass_normal = True; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01; s.cycles.max_bounces = 0
        im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception as e: print(e)
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32' if job == 'data' else '16'; im.exr_codec = 'ZIP'; s.render.filepath = os.path.abspath(f); bpy.ops.render.render(write_still=True); print('DONE', name, job, round(time.time()-t), flush=True)
if __name__ == '__main__':
    n, W, H, a, b, c = sys.argv[1], *map(int, sys.argv[2:7]); os.makedirs('plates', exist_ok=True); run(n, W, H, [('data', 1), ('clay', a), ('spec', b), ('lamp', c)])
