# python3 s.py w h dpr touch lang out js...   (film mode: nothing moves by itself)
import sys,asyncio
from playwright.async_api import async_playwright
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
async def main():
    w,h,dpr,touch,lang,out=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]=='1',sys.argv[5],sys.argv[6]; js=sys.argv[7:]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=w,height=h),device_scale_factor=dpr,has_touch=touch,is_mobile=touch); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:600])); g.on('console',lambda m:print('C',m.text[:600]) if m.type in('error','warning') and 'GPU stall' not in m.text else None)
        await g.add_init_script(f'self.still={dpr}')
        await g.goto(f'http://127.0.0.1:8123/site/layl-abyad/index.html#{lang}'); await g.evaluate('layl.ready'); await g.wait_for_timeout(300)
        for i,j in enumerate(js):
            r=await g.evaluate(j); await g.wait_for_timeout(350); await g.screenshot(path=f'{out}{i}.png'); 
            if r is not None: print(r)
        await b.close()
asyncio.run(main())
