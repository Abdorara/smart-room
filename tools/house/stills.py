import asyncio,re,base64
from playwright.async_api import async_playwright
from shot import ARGS,serve,route
async def main():
    serve(8531)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport={'width':1300,'height':900}); pg=await c.new_page(); await pg.route(re.compile('^https://'),route); await pg.add_init_script('self.still=1.2'); await pg.goto('http://127.0.0.1:8531/'); await pg.evaluate('sakna.ready')
        for s in('house','roof','first','ground'):
            await pg.evaluate("s=>{sakna.setLang('en');sakna.open(s);sakna.setHour(10.5);sakna.tick(5);sakna.paint()}",s); d=await pg.evaluate("document.querySelector('#gl').toDataURL('image/png')"); open(f'st_{s}.png','wb').write(base64.b64decode(d.split(',')[1]))
        await b.close()
asyncio.run(main())
