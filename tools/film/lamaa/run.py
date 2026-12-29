# python3 run.py page t0 t1 outdir port [sheet times]: frames of a page that offers frame(t, i) and moments(t); each picture is the mean of its moments
import sys, os, io, time, numpy as np; from shot import *; from PIL import Image
async def main():
    pg, t0, t1, d, port = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], int(sys.argv[5]); sheet = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None; os.makedirs(d, exist_ok=True); serve(port)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS); c = await b.new_context(viewport=dict(width=1080, height=1920)); g = await c.new_page(); g.on('pageerror', lambda e: print('ERR', str(e)[:900])); g.on('console', lambda m: print('C', m.text[:500]) if m.type == 'error' and '404' not in m.text else None); await g.goto(f'http://127.0.0.1:{port}/film/{pg}.html'); await g.wait_for_function('self.ok', timeout=90000); s0 = time.time(); F = [round(t*30) for t in sheet] if sheet else range(round(t0*30), round(t1*30))
        for n_, f in enumerate(F):
            q = f'{d}/{f+1000:05d}.jpg' if not sheet else f'{d}/s{n_:02d}.jpg'
            if os.path.exists(q) and not sheet: continue
            n = await g.evaluate('t=>moments(t)', f/30); s = 0
            for i in range(n): await g.evaluate('([t,i,n])=>frame(t,i,n)', [f/30+(i/n*.55)/30, i, n]); im = await g.screenshot(type='jpeg', quality=97); s = s+(np.asarray(Image.open(io.BytesIO(im)).convert('RGB')).astype(np.float32)/255)**2.2
            Image.fromarray(((s/n)**(1/2.2)*255+.5).astype(np.uint8)).save(q, quality=96)
            if n_ % 20 == 0: print(pg, f, round((time.time()-s0)/(n_+1), 2), flush=True)
        await b.close()
asyncio.run(main())
