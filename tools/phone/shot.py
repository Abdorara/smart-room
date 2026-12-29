import asyncio,sys,http.server,functools,threading,re
from playwright.async_api import async_playwright
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve(p,d='/home/claude/h/site'):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',p),functools.partial(Q,directory=d)); threading.Thread(target=s.serve_forever,daemon=True).start()
async def route(r):
    m=re.match(r'https://cdn\.jsdelivr\.net/npm/three@[\d.]+/(.*)',r.request.url)
    if m: return await r.fulfill(path='/home/claude/k/node_modules/three/'+m[1],content_type='text/javascript')
    await r.abort()
async def main():
    serve(8511)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for nm,w,h in (('d',1440,900),('m',390,844)):
            c=await b.new_context(viewport={'width':w,'height':h}); pg=await c.new_page(); await pg.route(re.compile('^https://'),route)
            pg.on('console',lambda m:print(nm,m.type,m.text[:600]) if m.type=='error' else None); pg.on('pageerror',lambda e:print(nm,'ERR',e))
            await pg.add_init_script('self.still=1'); await pg.goto('http://127.0.0.1:8511/#en'); await pg.evaluate('sakna.ready'); 
            for i,(s,hr) in enumerate((('house',17.3),('first',10.5),('ground',13.6),('ground',21.2),('house',21.4),('house',8.2))):
                await pg.evaluate('([s,h])=>{sakna.open(s);sakna.setHour(h);sakna.tick(4);sakna.paint()}',[s,hr]); await pg.screenshot(path=f'o_{nm}{i}.jpg',type='jpeg',quality=88)
            for l in('en','fr','ar'):
                await pg.evaluate('l=>{sakna.setLang(l);sakna.open("first");sakna.setHour(10);sakna.tick(4);sakna.paint();scrollTo(0,innerHeight)}',l); await pg.wait_for_timeout(150); await pg.screenshot(path=f'p_{nm}_{l}.jpg',type='jpeg',quality=88,full_page=True)
                print(nm,l,await pg.evaluate('[document.documentElement.scrollWidth,innerWidth]'))
            await c.close()
        await b.close()
if __name__=='__main__': asyncio.run(main())
