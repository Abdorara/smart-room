import asyncio,re; from t import *; from PIL import Image
async def main():
    serve(8200)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=1080,height=1080)); await c.route(re.compile('^https://'),route); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:500])); await g.goto('http://127.0.0.1:8200/thumbs.html'); await g.wait_for_function('self.ok')
        for k in ('base','p20','p25','p15','p10','p5'):
            await g.evaluate('k=>plate(k)',k); await g.screenshot(path=f'o/pl-{k}.png',omit_background=True); im=Image.open(f'o/pl-{k}.png')
            im.resize((360,360),Image.LANCZOS).save(f'site/hdida/plate-{k}.webp',quality=86)
            await g.evaluate('k=>stil(k)',k); await g.screenshot(path=f'o/st-{k}.png',omit_background=True); Image.open(f'o/st-{k}.png').resize((900,900),Image.LANCZOS).save(f'site/hdida/still-{k}.webp',quality=84)
        await b.close()
asyncio.run(main())
