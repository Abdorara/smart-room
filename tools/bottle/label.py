from playwright.sync_api import sync_playwright
import sys
D={'orange':('ORANGE','#ffb8cf','#ff8f0a','#fff6ef','#5b0c2c','5 and a half oranges.','Nothing else.'),'moro':('MORO','#ffb877','#b3142a','#fff3df','#5a0a10','6 blood oranges','and a quarter grapefruit.'),'lime':('LIME','#4c1a63','#b9d63a','#d9b3ff','#f6e9ff','Lime, cold water,','cane sugar, fresh mint.')}
W,H=2700,2000   # 250 degrees around, front in the middle
with sync_playwright() as p:
    b=p.chromium.launch()
    for k,(n,bg,ju,nc,ink,l1,l2) in D.items():
        pg=b.new_page(viewport={'width':W,'height':H})
        ticks=''.join(f'<i style="bottom:{120+i*88}px;width:{110 if i%5==0 else 56}px"></i>'+(f'<u style="bottom:{120+i*88}px">{i*25}</u>' if i%5==0 and i else '') for i in range(0,21))
        html=f'''<meta charset=utf-8><style>@font-face{{font-family:G;src:url(/site/fonts/gasoek.woff2)}}@font-face{{font-family:O;src:url(/site/fonts/onest.woff2);font-weight:100 900}}
*{{margin:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;background:{bg};position:relative;overflow:hidden;color:{ink};font:700 54px/1.2 O}}
.j{{position:absolute;left:0;right:0;bottom:0;height:560px;background:{ju}}}.n{{position:absolute;left:{W/2-660}px;width:1320px;bottom:330px;height:700px}}.n svg{{width:100%;height:100%;overflow:visible}}
.c{{position:absolute;left:{W/2-520}px;top:215px;width:1040px;height:1040px;clip-path:circle(48.4%)}}
.t{{position:absolute;left:{W/2-660}px;width:1320px;top:92px;display:flex;justify-content:space-between;align-items:center}}.t b{{font:400 120px/1 G}}
.b{{position:absolute;left:{W/2-660}px;width:1320px;bottom:92px;display:flex;justify-content:space-between;align-items:end;color:{'#fff1e6' if k=='moro' else '#3a0a12'};font-size:56px}}.b b{{font:400 128px/.8 G}}
.m{{position:absolute;right:300px;top:0;bottom:0;color:{ink}}}.m i{{position:absolute;right:0;height:10px;background:currentColor}}.m u{{position:absolute;right:140px;transform:translateY(42%);text-decoration:none;font-size:52px;line-height:1}}</style>
<div class=j></div><img class=c src=/site/{k}.webp><div class=n><svg id=s><text id=x y=0 font-family=G font-size=400 fill="{nc}">{n}</text></svg></div><div class=t><b>Asra</b><span>One squeeze</span></div><div class=b><span>{l1}<br>{l2}</span><b>500 ml</b></div><div class=m>{ticks}</div>
<script>document.fonts.load('400px G').then(()=>{{const x=document.getElementById('x'),b=x.getBBox();x.setAttribute('y',0);const c=document.createElement('canvas').getContext('2d');c.font='400px G';const m=c.measureText('{n}'),h=m.actualBoundingBoxAscent;x.setAttribute('transform',`translate(${{0}},700) scale(${{1320/m.width}},${{700/h}})`);document.title='ok'}})</script>'''
        pg.route('**/lab.html',(lambda h:(lambda r:r.fulfill(body=h,content_type='text/html')))(html)); pg.route('**/site/**',lambda r:r.fulfill(path='/home/claude/work/site/'+r.request.url.split('/site/')[1]))
        pg.goto('http://x.test/lab.html'); pg.wait_for_function("document.title=='ok'"); pg.wait_for_timeout(300); pg.screenshot(path=f'/home/claude/work/blend/label-{k}.png')
    b.close()
