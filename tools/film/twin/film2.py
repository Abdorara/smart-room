# python3 film2.py page.html sheet 0,1,2   |   python3 film2.py page.html run 0 120 8411 folder
import asyncio,sys,http.server,functools,threading,os,cv2,numpy as np
from playwright.async_api import async_playwright
from film import ARGS,Q
SUB=3
async def main(page,mode,a,b,port,out):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(Q,directory=os.path.abspath('..'))); threading.Thread(target=s.serve_forever,daemon=True).start()
    async with async_playwright() as p:
        br=await p.chromium.launch(args=ARGS); pg=await br.new_page(viewport={'width':1080,'height':1920}); pg.on('pageerror',lambda e:print('ERR',e)); pg.on('console',lambda m:print(m.text) if m.type=='error' else None)
        await pg.add_init_script('self.still=1'); await pg.goto(f'http://127.0.0.1:{port}/film/{page}'); await pg.evaluate('go()')
        if mode=='sheet':
            for t in [float(x) for x in out.split(',')]: await pg.evaluate('t=>frame(t)',t); await pg.screenshot(path=f's_{t:05.2f}.jpg',type='jpeg',quality=86)
        else:
            os.makedirs(out,exist_ok=True)
            for f in range(a,b):
                acc=None
                for k in range(SUB):
                    await pg.evaluate('t=>frame(t)',(f+k*.5/SUB)/30); im=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=96),np.uint8),1).astype(np.uint16); acc=im if acc is None else acc+im
                cv2.imwrite(f'{out}/{f:04d}.jpg',((acc+SUB//2)//SUB).astype(np.uint8),[1,96])
        await br.close()
if __name__=='__main__':
    m=sys.argv
    asyncio.run(main(m[1],'sheet',0,0,8402,m[3]) if m[2]=='sheet' else main(m[1],'run',int(m[3]),int(m[4]),int(m[5]),m[6]))
