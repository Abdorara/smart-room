import sys; sys.path.insert(0,'/home/claude/w'); from pw import *
# s.py tag w h lang js...   each js then a picture (still mode)
async def main():
    tag,w,h,l,*js=sys.argv[1:]; serve(8102); w=int(w)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=w,height=int(h)),device_scale_factor=1,has_touch=w<900); g=await c.new_page(); watch(g); await g.route(re.compile('^https://'),route)
        await g.add_init_script("self.still=1;self.clock={day:'Sat',m:352};self.go=s=>{for(let i=0;i<s*60;i++)tarf.tick(1/60);tarf.paint()}"); await g.goto(f'http://127.0.0.1:8102/tarf/index.html#{l}'); await g.evaluate('tarf.ready')
        for i,j in enumerate(js):
            r=await g.evaluate(j); r is not None and print(r); await g.screenshot(path=f'out/{tag}{i}.png')
        await b.close()
asyncio.run(main())
