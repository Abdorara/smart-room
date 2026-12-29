import sys,asyncio; sys.path.insert(0,'/home/claude/work'); from t import *
async def main():
    serve(8200)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=1080,height=1920)); await c.route(re.compile('^https://'),route); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:900])); g.on('console',lambda m:print('C',m.text[:600]) if m.type in('error','warning') and 'GPU stall' not in m.text else None)
        await g.add_init_script("if(location.pathname.includes('/hdida/')) self.still=2.77"); await g.goto(f'http://127.0.0.1:8200/film/{sys.argv[1]}.html'); await g.wait_for_function('self.ok',timeout=90000); n=0
        for t in sys.argv[2].split(','): await g.evaluate('t=>frame(t)',float(t)); await g.screenshot(path=f'o/f{n}.png'); n+=1
        await b.close()
    import subprocess; i=[]; [i.extend(['-i',f'o/f{k}.png']) for k in range(n)]; subprocess.run(['ffmpeg','-v','error','-y',*i,'-filter_complex',f'hstack={n},scale={min(2000,n*int(sys.argv[3]) if len(sys.argv)>3 else n*400)}:-1','look.jpg'])
asyncio.run(main())
