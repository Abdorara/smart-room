import asyncio,re,sys,os,base64,io
sys.path.insert(0,'/home/claude/h')
from playwright.async_api import async_playwright
from shot import ARGS,serve,route
from PIL import Image,ImageFilter,ImageDraw,ImageFont,ImageEnhance
import numpy as np
async def main():
    serve(8590,os.getcwd())
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); pg=await b.new_page(viewport={'width':1080,'height':1920}); await pg.route(re.compile('^https://'),route); pg.on('pageerror',lambda e:print('ERR',e)); pg.on('console',lambda m:print(m.text[:400]) if m.type=='error' else None)
        await pg.goto('http://127.0.0.1:8590/shop.html?bad=1'); await pg.wait_for_function('self.ready',timeout=60000); d=await pg.evaluate("document.querySelector('#c').toDataURL('image/png')"); await b.close()
    im=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB'); im.save('bad_raw.png')
    a=np.asarray(im.resize((210,210),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.1))).astype(float); y,x=np.mgrid[0:210,0:210]; v=np.exp(-(((x-108)/88)**2+((y-92)/88)**2)); a=a*(.52+.75*v[...,None])*[1.06,.95,.68]+np.random.default_rng(1).normal(0,9,a.shape)+10
    im=Image.fromarray(np.clip(a,0,255).astype('uint8')); b=io.BytesIO(); im.save(b,'JPEG',quality=22); im=Image.open(b).resize((448,448),Image.BILINEAR); dr=ImageDraw.Draw(im); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',22); dr.text((262,410),'14/03/2019',font=f,fill=(255,140,40)); im.save('site/bad.jpg',quality=90)
asyncio.run(main())
