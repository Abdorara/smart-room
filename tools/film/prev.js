// node prev.js page out N w t1,t2,...  (small contact sheet of moments)
(async()=>{const [pg,out,N,cols,ts]=process.argv.slice(2);const L=require('./lib');const o=await L.open({viewport:{width:1080,height:1920}});const p=o.page;await p.goto(o.base+`/${pg}?w=1080&h=1920&sh=1024&soft=2.5`);await p.waitForFunction(()=>self.ready&&self.timed,null,{timeout:120000});
const files=[];let i=0;for(const t of ts.split(',')){await p.evaluate(([t,N])=>{at(t);S.render(N||passes(t))},[+t,+N]);const f=`pv${i++}.jpg`;await p.screenshot({path:f,type:'jpeg',quality:90});files.push(f)}await o.close();
require('child_process').execFileSync('python3',['-c',`
from PIL import Image
import sys
fs=sys.argv[3:];c=int(sys.argv[2]);w=2000//c;h=w*16//9
W=Image.new('RGB',(w*c,h*((len(fs)+c-1)//c)))
for i,f in enumerate(fs): W.paste(Image.open(f).resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
W.save(sys.argv[1],quality=90)`,out,cols,...files])})()
