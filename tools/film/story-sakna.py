# python3 story.py f0 f1 step dir port : one day around the house, one hour on every beat (60 pictures a second, 8 s)
import asyncio,re,sys,json,os
sys.path.insert(0,'/home/claude/h')
from playwright.async_api import async_playwright
from shot import ARGS,serve,route
F0,F1,ST=map(int,sys.argv[1:4]); D=sys.argv[4]; P=int(sys.argv[5])
CSS='''header,.info,#floors,#dial,#tags{display:none!important}#top{height:694px!important;min-height:0!important}body{overflow:hidden}
#q{position:absolute;left:24px;right:24px;bottom:88px;font:800 27px/1.1 Unb,sans-serif;letter-spacing:-.045em;color:var(--ink);text-align:left}#q small{display:block;margin-top:10px;font:600 15px/1.3 Fig,Figtree,sans-serif;letter-spacing:0}'''
JS='''()=>{const q=document.createElement('div');q.id='q';q.innerHTML='How much sun does<br>your living room get?<small>Turn the sun yourself: link in bio</small>';document.querySelector('#top').append(q);
const B=.5,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),back=x=>{x=cl(x);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)},io=x=>(x=cl(x),x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2);
const S=sakna.sp;let lastOpen='';dispatchEvent(new Event('resize'));
self.one=f=>{const t=f/60,b=t/B,n=Math.floor(b),u=(b-n)/.62;const h=Math.min(22,6+n+(n<16?back(u):0));if(f===0){sakna.open('house',true)}
 const o=b>=13?'ground':'house';if(o!==lastOpen){lastOpen=o;sakna.open(o);}
 sakna.setHour(Math.min(22,h));S.hour.x=S.hour.to=cl(h,6,22);S.hour.v=0;const y=-74+100*io(t/8*.96+.02);S.yaw.x=S.yaw.to=y;S.yaw.v=0;sakna.tick(1/60);S.yaw.x=y;S.near.x=Math.min(S.near.x,1)*1;return h};}'''
async def main():
    serve(P); os.makedirs(D,exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport={'width':390,'height':694},device_scale_factor=1080/390); pg=await c.new_page(); await pg.route(re.compile('^https://'),route); pg.on('pageerror',lambda e:print('ERR',e))
        await pg.add_init_script(f'self.still={1080/390}'); await pg.goto(f'http://127.0.0.1:{P}/#en'); await pg.evaluate('sakna.ready'); await pg.add_style_tag(content=CSS); await pg.evaluate(JS); await pg.wait_for_timeout(300)
        for f in range(F1):
            await pg.evaluate('f=>one(f)',f)
            if f>=F0 and (f-F0)%ST==0: await pg.evaluate('sakna.paint()'); await pg.screenshot(path=f'{D}/{f:04d}.jpg',type='jpeg',quality=95)
        open(f'{D}/done{F0}','w').write('x'); await b.close()
asyncio.run(main())
