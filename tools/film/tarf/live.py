import sys; sys.path.insert(0,'/home/claude/w'); from pw import *
ST="({id:tarf.id,coming:tarf.run.on,hand:tarf.run.hand,p:+tarf.run.p.toFixed(2),price:document.querySelector('.price b').textContent,bg:getComputedStyle(document.documentElement).getPropertyValue('--bg'),y:scrollY,down:tarf.B&&tarf.B.down.length})"
async def main():
    serve(8105)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for (w,h,t) in ((390,844,True),(1200,760,False)):
            c=await b.new_context(viewport=dict(width=w,height=h),has_touch=t,is_mobile=t,device_scale_factor=1); g=await c.new_page(); watch(g); await g.route(re.compile('^https://(?!wa)'),route); await g.goto('http://127.0.0.1:8105/tarf/index.html'); await g.evaluate('tarf.ready'); await g.wait_for_timeout(800)
            async def st(n): print(n,await g.evaluate(ST))
            await st('start')
            if t:
                cdp=await c.new_cdp_session(g)
                async def touch(kind,x=None,y=None): await cdp.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=[] if x is None else [dict(x=x,y=y)]))
                await g.touchscreen.tap(190,330); await g.wait_for_timeout(300); await st('tap +.3'); await g.wait_for_timeout(2600); await st('tap +2.9')
                await touch('touchStart',80,340)
                for i in range(9): await touch('touchMove',80+i*18,341); await g.wait_for_timeout(40)
                await st('dragging'); await g.screenshot(path='out/l-drag.png'); await touch('touchEnd'); await g.wait_for_timeout(2600); await st('drag end +2.6')
                await g.touchscreen.tap(190,330); await g.wait_for_timeout(90); await g.touchscreen.tap(190,330); await g.wait_for_timeout(3000); await st('two quick taps +3')
                await touch('touchStart',190,500)
                for i in range(8): await touch('touchMove',191,500-i*40); await g.wait_for_timeout(30)
                await touch('touchEnd'); await g.wait_for_timeout(900); await st('scroll up with thumb'); await g.evaluate("document.documentElement.style.scrollBehavior='auto';scrollTo(0,0)")
                await g.locator('#chips button').nth(4).tap(); await g.wait_for_timeout(2600); await st('chip khal')
            else:
                await g.mouse.move(400,300); await g.mouse.down(); await g.mouse.move(700,320,steps=8); await st('mouse drag'); await g.mouse.move(420,330,steps=8); await g.mouse.up(); await g.wait_for_timeout(2500); await st('after drag')
                await g.mouse.click(600,350); await g.wait_for_timeout(100); await g.mouse.click(600,350); await g.wait_for_timeout(2800); await st('two clicks')
                await g.locator('#chips button').nth(5).click(); await g.wait_for_timeout(100); await g.locator('#chips button').nth(1).click(); await g.wait_for_timeout(4200); await st('chip khmir then dar quickly')
                await g.keyboard.press('Tab'); await g.focus('#saw'); await g.keyboard.press('Enter'); await g.wait_for_timeout(2600); await st('keyboard')
            await g.locator('#how button').nth(1).click(); await g.locator('#add').click(); await st('half, added'); print(await g.locator('#bagbtn').inner_text())
            await g.evaluate("document.documentElement.style.scrollBehavior='auto'"); await g.locator('#list li').nth(3).locator('[data-s="1"]').click(); await g.locator('#batch button').nth(1).click(); await g.locator('#send').click(); print('warn:',await g.locator('#warn').inner_text()); await g.fill('input[name=name]','Abdou'); await g.fill('input[name=note]','well baked'); await g.evaluate("self.open=u=>{self.sent=u}"); await g.locator('#send').click(); print(await g.evaluate('decodeURIComponent(self.sent)'))
            await g.locator('#list li').nth(4).locator('.pic').click(); await g.wait_for_timeout(4200); await st('cut from the list')
            await g.reload(); await g.evaluate('tarf.ready'); print('bag after reload',await g.locator('#bagbtn b').inner_text()); await c.close()
        # no 3D, and reduced motion
        b2=await p.chromium.launch(args=['--disable-gpu','--disable-webgl','--disable-3d-apis']); g=await b2.new_page(viewport=dict(width=390,height=844)); await g.route(re.compile('^https://'),route); g.on('pageerror',lambda e:print('ERR',e)); await g.goto('http://127.0.0.1:8105/tarf/index.html'); await g.evaluate('tarf.ready'); await g.mouse.click(190,330); await g.wait_for_timeout(420); await g.screenshot(path='out/l-no3d.png'); await g.wait_for_timeout(1500); print('no 3D',await g.evaluate(ST)); await g.screenshot(path='out/l-no3d2.png')
        c=await b.new_context(viewport=dict(width=390,height=844),reduced_motion='reduce'); g=await c.new_page(); watch(g); await g.route(re.compile('^https://'),route); await g.goto('http://127.0.0.1:8105/tarf/index.html#fr'); await g.evaluate('tarf.ready'); await g.mouse.click(190,330); await g.wait_for_timeout(2500); print('calm',await g.evaluate(ST)); await g.screenshot(path='out/l-calm.png')
        await b.close(); await b2.close()
asyncio.run(main())
