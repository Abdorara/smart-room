# the back window with real touches: write, keep, dust again, and the page still scrolls next to the window
import asyncio, sys; from shot import *
async def main():
    serve(8360)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS); c = await b.new_context(viewport=dict(width=390, height=844), device_scale_factor=2, has_touch=True, is_mobile=True, accept_downloads=True); g = await c.new_page(); g.on('pageerror', lambda e: print('ERR', str(e)[:500])); await g.goto('http://127.0.0.1:8360/site/lamaa/index.html#en'); await g.evaluate('lamaa.ready'); await g.wait_for_timeout(1500); await g.evaluate("document.querySelector('#write').scrollIntoView({behavior:'instant'})"); await g.wait_for_timeout(2500); await g.screenshot(path='o/r0.png')
        bx = await g.locator('#pane').bounding_box(); print(bx); cd = await c.new_cdp_session(g); T = lambda t, x, y: cd.send('Input.dispatchTouchEvent', dict(type=t, touchPoints=[dict(x=x, y=y)] if t != 'touchEnd' else []))
        import math; cx, cy = bx['x']+bx['width']*.5, bx['y']+bx['height']*.55; pts = [(cx+3.6*16*math.sin(a)**3/1.0, cy-3.6*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))) for a in [i*2*math.pi/40 for i in range(41)]]; s0 = await g.evaluate('scrollY'); await T('touchStart', *pts[0])
        for q in pts[1:]: await T('touchMove', *q); await g.wait_for_timeout(14)
        await T('touchEnd', 0, 0); await g.wait_for_timeout(900); print('page stands still', s0 == await g.evaluate('scrollY')); await g.screenshot(path='o/r1.png')
        try:
            async with g.expect_download(timeout=9000) as d: await g.locator("#keep").tap(timeout=9000)
            f = await d.value; await f.save_as('o/r2.jpg'); print('picture', f.suggested_filename)
        except Exception as e: print('keep', str(e)[:200])
        await g.locator('#rain').tap(); await g.wait_for_timeout(900); await g.screenshot(path='o/r3.png'); y = bx['y']+bx['height']+120; await T('touchStart', 200, y)
        for i in range(12): await T('touchMove', 200, y-i*22); await g.wait_for_timeout(16)
        await T('touchEnd', 0, 0); await g.wait_for_timeout(700); print('thumb beside the window scrolls', await g.evaluate('scrollY')-s0); await b.close()
asyncio.run(main())
