import asyncio,re
from playwright.async_api import async_playwright
from shot import ARGS,serve,route
async def main():
    serve(8601,'/home/claude/m/site')
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=3,has_touch=True,is_mobile=True); g=await c.new_page(); await g.route(re.compile('^https://'),route); g.on('pageerror',lambda e:print('ERR',e))
        await g.add_init_script('self.still=1'); await g.goto('http://127.0.0.1:8601/sniwa/index.html#en'); await g.evaluate('sniwa.ready')
        await g.evaluate('()=>{sniwa.set(12);for(let i=0;i<500;i++)sniwa.tick(1/60);sniwa.whom("You");for(let i=0;i<60;i++)sniwa.tick(1/60);}')
        print(await g.evaluate('({cur:sniwa.cur,shut:sniwa.box.shut,view:{a:sniwa.box.view.a,b:sniwa.box.view.b,box:sniwa.box.view.box,word2:sniwa.box.view.word2,lid:sniwa.box.view.lid},h:pin.clientHeight,col:getComputedStyle(pin).color})'))
        await g.wait_for_timeout(900); await g.evaluate('sniwa.box.draw()'); await g.screenshot(path='real.png')
        await g.add_style_tag(content='#gl{display:none!important}html,body,#top,#pin{background:transparent!important}'); await g.screenshot(path='site/ui.png',omit_background=True)
        await b.close()
asyncio.run(main())
