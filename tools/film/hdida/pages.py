# python3 pages.py lang w h : the whole page in columns
import sys,asyncio,re,subprocess; from t import *
async def main():
    serve(8200); l,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); touch=w<900
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=w,height=h),device_scale_factor=1,has_touch=touch,is_mobile=touch); await c.route(re.compile('^https://'),route); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:900]))
        await g.add_init_script("self.still=1;self.run=(t,d=1/60)=>{for(let i=0;i<t/d;i++)hdida.tick(d)}"); await g.goto(f'http://127.0.0.1:8200/site/hdida/index.html#{l}'); await g.evaluate('hdida.ready'); await g.evaluate("hdida.touch(1);hdida.set(['p20','p25','p15','p10','p5'].slice(0,%s))"%(sys.argv[4] if len(sys.argv)>4 else 5)); await g.evaluate('hdida.paint()')
        n=0; await g.screenshot(path=f'o/w{n}.png'); n+=1; await g.evaluate("scrollTo({top:hdida.state().L,behavior:'instant'});run(2.5);hdida.paint()"); await g.screenshot(path=f'o/w{n}.png'); n+=1
        y=await g.evaluate("document.querySelector('#prices').offsetTop"); H=await g.evaluate('document.documentElement.scrollHeight')
        while y<H-20 and n<(9 if touch else 7): await g.evaluate(f"scrollTo({{top:{y},behavior:'instant'}})"); await g.wait_for_timeout(250); await g.screenshot(path=f'o/w{n}.png'); n+=1; y+=h
        r=await g.evaluate('''()=>{const W=innerWidth,o=[];document.querySelectorAll('body *').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.right>W+1||r.left<-1)&&!e.closest('#slabs,#gl,.vh,.skip'))o.push(e.tagName+'.'+e.className+'#'+e.id+' '+Math.round(r.left)+'..'+Math.round(r.right))});const clip=[...document.querySelectorAll('button,a,h2,h3,p,b,span')].filter(e=>e.scrollWidth>e.clientWidth+2&&e.clientWidth&&!e.closest('.vh,#slabs')&&getComputedStyle(e).display!=='inline').map(e=>e.tagName+'#'+e.id+':'+e.textContent.slice(0,30)+' '+e.scrollWidth+'>'+e.clientWidth);return [document.documentElement.scrollWidth,o.slice(0,8),clip.slice(0,8)]}'''); print(l,w,h,r)
        i=[]; [i.extend(['-i',f'o/w{k}.png']) for k in range(n)]; subprocess.run(['ffmpeg','-v','error','-y',*i,'-filter_complex',f'hstack={n},scale={min(2000,n*w)}:-1',f'o/page-{l}-{w}.jpg']); await b.close()
asyncio.run(main())
