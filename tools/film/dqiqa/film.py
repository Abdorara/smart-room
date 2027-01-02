# python3 film.py page sheet 0,1,2 out.jpg cols scale [fine]   |   python3 film.py page run f0 f1 dir port [fine]
# page is film11 or story11. Folder: srv.py, node_modules, film -> tools/film/dqiqa; /site is the folder sites/ of the repository
import sys, os, io, time; import numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image
sys.path.insert(0, os.getcwd()); import srv
page, mode, *a = sys.argv[1:]; port = int(a[3]) if mode == 'run' else 8400+os.getpid()%90; srv.serve(port); W, H = 1080, 1920
with sync_playwright() as p:
    b = p.chromium.launch(args=srv.ARGS); g = srv.page(b, viewport={'width': W, 'height': H}); g.set_default_timeout(240000)
    g.add_init_script("if(location.pathname.includes('/dqiqa/index')){self.still=1;self.film=1;self.at=36528}"); g.goto(f'http://127.0.0.1:{port}/film/{page}.html'); g.wait_for_function('!!self.go'); g.evaluate('go()')
    shot = lambda q=97: Image.open(io.BytesIO(g.screenshot(type='jpeg', quality=q))).convert('RGB')
    if mode == 'sheet':
        T = [float(x) for x in a[0].split(',')]; c = int(a[2]); s = float(a[3]); fine = int(a[4]) if len(a) > 4 else 5; w, h = int(W*s), int(H*s); S = Image.new('RGB', (w*c, h*(-(-len(T)//c))))
        for i, t in enumerate(T): k = time.time(); g.evaluate('([t,n])=>frame(t,n)', [t, fine]); S.paste(shot().resize((w, h), Image.LANCZOS), (i%c*w, i//c*h)); print(t, round(time.time()-k, 1), flush=True)
        S.save(a[1], quality=90)
    else:
        f0, f1, d = int(a[0]), int(a[1]), a[2]; fine = int(a[4]) if len(a) > 4 else 10; os.makedirs(d, exist_ok=True); s0 = time.time(); n0 = 0
        for f in range(f0, f1):
            q = f'{d}/{f:04d}.jpg'; t = f/30
            if os.path.exists(q): continue
            n = g.evaluate('t=>moments(t)', t); s = 0
            for i in range(n): g.evaluate('([t,n])=>frame(t,n)', [t+i/n*.55/30, fine]); s = s+(np.asarray(shot()).astype(np.float32)/255)**2.2
            Image.fromarray(((s/n)**(1/2.2)*255+.5).astype(np.uint8)).save(q, quality=96); n0 += 1
            if n0%10 == 0: print(f, round((time.time()-s0)/n0, 2), flush=True)
    b.close()
