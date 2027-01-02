# run.py sheet t,t,t out cols scale   |   run f0 f1 dir port
import sys; sys.path.insert(0,'/home/claude/w'); from pw import *
import numpy as np, io, time; from PIL import Image
PAGE='film'
async def main():
    a=sys.argv[1:]; port=int(a[4]) if a[0]=='run' else 8120; serve(port,ROOT)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); g=await b.new_page(viewport=dict(width=1080,height=1920)); watch(g); await g.route(re.compile('^https://'),route)
        await g.add_init_script("if(location.pathname.includes('/tarf/')){self.still=innerWidth<900?2.77:1;self.clock={day:'Sat',m:352}}"); await g.goto(f'http://127.0.0.1:{port}/film/{os.environ.get("PAGE",PAGE)}.html'); await g.evaluate('go()')
        async def foam(t):
            f=0 if t>7 else min(211,max(0,int(round(t*30)))); d='/film/fa'; q=f'{ROOT}{d}/{f:04d}.jpg'
            while not os.path.exists(q) and f>0: f-=1; q=f'{ROOT}{d}/{f:04d}.jpg'
            await g.evaluate("async s=>{const e=document.querySelector('#foam');if(e&&e.dataset.s!==s){e.dataset.s=s;e.src=s;await e.decode()}}",f'{d}/{f:04d}.jpg')
        if a[0]=='sheet':
            T=list(map(float,a[1].split(','))); ims=[]
            for t in T:
                await foam(t); await g.evaluate('t=>frame(t)',t); ims.append(Image.open(io.BytesIO(await g.screenshot(type='jpeg',quality=90))).convert('RGB'))
            c=int(a[3]); s=float(a[4]); w,h=int(1080*s),int(1920*s); S=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c)))
            for i,m in enumerate(ims): S.paste(m.resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
            S.save(a[2],quality=88)
        else:
            f0,f1,d=int(a[1]),int(a[2]),a[3]; os.makedirs(d,exist_ok=True); s0=time.time()
            for f in range(f0,f1):
                q=f'{d}/{f:04d}.jpg'; t=f/30
                if os.path.exists(q): continue
                n=await g.evaluate('t=>moments(t)',t); await foam(t); s=0
                for i in range(n):
                    await g.evaluate('t=>frame(t)',t+i/n*.55/30); im=await g.screenshot(type='jpeg',quality=97); s=s+(np.asarray(Image.open(io.BytesIO(im)).convert('RGB')).astype(np.float32)/255)**2.2
                Image.fromarray(((s/n)**(1/2.2)*255+.5).astype(np.uint8)).save(q,quality=96)
                if f%15==0: print(f,round((time.time()-s0)/(f-f0+1),2),flush=True)
        await b.close()
asyncio.run(main())
