import asyncio, sys; from shot import *
async def main():
    serve(8311)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS); c = await b.new_context(viewport=dict(width=390, height=844), device_scale_factor=3, has_touch=True, is_mobile=True); g = await c.new_page(); g.on('pageerror', lambda e: print('ERR', str(e)[:500])); await g.goto('http://127.0.0.1:8311/site/lamaa/index.html#en'); await g.evaluate('lamaa.ready'); await g.wait_for_timeout(3500)
        print(await g.evaluate('''()=>{const S=lamaa.S,gl=S.gl,P=lamaa.P,o={};const q=new Uint8Array(4),t=(n,f)=>{const a=[];for(let i=0;i<14;i++){const b=performance.now();f(i);S.draw();gl.readPixels(0,0,1,1,6408,5121,q);a.push(performance.now()-b)}a.sort((x,y)=>x-y);o[n]=Math.round(a[7])};o.size=[gl.canvas.width,gl.canvas.height,S.dpr];t('stand',()=>{});t('wipe',i=>{lamaa.wipe(P.demo(i/14),P.demo((i+1)/14),.05);lamaa.step(.016)});t('foam',i=>{S.sweep=.2+i*.04});t('clean',()=>{S.sweep=1});return JSON.stringify(o)}''')); await b.close()
asyncio.run(main())
