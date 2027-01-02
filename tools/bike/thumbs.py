import sys,asyncio,io,re; sys.path.insert(0,'/home/claude/w'); from shot import *; import page
async def main():
    serve(8134)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for n,w,h,s,mob,W,H in (('d',1440,900,2,0,1200,750),('m',390,800,2.4,1,468,960)):
            x=await b.new_context(viewport=dict(width=w,height=h),device_scale_factor=s,has_touch=bool(mob),is_mobile=bool(mob)); g=await x.new_page(); watch(g); await g.route(re.compile('^https://'),page.route); await g.add_init_script(f'self.still={s};self.clock="2027-01-02T09:00:00Z"'); await g.goto('http://127.0.0.1:8134/site/dawra/index.html#en'); await g.evaluate('dawra.ready'); await g.evaluate('()=>{for(let i=0;i<60;i++)dawra.tick(.02);dawra.paint()}')
            im=Image.open(io.BytesIO(await g.screenshot())).convert('RGB').resize((W,H),Image.LANCZOS); im.save(f'/home/claude/w/thumbs-{n}.jpg',quality=88,subsampling=0)
        await b.close()
asyncio.run(main())
