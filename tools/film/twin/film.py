import asyncio,sys,http.server,functools,threading,os
from playwright.async_api import async_playwright
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def end_headers(s): s.send_header('Cache-Control','max-age=600'); super().end_headers()
import cv2,numpy as np
PHASE=2.42; SUB=3
async def main(mode,a,b,port,out):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(Q,directory=os.path.abspath('..'))); threading.Thread(target=s.serve_forever,daemon=True).start()
    async with async_playwright() as p:
        br=await p.chromium.launch(args=ARGS); pg=await br.new_page(viewport={'width':1080,'height':1920})
        pg.on('pageerror',lambda e:print('ERR',e)); pg.on('console',lambda m:print(m.text) if m.type=='error' else None)
        await pg.add_init_script('self.still=1'); await pg.goto(f'http://127.0.0.1:{port}/film/twin.html')
        mk=await pg.evaluate('p=>go(p)',PHASE); 
        if mode=='sheet':
            print([[ [round(v) if i else round(v,2) for i,v in enumerate(q)] for q in m] for m in mk])
            for t in [float(x) for x in out.split(',')]:
                await pg.evaluate('t=>frame(t)',t); await pg.screenshot(path=f's_{t:05.2f}.jpg',type='jpeg',quality=86)
        else:
            os.makedirs(out,exist_ok=True)
            if a: await pg.evaluate('t=>frame(t,false)',(a-1)/30)
            for f in range(a,b):
                acc=None
                for k in range(SUB):
                    await pg.evaluate('t=>frame(t)',(f+k*.5/SUB)/30); im=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=96),np.uint8),1).astype(np.uint16); acc=im if acc is None else acc+im
                cv2.imwrite(f'{out}/{f:04d}.jpg',((acc+SUB//2)//SUB).astype(np.uint8),[1,96])
        await br.close()
m=sys.argv if __name__=="__main__" else ["","none"]
if m[1]=='sheet': asyncio.run(main('sheet',0,0,8401,m[2]))
elif m[1]=="run": asyncio.run(main("run",int(m[2]),int(m[3]),int(m[4]),m[5]))
