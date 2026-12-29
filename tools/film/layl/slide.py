import sys,asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=await b.new_page(viewport=dict(width=1080,height=1350),device_scale_factor=float(sys.argv[3])); g.on('pageerror',lambda e:print('ERR',str(e)[:500])); await g.add_init_script("if(location.pathname.includes('index.html')) self.still=3.2"); await g.goto(f'http://127.0.0.1:8123/site/{sys.argv[1]}.html'); await g.wait_for_function('self.ok',timeout=90000); await g.evaluate('self.frame&&frame()'); await g.wait_for_timeout(400); await g.screenshot(path=sys.argv[2],**(dict(type='jpeg',quality=93) if sys.argv[2].endswith('jpg') else {})); await b.close()
asyncio.run(main())
