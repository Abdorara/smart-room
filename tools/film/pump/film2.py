# python3 film2.py sheet t,t,t samples scale | python3 film2.py run f0 f1 dir samples port
import sys,asyncio,os,io,time,re; sys.path.insert(0,'/home/claude/h')
import numpy as np
from PIL import Image
from shot import ARGS,serve,route
from playwright.async_api import async_playwright
async def main():
    a=sys.argv; run=a[1]=='run'; port=int(a[6]) if run else 8711; serve(port,'/home/claude/reel/w/site'); sc='1' if run else (a[4] if len(a)>4 else '.5'); n=int(a[5]) if run else int(a[3])
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); g=await b.new_page(viewport=dict(width=1080,height=1920)); await g.route(re.compile('^https://'),route); g.on('pageerror',lambda e:print('ERR',str(e)[:900])); g.on('console',lambda m:print('C',m.text[:500]) if m.type=='error' else None)
        await g.add_init_script("if(location.pathname.includes('index.html')) self.still=2.77"); await g.goto(f'http://127.0.0.1:{port}/film2.html?s={sc}'); await g.wait_for_function('self.ok',timeout=90000)
        if run:
            d=a[4]; os.makedirs(d,exist_ok=True)
            for f in range(int(a[2]),int(a[3])):
                q=f'{d}/{f:04d}.jpg'
                if os.path.exists(q) and not os.environ.get('AGAIN'): continue
                m=await g.evaluate('t=>moments(t)',f/30)
                if m==1: await g.evaluate('([t,n])=>frame(t,n)',[f/30,n]); await g.screenshot(path=q,type='jpeg',quality=96)
                else:
                    s=0
                    for i in range(m): await g.evaluate('([t,n])=>frame(t,n)',[f/30+i/m/30*.7,n]); s=s+(np.asarray(Image.open(io.BytesIO(await g.screenshot(type='jpeg',quality=97))).convert('RGB')).astype(np.float32)/255)**2.2
                    Image.fromarray(((s/m)**(1/2.2)*255+.5).astype(np.uint8)).save(q,quality=96)
        else:
            for t in a[2].split(','): s=time.time(); await g.evaluate('([t,n])=>frame(t,n)',[float(t),n]); await g.screenshot(path=f'f_{float(t):05.2f}.jpg',type='jpeg',quality=90); print(t,round(time.time()-s,1),flush=True)
        await b.close()
asyncio.run(main())
