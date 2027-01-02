# python3 post.py pics [passes]  : the pictures inside the watch, the cover and the phone   |   python3 post.py cards out-name : the six cards at double size
import sys, os, io; sys.path.insert(0, os.getcwd()); import srv
from playwright.sync_api import sync_playwright
from PIL import Image
srv.serve(8333); U = 'http://127.0.0.1:8333/'; D = os.path.join(os.getcwd(), 'film/'); mode = sys.argv[1]
V = {2: ([2.2, 6.4, 1.2], 8.0, .12, -.42, 0, 30, .14), 3: ([.9, -4.6, 1.6], 9.6, .08, -.36, 0, 30, .14), 4: ([-5.5, -7.9, 1.6], 4.0, -.05, -.6, -.45, 36, .07), 5: ([-9.3, -5.0, 3], 5.2, .15, -.55, .10, 34, .11)}
with sync_playwright() as p:
    b = p.chromium.launch(args=srv.ARGS)
    if mode == 'pics':
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 24
        g = srv.page(b, viewport={'width': 1080, 'height': 980}, device_scale_factor=2); g.set_default_timeout(600000); g.goto(U+'t.html?film'); g.wait_for_function('!!self.ok'); g.evaluate("import('/film/many.js').then(m=>{self.M=m.many(G)})"); g.wait_for_function('!!self.M')
        for k, (P, h, az, el, rl, fov, lens) in V.items():
            g.evaluate("([p,h,az,el,rl,fov,lens,n])=>{shot({lift:320,deep:true,t:36528.02},{p,h,az,el,rl,fov,sx:.5,sy:.5});document.body.style.background='#060b0a';G.size(1080,980,2);G.U.uGain.value=1.34;{const c=Math.cos(.46),q=Math.sin(.46);G.U.uEnv.value.set(1,0,0,0,c,-q,0,q,c)};M.shot(n,{lens})}", [P, h, az, el, rl, fov, lens, n]); g.screenshot(path=f'{D}p{k}.png'); print(k, flush=True)
        g.set_viewport_size({'width': 1080, 'height': 1350}); g.evaluate("(n)=>{G.U.uGain.value=1.12;G.U.uEnv.value.identity();shot({a:'lahda',t:36528.02,tilt:[-.07,-.05],roll:-.12},{p:[0,0,4],h:0,r:432,fov:24,sx:.5,sy:.735});G.size(1080,1350,2);G.view.h=0;M.shot(n,{lens:0})}", n); g.screenshot(path=D+'p1.png'); g.context.close()
        g = srv.page(b, viewport={'width': 390, 'height': 844}, device_scale_factor=3); g.add_init_script('self.still=3;self.film=1;self.at=36528'); g.goto(U+'site/dqiqa/index.html#ar'); g.evaluate('dqiqa.ready'); g.evaluate("import('/film/many.js').then(m=>{self.M=m.many(dqiqa.G)})"); g.wait_for_function('!!self.M'); g.evaluate('n=>{dqiqa.v=1;dqiqa.tick(0);dqiqa.paint();M.shot(n,{lens:.10})}', max(12, n//2)); g.screenshot(path=D+'p-ar.png')
    else:
        g = srv.page(b, viewport={'width': 1080, 'height': 1350}, device_scale_factor=2)
        for k in range(1, 7): g.goto(U+f'film/post.html?n={k}'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(400); Image.open(io.BytesIO(g.screenshot())).convert('RGB').save(f'{sys.argv[2]}-{k}.jpg', quality=92)
    b.close()
