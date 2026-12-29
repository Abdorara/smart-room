import asyncio, io; from shot import *; from PIL import Image
async def main():
    serve(8331)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        for n, w, h, k, o in (('d', 1440, 900, 1.2, (1200, 750)), ('m', 390, 800, 2, (468, 960))):
            c = await b.new_context(viewport=dict(width=w, height=h), device_scale_factor=k); g = await c.new_page(); await g.add_init_script(f'self.still=1;self.dprStill={k}'); await g.goto('http://127.0.0.1:8331/site/lamaa/index.html#en'); await g.evaluate('lamaa.ready'); await g.evaluate('()=>{lamaa.all();lamaa.S.done=[0,0,0,0];for(let i=0;i<%d;i++){lamaa.S.done=[0,0,0,0];lamaa.step(.05)}lamaa.S.draw()}' % (20 if n == 'd' else 15)); await g.wait_for_timeout(500); im = Image.open(io.BytesIO(await g.screenshot())).convert('RGB'); im.resize(o, Image.LANCZOS).save(f'o/lamaa-{n}.jpg', quality=88); await c.close()
        await b.close()
asyncio.run(main())
