import sys,asyncio,re,http.server,functools,threading,json
from playwright.async_api import async_playwright
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve(p,d='/home/claude/work'):
    try: s=http.server.ThreadingHTTPServer(('127.0.0.1',p),functools.partial(Q,directory=d)); threading.Thread(target=s.serve_forever,daemon=True).start()
    except OSError: pass
async def route(r):
    m=re.match(r'https://cdn\.jsdelivr\.net/npm/three@[\d.]+/(.*)',r.request.url)
    if m: return await r.fulfill(path='/home/claude/work/node_modules/three/'+m[1],content_type='text/javascript')
    await r.abort()
async def main():
    serve(8200); w,h,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=w,height=h)); await c.route(re.compile('^https://'),route); g=await c.new_page()
        g.on('pageerror',lambda e:print('ERR',str(e)[:900])); g.on('console',lambda m:print('C',m.text[:900]) if m.type in('error','warning') and 'GPU stall' not in m.text else None)
        await g.goto('http://127.0.0.1:8200/test.html'); await g.wait_for_function('self.ok',timeout=60000)
        for i,j in enumerate(sys.argv[4:]):
            r=await g.evaluate(j); r is not None and print(r); await g.screenshot(path=f'{out}{i}.png')
        await b.close()
if __name__=='__main__': asyncio.run(main())
