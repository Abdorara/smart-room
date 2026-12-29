import asyncio
from playwright.async_api import async_playwright
from PIL import Image
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
async def main():
    S={}
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for w,h in ((360,640),(390,844),(820,1180),(1024,768),(1440,900)):
            for l in ('en','fr','ar'):
                c=await b.new_context(viewport=dict(width=w,height=h),has_touch=w<1000,is_mobile=w<1000); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:300])); await g.add_init_script('self.still=.7'); await g.goto(f'http://127.0.0.1:8123/site/layl-abyad/index.html#{l}'); await g.evaluate('layl.ready'); await g.evaluate("layl.pick('ghroub',true);layl.spray();layl.run(3);layl.paint();layl.add({id:'qamra',s:2});layl.add({f:1})"); f=f'wd-{w}-{l}.png'; await g.screenshot(path=f); S[w,l]=f
                r=await g.evaluate('''()=>{const out=[],W=innerWidth,H=innerHeight,R=e=>e.getBoundingClientRect();if(document.documentElement.scrollWidth>W)out.push('SIDEWAYS '+document.documentElement.scrollWidth);for(const e of document.querySelectorAll('header *,#desk *')){const r=R(e);if(!r.width||e.id==='name'||e.classList.contains('vh'))continue;if(r.left<-1||r.right>W+1||r.bottom>H+1)out.push((e.id||e.className||e.tagName)+' out '+[r.left,r.right,r.bottom].map(Math.round))}
for(const e of document.querySelectorAll('section *,header *')){if(e.clientWidth>1&&e.scrollWidth>e.clientWidth+2&&!e.closest('.five'))out.push((e.id||e.tagName+'.'+e.textContent.slice(0,16))+' overflows '+e.scrollWidth+'>'+e.clientWidth)}
const hit=(a,b)=>{a=R(a);b=R(b);return !(a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top)};const q=s=>document.querySelector(s);for(const [a,b] of [['#what','#hours'],['#hours','#buy'],['#price','.sizes'],['.logo','.bag'],['.bag','.lang'],['#pump','#hours']])if(hit(q(a),q(b)))out.push(a+' meets '+b);const g=layl.G;out.push('room '+Math.round(g.name.y1-g.name.y0)+' bs '+Math.round(g.bs));for(const e of document.querySelectorAll('button,a.go')){const r=R(e);if(r.width&&(r.height<43||r.width<38)&&!e.classList.contains('vh'))out.push('small '+(e.id||e.textContent)+Math.round(r.width)+'x'+Math.round(r.height))}return out}''')
                print(w,l,r); await c.close()
        await b.close()
    a=[Image.open(S[w,l]).convert('RGB') for l in ('en','fr','ar') for w in (360,390,820)]; a=[x.resize((round(x.width*520/x.height),520)) for x in a]; W=Image.new('RGB',(sum(x.width for x in a),520)); u=0
    for x in a: W.paste(x,(u,0)); u+=x.width
    W.save('wa.jpg',quality=86); W=Image.new('RGB',(1800,860))
    for i,l in enumerate(('en','fr','ar')): W.paste(Image.open(S[1440,l]).convert('RGB').resize((600,375)),(i*600,0)); W.paste(Image.open(S[1024,l]).convert('RGB').resize((600,450)),(i*600,400))
    W.save('wb.jpg',quality=86)
asyncio.run(main())
