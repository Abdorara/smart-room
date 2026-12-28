import asyncio
from shot import *
async def main():
    serve('/home/claude/work',8320)
    async with async_playwright() as p:
        br=await p.chromium.launch(args=ARGS); ctx=await br.new_context(viewport={'width':900,'height':600}); await cdn(ctx); pg=await ctx.new_page(); pg.on('pageerror',lambda e:print('ERR',e))
        await pg.goto('http://127.0.0.1:8320/site/index.html'); await pg.evaluate('asra.ready'); await pg.wait_for_timeout(300)
        st=lambda: pg.evaluate('(()=>{const s=asra.state();return [Math.round(s.raw),Math.round(s.vis),s.segs.map(x=>x.f).join()]})()')
        for _ in range(6): await pg.mouse.wheel(0,100); await pg.wait_for_timeout(120)
        await pg.wait_for_timeout(500); print('wheel',await st())
        await pg.click('nav a[href="#bottles"]'); await pg.wait_for_timeout(500); await pg.mouse.wheel(0,-200); await pg.wait_for_timeout(300); print('went to the bottles',await st(), await pg.evaluate('scrollY'))
        await pg.evaluate('scrollBy(0,-1500)'); await pg.wait_for_timeout(700); print('back in the glass',await st())
        await pg.evaluate("scrollTo(0,document.querySelector('#order').offsetTop)"); await pg.wait_for_timeout(300); await pg.click('#go2'); await pg.wait_for_timeout(600); print('squeeze a glass first',await st(),await pg.evaluate('scrollY'))
        for f in ('moro','lemon','orange','ruby','lime'): await pg.click(f'#pick button[data-f={f}]'); await pg.wait_for_timeout(90); await pg.mouse.wheel(0,160); await pg.wait_for_timeout(350)
        await pg.wait_for_timeout(500); print('all five',await st(),await pg.evaluate("document.querySelector('#what').textContent"))
        await pg.click('.sizes button[data-ml="1000"]') if await pg.is_visible('.sizes') else None; await pg.wait_for_timeout(6000); print('1 L',await st())
        for _ in range(40): await pg.mouse.wheel(0,-120); await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(700); print('drunk',await st())
        await br.close()
asyncio.run(main())
