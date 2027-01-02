import sys,asyncio,io; sys.path.insert(0,'/home/claude/w'); from shot import *
IDS=['houma','rih','jbel','trab','sghir']
async def main():
    serve(8131)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); x=await b.new_context(viewport=dict(width=600,height=375),device_scale_factor=2); g=await x.new_page(); watch(g); await g.goto('http://127.0.0.1:8131/tools10/stills.html'); await g.evaluate('ready')
        for i,n in enumerate(IDS):
            await g.evaluate(f'shot({i},600,375)'); im=Image.open(io.BytesIO(await g.screenshot(omit_background=True))); im.resize((900,562),Image.LANCZOS).save(f'/home/claude/w/site/dawra/bike-{n}.webp',quality=84,method=6)
        y=await b.new_context(viewport=dict(width=1440,height=900)); g=await y.new_page(); watch(g); 
        import re,page
        await g.route(re.compile('^https://'),page.route); await g.add_init_script('self.still=1;self.clock="2027-01-02T09:00:00Z"'); await g.goto('http://127.0.0.1:8131/site/dawra/index.html#en'); await g.evaluate('dawra.ready')
        await g.add_style_tag(content='#stage>:not(canvas),header{visibility:hidden!important}')
        for i,n in enumerate(IDS):
            await g.evaluate('()=>{dawra.tick(.001);for(let i=0;i<200;i++)dawra.tick(.02);dawra.paint()}'); im=Image.open(io.BytesIO(await g.locator('#stage').screenshot())).convert('RGB'); im.save(f'/home/claude/w/site/dawra/still-{n}.webp',quality=80,method=6); await g.evaluate('dawra.roll(5.4)')
        await b.close()
asyncio.run(main())
