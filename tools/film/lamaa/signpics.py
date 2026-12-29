import asyncio, io, base64; from shot import *; from PIL import Image
async def main():
    serve(8351)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS); c = await b.new_context(viewport=dict(width=390, height=844)); g = await c.new_page(); await g.add_init_script('self.still=1;self.dprStill=1'); await g.goto('http://127.0.0.1:8351/site/lamaa/index.html#en'); await g.evaluate('lamaa.ready')
        for k in ('dirty', 'clean'):
            d = await g.evaluate('''k=>{const S=lamaa.S;if(k==="clean"){lamaa.all();for(let i=0;i<120;i++)lamaa.step(.05)}else{S.wipeAll()}const f=S.fit;S.band=0;S.letter=0;S.fit=[-10,-690,1364,2526];S.size(1344,1200,1);S.draw();const u=S.gl.canvas.toDataURL("image/png");S.fit=f;return u}''', k); Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB').save(f'sign-{k}.jpg', quality=93)
        await b.close()
asyncio.run(main())
