# shot.py out.jpg cols scale json-list of [w,h,view,s,opts]
import sys,json,asyncio,threading,http.server,functools,io,os
from PIL import Image
from playwright.async_api import async_playwright
ROOT='/home/claude/w'; PORT=int(os.environ.get('PORT','8100'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def end_headers(self): self.send_header('Cache-Control','no-store'); super().end_headers()
H.extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript','.woff2':'font/woff2','.webp':'image/webp'}
def serve(port=PORT):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(H,directory=ROOT)); threading.Thread(target=s.serve_forever,daemon=True).start()
ARGS=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--hide-scrollbars','--autoplay-policy=no-user-gesture-required']
def watch(g):
    g.on('console',lambda m: print('LOG',m.type,m.text[:600]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'GL Driver' not in m.text else None); g.on('pageerror',lambda e: print('ERR',str(e)[:900]))
async def main():
    serve(); L=json.loads(sys.argv[4]); c=int(sys.argv[2]); k=float(sys.argv[3])
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); g=await b.new_page(viewport=dict(width=1440,height=1200)); watch(g); await g.goto(f'http://127.0.0.1:{PORT}/test.html'); await g.evaluate('ready'); ims=[]
        import time
        for w,h,v,s,o in L:
            await g.set_viewport_size(dict(width=w,height=h)); t=time.time(); await g.evaluate('([w,h,v,s,o])=>shot(w,h,v,s,o)',[w,h,v,s,o]); ims.append(Image.open(io.BytesIO(await g.screenshot(type='png'))).convert('RGB')); print('ms',int((time.time()-t)*1000))
        ims=[i.resize((int(i.width*k),int(i.height*k)),Image.LANCZOS) for i in ims]; W=max(i.width for i in ims); HH=max(i.height for i in ims); S=Image.new('RGB',(W*c,HH*((len(ims)+c-1)//c)),(30,30,30))
        for i,m in enumerate(ims): S.paste(m,(i%c*W,i//c*HH))
        S.save(sys.argv[1],quality=90); await b.close()
if __name__=='__main__': asyncio.run(main())
