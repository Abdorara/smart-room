import {makePump} from './pump.js';
const $=s=>document.querySelector(s), cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)}, mix=(a,b,t)=>a+(b-a)*t, lin=h=>[1,3,5].map(i=>Math.pow(parseInt(h.slice(i,i+2),16)/255,2.2)), mu=(c,k)=>c.map(v=>v*k);
self.still=1; await document.fonts.load('620 100px Grenze'); await document.fonts.load('650 40px Hanken');
const Z=+(new URLSearchParams(location.search).get('s')||1), PU=makePump($('#f'),Z);
const LEN=15.6, T=[['#t0',0,2.35],['#t1',2.62,4.15],['#t2',4.35,5.92],['#t3',6.2,7.62],['#t5',10.35,11.6],['#t6',11.75,13.2],['#t7',13.35,14.52]], P0=6.1, SP=8.12;
/* ---------- the website ---------- */
const fr=$('#w'), dev=$('#dev'); await new Promise(r=>{ const k=()=>fr.contentWindow.layl?r():setTimeout(k,50); k(); }); const w=fr.contentWindow, d=w.document, L=w.layl; await L.ready; L.quiet(); d.querySelector('#hint').style.display='none';
const st=d.createElement('style'); st.textContent='*{transition:none!important}'; d.head.append(st);
const POP=[['header',10.0],['#hours',10.2],['#notes',10.4],['.sizes',10.6],['#price',10.8],['#keep',11.0],['#go',11.0]];
const W0={samar:['#8a52ff','#7a4be0'],qamra:['#3f5cff','#3c50d0']};
let c2=null, did={}; const col=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
function web(t){ // everything that happens in the shop, always in steps of a sixtieth
  if(c2===null){ c2=P0; L.pick('samar',true); L.spin=.30; L.E.S.veil=1.5; L.E.S.hold=0; L.E.clear(); L.run(3); L.E.S.veil=.55; }
  while(c2<t-1e-6){ const at=(k,s,f)=>{ if(c2>=s-1e-6&&!did[k]){ did[k]=1; f(); } };
    at('a',SP,()=>L.spray({dur:.80})); at('b',11.58,()=>{ L.pick('qamra'); L.E.S.dur=.62; }); at('c',13.18,()=>{ L.pick('samar'); L.E.S.dur=.62; }); if(c2>=13.9) L.spin=0;
    L.step((c2>11.55&&c2<14.2?1.5:1)/60); c2+=1/60; } }
const mk=(a,b,k)=>`rgb(${a.map((v,i)=>Math.round(v+(b[i]-v)*k))})`;
function ball(){ const p=L.E.proj([0,-.005,0]), H=844; return [p[0]*H, (1-p[1])*H, .392*L.E.S.bs*H]; } // middle and radius of the ball in the page
function headP(){ const S=L.E.S, a=L.E.proj([0,.801,0]), H=844; return [a[0]*H,(1-a[1])*H,.278*S.bs*H]; } // middle and height of the spray head in the page
const HB=PU.headBox(-.5);
self.frame=async(t,n=8)=>{ for(const [s,a,b] of T){ const e=$(s), k=ss(a,a+.16,t)*(1-ss(b-.12,b,t)); e.style.opacity=s==='#t0'?(t<2.4?1-ss(2.22,2.35,t):ss(15.2,15.42,t)):k; e.style.transform=`translateY(${(1-ss(a,a+.32,t))*(s==='#t0'?0:26)}px)`; }
  const f=$('#f'), tap=$('#tap'), ln=$('#ln'), pump=t<8.42, back=t>15.0; f.style.visibility=pump||back?'visible':'hidden'; dev.style.visibility=t<P0?'hidden':'visible'; ln.style.opacity=0;
  if(pump) PU.render(t,t>6.1?n+4:n); if(back){ PU.render(t-LEN,n); const w=1080*(1-ss(15.02,15.40,t)); f.style.clipPath=`inset(0 0 0 ${w}px)`; ln.style.left=w+'px'; ln.style.opacity=t<15.42?1:0; } else f.style.clipPath='none';
  if(t<P0||t>15.42){ return; }
  web(t);
  const Z0=1080/560, e=ss(8.25,10.45,t), q=e, k0=Z0*2.0; let k=Math.exp(mix(Math.log(k0),0,e)); $('#scr').style.borderRadius=69*ss(9.75,10.1,t)+'px'; $('#gls').style.opacity=ss(10.2,10.8,t); L.E.S.tone=1+.35*Math.exp(-Math.max(0,t-8.3)/.18);
  // the camera starts in the mist where the name begins and goes straight back until the phone stands there
  const fx=mix(118,195,ss(8.2,9.5,t)), fy=mix(205,422,ss(8.2,10.3,t)), sx=540, sy=mix(960,560+606,ss(9.0,10.45,t)); let x=sx-fx*1.4359*k, y=sy-fy*1.4359*k;
  if(k*560>1080){ x=Math.min(0,Math.max(1080-560*k,x)); y=Math.min(0,Math.max(1920-1212*k,y)); } else { x=540-280*k; const s=ss(Z0,1.0,k); y=mix(Math.min(0,Math.max(1920-1212*k,sy-fy*1.4359*k)),560,1-(k-1)/(Z0-1)); }
  if(t>14.45){ const h=headP(), g=ss(14.45,15.12,t), G=g*g*(1.6-.6*g), s1=HB.h/(h[2]*1.4359); k=Math.exp(mix(0,Math.log(s1),G)); const bx=260+h[0]*1.4359, by=560+h[1]*1.4359, tx=mix(bx,HB.x,G), ty=mix(by,HB.y,G); x=tx-h[0]*1.4359*k; y=ty-h[1]*1.4359*k; }
  dev.style.transform=`translate(${x-260*k}px,${y-560*k}px) scale(${k})`;
  for(const [s,a] of POP){ const o=d.querySelector(s), u=cl((t-a)/.26), v=u<1?1-Math.pow(2,-9*u)*Math.cos(u*9):1; o.style.opacity=t<a?0:cl((t-a)/.05); o.style.transform=t<a+.3?`scale(${mix(.6,1,v)})`:''; }
  const qm=t<11.58?0:t<13.18?ss(11.6,12.3,t):1-ss(13.2,14.1,t); $('#wt').style.background=mk(col(W0.samar[0]),col(W0.qamra[0]),qm); $('#st').style.background=mk(col(W0.samar[1]),col(W0.qamra[1]),qm);
  { const o=t<12.6?['qamra',11.6]:['samar',13.2], r=d.querySelector(`#hours [data-id=${o[0]}] i`).getBoundingClientRect(), u=t-o[1], X=260+(r.left+r.width/2)*1.4359, Y=560+(r.top+r.height/2)*1.4359, near=ss(-.42,-.06,u); tap.style.opacity=ss(-.42,-.22,u)*(1-ss(.12,.34,u)); tap.style.transform=`translate(${X+(1-near)*120}px,${Y+(1-near)*150}px) scale(${1-.22*Math.exp(-Math.pow((u-.0)/.07,2))+.5*ss(.05,.34,u)})`; tap.style.display=t>11.1&&t<13.7?'block':'none'; }
  const want=Math.min(t>14.45?4:2.77,Math.max(1.5,1.4359*k*1.02)); L.E.size(390,844,want); L.E.S.show=1; L.paint(); L.E.g.finish(); };
self.moments=t=>(t>8.42&&t<10.4)?3:(t>14.55&&t<15.1)?5:1; self.ok=1;
