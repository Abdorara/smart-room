import asyncio
from shot import *
async def main():
    serve('/home/claude/work',8303)
    async with async_playwright() as p:
        br=await p.chromium.launch(args=ARGS)
        ctx=await br.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True,is_mobile=True); await cdn(ctx); pg=await ctx.new_page()
        pg.on('pageerror',lambda e:print('ERR',e)); pg.on('console',lambda m:print(m.type,m.text[:300]) if m.type=='error' else None)
        await pg.goto('http://127.0.0.1:8303/site/index.html'); await pg.evaluate('asra.ready'); await pg.wait_for_timeout(800)
        print('start',await pg.evaluate('asra.state()'))
        print('cpu ms per frame of JS', await pg.evaluate('''()=>{const g=asra.glass;const t=performance.now();for(let i=0;i<60;i++)asra.tick(1/60);return (performance.now()-t)/60}'''))
        c=await ctx.new_cdp_session(pg)
        async def swipe(y0,y1,ms=260,x=195):
            await c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y0}]})
            for i in range(1,9):
                await c.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':y0+(y1-y0)*i/8}]}); await pg.wait_for_timeout(ms//8)
            await c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        await swipe(600,250); await swipe(600,250); await pg.wait_for_timeout(900); s=await pg.evaluate('asra.state()'); print('after 2 swipes',s['raw'],s['vis'],s['parts'])
        await pg.tap('#pick button[data-f=lemon]'); await pg.wait_for_timeout(60); await pg.tap('#pick button[data-f=lime]'); await pg.wait_for_timeout(1200); s=await pg.evaluate('asra.state()'); print('two quick picks',s['segs'],s['vis'])
        await swipe(600,300); await pg.wait_for_timeout(900); print('lime on top',(await pg.evaluate('asra.state()'))['parts'])
        await swipe(250,600); await swipe(250,600); await pg.wait_for_timeout(900); s=await pg.evaluate('asra.state()'); print('drink',s['vis'],s['parts'])
        await pg.tap('#go') if False else None
        print('go',await pg.evaluate("[document.querySelector('#go').textContent,decodeURIComponent(document.querySelector('#go').href),document.querySelector('#keep').hidden]"))
        await pg.evaluate('asra.to(0)'); await pg.wait_for_timeout(400); print('go0',await pg.evaluate("[document.querySelector('#go').textContent,document.querySelector('#go').getAttribute('href')]"))
        await pg.tap('#go'); await pg.wait_for_timeout(3600); print('auto',(await pg.evaluate('asra.state()'))['vis'])
        await pg.tap('#keep'); await pg.tap('#keep'); await pg.wait_for_timeout(400); print('crate',await pg.evaluate("[document.querySelector('#count').textContent,document.querySelector('#items').innerText,document.querySelector('#total').textContent,decodeURIComponent(document.querySelector('#go2').href)]"))
        # hold on the fruit
        v0=(await pg.evaluate('asra.state()'))['vis']; b=await pg.evaluate("(()=>{const r=document.querySelector('#press').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
        await c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':b[0],'y':b[1]}]}); await pg.wait_for_timeout(1500); await c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); await pg.wait_for_timeout(500); print('hold',v0,(await pg.evaluate('asra.state()'))['vis'])
        await pg.evaluate("document.querySelector('#shelf').scrollIntoView()"); await pg.wait_for_timeout(500); await pg.tap('#shelf article:nth-child(1) button'); print(await pg.evaluate("document.querySelector('#items').innerText"))
        await pg.evaluate("document.querySelector('#rows article:nth-child(3) button').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300); await pg.tap('#rows article:nth-child(3) button'); await pg.wait_for_timeout(3200); s=await pg.evaluate('asra.state()'); print('squeeze this ruby',s['parts'],await pg.evaluate('scrollY'))
        await pg.tap('.lang button[data-l=fr]'); await pg.wait_for_timeout(500); await pg.screenshot(path='out/live-fr.jpg',type='jpeg',quality=85)
        await pg.reload(); await pg.evaluate('asra.ready'); await pg.wait_for_timeout(400); print('again',await pg.evaluate("[document.documentElement.lang,document.querySelector('#count').textContent]"))
        await ctx.close()
        # keyboard and reduced motion on a computer
        ctx=await br.new_context(viewport={'width':1280,'height':720},reduced_motion='reduce'); await cdn(ctx); pg=await ctx.new_page(); pg.on('pageerror',lambda e:print('ERR',e))
        await pg.goto('http://127.0.0.1:8303/site/index.html'); await pg.evaluate('asra.ready'); await pg.wait_for_timeout(500)
        await pg.focus('#pick button'); await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(300); await pg.click('.sizes button[data-ml="500"]'); await pg.wait_for_timeout(700); s=await pg.evaluate('asra.state()'); print('reduced',s['segs'],s['vis'])
        await pg.focus('#press'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(500); print('enter on fruit',(await pg.evaluate('asra.state()'))['vis']); await pg.screenshot(path='out/live-reduced.jpg',type='jpeg',quality=85)
        await pg.mouse.wheel(0,400); await pg.wait_for_timeout(500); print('wheel',(await pg.evaluate('asra.state()'))['vis'])
        await br.close()
        # no 3D at all
        br=await p.chromium.launch(args=['--disable-gpu','--disable-webgl','--disable-3d-apis'])
        for w,h in ((1280,720),(390,844)):
            ctx=await br.new_context(viewport={'width':w,'height':h}); await cdn(ctx); pg=await ctx.new_page(); pg.on('pageerror',lambda e:print('ERR',e))
            await pg.goto('http://127.0.0.1:8303/site/index.html'); await pg.evaluate('asra.ready'); await pg.wait_for_timeout(300); await pg.evaluate('asra.pour(400,.8)'); await pg.wait_for_timeout(1500); print('flat',(await pg.evaluate('asra.state()'))['flat'],(await pg.evaluate('asra.state()'))['vis']); await pg.screenshot(path=f'out/flat-{w}.jpg',type='jpeg',quality=85)
        await br.close()
asyncio.run(main())
