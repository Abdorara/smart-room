import sys; sys.path.insert(0,'/home/claude/w'); from pw import *
import cv2,numpy as np
# tour.py lang wxh[,wxh]  : checks overflow and makes one picture of all sections below the first screen
async def main():
    l=sys.argv[1]; serve(8103); pics=len(sys.argv)>3
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for s in sys.argv[2].split(','):
            w,h=map(int,s.split('x')); c=await b.new_context(viewport=dict(width=w,height=h),has_touch=w<900); g=await c.new_page(); watch(g); await g.route(re.compile('^https://'),route)
            await g.add_init_script("self.still=1;self.clock={day:'Sat',m:352};self.go=s=>{for(let i=0;i<s*60;i++)tarf.tick(1/60);tarf.paint()}"); await g.goto(f'http://127.0.0.1:8103/tarf/index.html#{l}'); await g.evaluate('tarf.ready'); await g.evaluate("tarf.put('khmir','14',1);tarf.put('dar','whole',2);go(.3)")
            await g.screenshot(path=f'out/t-{l}-{w}.png')
            r=await g.evaluate('''()=>{const W=innerWidth,o=[];document.querySelectorAll('body *').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.right>W+1||r.left<-1)&&!e.closest('.page,#holes .pin,#oven img,.vh,.skip'))o.push(e.tagName+'#'+e.id+'.'+e.className+' '+Math.round(r.left)+'..'+Math.round(r.right))});const clip=[...document.querySelectorAll('button,a,h2,h3,p,b,span,dd')].filter(e=>!e.closest('.page,.vh')&&!e.matches('.vh')&&e.scrollWidth>e.clientWidth+2&&e.clientWidth&&getComputedStyle(e).display!=='inline').map(e=>e.tagName+'#'+e.id+':'+e.textContent.slice(0,26)+' '+e.scrollWidth+'>'+e.clientWidth);
              const hit=[],R=s=>[...document.querySelectorAll(s)].filter(e=>e.offsetParent).map(e=>[s,e.getBoundingClientRect()]),L=[...R('#say h2'),...R('#say .what'),...R('#say .facts'),...R('#chips button'),...R('#how button'),...R('.price'),...R('#add')];for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i][1],b=L[j][1];if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)hit.push(L[i][0]+'x'+L[j][0])}
              const head=[...document.querySelectorAll('header>*')].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect());for(let i=1;i<head.length;i++)for(let j=0;j<i;j++)if(Math.min(head[i].right,head[j].right)-Math.max(head[i].left,head[j].left)>1)hit.push('header '+i+j);return [document.documentElement.scrollWidth,o.slice(0,6),clip.slice(0,6),hit.slice(0,8)]}'''); print(l,s,r)
            if pics:
                H=await g.evaluate('document.documentElement.scrollHeight'); y=h; out=[]
                hs=await g.evaluate("[document.querySelector('#holes').offsetTop,document.querySelector('#holes').offsetHeight]")
                ys=[h]+[hs[0],hs[0]+int((hs[1]-h)*.5),hs[0]+hs[1]-h]; y=hs[0]+hs[1]
                while y<H-20: ys.append(min(y,H-h)); y+=h
                for i,y in enumerate(ys):
                    await g.evaluate(f"document.documentElement.style.scrollBehavior='auto';scrollTo(0,{y})"); await g.wait_for_timeout(260); await g.screenshot(path='out/_.png'); out.append(cv2.imread('out/_.png'))
                k=int(sys.argv[3]); sc=float(sys.argv[4]); out=[cv2.resize(o,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA) for o in out]
                while len(out)%k: out.append(np.zeros_like(out[0]))
                cv2.imwrite(f'out/tour-{l}-{w}.jpg',np.vstack([np.hstack(out[i:i+k]) for i in range(0,len(out),k)]))
            await c.close()
        await b.close()
asyncio.run(main())
