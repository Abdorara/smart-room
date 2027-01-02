import sys; sys.path.insert(0,'/home/claude/w'); from pw import *
# probe.py out w h view js [js ...]
async def main():
    out,w,h,v,*js=sys.argv[1:]; serve(8101)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); g=await b.new_page(viewport=dict(width=int(w),height=int(h))); watch(g); await g.route(re.compile('^https://'),route)
        await g.goto('http://127.0.0.1:8101/probe.html?v='+v); await g.wait_for_function('self.ok',timeout=15000)
        for i,j in enumerate(js):
            r=await g.evaluate(j); r and print(r); await g.screenshot(path=f'{out}{i}.png')
        await b.close()
asyncio.run(main())
