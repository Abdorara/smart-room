# the site as a visitor uses it: real touches, two quick ones, keyboard, less movement, no 3D
import asyncio, sys, urllib.parse; from shot import *
U = 'http://127.0.0.1:8310/site/lamaa/index.html'
async def main():
    serve(8310); only = sys.argv[1] if len(sys.argv) > 1 else 'all'
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        async def new(w, h, touch=False, calm=False, lang='en', dpr=2):
            c = await b.new_context(viewport=dict(width=w, height=h), device_scale_factor=dpr, has_touch=touch, is_mobile=touch, reduced_motion='reduce' if calm else 'no-preference'); g = await c.new_page(); g.on('pageerror', lambda e: print('ERR', str(e)[:500])); g.on('console', lambda m: print('LOG', m.text[:300]) if m.type == 'error' and '404' not in m.text else None); await g.goto(U+'#'+lang); await g.evaluate('lamaa.ready'); return c, g
        st = lambda g: g.evaluate('JSON.stringify([lamaa.state.on,lamaa.state.total,lamaa.state.washed,document.querySelector("#price").textContent,Math.round(scrollY),lamaa.S&&lamaa.S.done.map(x=>+x.toFixed(2)).join(),lamaa.S&&lamaa.S.sweep])')
        ok = lambda n, v: print(('ok   ' if v else 'FAIL ')+n)
        if only in ('all', 'phone'):
            c, g = await new(390, 844, True); await g.wait_for_timeout(3000); await g.screenshot(path='o/v0.png'); print('start', await st(g)); cd = await c.new_cdp_session(g); T = lambda t, x, y: cd.send('Input.dispatchTouchEvent', dict(type=t, touchPoints=[dict(x=x, y=y)] if t != 'touchEnd' else []))
            async def swipe(pts, dt=16):
                await T('touchStart', *pts[0])
                for x, y in pts[1:]: await T('touchMove', x, y); await g.wait_for_timeout(dt)
                await T('touchEnd', 0, 0)
            line = lambda x0, y0, x1, y1, n=14: [(x0+(x1-x0)*i/n, y0+(y1-y0)*i/n) for i in range(n+1)]
            for y in (320, 345): await swipe(line(170, y, 350, y+8))
            await g.wait_for_timeout(1600); print('windscreen', await st(g)); await g.screenshot(path='o/v1.png'); ok('glass chosen', await g.evaluate('lamaa.state.on.glass')); ok('page did not move', await g.evaluate('scrollY') == 0)
            for y in (395, 430, 470, 520): await swipe(line(20, y, 370, y+10))
            await g.wait_for_timeout(1800); print('body', await st(g)); await g.screenshot(path='o/v2.png'); ok('outside chosen', await g.evaluate('lamaa.state.on.body'))
            await g.locator('#parts [data-k=glass]').tap(); await g.wait_for_timeout(60); await g.locator('#parts [data-k=glass]').tap(); await g.wait_for_timeout(1500); ok('off and on again', await g.evaluate('lamaa.state.on.glass')); await g.locator('#parts [data-k=glass]').tap(); await g.wait_for_timeout(1200); ok('off', not await g.evaluate('lamaa.state.on.glass')); await g.screenshot(path='o/v3.png')
            await g.locator('#cols [data-k=yellow]').tap(); await g.wait_for_timeout(50); await g.locator('#cols [data-k=green]').tap(); await g.wait_for_timeout(1400); ok('colour', await g.evaluate('lamaa.state.col') == 'green')
            await g.locator('#all').tap(); await g.wait_for_timeout(3600); print('all', await st(g)); await g.screenshot(path='o/v4.png'); ok('all washed', await g.evaluate('lamaa.state.washed')); await g.locator('#all').tap(); await g.wait_for_timeout(3000); print('beach', await st(g)); await g.screenshot(path='o/v5.png'); ok('dirty again', await g.evaluate('lamaa.state.total') == 0)
            for _ in range(3): await swipe(line(200, 560, 200, 120, 12)); await g.wait_for_timeout(500)
            y = await g.evaluate('scrollY'); ok(f'thumb moves the page ({y})', y > 400); await g.evaluate('scrollTo(0,0)'); await g.locator('#parts [data-k=wheel]').tap(); await g.locator('#parts [data-k=inside]').tap(); await g.locator('#go').tap(); await g.wait_for_timeout(1500); print('booking', await g.evaluate('scrollY')); await g.locator('#size [data-k=l]').tap(); await g.locator('#days [data-k="1"]').tap(); await g.locator('#hours button').nth(1).tap(); print(urllib.parse.unquote(await g.locator('#wa').get_attribute('href')))
            await g.locator('.lang [data-l=ar]').evaluate('e=>e.click()'); await g.wait_for_timeout(300); print(urllib.parse.unquote(await g.locator('#wa').get_attribute('href'))); await c.close()
        if only in ('all', 'desk'):
            c, g = await new(1440, 900, dpr=1); await g.wait_for_timeout(1200)
            for i in range(60): await g.mouse.move(200+i*17, 300+90*__import__('math').sin(i/6)); await g.wait_for_timeout(12)
            await g.wait_for_timeout(900); print('mouse', await st(g)); await g.screenshot(path='o/d0.png'); await g.keyboard.press('Tab'); await g.wait_for_timeout(200); ok('skip link', await g.evaluate('document.activeElement.className') == 'skip'); 
            await g.focus('#parts [data-k=lamp]'); await g.keyboard.press('Enter'); await g.wait_for_timeout(1500); print('keyboard', await st(g)); await g.screenshot(path='o/d1.png'); await g.click('#all'); await g.wait_for_timeout(3500); print('all', await st(g)); await g.screenshot(path='o/d2.png')
            await g.set_viewport_size(dict(width=760, height=1000)); await g.wait_for_timeout(1500); await g.screenshot(path='o/d3.png'); print('narrow', await g.evaluate('lamaa.S.plate.name')); await c.close()
            c, g = await new(390, 844, True, True); await g.locator('#all').tap(); await g.wait_for_timeout(500); await g.screenshot(path='o/d4.png'); print('calm', await st(g)); await c.close()
        await b.close()
        if only in ('all', 'flat'):
            b = await p.chromium.launch(args=['--no-sandbox', '--disable-gpu', '--disable-webgl', '--disable-3d-apis'])
            for i, (w, h) in enumerate(((390, 844), (1440, 900))):
                c = await b.new_context(viewport=dict(width=w, height=h)); g = await c.new_page(); g.on('pageerror', lambda e: print('ERR', str(e)[:500])); await g.goto(U+'#en'); await g.evaluate('lamaa.ready'); await g.wait_for_timeout(500)
                for k in range(30): await g.mouse.move(w*.1+k*w*.025, h*.45+10*k%60)
                await g.locator('#parts [data-k=body]').click(); await g.screenshot(path=f'o/f{i}.png'); await g.evaluate('document.querySelector("#write").scrollIntoView()'); await g.wait_for_timeout(700); await g.screenshot(path=f'o/f{i}w.png'); await c.close()
            await b.close()
asyncio.run(main())
