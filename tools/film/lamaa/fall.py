import asyncio, io; from shot import *; from PIL import Image
async def main():
    serve(8330)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        for n, vw, vh, w, h in (('phone', 390, 844, 1000, 1852), ('desk', 1440, 900, 1760, 1100)):
            c = await b.new_context(viewport=dict(width=vw, height=vh)); g = await c.new_page(); await g.add_init_script('self.still=1;self.dprStill=1'); await g.goto('http://127.0.0.1:8330/site/lamaa/index.html#en'); await g.evaluate('lamaa.ready')
            for k in ('dirty', 'clean'):
                d = await g.evaluate('''([w,h,k])=>{const S=lamaa.S;if(k==="clean"){lamaa.all();for(let i=0;i<120;i++)lamaa.step(.05)}const f=S.fit.slice(),v=S.wfit.slice(),b=S.band,s=w/f[2],W=S.W,H=S.H;S.band=0;S.fit=[0,0,w,h];S.wfit=[(v[0]-f[0])*s,(v[1]-f[1])*s,v[2]*s,v[3]*s];S.size(w,h,1);S.draw();const u=S.gl.canvas.toDataURL("image/png");S.fit=f;S.wfit=v;S.band=b;S.size(W,H,1);return u}''', [w, h, k])
                import base64; Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB').save(f'../site/lamaa/{n}-{k}.webp', quality=74, method=6)
            await c.close()
        c = await b.new_context(viewport=dict(width=900, height=900)); g = await c.new_page(); await g.add_init_script('self.still=1;self.dprStill=1'); await g.goto('http://127.0.0.1:8330/site/lamaa/index.html#en'); await g.evaluate('lamaa.ready'); await g.evaluate('lamaa.rear()'); d = await g.evaluate('''()=>{const R=lamaa.R;R.fit=[0,0,1400,1400];R.size(1400,1400,1);R.draw();return R.gl.canvas.toDataURL("image/png")}'''); import base64; Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB').crop((0, 100, 1400, 1200)).save('../site/lamaa/rear-still.webp', quality=72, method=6)
        await b.close()
asyncio.run(main())
