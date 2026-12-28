# real clicks and touches, not the still mode
import sys; sys.path.insert(0,'t')
from web import *
async def main():
    serve('site',8805)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        # phone, touch
        c=await b.new_context(viewport={'width':390,'height':700},has_touch=True,is_mobile=True,device_scale_factor=1); await cdn(c); pg=await c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:300])); pg.on('console',lambda m:er.append(m.text[:200]) if m.type=='error' else 0)
        await pg.goto('http://127.0.0.1:8805/index.html'); await pg.evaluate('khatwa.ready'); await pg.wait_for_timeout(9000); st=lambda:pg.evaluate("(()=>{const s=khatwa.state();return [s.open,s.sel,s.word,Object.entries(s.dress).filter(x=>x[1]!='chalk').map(x=>x.join(':')).join(' '),document.querySelector('#price').textContent]})()")
        print('after load',await st()); pt=await pg.evaluate("khatwa.shoe.pose(),khatwa.shoe.screen('sideL')"); print(pt); await pg.touchscreen.tap(*pt); await pg.wait_for_timeout(1500); print('tap saddle',await st())
        await pg.tap('#dyes [data-c=tomato]'); await pg.tap('#dyes [data-c=mint]'); await pg.wait_for_timeout(2500); print('two quick colours',await st()); await pg.tap('#parts [data-p=laces]'); await pg.tap('#dyes [data-c=volt]'); await pg.wait_for_timeout(2000); print('laces',await st()); await pg.tap('#join'); await pg.tap('#join'); await pg.tap('#join'); await pg.wait_for_timeout(4000); print('join x3',await st()); await pg.screenshot(path='t/l1.png')
        await pg.tap('#luck'); await pg.wait_for_timeout(5000); print('luck',await st()); await pg.screenshot(path='t/l2.png'); print('href',(await pg.get_attribute('#go','href'))[:400]); await pg.tap('#again'); await pg.wait_for_timeout(2500); print('again',await st())
        await pg.evaluate("document.querySelector('#rail').scrollIntoView()"); await pg.wait_for_timeout(1500); await pg.tap('#rail article:nth-child(3) button'); await pg.wait_for_timeout(5000); print('pair',await st(),await pg.evaluate('scrollY')); await pg.screenshot(path='t/l3.png'); 
        await pg.select_option('#sz','39'); print('size',await pg.evaluate("[document.querySelector('#eu').textContent,document.querySelector('#cm').value]")); await pg.fill('#nm','Lina'); await pg.wait_for_timeout(300); print('name', 'Lina' in __import__('urllib.parse',fromlist=['x']).unquote(await pg.get_attribute('#go2','href')))
        print('errors',er); await c.close()
        # computer, mouse and keyboard
        c=await b.new_context(viewport={'width':1200,'height':760}); await cdn(c); pg=await c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:300])); await pg.goto('http://127.0.0.1:8805/index.html#fr'); await pg.evaluate('khatwa.ready'); await pg.wait_for_timeout(9000); print('desktop',await st())
        pt=await pg.evaluate("khatwa.shoe.screen('collar')"); await pg.mouse.move(*pt); await pg.wait_for_timeout(2500); print('tip',await pg.evaluate("[document.querySelector('#tip').className,document.querySelector('#tip').textContent]")); await pg.mouse.click(*pt); await pg.wait_for_timeout(2500); print('click lining',await st()); y=await pg.evaluate('khatwa.shoe.S.yaw'); await pg.mouse.move(600,360); await pg.mouse.down(); await pg.mouse.move(760,362,steps=6); await pg.mouse.up(); await pg.wait_for_timeout(800); print('drag',y,await pg.evaluate('khatwa.shoe.S.yaw')); await pg.focus('#dyes button'); await pg.keyboard.press('ArrowRight'); await pg.keyboard.press('ArrowRight'); await pg.wait_for_timeout(2000); print('keys',await st()); await pg.screenshot(path='t/l4.png'); print('errors',er); await c.close()
        await b.close()
asyncio.run(main())
