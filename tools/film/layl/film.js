import {makeMist} from './layl-abyad/mist.js';
const $=s=>document.querySelector(s), cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)}, mix=(a,b,t)=>a+(b-a)*t, lin=h=>[1,3,5].map(i=>Math.pow(parseInt(h.slice(i,i+2),16)/255,2.2)), mu=(c,k)=>c.map(v=>v*k);
self.still=1; await document.fonts.load('620 100px Grenze'); await document.fonts.load('650 40px Hanken');
const E=makeMist($('#f'),{still:true,aa:4,grain:2.2,fine:1.15}); const S=E.S; E.size(1080,1920,1); const blank=document.createElement('canvas'); blank.width=8; blank.height=2; E.label(blank);
S.bs=.30; S.bc=[1080/1920/2,.44]; S.tube=0; S.fill=1; S.hold=0; S.breeze=1.5; S.calmv=0; S.dens=2.5; S.shade=.5; S.loose=1; S.front=1;
const sig=k=>lin('#ff9a1f').map(v=>-Math.log(Math.max(v,.004))/.70*k);
// the light of every moment: night, mist, lamp, edge light, light behind the ball
function look(t){ const o={ b0:lin('#070216'), b1:lin('#1c0a4e'), fog:lin('#8a6ff0'), liq:lin('#ff9a1f'), key:[0,0,0], lk:mu(lin('#ffb067'),.9), card:mu(lin('#fff0d6'),1.18), sig:sig(.40) }; S.fk=.30; S.mg=mu(lin('#ffa552'),.95);
  if(t<4.2){ if(t>=2.4){ S.fk=.24; S.mg=mu(lin('#ffa552'),.7); } }
  else if(t<6){ o.b0=mu(o.b0,.22); o.b1=mu(o.b1,.22); const k=Math.sin(Math.PI*cl((t-4.3)/1.6)); o.key=mu([1,.93,.86],.03+.62*k*k); o.lk=mu(lin('#ffb067'),.12+.8*k); o.card=mu(o.card,.10); o.sig=sig(1.6); S.fk=.10; S.mg=[0,0,0]; }
  else if(t<7.6){ o.b0=mu(o.b0,.10); o.b1=mu(o.b1,.10); const k=Math.sin(Math.PI*cl((t-6.05)/1.5)); o.key=mu([1,.93,.86],.03+.17*k); o.lk=mu(lin('#ff9a4a'),.10+.9*k); o.card=mu(o.card,.05); S.fk=.05; S.mg=[0,0,0]; }
  else { const d=1-ss(8.0,8.2,t); o.b0=mu(o.b0,.05); o.b1=mu(o.b1,.07); o.key=mu([1,.93,.86],.05*d); o.lk=mu(lin('#ff9a4a'),1.5*d); o.card=mu(o.card,.0); o.sig=sig(2); S.fk=.04; S.mg=[0,0,0]; }
  return o; }
function cam(t){ // view: shift from the middle, zoom
  const by=S.bc[1]-.5; S.rot=[.05*Math.sin(t*.8),0,0]; S.front=1.92; S.lvl=.6; S.show=1; S.wind=.10; S.veil=2.4; S.tone=1; S.rough=1; S.bare=0; S.tube=1; S.cardAll=0;
  if(t<2.4){ const k=(t+.6)/3; S.bare=1; S.view=[mix(-.012,.012,k),.050,mix(1.10,1.52,k)]; }
  else if(t<4.2){ const k=(t-2.4)/1.8; S.bare=1; S.view=[mix(.05,.02,k),mix(.05,.03,k),mix(2.05,2.45,k)]; S.wind=.16; }
  else if(t<6){ const k=(t-4.2)/1.8; S.rot=[mix(.50,1.02,k),0,0]; S.view=[mix(.10,.085,k),mix(-.175,-.165,k),mix(3.9,3.5,k)]; S.front=.0; S.lvl=.3; }
  else if(t<7.6){ const k=(t-6)/1.6; const n=E.nozzle(); S.view=[n[0]-1080/1920/2-.003,n[1]-.5+.003,mix(9,15,k*k)]; S.front=0; S.lvl=.3; }
  else { const k=(t-7.6)/.8; S.rot=[.45,0,0]; S.view=[0,.03,mix(1.30,1.36,k)]; S.front=0; S.lvl=.3; } }
let clock=null; const PRE=5;
function sim(t){ // one clock, always the same steps
  if(clock===null){ clock=-PRE; S.t=40; S.veil=2.4; S.fill=1; S.wind=.05; S.to=look(0); }
  const n=Math.round((t-clock)*60); for(let i=0;i<n;i++){ clock+=1/60; cam(Math.max(clock,-.6)); S.to=look(clock); E.step((clock<4.2?1.75:1)/60); } }
