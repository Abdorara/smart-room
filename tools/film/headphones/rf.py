from anim import *; import time
OUT,N=sys.argv[1],int(sys.argv[2]); os.makedirs(OUT,exist_ok=True); setup(900,8,.1); sc.render.use_motion_blur=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.compression=30
order=[f for s in (0,) for f in range(s,N,8)]+[f for f in range(N) if f%8]; T0=time.time(); d=0
for f in order:
    p=f'{OUT}/{f:04d}.png'
    if os.path.exists(p): continue
    clean(); bake(f); sc.render.filepath=os.path.abspath(OUT+'/tmp.png'); bpy.ops.render.render(write_still=True); os.rename(OUT+'/tmp.png',p); d+=1; open(OUT+'/log','w').write(f'{d} done, {(time.time()-T0)/d:.1f}s each, last {f}')
open(OUT+'/log','w').write('done')
