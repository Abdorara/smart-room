import asyncio,re,os,sys,threading,http.server,functools
from playwright.async_api import async_playwright
ROOT='/home/claude/w'; ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--force-color-profile=srgb']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve(port,root=ROOT+'/site'):
    h=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(Q,directory=root)); threading.Thread(target=h.serve_forever,daemon=True).start()
async def route(r):
    u=r.request.url; m=re.search(r'three@0\.170\.0/(.*)$',u)
    if m: await r.fulfill(path=ROOT+'/node_modules/three/'+m[1].split('?')[0],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
    else: print('blocked',u); await r.abort()
def watch(g):
    g.on('response',lambda r:print('404',r.url) if r.status==404 and 'favicon' not in r.url else None)
    g.on('pageerror',lambda e:print('ERR',str(e)[:1200])); g.on('console',lambda m:print('LOG',m.text[:1500]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'swiftshader' not in m.text.lower() else None)
