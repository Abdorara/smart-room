# python3 film.py sheet t,t,t   |  python3 film.py run f0 f1 dir
import sys,asyncio,os,io,time
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
PAGE=os.environ.get('PAGE','film')
async def main():
    a=sys.argv
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=await b.new_page(viewport=dict(width=1080,height=1920)); g.on('pageerror',lambda e:print('ERR',str(e)[:700])); g.on('console',lambda m:print('C',m.text[:500]) if m.type=='error' else None)
        await g.add_init_script("if(location.pathname.includes('index.html')) self.still=2.77"); await g.goto(f'http://127.0.0.1:8123/site/{PAGE}.html'); await g.wait_for_function('self.ok',timeout=90000)
        if a[1]=='run':
            d=a[4]; os.makedirs(d,exist_ok=True)
            for f in range(int(a[2]),int(a[3])):
                q=f'{d}/{f:04d}.jpg'
                if os.path.exists(q) and not os.environ.get('AGAIN'): continue
                n=await g.evaluate('t=>moments(t)',f/30)
                if n==1: await g.evaluate('t=>frame(t)',f/30); await g.screenshot(path=q,type='jpeg',quality=96)
                else:
                    s=0
                    for i in range(n): await g.evaluate('t=>frame(t)',f/30+i/n/30); s=s+(np.asarray(Image.open(io.BytesIO(await g.screenshot(type='jpeg',quality=97))).convert('RGB')).astype(np.float32)/255)**2.2
                    Image.fromarray(((s/n)**(1/2.2)*255+.5).astype(np.uint8)).save(q,quality=96)
        else:
            for t in a[2].split(','): s=time.time(); await g.evaluate('t=>frame(t)',float(t)); await g.screenshot(path=f'f_{float(t):05.2f}.jpg',type='jpeg',quality=90); print(t,round(time.time()-s,1),flush=True)
        await b.close()
asyncio.run(main())
