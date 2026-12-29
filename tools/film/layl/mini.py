import asyncio,io
from playwright.async_api import async_playwright
from PIL import Image,ImageFilter
import numpy as np
IDS=['ghroub','samar','qamra','nada','fjer']; ROT=[.62,.30,.0,-.34,-.66]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=await b.new_page(viewport=dict(width=1040,height=1520)); g.on('pageerror',lambda e:print('ERR',str(e)[:500])); g.on('console',lambda m:print(m.text[:300]) if m.type=='error' else None)
        await g.goto('http://127.0.0.1:8123/site/mini.html'); await g.wait_for_function('self.ok')
        for k,r in zip(IDS,ROT):
            await g.evaluate(f"mini('{k}',{r},1040,1520,.50,.38,'#c9b2f2')"); im=Image.open(io.BytesIO(await g.screenshot(clip=dict(x=0,y=0,width=1040,height=1520)))).convert('RGB'); a=np.zeros((1520,1040),np.float32); 
            q=np.asarray(im).astype(np.float32); d=np.abs(q-q[4,4]).max(2)>3; d=np.asarray(Image.fromarray((d*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5))); al=Image.fromarray(np.clip(d.astype(np.float32)*1.6,0,255).astype(np.uint8)); im.putalpha(al); im.resize((520,760),Image.LANCZOS).save(f'site/layl-abyad/mini-{k}.webp',quality=84,method=6); print(k,q[4,4])
            await g.evaluate(f"mini('{k}',0,400,400,1.27,.503,null,{{plain:1,lvl:.6}})"); im=Image.open(io.BytesIO(await g.screenshot(clip=dict(x=0,y=0,width=400,height=400)))).convert('RGB'); im.resize((112,112),Image.LANCZOS).save(f'site/layl-abyad/dot-{k}.webp',quality=86,method=6)
        await b.close()
asyncio.run(main())
