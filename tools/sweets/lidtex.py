import asyncio,sys,base64; sys.path.insert(0,'/home/claude/work')
from shot import *
async def go():
    serve('/home/claude/work/sn/site',8590)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=1440,height=900)); await cdn(c); g=await c.new_page(); await g.add_init_script('self.still=1'); await g.goto('http://127.0.0.1:8590/sniwa/index.html#en'); await g.evaluate('sniwa.ready')
        for i,n in enumerate(await g.evaluate("sniwa.box.lid().map(c=>c.toDataURL())")): open(f'lid-{"cm"[i]}.png','wb').write(base64.b64decode(n.split(',')[1]))
        await b.close()
asyncio.run(go())
