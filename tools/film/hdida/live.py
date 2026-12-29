import asyncio,re,urllib.parse; from t import *
U='http://127.0.0.1:8200/site/hdida/index.html'
async def main():
    serve(8200)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,has_touch=True,is_mobile=True); await c.route(re.compile('^https://'),route); g=await c.new_page(); E=[]; g.on('pageerror',lambda e:print('ERR',str(e)[:400])); g.on('console',lambda m:print('C',m.text[:300]) if m.type=='error' else None)
        st=lambda:g.evaluate('JSON.stringify([hdida.state(),hdida.S&&hdida.S.stack,document.querySelector("#price").textContent,document.querySelectorAll(".slab").length,Math.round(scrollY)])')
        await g.goto(U); await g.wait_for_timeout(5000); await g.screenshot(path='o/v0.png'); print('start',await st())
        await g.locator('#rack [data-k=p20]').tap(); await g.wait_for_timeout(60); await g.locator('#rack [data-k=p25]').tap(); await g.wait_for_timeout(3500); print('two quick taps',await st()); await g.screenshot(path='o/v1.png')
        await g.locator('#rack [data-k=p20]').tap(); await g.wait_for_timeout(40); await g.locator('#rack [data-k=p20]').tap(); await g.wait_for_timeout(3500); print('off and on',await st())
        await g.locator('#rack [data-k=p15]').tap(); await g.wait_for_timeout(3500); print('middle one off',await st())
        bx=await g.locator('#off').bounding_box(); X,Y=bx['x']+bx['width']/2,bx['y']+bx['height']/2; await g.touchscreen.tap(X,Y); await g.wait_for_timeout(3000); print('tap on the bar',await st()); await g.screenshot(path='o/v2.png')
        cd=await c.new_cdp_session(g); T=lambda t,x,y:cd.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[dict(x=x,y=y)] if t!='touchEnd' else []))
        await T('touchStart',X-60,Y)
        for i in range(12): await T('touchMove',X-60+i*12,Y); await g.wait_for_timeout(30)
        print('turn',await g.evaluate('hdida.S.az'),'scroll',await g.evaluate('scrollY')); await T('touchEnd',0,0); await g.wait_for_timeout(1500); print('back',await g.evaluate('hdida.S.az'))
        for q in range(3):
            await T('touchStart',200,640)
            for i in range(14): await T('touchMove',200,640-i*32); await g.wait_for_timeout(16)
            await T('touchEnd',0,0); await g.wait_for_timeout(900)
            if q==0: await g.screenshot(path='o/v3.png')
            print('swipe',await st(),await g.evaluate("getComputedStyle(document.querySelector('#card')).visibility"))
            if (await g.evaluate('hdida.state().pd'))>.99: break
        await g.evaluate("scrollTo({top:hdida.state().L,behavior:'instant'})"); await g.wait_for_timeout(1500); await g.locator('#time [data-m="12"]').tap(); await g.wait_for_timeout(200); await g.screenshot(path='o/v4.png'); print(urllib.parse.unquote(await g.locator('#go').get_attribute('href')))
        await g.locator('.row').nth(2).scroll_into_view_if_needed(); await g.locator('.row').nth(2).tap(); await g.locator('.row').nth(3).tap(); await g.wait_for_timeout(300); print('classes',await st(),await g.evaluate("[...document.querySelectorAll('.row')].map(r=>r.ariaPressed).join()")); await g.locator('#list .tick[data-k=p10]').scroll_into_view_if_needed(); await g.locator('#list .tick[data-k=p10]').tap(); await g.wait_for_timeout(200); await g.locator('.lang [data-l=fr]').evaluate('e=>e.click()'); print(urllib.parse.unquote(await g.locator('#go').get_attribute('href')))
        await g.locator('#lift').tap(); await g.wait_for_timeout(2500); print('back',await st()); await g.screenshot(path='o/v5.png'); await g.reload(); await g.wait_for_timeout(3000); print('reload',await st(),await g.evaluate('document.documentElement.lang')); await g.screenshot(path='o/v6.png'); await c.close()
        # keyboard, desktop
        c=await b.new_context(viewport=dict(width=1440,height=900)); await c.route(re.compile('^https://'),route); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:400])); await g.goto(U); await g.wait_for_timeout(3500)
        for i in range(12):
            await g.keyboard.press('Tab')
            if await g.evaluate("document.activeElement.dataset.k==='p25'"): break
        await g.keyboard.press('Enter'); await g.wait_for_timeout(2500); await g.screenshot(path='o/v7.png'); print('keyboard',await g.evaluate('JSON.stringify(hdida.state())')); await c.close()
        c=await b.new_context(viewport=dict(width=390,height=844),reduced_motion='reduce'); await c.route(re.compile('^https://'),route); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:400])); await g.goto(U); await g.wait_for_timeout(2500); await g.locator('#rack [data-k=p25]').click(); await g.wait_for_timeout(300); await g.screenshot(path='o/v8.png'); print('calm',await g.evaluate('JSON.stringify(hdida.state())')); await c.close(); await b.close()
        b=await p.chromium.launch(args=['--disable-gpu','--disable-webgl','--disable-3d-apis']); c=await b.new_context(viewport=dict(width=390,height=844)); await c.route(re.compile('^https://'),route); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:400])); await g.goto(U); await g.wait_for_timeout(2500); await g.locator('#rack [data-k=p25]').click(); await g.wait_for_timeout(300); await g.screenshot(path='o/v9.png'); await g.set_viewport_size(dict(width=1440,height=900)); await g.wait_for_timeout(400); await g.screenshot(path='o/v10.png'); await b.close()
asyncio.run(main())
