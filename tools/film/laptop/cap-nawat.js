// films sites/nawat for the laptop Reel: node cap-nawat.js outdir dpr f0 f1 step      (60 pictures a second, 12 s, beat .75 s = 80 bpm)
(async()=>{const [out,dpr,f0=0,f1=720,st=1]=process.argv.slice(2);const L=require('./lib'),fs=require('fs');fs.mkdirSync(out,{recursive:true});const o=await L.open({viewport:{width:1440,height:900},dpr:+dpr});const p=o.page;
// the clock of the page belongs to the film
await p.addInitScript(()=>{let now=1000,q=[];self.__raf=self.requestAnimationFrame.bind(self);performance.now=()=>now;self.requestAnimationFrame=f=>{q.push(f);return q.length};self.cancelAnimationFrame=()=>{};self.vt=ms=>{now+=ms;const k=q;q=[];for(const f of k)f(now)}});
await p.goto(o.base+'/site/index.html#en');await p.waitForFunction(()=>self.nw,null,{timeout:90000});await p.waitForTimeout(1500);await p.evaluate(()=>document.fonts.ready);
await p.evaluate(async()=>{document.documentElement.style.scrollBehavior='auto';document.querySelectorAll('img').forEach(i=>{i.loading='eager'});await Promise.all([...document.images].map(i=>i.decode().catch(()=>0)));
const T=12,B=.75,H=900,sm=x=>(x=Math.max(0,Math.min(1,x)),x*x*(3-2*x)),io=x=>(x=Math.max(0,Math.min(1,x)),x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2);
const topOf=q=>{const e=document.querySelector(q);return e.getBoundingClientRect().top+scrollY};const $=q=>document.querySelector(q);
const YR=topOf('#roast')+4,YS=topOf('#goods')-120,YF=topOf('#fruit'),YT=topOf('#story'),LT=$('#story').offsetHeight-H;
// how far the page really moves on the screen: nothing while a scene is pinned
const PIN=[[0,H*.5],[YT,YT+LT],[YR-4,YR-4+$('#roast').offsetHeight-H]];const moved=y=>y-PIN.reduce((s,[a,b])=>s+Math.max(0,Math.min(y,b)-a),0);
const slider=$('#deg');scrollTo(0,YR);const sr=slider.getBoundingClientRect();const sx=v=>sr.left+18+(sr.width-36)*v/100,sy=sr.top+22;scrollTo(0,YS);const bt=[...document.querySelectorAll('.goods .btn')].map(b=>{const r=b.getBoundingClientRect();return [r.left+r.width*.55,r.top+r.height*.6]});
// scroll: [beat, y] with an easing between the points
const SC=[[0,YR],[3.15,YR,'io'],[4.35,YS,'io'],[6.45,YS,'io'],[7.7,0,'io'],[8.5,0,'io'],[9.5,YF-60,'s'],[9.8,YF+40,'l'],[10.6,YT+LT*.055,'s'],[11.55,YT+LT*.30,'s'],[12.45,YT+LT*.60,'s'],[13.4,YT+LT*.93,'s'],[14.6,YR,'io'],[16,YR]];
const scroll=t=>{const b=t/B;for(let i=0;i<SC.length-1;i++){const a=SC[i],c=SC[i+1];if(b<=c[0]){const u=(b-a[0])/(c[0]-a[0]);return a[1]+(c[1]-a[1])*(c[2]==='io'?io(u):c[2]==='s'?sm(u)*.7+u*.3:u)}}return YR};
// slider value while the hand holds it
const V=t=>{const b=t/B;if(b<8)return 34+(100-34)*(sm((b)/1.75));return 8+(34-8)*io((b-15.0)/1.0)*1};
const K=[[0,sx(34),sy],[1.75,sx(100),sy],[2.05,900,420],[2.10,900,420],[2.55,610,470],[3.0,880,440],[3.06,880,440],[4.6,bt[1][0]-40,bt[1][1]+90],[4.95,...bt[1]],[5.12,...bt[1]],[5.95,...bt[2]],[6.12,...bt[2]],[7.4,980,560],[8.4,640,520],[9.6,760,470],[11,840,520],[12.6,740,470],[14.0,900,560],[14.8,sx(8)+4,sy-2],[15.0,sx(8),sy],[16,sx(34),sy]];
const pos=t=>{const b=t/B;if(b<=1.75)return [sx(V(t)),sy];if(b>=15)return [sx(V(t)),sy];let i=0;while(i<K.length-2&&b>K[i+1][0])i++;const a=K[i],c=K[i+1],u=(b-a[0])/(c[0]-a[0]),D=Math.hypot(c[1]-a[1],c[2]-a[2]);if(D<3)return [c[1],c[2]];const e=io(u)*.6+sm(u)*.4,cv=Math.sin(Math.PI*e)*Math.min(38,D*.07);return [a[1]+(c[1]-a[1])*e+(c[2]-a[2])/D*cv,a[2]+(c[2]-a[2])*e-(c[1]-a[1])/D*cv]};
const setV=v=>{slider.value=v;slider.dispatchEvent(new Event('input'))};
const click=i=>document.querySelectorAll('.goods .btn')[i].click();let hov=null;const hover=e=>{if(hov===e)return;hov&&hov.querySelector('img').style.removeProperty('transform');hov=e;if(e){const im=e.querySelector('img');im.style.transform=`translateY(-10px) rotateY(${getComputedStyle(e).getPropertyValue('--ry')})`}};
let clock=0,last=null,ev=new Set();const once=(k,f)=>{if(!ev.has(k)){ev.add(k);f()}};
const cartReset=()=>{cart={guji:1};basket()};
self.step1=t=>{const b=t/B;const q=pos(t);if(Math.abs(scrollY-scroll(t))>.3){scrollTo(0,scroll(t));dispatchEvent(new Event('scroll'))}
 if(b<=1.8||b>=15)setV(V(t));if(b>2.10&&b<3.0&&last)nw.turn((q[0]-last[0])*.36,(q[1]-last[1])*1.2);last=q;nw.mx=q[0]/1440*2-1;
 if(b>5.02)once('a',()=>click(1));if(b>6.02)once('b',()=>click(2));if(b>8&&b<14)once('r',()=>{cartReset();nw.reset();roast.touched=false});
 const goods=document.querySelectorAll('.goods article');hover(b>4.3&&b<6.9?(b<5.5?goods[1]:goods[2]):null);
 for(const [i,x] of [[1,5.02],[2,6.02]]){const e=document.querySelectorAll('.goods .btn')[i];e.style.background=(b>x-.12&&b<x+.4)?'#a40f21':'';e.style.transform=(b>x-.05&&b<x+.12)?'scale(.96)':''}
 vt(1000/60);document.getAnimations().forEach(a=>{a.pause();a.currentTime=(a.currentTime||0)+1000/60});
 const press=b<1.75||b>15||(b>2.08&&b<3.02)||[5.02,6.02].some(x=>b>x-.05&&b<x+.12);return [q[0],q[1],press?1:0,moved(scroll(t))]};
// one silent round before, so that the film begins in the state in which it ends
cartReset();for(let f=0;f<60;f++){}
for(let f=420;f<720;f++)step1(f/60);ev=new Set();last=null});
const cur=[];for(let f=0;f<+f1;f++){const want=f>=+f0&&(f-f0)%st===0;cur[f]=await p.evaluate(t=>step1(t),f/60);if(want)await p.screenshot({path:`${out}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:94,timeout:0});if(f%30===0)fs.writeFileSync(out+'/log',f+'')}
fs.writeFileSync(out+'/cursor.json',JSON.stringify(cur));fs.writeFileSync(out+'/log','done');await o.close()})()
