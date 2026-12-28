# python3 film.py sheet t,t samples | python3 film.py run f0 f1 port dir samples
import asyncio,re,sys,os,time
from playwright.async_api import async_playwright
from shot import ARGS,serve,route
async def main():
    a=sys.argv; run=a[1]=='run'; port=int(a[4]) if run else 8611; serve(port,'/home/claude/m/site')
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport={'width':1080,'height':1920}); g=await c.new_page(); await g.route(re.compile('^https://'),route); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:print(m.type,m.text[:400]) if m.type in('error',) else None)
        await g.goto(f'http://127.0.0.1:{port}/film.html'); await g.wait_for_function('self.ready',timeout=90000)
        if run:
            d=a[5]; os.makedirs(d,exist_ok=True)
            for f in range(int(a[2]),int(a[3])):
                q=f'{d}/{f:04d}.jpg'
                if os.path.exists(q): continue
                await g.evaluate('([t,n])=>frame(t,n)',[f/30,int(a[6])]); await g.screenshot(path=q,type='jpeg',quality=95)
        else:
            for t in a[2].split(','):
                s=time.time(); await g.evaluate('([t,n])=>frame(t,n)',[float(t),int(a[3])]); await g.screenshot(path=f's_{float(t):05.2f}.jpg',type='jpeg',quality=90); print(t,round(time.time()-s,1),flush=True)
        await b.close()
asyncio.run(main())
