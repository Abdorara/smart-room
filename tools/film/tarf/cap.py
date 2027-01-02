import sys; sys.path.insert(0,'/home/claude/w'); from pw import *
# cap.py /path.html w h scale out [js]
async def main():
    u,w,h,s,o,*js=sys.argv[1:]; serve(8130,ROOT)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); g=await b.new_page(viewport=dict(width=int(w),height=int(h)),device_scale_factor=float(s)); watch(g); await g.route(re.compile('^https://'),route); await g.add_init_script("if(location.pathname.includes('/tarf/')){self.still=3;self.clock={day:'Sat',m:352}}"); await g.goto('http://127.0.0.1:8130'+u); await g.evaluate('document.fonts.ready'); await g.wait_for_timeout(700)
        for j in js: r=await g.evaluate(j); r is not None and print(r)
        await g.screenshot(path=o,omit_background=True); await b.close()
asyncio.run(main())
