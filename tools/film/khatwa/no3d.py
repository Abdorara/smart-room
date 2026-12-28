import sys; sys.path.insert(0,'t')
from web import *
async def main():
    serve('site',8806)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--disable-gpu','--disable-webgl','--disable-3d-apis'])
        for i,(w,h) in enumerate(((390,844),(1440,900),(1240,800))):
            c=await b.new_context(viewport={'width':w,'height':h}); await cdn(c); pg=await c.new_page(); pg.on('pageerror',lambda e:print('ERR',str(e)[:300])); await pg.goto('http://127.0.0.1:8806/index.html'); await pg.evaluate('khatwa.ready'); await pg.wait_for_timeout(1200)
            await pg.click('#parts [data-p=saddle]'); await pg.click('#dyes [data-c=tomato]'); await pg.click('#parts [data-p=toe]'); await pg.click('#dyes [data-c=bubble]'); await pg.click('#parts [data-p=laces]'); await pg.click('#dyes [data-c=volt]'); await pg.wait_for_timeout(1300); await pg.screenshot(path=f't/n{i}.png'); await c.close()
        await b.close()
asyncio.run(main())
