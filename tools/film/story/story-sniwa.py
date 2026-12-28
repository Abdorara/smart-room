# python3 story.py sheet 0,1,2   or   python3 story.py run 0 240 fr2
import asyncio,sys,os
sys.path.insert(0,'/home/claude/work')
from shot import *
async def main():
    port=8700+(int(sys.argv[2]) if sys.argv[1]=='run' else 299)%300; os.system('mkdir -p '+(sys.argv[4] if sys.argv[1]=='run' else 'st')); os.system('cp story-sniwa.html ../site/story-sniwa.html') if sys.argv[1]!='run' else 0; serve('/home/claude/work/sn/site',port)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=1080,height=1920)); await cdn(c); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); await g.goto(f'http://127.0.0.1:{port}/story-sniwa.html'); await g.wait_for_function('self.ready2',timeout=60000)
        if sys.argv[1]=='sheet':
            for i,t in enumerate(sys.argv[2].split(',')): await g.evaluate('t=>frame(t)',float(t)); await g.screenshot(path=f'st/{i:02d}.jpg',type='jpeg',quality=90)
        else:
            a,z=int(sys.argv[2]),int(sys.argv[3])
            for f in range(a,z): await g.evaluate('t=>frame(t)',f/30); await g.screenshot(path=f'{sys.argv[4]}/{f:04d}.jpg',type='jpeg',quality=95)
        await b.close()
asyncio.run(main())
