import asyncio,sys,urllib.parse; sys.path.insert(0,'/home/claude/work')
from shot import *
async def go():
    serve('/home/claude/work/sn/site',8570)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        async def new(w,h,touch=False,calm=False,lang='en',path=''):
            c=await b.new_context(viewport=dict(width=w,height=h),has_touch=touch,is_mobile=touch,reduced_motion='reduce' if calm else 'no-preference'); await cdn(c); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:print('LOG',m.text) if m.type=='error' else None); await g.goto(f'http://127.0.0.1:8570/sniwa/index.html#{lang}'); await g.evaluate('sniwa.ready'); return c,g
        async def until(g,js,t=60): 
            try: await g.wait_for_function(js,timeout=t*1000)
            except Exception as e: print('  TIMEOUT',js, await g.evaluate('[sniwa.cur,sniwa.want,sniwa.box&&sniwa.box.shut,scrollY]'))
        ok=lambda n,v:print(('ok   ' if v else 'FAIL ')+n)
        c,g=await new(1000,640); step=await g.evaluate('Math.round(document.querySelector("#pin").clientHeight*.2)')
        await g.mouse.move(500,300); await g.mouse.wheel(0,step*3); await until(g,'sniwa.cur===3'); ok('wheel puts three',await g.evaluate('sniwa.cur')==3)
        x,y=await g.evaluate('sniwa.box.screen(sniwa.box.view.hand)'); await g.mouse.click(x,y); await until(g,'sniwa.cur===4'); ok('tap on the sweet in the air',await g.evaluate('sniwa.cur')==4)
        await g.click('#pick button[data-k=tcharek]'); await g.mouse.click(x,y); await until(g,'sniwa.cur===5'); ok('picked sweet goes in',await g.evaluate('sniwa.kinds[4]')=='tcharek')
        q=await g.evaluate('''(()=>{for(let y=0;y<640;y+=6)for(let x=0;x<1000;x+=6)if(sniwa.box.at(x,y)===0)return [x+18,y+18]})()'''); k0=await g.evaluate('sniwa.kinds[0]'); await g.mouse.click(*q); await g.wait_for_timeout(300); ok(f'tap on a piece swaps it ({k0} -> {await g.evaluate("sniwa.kinds[0]")})',await g.evaluate('sniwa.kinds[0]')!=k0 and await g.evaluate('sniwa.cur')==5)
        await g.click('#back'); await until(g,'sniwa.cur===4'); ok('take one out',True)
        await g.click('#auto'); await until(g,'sniwa.cur===12',90); await until(g,'sniwa.box.shut===2',90); ok('fills and closes itself',await g.evaluate('sniwa.box.shut')==2)
        await g.fill('#who','Yemma <3'); await g.wait_for_timeout(700); u=urllib.parse.unquote(await g.get_attribute('#go','href')); print(u)
        await g.screenshot(path='live0.png'); await g.click('#open'); await until(g,'sniwa.cur===11&&sniwa.box.shut===0'); ok('opens again',await g.evaluate('sniwa.cur')==11)
        await g.evaluate('scrollTo(0,0)'); await until(g,'sniwa.cur===0'); ok('scroll back empties it',await g.evaluate('sniwa.cur')==0)
        await g.evaluate(f'scrollTo(0,{step*7})'); await until(g,'sniwa.cur===7'); await g.reload(); await g.evaluate('sniwa.ready'); await g.wait_for_timeout(500); print('after reload',await g.evaluate('[sniwa.cur,sniwa.want,scrollY]'))
        await g.evaluate('document.querySelector("#sweets").scrollIntoView()'); await until(g,'sniwa.cur===12',90); await g.wait_for_timeout(400); s0=await g.evaluate('scrollY'); await g.click('#tiles article:nth-child(5) button'); await g.wait_for_timeout(1500); print('tile button',s0,await g.evaluate('[scrollY,sniwa.cur,sniwa.want,sniwa.kinds.join()]')); await until(g,'sniwa.kinds[11]==="dziriette"&&sniwa.cur===12'); ok('tile button puts it in',await g.evaluate('sniwa.kinds[11]')=='dziriette')
        await g.click('.lang button[data-l=ar]'); await g.wait_for_timeout(300); ok('arabic',await g.evaluate('document.documentElement.dir')=='rtl'); await g.screenshot(path='live1.png'); await c.close()
        # keyboard
        c,g=await new(1000,640); await g.focus('#drop'); await g.keyboard.press('Enter'); await until(g,'sniwa.cur===1'); await g.keyboard.press('Space'); await until(g,'sniwa.cur===2'); ok('keyboard drops',await g.evaluate('sniwa.cur')==2); await g.focus('#pick button'); await g.keyboard.press('ArrowDown'); ok('arrows choose',await g.evaluate('document.activeElement.dataset.k')=='makroud'); await c.close()
        # phone with real touches
        c,g=await new(390,844,True); x,y=await g.evaluate('sniwa.box.screen(sniwa.box.view.hand)'); await g.touchscreen.tap(x,y); await until(g,'sniwa.cur===1'); ok('phone tap',await g.evaluate('sniwa.cur')==1); await g.tap('#pick button[data-k=mkhabez]'); await g.touchscreen.tap(x,y); await until(g,'sniwa.cur===2'); ok('phone pick',await g.evaluate('sniwa.kinds[1]')=='mkhabez'); await g.tap('#auto'); await until(g,'sniwa.box.shut===2',120); ok('phone fills and closes',True); await g.screenshot(path='live2.png'); await c.close()
        c,g=await new(390,844,True,True); await g.tap('#auto'); await until(g,'sniwa.box.shut===2',120); ok('less movement still works',True); await c.close(); await b.close()
        b=await p.chromium.launch(args=['--disable-gpu','--disable-webgl','--disable-3d-apis']); 
        for w,h,n in ((1200,750,3),(390,844,4)):
            c=await b.new_context(viewport=dict(width=w,height=h)); await cdn(c); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); await g.goto('http://127.0.0.1:8570/sniwa/index.html#en'); await g.evaluate('sniwa.ready'); await g.evaluate(f'scrollTo(0,{h*.2*5})'); await g.wait_for_timeout(2500); print('no 3D',await g.evaluate('sniwa.cur')); await g.screenshot(path=f'live{n}.png'); await c.close()
        await b.close()
asyncio.run(go())
