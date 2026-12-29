# python3 s.py w h dpr touch lang out js...  (still mode)
import sys,asyncio,re; sys.path.insert(0,'/home/claude/work')
from t import *
async def main():
    serve(8200); w,h,dpr,touch,lang,out=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]=='1',sys.argv[5],sys.argv[6]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=w,height=h),device_scale_factor=dpr,has_touch=touch,is_mobile=touch); await c.route(re.compile('^https://'),route); g=await c.new_page()
        g.on('pageerror',lambda e:print('ERR',str(e)[:900])); g.on('console',lambda m:print('C',m.text[:900]) if m.type in('error','warning') and 'GPU stall' not in m.text else None)
        await g.add_init_script(f"self.still={dpr};self.run=(t,d=1/60)=>{{for(let i=0;i<t/d;i++)hdida.tick(d)}}")
        await g.goto(f'http://127.0.0.1:8200/site/hdida/index.html#{lang}'); await g.evaluate('hdida.ready'); await g.wait_for_timeout(200)
        for i,j in enumerate(sys.argv[7:]):
            r=await g.evaluate(j); await g.wait_for_timeout(120); await g.evaluate('hdida.paint()'); r is not None and print(r); await g.screenshot(path=f'{out}{i}.png')
        await b.close()
asyncio.run(main())
