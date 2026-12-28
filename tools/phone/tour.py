import asyncio,sys; sys.path.insert(0,'/home/claude/work')
from shot import *
async def main():
    serve('/home/claude/work/perf/new',8880)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); out=[]
        async def new(s,wait=7000):
            c=await b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,has_touch=True,is_mobile=True); await cdn(c); await c.route('https://fonts.g*/**',lambda r:r.abort()); g=await c.new_page(); g.on('pageerror',lambda e:print(s,'ERR',str(e)[:200])); g.on('console',lambda m:print(s,'LOG',m.text[:200]) if m.type=='error' and 'fonts' not in m.text and 'ERR_FAILED' not in m.text else None); await g.goto(f'http://127.0.0.1:8880/{s}/index.html#en'); await g.wait_for_timeout(wait); return c,g
        async def snap(g,n): await g.screenshot(path=f'fl-{n}.png'); out.append(n)
        async def drag(c,g,a,bb,n=10,hold=60):
            cd=await c.new_cdp_session(g); await cd.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=a[0],y=a[1])]))
            for k in range(1,n+1): await cd.send('Input.dispatchTouchEvent',dict(type='touchMove',touchPoints=[dict(x=a[0]+(bb[0]-a[0])*k/n,y=a[1]+(bb[1]-a[1])*k/n)])); await g.wait_for_timeout(hold)
            return cd
        end=lambda cd:cd.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
        c,g=await new('sakna'); await g.tap('#floors button[data-p=first]'); await g.wait_for_timeout(9000); await snap(g,'sakna1'); await g.evaluate("(e=>{e.value=21;e.dispatchEvent(new Event('input'))})(document.querySelector('#hr'))"); await g.wait_for_timeout(8000); await snap(g,'sakna2'); await c.close()
        c,g=await new('khatwa',12000); await g.evaluate("khatwa.pick&&0"); bt=g.locator('button:has-text("Surprise me")').first; await bt.tap(); await g.wait_for_timeout(8000); await snap(g,'khatwa1'); await g.evaluate('khatwa.setOpen(false)'); await g.wait_for_timeout(12000); await snap(g,'khatwa2'); await c.close()
        c,g=await new('tira-tira'); r=await g.evaluate("(r=>[r.left+r.width*.62,r.top+r.height*.62])(document.querySelector('#s1').getBoundingClientRect())"); cd=await drag(c,g,r,(r[0]+30,r[1]+150),12,160); await g.wait_for_timeout(1500); await snap(g,'tira1'); await end(cd); await g.wait_for_timeout(3000); await snap(g,'tira2'); await c.close()
        c,g=await new('bab-nouar'); cd=await drag(c,g,(195,330),(330,330)); await end(cd); await g.wait_for_timeout(3000); await snap(g,'bab1'); await g.evaluate("document.querySelector('#pick button').click()"); await g.wait_for_timeout(5000); await snap(g,'bab2'); await c.close()
        c,g=await new('chouf'); await g.locator('text=Put them on').first.tap(); await g.wait_for_timeout(6000); await snap(g,'chouf1'); await g.evaluate('scrollTo(0,850)'); await g.wait_for_timeout(5000); await snap(g,'chouf2'); await c.close()
        c,g=await new('asra'); await g.evaluate('scrollTo(0,900)'); await g.wait_for_timeout(6000); await snap(g,'asra1'); await g.evaluate('scrollTo(0,1900)'); await g.wait_for_timeout(9000); await snap(g,'asra2'); await c.close()
        c,g=await new('nawat'); await g.evaluate('scrollTo(0,1500)'); await g.wait_for_timeout(2500); await snap(g,'nawat1'); await g.evaluate("scrollTo(0,document.querySelector('#roast').offsetTop+900)"); await g.wait_for_timeout(4000); await snap(g,'nawat2'); await c.close()
        c,g=await new('karmousa'); await g.evaluate("karmousa.pick('pistachio')"); await g.wait_for_timeout(900); await snap(g,'karm1'); await g.wait_for_timeout(3500); await snap(g,'karm2'); await c.close()
        c,g=await new('sniwa',9000); await g.tap('#auto'); await g.wait_for_function('sniwa.box.shut===2',timeout=120000); await g.fill('#who','Yemma'); await g.wait_for_timeout(5000); await snap(g,'sniwa1'); await g.tap('#open'); await g.wait_for_timeout(5000); await snap(g,'sniwa2'); await c.close(); await b.close()
    from PIL import Image
    O=Image.new('RGB',(len(out)//2*220,960)); [O.paste(Image.open(f'fl-{n}.png').convert('RGB').resize((220,476)),((i%(len(out)//2))*220,(i//(len(out)//2))*480)) for i,n in enumerate(out)]; O.save('flow.jpg',quality=90); print(out)
asyncio.run(main())
