# a small server for the shots: /site is the folder of the website, three.js comes from npm
import http.server, threading, os, functools, mimetypes
mimetypes.add_type('text/javascript','.js'); mimetypes.add_type('font/woff2','.woff2')
ROOT=os.path.dirname(os.path.abspath(__file__)); SITES='/home/claude/smart-room/sites'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        p=p.split('?')[0].split('#')[0]
        if p.startswith('/site/'): return SITES+'/'+p[6:]
        return ROOT+p
    def log_message(s,*a): pass
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
def serve(port):
    h=http.server.ThreadingHTTPServer(('127.0.0.1',port),H); threading.Thread(target=h.serve_forever,daemon=True).start(); return h
def page(b,**k):
    c=b.new_context(**k); c.route('**/cdn.jsdelivr.net/**',lambda r: r.fulfill(path=ROOT+'/node_modules/three/'+r.request.url.split('three@0.170.0/')[1],headers={'content-type':'text/javascript','access-control-allow-origin':'*'}))
    g=c.new_page(); g.on('console',lambda m: print('LOG',m.type,m.text[:1500]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'swiftshader' not in m.text.lower() else None); g.on('pageerror',lambda e: print('ERR',str(e)[:1500])); return g
ARGS=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
