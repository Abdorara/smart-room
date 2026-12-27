// EXAMPLE of 27 December 2026 (Tira Tira). Copy it and change the path of the pointer, the clicks and the scroll. Film at 60 pictures a second.
// node cap.js outdir dpr [f0 f1 step]   films the site, frame by frame, with a cursor that acts like a hand
(async()=>{const [out,dpr,f0=0,f1=900,st=1]=process.argv.slice(2);const L=require('./lib'),fs=require('fs');fs.mkdirSync(out,{recursive:true});const o=await L.open({viewport:{width:1440,height:900},dpr:+dpr});const p=o.page;await p.addInitScript(d=>{self.still=1;self.dpr=d},+dpr);await p.goto(o.base+'/site/index.html#en');await p.waitForFunction(()=>self.tira&&tira.ok,null,{timeout:90000});await p.waitForTimeout(2500);
await p.evaluate(()=>{document.documentElement.style.scrollBehavior='auto';document.querySelector('.how').style.transition='none';document.querySelectorAll('img').forEach(i=>i.loading='eager');
const T=15,B=T/14,A=tira.A,sm=x=>(x=Math.max(0,Math.min(1,x)),x*x*(3-2*x)),io=x=>(x=Math.max(0,Math.min(1,x)),x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2);
const by=m=>A.slices.reduce((a,s)=>Math.abs(s.g.mid-m)<Math.abs(a.g.mid-m)?s:a);const at=(s,r=.62)=>{A.aim();const v=s.axis.clone().multiplyScalar(r).setY(.07).project(tira.S.cam);return [(v.x+1)/2*1440,(1-v.y)/2*900]};
scrollTo(0,0);tira.tick(1/60,false);const S1=by(1.87),S2=by(.89),a1=at(S1),a2=at(S2,.58);
const el=q=>{const r=document.querySelector(q).getBoundingClientRect();return [r.left,r.top+scrollY,r.width,r.height]};const top=q=>document.querySelector(q).getBoundingClientRect().top+scrollY;
const Y1=top('#halves')-0,Y2=top('#menu')+10;const mid=(q,y,dx=.5)=>{const r=el(q);return [r[0]+r[2]*dx,r[1]+r[3]*.55-y]};
// pointer path: [time, x, y, ease]
const g1=[a1[0]-690,a1[1]+34];const K=[];const key=(t,x,y)=>K.push([t,x,y]);
const pull1=t0=>{key(t0,...a1);key(t0+.42,a1[0]-150,a1[1]-22);key(t0+1.15,a1[0]-430,a1[1]-26);key(t0+1.95,...g1);};
const t0=-1.15;pull1(t0);key(B*.98,g1[0]-6,g1[1]+2);
key(B*1.62,a2[0]+6,a2[1]-4);key(B*1.72,...a2);key(B*2.2,a2[0]-190,a2[1]-10);key(B*2.9,a2[0]-560,a2[1]+6);key(B*3.0,a2[0]-600,a2[1]+8);key(B*3.12,a2[0]-600,a2[1]+8);
const c=(t,q,y,dx)=>{const m=mid(q,y,dx);key(t-.10,...m);key(t+.14,m[0]+1,m[1]);return m};
c(B*4.5,'#L label:has([value=funghi])',Y1,.45);c(B*5.75,'#R label:has([value=verdura])',Y1,.4);c(B*6.75,'#L label:has([value=pepperoni])',Y1,.42);c(B*7.75,'#size label:last-of-type',Y1);c(B*8.5,'#add',Y1,.55);
c(B*9.75,'#tb tr:nth-child(3) td:nth-child(3)',Y2);c(B*10.25,'#tb tr:nth-child(5) td:nth-child(4)',Y2);
key(B*11.6,a1[0]+70,a1[1]-120);key(T+t0-.12,a1[0]+2,a1[1]-1);pull1(T+t0);
const pos=t=>{let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const a=K[i],b=K[i+1],P=K[Math.max(0,i-1)],N=K[Math.min(K.length-1,i+2)],h=b[0]-a[0],u=Math.max(0,Math.min(1,(t-a[0])/h));const hold=Math.hypot(b[1]-a[1],b[2]-a[2])<8;const drag=(t>t0&&t<B)||(t>B*1.72&&t<B*3)||(t>T+t0);if(hold)return [a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u];if(!drag){const e=io(u)*.75+sm(u)*.25,L=Math.hypot(b[1]-a[1],b[2]-a[2]),c=Math.sin(Math.PI*e)*Math.min(46,L*.07);return [a[1]+(b[1]-a[1])*e+(b[2]-a[2])/L*c,a[2]+(b[2]-a[2])*e-(b[1]-a[1])/L*c]}
 const m=(k)=>{const d=(N[0]-a[0])||1,d2=(b[0]-P[0])||1;return [(b[k]-P[k])/d2*h,(N[k]-a[k])/d*h]};const H=k=>{let [m0,m1]=m(k);if(a[0]===t0||a[0]===T+t0||a[0]===B*1.72)m0=0;const u2=u*u,u3=u2*u;return (2*u3-3*u2+1)*a[k]+(u3-2*u2+u)*m0+(-2*u3+3*u2)*b[k]+(u3-u2)*m1};return [H(1),H(2)]};
const scroll=t=>{const e1=io((t-B*3.2)/(B*1.0)),e2=io((t-B*8.75)/(B*.85)),e3=io((t-B*10.6)/(B*1.35));return Y1*e1+(Y2-Y1)*e2-Y2*e3};
const click=q=>document.querySelector(q).click();const E=[[t0,()=>{A.seed=1;A.grab(S1,...pos(t0))}],[B,()=>{S1.torn=true;A.drop()}],[B*1.72,()=>A.grab(S2,...pos(B*1.72))],[B*3,()=>{S2.torn=true;A.drop()}],
[B*4.5,()=>click('#L [value=funghi]')],[B*5.75,()=>click('#R [value=verdura]')],[B*6.75,()=>click('#L [value=pepperoni]')],[B*7.75,()=>click('#size [value="2"]')],[B*8.5,()=>click('#add')],[B*9.75,()=>click('#tb tr:nth-child(3) td:nth-child(3) button')],[B*10.25,()=>click('#tb tr:nth-child(5) td:nth-child(4) button')],[T+t0,()=>{A.fresh();A.seed=1;A.grab(S1,...pos(T+t0))}]];
let clock=t0-.001,done=0;self.to=(t,draw)=>{while(clock<t-1e-6){const d=Math.min(1/60,t-clock);clock+=d;while(done<E.length&&E[done][0]<=clock+1e-6)E[done++][1]();const y=Math.round(scroll(clock)*2)/2;if(Math.abs(scrollY-y)>.2)scrollTo(0,y);const q=pos(clock);if(A.grabbed)A.move(...q);const last=clock>=t-1e-6;tira.tick(d,last&&draw)}document.querySelector('#top').classList.toggle('held',!!A.grabbed);
 document.getAnimations().forEach(a=>{a.pause();a.currentTime=(a.currentTime||0)+1000/60});const q=pos(t);const press=(t>t0&&t<B)||(t>B*1.72&&t<B*3)||t>=T+t0||[4.5,5.75,6.75,7.75,8.5,9.75,10.25].some(b=>t>B*b-.05&&t<B*b+.12);return [q[0],q[1],press?1:0,scrollY]}});
const cur=[];for(let f=0;f<+f1;f++){const want=f>=+f0&&(f-f0)%st===0;const c=await p.evaluate(([t,d])=>to(t,d),[f/60,want]);cur[f]=c;if(want)await p.screenshot({path:`${out}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:94,timeout:0});if(f%30===0)fs.writeFileSync(out+'/log',f+'')}
fs.writeFileSync(out+'/cursor.json',JSON.stringify(cur));await o.close()})()
