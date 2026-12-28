import asyncio,sys,http.server,functools,threading,os,mimetypes
from playwright.async_api import async_playwright
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve(d,port):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(Q,directory=d)); threading.Thread(target=s.serve_forever,daemon=True).start()
async def cdn(ctx):
    async def h(r):
        u=r.request.url; p=u.split('three@0.170.0/')[1]; await r.fulfill(path='/home/claude/work/node_modules/three/'+p,content_type='text/javascript',headers={'Access-Control-Allow-Origin':'*'})
    await ctx.route('https://cdn.jsdelivr.net/**',h)
