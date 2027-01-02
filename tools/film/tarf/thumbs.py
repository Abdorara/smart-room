import sys; sys.path.insert(0,'/home/claude/w'); from pw import *
from PIL import Image
async def main():
    serve(8107); D='/home/claude/smart-room/portfolio/thumbs/'
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for n,w,h,js,o in (('d',1440,900,"tarf.cut('dar');go(3);tarf.cut('khmir');go(.47)",(1200,750)),('m',390,800,"tarf.cut('dar');go(3);tarf.cut('jouz');go(3)",(468,960))):
            g=await b.new_page(viewport=dict(width=w,height=h),device_scale_factor=2); watch(g); await g.route(re.compile('^https://'),route); await g.add_init_script("self.still=2;self.clock={day:'Sat',m:352};self.go=s=>{for(let i=0;i<s*60;i++)tarf.tick(1/60);tarf.paint()}"); await g.goto('http://127.0.0.1:8107/tarf/index.html'); await g.evaluate('tarf.ready'); await g.evaluate("document.querySelector('#hint').hidden=true"); await g.evaluate(js); await g.screenshot(path='out/_t.png'); Image.open('out/_t.png').convert('RGB').resize(o,Image.LANCZOS).save(f'{D}tarf-{n}.jpg',quality=88,optimize=True); await g.close()
        await b.close()
asyncio.run(main())
