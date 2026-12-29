# python3 film/run.py page f0 f1 dir port : renders frames, several moments for each (motion, soft lamps, the depth of the lens)
import sys,asyncio,os,io,time; sys.path.insert(0,'/home/claude/work'); from t import *
import numpy as np; from PIL import Image
async def main():
    pg,f0,f1,d,port=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]); os.makedirs(d,exist_ok=True); serve(port)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=1080,height=1920)); await c.route(re.compile('^https://'),route); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:900]))
        await g.add_init_script("if(location.pathname.includes('/hdida/')) self.still=2.77"); await g.goto(f'http://127.0.0.1:{port}/film/{pg}.html'); await g.wait_for_function('self.ok',timeout=90000); s0=time.time()
        for f in range(f0,f1):
            q=f'{d}/{f:04d}.jpg'
            if os.path.exists(q): continue
            n=await g.evaluate('t=>moments(t)',f/30); s=0
            for i in range(n):
                await g.evaluate('([t,i,n])=>frame(t,i,n)',[f/30+(i/n*.55)/30,i,n]); im=await g.screenshot(type='jpeg',quality=97); s=s+(np.asarray(Image.open(io.BytesIO(im)).convert('RGB')).astype(np.float32)/255)**2.2
            Image.fromarray(((s/n)**(1/2.2)*255+.5).astype(np.uint8)).save(q,quality=96)
            if f%20==0: print(f,round((time.time()-s0)/(f-f0+1),2),flush=True)
        print('extra',await g.evaluate('self.thudAt||null')); await b.close()
asyncio.run(main())