const LEN=15.6, T=[['#t0',0,2.3],['#t1',2.45,4.1],['#t2',4.25,5.9],['#t3',6.05,7.5],['#t4',7.65,8.25],['#t5',10.42,11.6],['#t6',11.75,13.2],['#t7',13.35,14.9]];
/* ---------- the website ---------- */
const fr=$('#w'), dev=$('#dev'); await new Promise(r=>{ const k=()=>fr.contentWindow.layl?r():setTimeout(k,50); k(); }); const w=fr.contentWindow, d=w.document, L=w.layl; await L.ready; L.quiet(); d.querySelector('#hint').style.display='none';
const st=d.createElement('style'); st.textContent='*{transition:none!important}'; d.head.append(st);
const POP=[['header',10.0],['#hours',10.2],['#notes',10.4],['.sizes',10.6],['#price',10.8],['#keep',11.0],['#go',11.0]];
const W0={samar:['#8a52ff','#7a4be0'],qamra:['#3f5cff','#3c50d0']};
let c2=null, did={}; const col=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
function web(t){ // everything that happens in the shop, always in steps of a sixtieth
  if(c2===null){ c2=8.4; L.pick('samar',true); L.spin=.30; L.E.S.veil=.55; L.E.S.hold=0; L.E.clear(); L.run(1.4); }
  while(c2<t-1e-6){ const at=(k,s,f)=>{ if(c2>=s-1e-6&&!did[k]){ did[k]=1; f(); } };
    at('a',8.4,()=>L.spray({dur:.80})); at('b',11.58,()=>{ L.pick('qamra'); L.E.S.dur=.62; }); at('c',13.18,()=>{ L.pick('samar'); L.E.S.dur=.62; }); if(c2>=13.9) L.spin=0;
    L.step((c2>11.55&&c2<14.2?1.5:1)/60); c2+=1/60; } }
const mk=(a,b,k)=>`rgb(${a.map((v,i)=>Math.round(v+(b[i]-v)*k))})`;
function ball(){ const p=L.E.proj([0,-.005,0]), H=844; return [p[0]*H, (1-p[1])*H, .392*L.E.S.bs*H]; } // middle and radius of the ball in the page
function moon(){ const p=E.proj([0,-.005,0]), z=S.view[2], x=(p[0]-1080/1920/2-S.view[0])*z*1920+540, y=(.5-(p[1]-.5-S.view[1])*z)*1920; return [x,y,.392*S.bs*z*1920]; }
self.frame=async(t)=>{ for(const [s,a,b] of T){ const e=$(s), k=ss(a,a+.14,t)*(1-ss(b-.1,b,t)); e.style.opacity=s==='#t0'?(t<2.3?1-ss(2.2,2.3,t):ss(15.25,15.45,t)):k; e.style.transform=`translateY(${(1-ss(a,a+.3,t))*(s==='#t0'?0:22)}px)`; }
  const f=$('#f'), tap=$('#tap'); f.style.opacity=t<8.4?1:ss(15.0,15.42,t); dev.style.visibility=t<8.4?'hidden':'visible';
  if(t<8.4){ sim(t); cam(t); S.to=look(t); E.draw(false); E.g.finish(); return; }
  web(t); if(t>=15){ const u=t-LEN; sim(u); cam(u); S.to=look(0); E.draw(false); E.g.finish(); }
  // from the whole picture to the phone, and into the ball at the end
  const e=ss(9.7,10.5,t); $('#scr').style.borderRadius=69*ss(9.7,9.95,t)+'px'; $('#gls').style.opacity=ss(10.2,10.8,t); L.E.S.tone=1+.55*Math.exp(-(t-8.4)/.10); const X0=0,Y0=0,Z0=1080/560, z=Math.exp(mix(Math.log(Z0),0,e)), q=(z-1)/(Z0-1); let x=mix(260,X0,q),y=mix(560,Y0,q),k=z;
  if(t>14.5){ const b=ball(), m=(()=>{ cam(Math.min(0,t-LEN)); return moon(); })(), g=ss(14.5,15.45,t), G=g*g*(1.6-.6*g), s1=m[2]/(b[2]*1.4359); k=Math.exp(mix(0,Math.log(s1),G)); const bx=260+b[0]*1.4359, by=560+b[1]*1.4359; const tx=mix(bx,m[0],G), ty=mix(by,m[1],G); x=tx-(b[0]*1.4359)*k; y=ty-(b[1]*1.4359)*k; }
  dev.style.transform=`translate(${x-260*k}px,${y-560*k}px) scale(${k})`;
  for(const [s,a] of POP){ const o=d.querySelector(s), u=cl((t-a)/.26), v=u<1?1-Math.pow(2,-9*u)*Math.cos(u*9):1; o.style.opacity=t<a?0:cl((t-a)/.05); o.style.transform=t<a+.3?`scale(${mix(.6,1,v)})`:''; }
  const qm=t<11.58?0:t<13.18?ss(11.6,12.3,t):1-ss(13.2,14.1,t); $('#wt').style.background=mk(col(W0.samar[0]),col(W0.qamra[0]),qm); $('#st').style.background=mk(col(W0.samar[1]),col(W0.qamra[1]),qm);
  { const o=t<12.6?['qamra',11.6]:['samar',13.2], r=d.querySelector(`#hours [data-id=${o[0]}] i`).getBoundingClientRect(), u=t-o[1], X=260+(r.left+r.width/2)*1.4359, Y=560+(r.top+r.height/2)*1.4359, near=ss(-.42,-.06,u); tap.style.opacity=ss(-.42,-.22,u)*(1-ss(.12,.34,u)); tap.style.transform=`translate(${X+(1-near)*120}px,${Y+(1-near)*150}px) scale(${1-.22*Math.exp(-Math.pow((u-.0)/.07,2))+.5*ss(.05,.34,u)})`; tap.style.display=t>11.1&&t<13.7?'block':'none'; }
  const want=Math.min(2.77,Math.max(1.5,1.4359*k*1.02)); L.E.size(390,844,want); L.E.S.show=1; L.paint(); L.E.g.finish(); };
self.moments=t=>(t>9.72&&t<10.46)||(t>14.55&&t<15.4)?7:1; self.ok=1;
