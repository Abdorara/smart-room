# films sites/sakna for the laptop Reel: python3 cap.py f0 f1 step   (60 pictures a second, 12 s, 1200x750 at 1.5)
import asyncio,re,sys,json
sys.path.insert(0,'/home/claude/h')
from playwright.async_api import async_playwright
from shot import ARGS,serve,route
F0,F1,ST=map(int,sys.argv[1:4]); B=float(open('beat').read())
JS='''(B)=>{
const T=12,N=720,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>(x=cl(x),x*x*(3-2*x)),io=x=>(x=cl(x),x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2),mid=q=>{const r=document.querySelector(q).getBoundingClientRect();return [r.left+r.width*.52,r.top+r.height*.6]};
const hx=h=>{const r=document.querySelector('#hr').getBoundingClientRect(),w=44;return [r.left+w/2+(r.width-w)*(h-6)/16,r.top+r.height*.62]};
const M=BEATS=>BEATS*B,fl=k=>mid(`#floors button[data-p=${k}]`);
// hours: golden evening, then the hand pulls the sun down into the night, later back through noon to the evening
const HR=[[0,17.3],[7,17.3],[10.6,21.35],[16.1,21.35],[18.6,12.2],[20.3,17.3],[24,17.3]];
const hour=b=>{let i=0;while(i<HR.length-2&&b>HR[i+1][0])i++;const a=HR[i],c=HR[i+1];return a[1]+(c[1]-a[1])*io((b-a[0])/(c[0]-a[0]))*1};
const dragH=b=>(b>=6.9&&b<=10.7)||(b>=16&&b<=20.4);
// two walks around the house, half a turn each
const TURN=[[11.6,13.6],[14.0,15.55]];const X0=905,X1=262;
const yaw=b=>-34+(sm((b-11.6)/2.0)*180+sm((b-14.0)/1.55)*180);
const K=[[0,...fl('first')],[2.7,...fl('ground')],[3.0,...fl('ground')],[4.2,1010,540],[6.7,...hx(17.3)],[10.7,...hx(21.35)],[11.5,X0,400],[11.6,X0,400],[13.6,X1,415],[13.7,X1,415],[13.95,X0-60,395],[14.0,X0-60,395],[15.55,X1-60+0,420],[15.9,...hx(21.35)],[20.4,...hx(17.3)],[21.0,...fl('house')],[21.2,...fl('house')],[22.4,900,470],[23.75,...fl('first')],[24,...fl('first')]];
const pos=b=>{if(dragH(b))return hx(hour(b));for(const [a,c] of TURN)if(b>=a&&b<=c){const i=K.findIndex(k=>k[0]===a),u=sm((b-a)/(c-a));return [K[i][1]+(K[i+1][1]-K[i][1])*u,K[i][2]+(K[i+1][2]-K[i][2])*u]}let i=0;while(i<K.length-2&&b>K[i+1][0])i++;const a=K[i],c=K[i+1],u=(b-a[0])/(c[0]-a[0]),D=Math.hypot(c[1]-a[1],c[2]-a[2]);if(D<3)return [c[1],c[2]];const e=io(u)*.5+sm(u)*.5,cv=Math.sin(Math.PI*e)*Math.min(34,D*.07);return [a[1]+(c[1]-a[1])*e+(c[2]-a[2])/D*cv,a[2]+(c[2]-a[2])*e-(c[1]-a[1])/D*cv]};
const CL=[[0,'first'],[3,'ground'],[21.1,'house']];let done=new Set();
document.getAnimations().forEach(a=>a.pause());
self.one=(f)=>{const t=f/60,b=t/B;if(f===0)done=new Set();for(const [x,k] of CL)if(b>=x-1e-6&&!done.has(k)){done.add(k);sakna.open(k)}
 if(dragH(b))sakna.setHour(hour(b));const y=yaw(b)-(b>=16?360:0);sakna.sp.yaw.x=sakna.sp.yaw.to=y;sakna.sp.yaw.v=0;self.saknaTurn=TURN.some(([a,c])=>b>=a&&b<=c);sakna.tick(1/60);sakna.sp.yaw.x=y;
 document.getAnimations().forEach(a=>{a.pause();a.currentTime=(a.currentTime||0)+1000/60});
 const bs=[...document.querySelectorAll('#floors button')];for(const [x,k] of CL){const e=bs.find(q=>q.dataset.p===k),d=(b>x-.1&&b<x+.16)||(b>x+24-.1);e.style.transform=d?'scale(.965)':''}
 const p=pos(b);const press=dragH(b)||TURN.some(([a,c])=>b>=a&&b<=c)||CL.some(([x])=>(b>x-.1&&b<x+.16)||b>x+24-.1);return [p[0],p[1],press?1:0,0]};
for(let f=0;f<N;f++)one(f);
}'''
async def main():
    serve(8520+F0%97)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); c=await b.new_context(viewport={'width':1200,'height':750},device_scale_factor=1.5); pg=await c.new_page(); await pg.route(re.compile('^https://'),route); pg.on('pageerror',lambda e:print('ERR',e))
        await pg.add_init_script('self.still=1.5'); await pg.goto(f'http://127.0.0.1:{8520+F0%97}/#en'); await pg.evaluate('sakna.ready'); await pg.wait_for_timeout(500); await pg.evaluate(JS,B)
        cur=[]
        for f in range(F1):
            cur.append(await pg.evaluate('f=>one(f)',f))
            if f>=F0 and (f-F0)%ST==0: await pg.evaluate('sakna.paint()'); await pg.screenshot(path=f'cap/{f:04d}.jpg',type='jpeg',quality=94)
            if f%30==0: open(f'cap/log{F0}','w').write(str(f))
        if F1==720: json.dump(cur,open('cap/cursor.json','w'))
        open(f'cap/log{F0}','w').write('done'); await b.close()
asyncio.run(main())
