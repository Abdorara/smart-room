# the website of number 6 on a computer, the whole screen: python3 film/web.py sheet 0,1,2 | run f0 f1 dir port   (60 pictures a second, 1920x1080, 24 s)
import sys,asyncio,os,io,time; sys.path.insert(0,'/home/claude/work'); from t import *
import numpy as np; from PIL import Image
JS='''()=>{const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),io=x=>{x=cl(x);return x*x*x*(x*(6*x-15)+10)},$=s=>document.querySelector(s),H=hdida; H.set(['p15']); H.touch(1);
const top=s=>$(s).getBoundingClientRect().top+scrollY; let c=0,done={},K=null; const at=(k,t,f)=>{if(c>=t-1e-6&&!done[k]){done[k]=1;f()}};
const PUT=[[1,'p20'],[2,'p25'],[3,'p10'],[4,'p5']],FL=.49; const day=n=>()=>document.querySelectorAll('.row')[n].click();
// where the page stands: [second, place]. Between two of them it moves softly
const keys=()=>{const L=H.state().L,V=innerHeight,p=top('#prices'),w=top('#week'),f=top('#first'),v=top('#visit'),fh=$('#first').offsetHeight,E=document.documentElement.scrollHeight-V; return [[0,0],[4.85,0],[7.55,L],[9.4,L],[10.8,p+30],[11.6,p+64],[13.0,w-V],[14.3,w+104],[16.0,w+140],[17.3,f+(fh-V)/2],[18.6,f+(fh-V)/2+24],[19.8,E-64],[20.9,E-50],[22.35,0],[24,0]]};
self.place=t=>{if(t<4.8)return 0;K??=keys();let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const a=K[i],b=K[i+1],u=cl((t-a[0])/(b[0]-a[0]));return a[1]+(b[1]-a[1])*(i===1?Math.pow(io(u),1.0)*.5+u*.5*1:io(u))};
self.go=t=>{while(c<t-1e-9){for(const [h,k] of PUT){if(c>h-FL-.22&&c<h-FL)H.hot(k,1);at('h'+k,h-FL,()=>{H.toggle(k);H.hot(k,0)})} at('y',8.75,()=>$('#time [data-m="12"]').click()); at('r1',15.0,day(2)); at('r2',15.5,day(3)); if(!self.good&&document.querySelector('.lights .on'))self.good=c;
 H.az=2.6*Math.sin(c*.8)*cl(c/1.5)*cl((24-c)/1.2); scrollTo({top:place(c),behavior:'instant'}); H.tick(1/120); if(H.S.hit!==self.lh){self.lh=H.S.hit;(self.hits??=[]).push([+c.toFixed(2),+(H.S.last||0).toFixed(2)])} c+=1/120} scrollTo({top:place(t),behavior:'instant'})};
self.speed=t=>Math.abs(place(t+1/120)-place(t-1/120))*60; self.moments=t=>PUT.some(([h])=>t>h-FL&&t<h+.10)?4:speed(Math.max(.01,t))>14*60&&t>9?3:t>4.8&&t<8.2?1:t>22&&t<22.9?3:1; return keys().map(k=>k.map(Math.round)).join(' ')}'''
async def main():
    a=sys.argv; port=int(a[5]) if a[1]=='run' else 8331; serve(port)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=1440,height=810),device_scale_factor=4/3); await c.route(re.compile('^https://'),route); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:900]))
        await g.add_init_script('self.still=4/3'); await g.goto(f'http://127.0.0.1:{port}/site/hdida/index.html#en'); await g.evaluate('hdida.ready'); await g.add_style_tag(content='html{scroll-behavior:auto!important;scrollbar-width:none}*,*::before,*::after{transition:none!important}::-webkit-scrollbar{display:none}:focus-visible{outline:none!important}')
        await g.evaluate("Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode().catch(()=>{})}))"); print(await g.evaluate(JS))
        async def shot(t): await g.evaluate('t=>{go(t);hdida.paint()}',t); return await g.screenshot(type='jpeg',quality=97)
        if a[1]=='sheet':
            fs=[]
            for i,t in enumerate(a[2].split(',')): open(f'o/w{i}.jpg','wb').write(await shot(float(t))); fs.append(f'o/w{i}.jpg')
            ims=[Image.open(f).resize((640,360),Image.LANCZOS) for f in fs]; n=3; S=Image.new('RGB',(640*n,360*((len(ims)+n-1)//n))); [S.paste(m,(640*(i%n),360*(i//n))) for i,m in enumerate(ims)]; S.save('look.jpg',quality=88); print(await g.evaluate('JSON.stringify([self.hits,self.good])'))
        else:
            d=a[4]; os.makedirs(d,exist_ok=True); s0=time.time()
            for f in range(int(a[2]),int(a[3])):
                q=f'{d}/{f:04d}.jpg'
                if os.path.exists(q): continue
                n=await g.evaluate('t=>{go(t);return moments(t)}',f/60) if f/60>4.8 else (4 if any(h-.49<f/60<h+.10 for h in (1,2,3,4)) else 1)
                if n==1: open(q,'wb').write(await shot(f/60))
                else:
                    s=0
                    for i in range(n): s=s+(np.asarray(Image.open(io.BytesIO(await shot(f/60+i/n*.6/60))).convert('RGB')).astype(np.float32)/255)**2.2
                    Image.fromarray(((s/n)**(1/2.2)*255+.5).astype(np.uint8)).save(q,quality=96)
                if f%60==0: print(f,round((time.time()-s0)/(f-int(a[2])+1),2),flush=True)
        await b.close()
asyncio.run(main())
