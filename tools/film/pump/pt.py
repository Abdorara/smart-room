import sys,asyncio,re,time; sys.path.insert(0,'/home/claude/h')
from shot import ARGS,serve,route
from playwright.async_api import async_playwright
async def main():
    serve(8701,'/home/claude/reel/w/site'); s=sys.argv[3] if len(sys.argv)>3 else '.5'; n=int(sys.argv[2])
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); g=await b.new_page(viewport=dict(width=1080,height=1920)); await g.route(re.compile('^https://'),route); g.on('pageerror',lambda e:print('ERR',str(e)[:900])); g.on('console',lambda m:print('C',m.text[:900]) if m.type in('error','warning') and 'GPU stall' not in m.text else None)
        await g.goto(f'http://127.0.0.1:8701/ptest.html?s={s}'); await g.wait_for_function('self.ok',timeout=60000)
        for t in sys.argv[1].split(','): k=time.time(); await g.evaluate('([t,n])=>frame(t,n)',[float(t),n]); await g.screenshot(path=f'p_{float(t):05.2f}.jpg',type='jpeg',quality=90); print(t,round(time.time()-k,1),flush=True)
        await b.close()
asyncio.run(main())
