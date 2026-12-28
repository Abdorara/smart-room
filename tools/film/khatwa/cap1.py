# films the phone version of the site for the Reel: 390x864 at 2, the shoe itself is added in Blender
import sys,json,os; sys.path.insert(0,'t')
from web import *
import numpy as np
BT=.75; FPS=30; J=json.load(open('reel1.json')); d1=dict(saddle='tomato',toe='bubble',laces='volt',outsole='mint')
import re; src=open('shoe/reel1.py').read(); ns={}; exec('\n'.join(l for l in src.split('\n') if l.startswith(('D2=','D3=','WORLD='))),ns); D2,D3,WORLD=ns['D2'],ns['D3'],ns['WORLD']
def hom(q):
    A=[];b=[]
    for (x,y),(X,Y) in zip(((0,0),(390,0),(390,864),(0,864)),q): A+=[[x,y,1,0,0,0,-X*x,-X*y],[0,0,0,x,y,1,-Y*x,-Y*y]]; b+=[X,Y]
    return np.append(np.linalg.solve(np.array(A,float),np.array(b,float)),1).reshape(3,3)
def inv(f,x,y): v=np.linalg.inv(hom(J['corners'][f%360]))@[x,y,1]; return v[:2]/v[2]
async def main(frames,d):
    os.makedirs(d,exist_ok=True); serve('site',8811); taps=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport={'width':390,'height':864},device_scale_factor=2); await cdn(c); pg=await c.new_page(); await pg.add_init_script('self.still=1'); await pg.goto('http://127.0.0.1:8811/index.html'); await pg.evaluate('khatwa.ready')
        await pg.add_style_tag(content='#gl{display:none}'); K=await pg.evaluate("()=>{const g=(s)=>{const r=document.querySelector(s).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]};const o={};for(const e of document.querySelectorAll('#dyes button'))o[e.dataset.c]=[e.getBoundingClientRect().x+e.offsetWidth/2,e.getBoundingClientRect().y+22];o.join=g('#join');o.luck=g('#luck');o.again=g('#again');return o}")
        ev={}
        for bb,w,cc in WORLD: ev[round(bb*BT*FPS)]=(bb,w,cc)
        await pg.evaluate("()=>{khatwa.setOpen(true)}")
        for f in range(360):
            if f in ev:
                bb,w,cc=ev[f]; X,Y=J['parts'][str(bb)]; x,y=inv(f,X,Y); r=2150*390/556/1.02
                if w!='mark':
                    if bb%2: await pg.evaluate(f"()=>{{khatwa.select('{w}');khatwa.world('{w}','{cc}',{x},{y},false,{r})}}"); taps.append((f,'part',X,Y))
                    else: await pg.evaluate(f"()=>{{khatwa.dress['{w}']='{cc}';khatwa.say();khatwa.world('{w}','{cc}',{x},{y},false,{r})}}"); taps.append((f,'ui',*K[cc]))
                elif bb<10: await pg.evaluate(f"()=>{{khatwa.setOpen(false);khatwa.world('mark','tomato',{x},{y},false,{r})}}"); taps.append((round(9.02*BT*FPS),'ui',*K['join']))
                elif bb<14: await pg.evaluate(f"(d)=>{{khatwa.wear(d,true);khatwa.select(null);khatwa.world('mark','{cc}',{x},{y},false,{r})}}",D2 if bb<12 else D3); taps.append((f,'ui',*K['luck']))
                else: await pg.evaluate(f"()=>{{khatwa.wear({{}},true);khatwa.select(null);khatwa.world('mark','chalk',{x},{y},false,{r})}}"); taps.append((f,'ui',*K['again']))
            if f==round(15.45*BT*FPS): await pg.evaluate("()=>khatwa.setOpen(true)")
            if frames is None or f in frames: await pg.screenshot(path=f'{d}/p{f:04d}.jpg',type='jpeg',quality=95)
            await pg.evaluate("()=>khatwa.tick(1/30)")
        await b.close()
    json.dump(taps,open('taps.json','w')); print(taps)
fr=None if sys.argv[1]=='all' else {round(float(x)*BT*FPS)%360 for x in sys.argv[1].split(',')}
asyncio.run(main(fr,sys.argv[2]))
