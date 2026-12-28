import asyncio,sys,http.server,functools,threading
from playwright.async_api import async_playwright
NPM='/tmp/claude-0/-home-claude/436ae7cc-87d4-5643-9778-02d392de2977/scratchpad/work/npm/node_modules/three/'
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve(d,port):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(Q,directory=d)); threading.Thread(target=s.serve_forever,daemon=True).start()
async def cdn(ctx):
    async def h(r): p=r.request.url.split('three@0.170.0/')[1]; await r.fulfill(path=NPM+p,content_type='text/javascript',headers={'Access-Control-Allow-Origin':'*'})
    await ctx.route('https://cdn.jsdelivr.net/**',h)
