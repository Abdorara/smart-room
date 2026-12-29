# python3 cap8.py t0 t1 port : the website itself, filmed at 1440x900 with two points for each pixel
import sys, os, io, time, numpy as np; from shot import *; from PIL import Image
async def main():
    t0, t1, port = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); sheet = [float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None; os.makedirs('cap', exist_ok=True); serve(port)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS); c = await b.new_context(viewport=dict(width=1440, height=900), device_scale_factor=2); g = await c.new_page(); g.on('pageerror', lambda e: print('ERR', str(e)[:900])); await g.add_init_script('self.still=1;self.dprStill=2'); await g.goto(f'http://127.0.0.1:{port}/site/lamaa/index.html#en'); await g.evaluate('lamaa.ready'); await g.add_script_tag(path='page8.js'); s0 = time.time(); F = [round(t*30) for t in sheet] if sheet else range(round(t0*30), round(t1*30))
        if t0 > 8.7: await g.evaluate('t=>run(t)', t0-.01)
        for n_, f in enumerate(F):
            q = f'cap/{f+1000:05d}.jpg' if not sheet else f'cap/s{n_:02d}.jpg'
            if os.path.exists(q) and not sheet: await g.evaluate('t=>run(t)', f/30); continue
            n = 1 if sheet else await g.evaluate('t=>moments8(t)', f/30); s = 0
            for i in range(n): await g.evaluate('t=>run(t)', (f+i/n*.5)/30); im = await g.screenshot(type='jpeg', quality=95); s = s+(np.asarray(Image.open(io.BytesIO(im)).convert('RGB')).astype(np.float32)/255)**2.2
            Image.fromarray(((s/n)**(1/2.2)*255+.5).astype(np.uint8)).save(q, quality=94)
            if n_ % 20 == 0: print('cap', f, round((time.time()-s0)/(n_+1), 2), flush=True)
        await b.close()
asyncio.run(main())
