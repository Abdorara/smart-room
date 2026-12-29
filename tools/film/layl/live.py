import asyncio,urllib.parse
from playwright.async_api import async_playwright
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
U='http://127.0.0.1:8123/site/layl-abyad/index.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,has_touch=True,is_mobile=True); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:300]))
        await g.goto(U); await g.wait_for_timeout(5000); await g.screenshot(path='v0.png'); print('start',await g.evaluate('[layl.state().id,layl.E.S.tw.toFixed(1),document.querySelector("#hint").className]'))
        bx=await g.locator('#pump').bounding_box(); X,Y=bx['x']+bx['width']/2,bx['y']+bx['height']/2
        await g.touchscreen.tap(X,Y); await g.wait_for_timeout(120); await g.touchscreen.tap(X,Y); await g.wait_for_timeout(200); print('two taps tw',await g.evaluate('layl.E.S.tw'))
        cd=await c.new_cdp_session(g); s0=await g.evaluate('layl.E.S.rot[0]'); T=lambda t,x,y:cd.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[dict(x=x,y=y)] if t!='touchEnd' else []))
        await T('touchStart',X-60,Y)
        for i in range(12): await T('touchMove',X-60+i*12,Y); await g.wait_for_timeout(30)
        await T('touchEnd',0,0); await g.wait_for_timeout(900); print('spin',s0,await g.evaluate('layl.E.S.rot[0]'),'scroll',await g.evaluate('scrollY'))
        for k in ('nada','qamra'): await g.locator(f'#hours [data-id={k}]').tap(); await g.wait_for_timeout(150)
        await g.wait_for_timeout(3500); await g.screenshot(path='v1.png'); await g.locator('.sizes [data-ml="100"]').tap(); await g.locator('#keep').tap(); await g.locator('#keep').tap(); await g.wait_for_timeout(300)
        print(await g.evaluate('[JSON.stringify(layl.state().bag),document.querySelector("#count").textContent,document.querySelector("#keep").textContent]')); print(urllib.parse.unquote(await g.locator('#go').get_attribute('href')))
        await T('touchStart',200,600)
        for i in range(14): await T('touchMove',200,600-i*32); await g.wait_for_timeout(16)
        await T('touchEnd',0,0); await g.wait_for_timeout(700); print('swipe on the bottle scrolls',await g.evaluate('scrollY'))
        await g.locator('#nada .go').scroll_into_view_if_needed(); await g.locator('#nada .go').tap(); await g.wait_for_timeout(2500); print('spray from row',await g.evaluate('[layl.state().id,scrollY]'))
        await g.locator('#five').scroll_into_view_if_needed(); await g.locator('#five').tap(); await g.locator('.lang [data-l=fr]').evaluate('e=>e.click()'); await g.wait_for_timeout(300); print(urllib.parse.unquote(await g.locator('#go2').get_attribute('href'))); await g.locator('.q button').first.tap(); await g.locator('.q button').first.tap(); print(await g.evaluate('JSON.stringify(layl.state().bag)'))
        await g.reload(); await g.wait_for_timeout(1500); print('after reload',await g.evaluate('[document.documentElement.lang,JSON.stringify(layl.state().bag)]')); await c.close()
        # reduced motion
        c=await b.new_context(viewport=dict(width=390,height=844),device_scale_factor=1,reduced_motion='reduce'); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:300])); await g.goto(U); await g.wait_for_timeout(4000); await g.locator('#hours [data-id=fjer]').click(); await g.wait_for_timeout(4000); await g.screenshot(path='v2.png'); await c.close()
        # keyboard
        c=await b.new_context(viewport=dict(width=1100,height=760)); g=await c.new_page(); await g.goto(U+'#ar'); await g.wait_for_timeout(2500)
        o=[]
        for i in range(14): await g.keyboard.press('Tab'); o.append(await g.evaluate('document.activeElement.id||document.activeElement.dataset.id||document.activeElement.textContent.trim().slice(0,12)'))
        print(o); await g.focus('#hours [aria-checked=true]'); await g.keyboard.press('ArrowLeft'); print(await g.evaluate('[layl.state().id,document.activeElement.dataset.id]')); await b.close()
        b=await p.chromium.launch(args=['--disable-gpu','--disable-webgl','--disable-3d-apis','--disable-webgl2']); 
        for i,(w,h) in enumerate(((390,844),(1440,900))):
            g=await b.new_page(viewport=dict(width=w,height=h)); g.on('pageerror',lambda e:print('ERR',str(e)[:300])); await g.goto(U); await g.wait_for_timeout(1500); await g.locator('#hours [data-id=qamra]').click(); await g.wait_for_timeout(900); await g.screenshot(path=f'v{3+i}.png')
        await b.close()
asyncio.run(main())
