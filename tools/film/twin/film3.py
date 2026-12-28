# python3 film.py page.html sheet 0,1,2 [phase]  |  python3 film.py page.html run 0 180 8411 folder [phase]
import asyncio,sys,http.server,functools,threading,os,cv2,numpy as np
from playwright.async_api import async_playwright
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']
NM=os.environ.get('THREE_DIR','/home/claude/work/node_modules/three/'); SUB=3
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def end_headers(s): s.send_header('Cache-Control','max-age=600'); super().end_headers()
async def open_page(p,page,port,phase):
    http.server.ThreadingHTTPServer.allow_reuse_address=True; s=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(Q,directory=os.path.abspath('..'))); threading.Thread(target=s.serve_forever,daemon=True).start()
    br=await p.chromium.launch(args=ARGS); ctx=await br.new_context(viewport={'width':1080,'height':1920})
    async def cdn(r): await r.fulfill(path=NM+r.request.url.split('three@0.170.0/')[1],content_type='text/javascript',headers={'Access-Control-Allow-Origin':'*'})
    await ctx.route('https://cdn.jsdelivr.net/**',cdn); pg=await ctx.new_page(); pg.on('pageerror',lambda e:print('ERR',e)); pg.on('console',lambda m:print(m.text[:400]) if m.type=='error' else None)
    await pg.add_init_script('self.still=1'); await pg.goto(f'http://127.0.0.1:{port}/film/{page}'); await pg.wait_for_function('self.loaded'); print(await pg.evaluate('p=>go(p)',phase),flush=True); return br,pg
async def main():
    a=sys.argv; page,mode=a[1],a[2]
    async with async_playwright() as p:
        if mode=='sheet':
            br,pg=await open_page(p,page,8401+os.getpid()%90,float(a[4]) if len(a)>4 else 0)
            for t in [float(x) for x in a[3].split(',')]: await pg.evaluate('t=>frame(t)',t); await pg.screenshot(path=f's_{t:05.2f}.jpg',type='jpeg',quality=88)
        else:
            f0,f1,port,out=int(a[3]),int(a[4]),int(a[5]),a[6]; br,pg=await open_page(p,page,port,float(a[7]) if len(a)>7 else 0); os.makedirs(out,exist_ok=True)
            if f0: await pg.evaluate('t=>frame(t,false)',(f0-1)/30)
            for f in range(f0,f1):
                acc=None
                for k in range(SUB):
                    await pg.evaluate('t=>frame(t)',(f+k*.5/SUB)/30); im=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=96),np.uint8),1).astype(np.uint16); acc=im if acc is None else acc+im
                cv2.imwrite(f'{out}/{f:04d}.jpg',((acc+SUB//2)//SUB).astype(np.uint8),[1,96])
        await br.close()
asyncio.run(main())
