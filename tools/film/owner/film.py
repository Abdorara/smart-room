# python3 film.py sheet t,t,t [samples] [scale]   |   python3 film.py run f0 f1 port dir samples
import asyncio,re,sys,os,time
sys.path.insert(0,'/home/claude/h')
from playwright.async_api import async_playwright
from shot import ARGS,serve,route
async def main():
    a=sys.argv; run=a[1]=='run'; port=int(a[4]) if run else 8571; serve(port,os.getcwd()); page=os.environ.get('PAGE','lock.html')
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport={'width':1080,'height':1920}); pg=await c.new_page(); await pg.route(re.compile('^https://'),route); pg.on('pageerror',lambda e:print('ERR',e)); pg.on('console',lambda m:print(m.text[:500]) if m.type=='error' else None)
        sc=a[4] if not run and len(a)>4 else '1'; await pg.goto(f'http://127.0.0.1:{port}/{page}?s={sc}'); await pg.wait_for_function('self.ready',timeout=60000)
        if run:
            d=a[5]; os.makedirs(d,exist_ok=True)
            for f in range(int(a[2]),int(a[3])):
                q=f'{d}/{f:04d}.jpg'
                if os.path.exists(q): continue
                await pg.evaluate('([t,n])=>frame(t,n)',[f/30,int(a[6])]); await pg.screenshot(path=q,type='jpeg',quality=95)
        else:
            if a[2]=='pins':
                import json; json.dump(await pg.evaluate('[...Array(1440)].map((_,i)=>pins(i/120))'),open('pins.json','w')); a[2]='0'
            for t in a[2].split(','):
                s=time.time(); await pg.evaluate('([t,n])=>frame(t,n)',[float(t),int(a[3]) if len(a)>3 else 4]); await pg.screenshot(path=f's_{float(t):05.2f}.jpg',type='jpeg',quality=92); print(t,round(time.time()-s,1))
        await b.close()
asyncio.run(main())
