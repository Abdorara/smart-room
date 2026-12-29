# python3 snap.py root tag sites... : the first screen of each site as a phone (390x844, 3 points) sees it, at rest and in the middle of a movement
import asyncio,sys,re; from playwright.async_api import async_playwright; from shot import ARGS,serve
ROOT,TAG,*S=(sys.argv[1:]+["","x"])[:max(2,len(sys.argv)-1)]; PORT=8830+(sum(map(ord,TAG))%60)
async def cdn(r):
    m=re.match(r'https://cdn\.jsdelivr\.net/npm/three@[\d.]+/(.*)',r.request.url)
    if m: return await r.fulfill(path='/home/claude/k/node_modules/three/'+m[1],content_type='text/javascript')
    await r.abort()
async def main():
    serve(PORT,ROOT)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for s in S:
            c=await b.new_context(viewport=dict(width=390,height=844),device_scale_factor=3,has_touch=True,is_mobile=True); await c.route(re.compile('^https://'),cdn); g=await c.new_page(); g.on('pageerror',lambda e:print(s,'ERR',str(e)[:200]))
            await g.goto(f'http://127.0.0.1:{PORT}/{s}/index.html#en'); await g.wait_for_timeout(11000)
            print(s,await g.evaluate("[...document.querySelectorAll('canvas')].map(c=>c.id+':'+c.width+'x'+c.height+' of '+c.clientWidth+'x'+c.clientHeight).join(' | ')"),flush=True)
            await g.screenshot(path=f'{TAG}-{s}.png'); await c.close()
        await b.close()
if __name__=="__main__": asyncio.run(main())
