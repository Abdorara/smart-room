import sys,asyncio,io,re,time; sys.path.insert(0,'/home/claude/w'); from shot import *; import page
async def main():
    serve(8133)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for mob in (1,0):
            x=await b.new_context(viewport=dict(width=390,height=844) if mob else dict(width=1280,height=800),device_scale_factor=1,has_touch=bool(mob),is_mobile=bool(mob)); g=await x.new_page(); watch(g); await g.route(re.compile('^https://cdn'),page.route); await g.goto('http://127.0.0.1:8133/site/dawra/index.html'); await g.evaluate('dawra.ready'); await g.wait_for_timeout(5000)
            st=lambda: g.evaluate('()=>[dawra.id,(dawra.S.s/5.4).toFixed(2),dawra.run.on,+dawra.S.th.toFixed(1),document.querySelector("#odo").textContent.trim(),dawra.vu,document.querySelector("#p1 h2").textContent].join(" | ")')
            print('mob' if mob else 'desk','start',await st())
            bx=await g.locator('#wheel').bounding_box(); cx,cy,r=bx['x']+bx['width']/2,bx['y']+bx['height']/2,bx['width']/2; print('wheel',[round(v) for v in (cx,cy,r)])
            cdp=await x.new_cdp_session(g)
            async def flick(x0,y0,x1,y1,n=6,ms=12):
                if mob:
                    await cdp.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=x0,y=y0)]))
                    for i in range(1,n+1): await cdp.send('Input.dispatchTouchEvent',dict(type='touchMove',touchPoints=[dict(x=x0+(x1-x0)*i/n,y=y0+(y1-y0)*i/n)])); await asyncio.sleep(ms/1000)
                    await cdp.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
                else:
                    await g.mouse.move(x0,y0); await g.mouse.down()
                    for i in range(1,n+1): await g.mouse.move(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n); await asyncio.sleep(ms/1000)
                    await g.mouse.up()
            await flick(cx-r*.5,cy-r*.7,cx+r*.6,cy-r*.6); await g.wait_for_timeout(6000); print('flick forward',await st())
            await flick(cx+r*.5,cy-r*.7,cx-r*.6,cy-r*.6); await g.wait_for_timeout(6000); print('flick back',await st())
            await flick(200,cy-r*1.6,120,cy-r*1.6,8,20); await g.wait_for_timeout(6000); print('drag wall left',await st())
            if mob: await g.touchscreen.tap(cx,cy-r*.6); await g.wait_for_timeout(60); await g.touchscreen.tap(cx,cy-r*.6)
            else: await g.mouse.click(cx,cy-r*.6); await g.mouse.click(cx,cy-r*.6)
            await g.wait_for_timeout(8000); print('two quick taps',await st())
            await g.locator('#tabs button').nth(2).click(); await g.wait_for_timeout(300); await g.locator('#tabs button').nth(4).click(); await g.wait_for_timeout(9000); print('tab jbel then sghir',await st())
            await g.locator('#wheel').focus(); await g.keyboard.press('ArrowRight'); await g.wait_for_timeout(6000); print('key',await st())
            if mob:
                y0=await g.evaluate('scrollY'); await flick(200,700,200,400,10,16); await g.wait_for_timeout(1500); print('scrolled by thumb on panel',await g.evaluate('scrollY')); await g.evaluate('scrollTo(0,0)'); await g.wait_for_timeout(900); await flick(200,300,205,120,10,16); await g.wait_for_timeout(1500); print('scrolled by thumb on the stage',await g.evaluate('scrollY'), await st())
            P=await g.evaluate('document.querySelector("#p1").offsetHeight'); await g.evaluate(f'scrollTo({{top:{P},behavior:"instant"}})'); await g.wait_for_timeout(2500); await g.evaluate('()=>{const r=document.querySelector("#tall");r.value=191;r.dispatchEvent(new Event("input",{bubbles:true}))}'); await g.wait_for_timeout(1500); print('tall',await g.evaluate('[dawra.S.lift.toFixed(3),document.querySelector(".fit").textContent,document.querySelector(".note").textContent,document.querySelector("#tape b").textContent].join(" | ")'))
            await g.evaluate(f'scrollTo({{top:{2*P},behavior:"instant"}})'); await g.wait_for_timeout(2000); await g.locator('#extras button').nth(1).click(); await g.wait_for_timeout(2500); print('extras',await g.evaluate('[JSON.stringify(dawra.S.acc),document.querySelector("#p3 .price").textContent].join(" | ")')); await g.locator('#p3 .add').click()
            await g.evaluate(f'scrollTo({{top:{3*P},behavior:"instant"}})'); await g.wait_for_timeout(2500); a=await g.evaluate('dawra.S.th'); await g.wait_for_timeout(800); print('hub turns',round(await g.evaluate('dawra.S.th')-a,2), await st())
            await g.locator('#jobs button').nth(2).click(); await g.evaluate('window.open=(u)=>{self.sentUrl=u}'); await g.locator('#send, form .go').first.click(); print('no name:',await g.evaluate('document.querySelector("#warn").textContent')); await g.fill('input[name=name]','Test'); await g.fill('input[name=note]','Front brake left'); await g.locator('#days button').nth(2).click(); await g.locator('#hours button').nth(1).click(); await g.locator('form .go').click(); print('sent:',await g.evaluate('self.sent')); print(await g.evaluate('self.sentUrl.slice(0,60)'))
            for l in ('fr','ar'): await g.locator(f'.lang button[data-l={l}]').click()
            print('lang',await g.evaluate('document.documentElement.dir+document.querySelector("#h-shop").textContent'))
            await x.close()
        # without 3D, and with reduced motion
        b2=await p.chromium.launch(args=['--disable-gpu','--disable-webgl','--disable-3d-apis']); g=await b2.new_page(viewport=dict(width=1280,height=800)); await g.route(re.compile('^https://cdn'),page.route); g.on('pageerror',lambda e: print('ERR2',e)); await g.goto('http://127.0.0.1:8133/site/dawra/index.html'); await g.evaluate('dawra.ready'); await g.locator('#tabs button').nth(1).click(); await g.wait_for_timeout(3500); print('no 3D',await g.evaluate('[dawra.id,document.querySelector("#flat").getAttribute("src"),document.querySelector("#flat").hidden].join()')); await g.screenshot(path='/home/claude/w/flat.png'); await b2.close()
        x=await b.new_context(viewport=dict(width=390,height=844),reduced_motion='reduce'); g=await x.new_page(); watch(g); await g.route(re.compile('^https://cdn'),page.route); await g.goto('http://127.0.0.1:8133/site/dawra/index.html'); await g.evaluate('dawra.ready'); await g.locator('#tabs button').nth(3).click(); await g.wait_for_timeout(600); print('calm',await g.evaluate('dawra.id+dawra.run.on')); await b.close()
asyncio.run(main())
