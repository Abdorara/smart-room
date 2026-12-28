import asyncio,sys
from shot import *
async def main():
    serve('/home/claude/work',8302)
    async with async_playwright() as p:
        br=await p.chromium.launch(args=ARGS)
        for l in sys.argv[2].split(','):
          for (w,h) in [tuple(map(int,x.split('x'))) for x in sys.argv[1].split(',')]:
            ctx=await br.new_context(viewport={'width':w,'height':h},device_scale_factor=1,has_touch=w<900); await cdn(ctx); pg=await ctx.new_page()
            pg.on('pageerror',lambda e:print('ERR',e)); pg.on('console',lambda m:print(m.type,m.text[:500]) if m.type in('error',) else None)
            await pg.add_init_script('self.still=1'); await pg.goto(f'http://127.0.0.1:8302/site/index.html#{l}'); await pg.evaluate('asra.ready')
            await pg.evaluate('asra.to(330);asra.tick(1.6);asra.paint()'); await pg.screenshot(path=f'out/{l}-{w}-0.jpg',type='jpeg',quality=80)
            r=await pg.evaluate('''()=>{const W=innerWidth,o=[];document.querySelectorAll('body *').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.right>W+1||r.left<-1)&&!e.closest('#shelf,.track,#pin canvas')&&getComputedStyle(e).position!=='fixed')o.push(e.tagName+'.'+e.className+'#'+e.id+' '+Math.round(r.left)+'..'+Math.round(r.right))});const clip=[...document.querySelectorAll('button,a,h2,h3,p,b,span')].filter(e=>e.scrollWidth>e.clientWidth+2&&e.clientWidth&&getComputedStyle(e).display!=='inline').map(e=>e.tagName+'#'+e.id+':'+e.textContent.slice(0,30)+' '+e.scrollWidth+'>'+e.clientWidth);return [document.documentElement.scrollWidth,o.slice(0,8),clip.slice(0,8)]}''')
            print(l,w,r)
            y=await pg.evaluate("document.querySelector('#fruit').offsetTop"); H=await pg.evaluate('document.documentElement.scrollHeight')
            n=0; yy=y
            shots=[]
            while yy<H-10 and n<9:
                await pg.evaluate(f'scrollTo(0,{yy})'); await pg.wait_for_timeout(120); await pg.evaluate("dispatchEvent(new Event('scroll'))"); await pg.wait_for_timeout(150); f=f'out/{l}-{w}-s{n}.png'; await pg.screenshot(path=f); shots.append(f); yy+=h; n+=1
            import subprocess
            ins=[]; [ins.extend(['-i',f]) for f in shots]
            subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',f'{"hstack" if w<900 else "vstack"}={len(shots)}'+('' if w<900 else ',scale=1000:-1'),f'out/{l}-{w}-page.jpg']) if len(shots)>1 else None
            await ctx.close()
        await br.close()
asyncio.run(main())
