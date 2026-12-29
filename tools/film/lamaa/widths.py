import asyncio, sys; from shot import *
async def main():
    serve(8306)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        for w, h in ((360, 640), (390, 844), (820, 1180), (1024, 700), (1440, 900)):
            for l in ('en', 'fr', 'ar'):
                c = await b.new_context(viewport=dict(width=w, height=h)); g = await c.new_page(); g.on('pageerror', lambda e: print('ERR', str(e)[:300])); await g.add_init_script('self.still=1;self.dprStill=1'); await g.goto(f'http://127.0.0.1:8306/site/lamaa/index.html#{l}'); await g.evaluate('lamaa.ready'); await g.evaluate('()=>{lamaa.all();lamaa.toggle("inside");for(let i=0;i<60;i++)lamaa.step(.05);lamaa.S.draw()}')
                r = await g.evaluate('''()=>{const o=[],W=innerWidth;for(const e of document.querySelectorAll('main button,main a,main b,main h2,main h3,main p,main dd,main dt,main span')){const r=e.getBoundingClientRect(),s=getComputedStyle(e);if(!r.width||e.closest('.vh'))continue;if(r.left<-1||r.right>W+1)o.push(e.tagName+'#'+e.id+' '+e.textContent.slice(0,20)+' '+Math.round(r.left)+'-'+Math.round(r.right));if(e.scrollWidth>e.clientWidth+2&&s.display!=='inline')o.push('over '+e.tagName+' '+e.textContent.slice(0,24));if(parseFloat(s.fontSize)<14&&e.children.length===0)o.push('small '+e.textContent.slice(0,16)+s.fontSize)}return [document.documentElement.scrollWidth-W,document.querySelector('#dock').offsetHeight,document.querySelector('#pin').clientHeight,o.slice(0,8)]}'''); print(w, l, r)
                if w in (360, 1024) or (w == 820 and l == 'ar') or (w == 1440 and l == 'ar'): await g.screenshot(path=f'o/z-{w}-{l}.png')
                await c.close()
        await b.close()
asyncio.run(main())
