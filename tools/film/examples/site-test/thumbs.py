import asyncio
from shot import *
import cv2
async def main():
    serve('/home/claude/work',8310)
    async with async_playwright() as p:
        br=await p.chromium.launch(args=ARGS)
        for (w,h,W,H,n) in [(1440,900,1200,750,'d'),(390,800,468,960,'m')]:
            ctx=await br.new_context(viewport={'width':w,'height':h},device_scale_factor=2); await cdn(ctx); pg=await ctx.new_page(); await pg.add_init_script('self.still=2'); await pg.goto('http://127.0.0.1:8310/site/index.html#en'); await pg.evaluate('asra.ready'); await pg.add_style_tag(content='*{transition:none!important}')
            await pg.evaluate('asra.tick(1);asra.raw(180);asra.tick(1.2);for(let i=0;i<30;i++){asra.raw(180+90*(1-Math.pow(1-Math.min(1,i/30*.29),1.75)));asra.tick(1/100)};asra.paint()'); await pg.wait_for_timeout(300); await pg.evaluate('asra.paint()'); await pg.screenshot(path=f'out/th-{n}.png')
            im=cv2.imread(f'out/th-{n}.png'); cv2.imwrite(f'out/asra-{n}.jpg',cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA),[1,86])
        await br.close()
asyncio.run(main())
