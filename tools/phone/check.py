import asyncio,sys,re; from playwright.async_api import async_playwright; from shot import ARGS,serve; from snap import cdn
import os; ROOT=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sites')
S=sys.argv[2:] or sorted(d for d in os.listdir(ROOT) if os.path.exists(f'{ROOT}/{d}/index.html'))
async def main():
    serve(8897,ROOT)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for weak in (0,1):
            for s in S:
                c=await b.new_context(viewport=dict(width=390,height=844),device_scale_factor=3,has_touch=True,is_mobile=True); await c.route(re.compile('^https://'),cdn); g=await c.new_page(); bad=[]; g.on('pageerror',lambda e:bad.append('ERR '+str(e)[:200])); g.on('console',lambda m:bad.append(m.text[:240]) if m.type=='error' and 'ERR_FAILED' not in m.text else None); g.on('response',lambda r:bad.append(f'{r.status} {r.url[-60:]}') if r.status>=400 else None)
                await g.add_init_script("try{localStorage.setItem('light-weak',%s)}catch{}"%('Date.now()' if weak else '0'))
                await g.goto(f'http://127.0.0.1:8897/{s}/index.html#en'); await g.wait_for_timeout(9000)
                cd=await c.new_cdp_session(g); await g.touchscreen.tap(195,420); await cd.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=195,y=600)]))
                for k in range(8): await cd.send('Input.dispatchTouchEvent',dict(type='touchMove',touchPoints=[dict(x=195+k*3,y=600-k*30)])); await g.wait_for_timeout(30)
                await cd.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[])); await g.wait_for_timeout(2500)
                print('weak' if weak else 'full',s,'ok' if not bad else bad[:3],await g.evaluate("[...document.querySelectorAll('canvas')].slice(0,1).map(c=>c.width+'x'+c.height)+' over:'+(document.documentElement.scrollWidth-innerWidth)"),flush=True); await g.screenshot(path=f"chk{weak}-{s}.png"); await c.close()
        await b.close()
asyncio.run(main())
