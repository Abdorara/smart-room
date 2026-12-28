# films sites/sniwa for the laptop Reel: python3 cap.py f0 f1 step   (60 pictures a second, 12 s, 1200x750 at 1.5)
import asyncio,sys,json,os
sys.path.insert(0,'/home/claude/work')
from shot import *
F0,F1,ST=map(int,sys.argv[1:4]); PICK=set(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 else None; os.makedirs('cap',exist_ok=True)
JS='''()=>{
const N=720,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>(x=cl(x),x*x*(3-2*x)),io=x=>(x=cl(x),x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2),mid=(q,a=.5,b=.6)=>{const r=document.querySelector(q).getBoundingClientRect();return [r.left+r.width*a,r.top+r.height*b]};
const K0=['baklawa','baklawa','makroud','mkhabez','mkhabez','tcharek','tcharek','dziriette','dziriette','makroud','ghribia','baklawa'],box=sniwa.box,H=(()=>{const p=box.screen(box.view.hand);return [p[0]+16,p[1]+16]})();
for(let i=0;i<12;i++)sniwa.kinds[i]=K0[i];
// moments in seconds; a piece lands half a second after the click
const PUT=[[.5,11],[1.5,12],[8.5,4],[9,5],[9.5,6],[10,7],[10.5,8],[11,9],[11.5,10]],KEY=[[4.5,'M'],[4.75,'Ma'],[5,'Mam'],[5.25,'Mama']],OPEN=7,BACK=7.3;
let run,P;self.setup=()=>{sniwa.set(9);for(let i=0;i<240;i++)sniwa.tick(1/60)};
const pts=()=>{const f=document.querySelector('#slip .fill').hidden,d=document.querySelector('#slip .done');if(f){P??={};P.who=mid('#who',.20,.5);P.go=mid('#go',.6,.6);P.open=mid('#open',.5,.5)}};
const path=()=>[[0,...H],[1.6,...H],[2.6,600,330],[3.4,560,430],[4.2,...P.who],[5.4,P.who[0]+60,P.who[1]+14],[6.1,430,330],[6.55,520,420],[6.95,...P.open],[7.15,...P.open],[8.35,...H],[12,...H]];
const pos=t=>{if(!P)return H;const K=path();let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const a=K[i],c=K[i+1],u=(t-a[0])/(c[0]-a[0]),D=Math.hypot(c[1]-a[1],c[2]-a[2]);if(D<3)return [c[1]+2.5*Math.sin(t*2.6),c[2]+2*Math.sin(t*3.7)];const e=io(u)*.5+sm(u)*.5,cv=Math.sin(Math.PI*e)*Math.min(34,D*.07);return [a[1]+(c[1]-a[1])*e+(c[2]-a[2])/D*cv,a[2]+(c[2]-a[2])*e-(c[1]-a[1])/D*cv]};
const CLICK=[...PUT.map(x=>x[0]),4.25,OPEN];let done;document.getAnimations().forEach(a=>a.pause());
self.one=f=>{const t=f/60;if(f===0)done=new Set();const hit=(k,x)=>t>=x-1e-6&&!done.has(k)&&(done.add(k),true);
 for(const [x,n] of PUT)if(hit('p'+x,x))sniwa.set(n);for(const [x,w] of KEY)if(hit('k'+x,x))sniwa.whom(w);if(hit('f',4.25)){document.querySelector('#who').focus({preventScroll:true})}if(hit('o',OPEN)){document.querySelector('#who').blur();sniwa.set(11)}if(hit('b',BACK))sniwa.set(3);if(hit('n',8.2))sniwa.whom('');
 const p=pos(t);box.tilt(p[0]/1200-.5,p[1]/750-.5);sniwa.tick(1/60);pts();
 document.getAnimations().forEach(a=>{a.pause();a.currentTime=(a.currentTime||0)+1000/60});
 const d=CLICK.some(x=>t>x-.07&&t<x+.12);const o=document.querySelector('#open');o.style.transform=t>OPEN-.07&&t<OPEN+.1?'scale(.95)':'';return [p[0],p[1],d?1:0,0]};
setup();for(let k=0;k<2;k++)for(let f=0;f<N;f++)one(f);
}'''
async def main():
    port=8600+F0%97; serve('/home/claude/work/sn/site',port)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport=dict(width=1200,height=750),device_scale_factor=1.5); await cdn(c); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',e))
        await g.add_init_script('self.still=1.5'); await g.goto(f'http://127.0.0.1:{port}/sniwa/index.html#en'); await g.evaluate('sniwa.ready'); await g.wait_for_timeout(400); await g.add_style_tag(content='#who{caret-color:transparent}:focus-visible{outline:none!important}'); await g.evaluate(JS); cur=[]
        for f in range(F1):
            cur.append(await g.evaluate('f=>one(f)',f))
            if (f in PICK) if PICK else (f>=F0 and (f-F0)%ST==0): await g.evaluate('sniwa.paint()'); await g.screenshot(path=f'cap/{f:04d}.jpg',type='jpeg',quality=94)
            if f%30==0: open(f'cap/log{F0}','w').write(str(f))
        if F1==720: json.dump(cur,open('cap/cursor.json','w'))
        open(f'cap/log{F0}','w').write('done'); await b.close()
asyncio.run(main())
