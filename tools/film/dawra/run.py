# run.py page sheet t,t,t out cols scale | run.py page run f0 f1 dir port
import sys; sys.path.insert(0,'/home/claude/w'); from shot import *; import page,re,time,numpy as np
async def main():
    pg=sys.argv[1]; a=sys.argv[2:]; port=int(a[4]) if a[0]=='run' else 8120; serve(port)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); g=await b.new_page(viewport=dict(width=1080,height=1920)); watch(g); await g.route(re.compile('^https://'),page.route)
        await g.add_init_script("if(location.pathname.includes('/dawra/')){self.still=1;self.clock='2027-01-02T09:00:00Z'}"); await g.goto(f'http://127.0.0.1:{port}/film/{pg}.html'); await g.evaluate('go()')
        async def hub(t):
            n=int(await g.evaluate('t=>self.hubAt?hubAt(t):-1',t))
            if n<0: return
            d=next((d for d in ('hub2','hub') if os.path.exists(f'{ROOT}/film/{d}/{n:04d}.jpg')),None)
            while d is None and n>0:
                n-=1; d='hub' if os.path.exists(f'{ROOT}/film/hub/{n:04d}.jpg') else None
            await g.evaluate("async s=>{const e=document.querySelector('#hub');if(e.dataset.s!==s){e.dataset.s=s;e.src=s;await e.decode()}}",f'/film/{d}/{n:04d}.jpg')
        J=[(.0,.0),(.5,.33),(-.37,-.41),(.19,-.17),(-.25,.44),(.41,-.05),(-.1,.12),(.3,-.38),(-.45,.1),(.1,.45),(-.2,-.3)]
        if a[0]=='sheet':
            T=sorted(map(float,a[1].split(','))); ims=[]
            for t in T:
                await hub(t); await g.evaluate('([t,x,y])=>frame(t,x,y)',[t,0,0]); ims.append(Image.open(io.BytesIO(await g.screenshot(type='jpeg',quality=90))).convert('RGB'))
            c=int(a[3]); s=float(a[4]); w,h=int(1080*s),int(1920*s); S=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c)))
            for i,m in enumerate(ims): S.paste(m.resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
            S.save(a[2],quality=88)
        else:
            f0,f1,d=int(a[1]),int(a[2]),a[3]; os.makedirs(d,exist_ok=True); s0=time.time(); k=0
            for f in range(f0,f1):
                q=f'{d}/{f:04d}.jpg'; t=f/30
                if os.path.exists(q): continue
                n=await g.evaluate('t=>moments(t)',t); await hub(t); s=0; k+=1
                for i in range(n):
                    await g.evaluate('([t,x,y])=>frame(t,x,y)',[t+i/n*.55/30,*J[i%11]]); im=await g.screenshot(type='jpeg',quality=97); s=s+(np.asarray(Image.open(io.BytesIO(im)).convert('RGB')).astype(np.float32)/255)**2.2
                Image.fromarray(((s/n)**(1/2.2)*255+.5).astype(np.uint8)).save(q,quality=96)
                if f%10==0: print(f,round((time.time()-s0)/k,2),flush=True)
            if await g.evaluate('!!self.clicks'): json.dump(await g.evaluate('self.clicks'),open(f'{d}/clicks-{f0}.json','w'))
        await b.close()
asyncio.run(main())
