import asyncio,sys; sys.path.insert(0,'/home/claude/work')
from shot import *
from PIL import Image
async def go():
    serve('/home/claude/work/sn/site',8560); shots=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for w,h in ((360,740),(390,844),(820,1180),(1024,768),(1440,900)) if len(sys.argv)<2 else ((360,740),(1024,768),(1440,900)):
            for l in ('en','fr','ar'):
                c=await b.new_context(viewport=dict(width=w,height=h)); await cdn(c); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); await g.add_init_script('self.still=.6'); await g.goto(f'http://127.0.0.1:8560/sniwa/index.html#{l}'); await g.evaluate('sniwa.ready')
                r=[]
                for n,s in ((4,2),(12,6)):
                    await g.evaluate('([n,s])=>{sniwa.set(n);for(let i=0;i<s*20;i++)sniwa.tick(1/20);sniwa.paint()}',[n,s]); f=f'wd/{w}-{l}-{n}.png'; await g.screenshot(path=f); shots.append((w,l,n,f))
                    r+=await g.evaluate('''()=>{const out=[],W=innerWidth,H=innerHeight;for(const e of document.querySelectorAll('#pin header *,#line *,#slip *,#pick button')){const r=e.getBoundingClientRect();if(!r.width||getComputedStyle(e).visibility==='hidden')continue;if(r.left<-1||r.right>W+1||r.bottom>H+1)out.push((e.id||e.className||e.tagName)+' out '+[r.left,r.right,r.bottom].map(Math.round));if(e.scrollWidth>e.clientWidth+2&&e.clientWidth&&!e.closest('#pick')&&e.tagName!=='INPUT')out.push((e.id||e.tagName)+' overflows '+e.scrollWidth+'>'+e.clientWidth)}const a=document.querySelector('#line').getBoundingClientRect(),b=document.querySelector('#slip').getBoundingClientRect();if(!(a.right<b.left||b.right<a.left||a.bottom<b.top||b.bottom<a.top))out.push('line meets slip');return out}''')
                r+=await g.evaluate('''()=>{const out=[];if(document.documentElement.scrollWidth>innerWidth)out.push('SIDEWAYS '+document.documentElement.scrollWidth);for(const e of document.querySelectorAll('section:not(#top) *')){if(e.clientWidth&&e.scrollWidth>e.clientWidth+2&&!['svg','CANVAS'].includes(e.tagName))out.push((e.id||e.tagName+'.'+e.textContent.slice(0,16))+' overflows '+e.scrollWidth+'>'+e.clientWidth)}return out}''')
                print(w,l,r or 'fine'); await c.close()
        await b.close()
    for n in (4,12):
        for wset,name in (((360,390,820),'a'),((1024,1440),'b')):
            S=[Image.open(f).convert('RGB') for w,l,m,f in shots if m==n and w in wset]; S=[s.resize((int(s.width*420/s.height),420)) if name=='a' else s.resize((600,int(s.height*600/s.width))) for s in S]; W=sum(s.width for s in S[:3 if name=='b' else 9]); 
            if name=='a': O=Image.new('RGB',(W,420)); x=0; [(O.paste(s,(sum(q.width for q in S[:i]),0))) for i,s in enumerate(S)]
            else: O=Image.new('RGB',(1800,825)); [O.paste(s,(600*(i%3),450*(i//3) if i<3 else 450)) for i,s in enumerate(S)]
            O.save(f'wd/{name}{n}.jpg',quality=86)
asyncio.run(go())
