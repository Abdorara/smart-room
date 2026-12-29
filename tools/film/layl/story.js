import {makeMist} from './layl-abyad/mist.js';
const $=s=>document.querySelector(s), cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)}; self.still=1;
const src=await (await fetch('layl-abyad/shop.js')).text(); const P=(0,eval)('('+src.slice(src.indexOf('const P = ')+10, src.indexOf('};\nconst IDS')+1)+')'), IDS=Object.keys(P);
await document.fonts.load('640 100px Grenze'); await document.fonts.load('650 40px Hanken'); await document.fonts.load('560 40px Hanken');
const E=makeMist($('#f'),{still:true,aa:4,grain:1.8,fine:1.2}), S=E.S, W=1080, H=1920, BAR=1.2, LEN=8.4; E.size(W,H,1);
const l=document.createElement('canvas'); l.width=720; l.height=180; const y=l.getContext('2d'); y.fillStyle='#fff'; y.textAlign='center'; y.font='520 122px Grenze'; y.fillText('Layl Abyad',360,122); E.label(l);
S.bs=.248; S.bc=[W/H/2,.428]; S.mixD=.42; S.soft=3; S.veil=.6; S.calmv=.4;
IDS.forEach(k=>{ const e=document.createElement('div'); e.className='t n'; e.id='n-'+k; e.innerHTML=`<b>${P[k].en[0]}</b><i>${P[k].en[1]}</i>`; if(k==='fjer') e.style.color='#26094f'; $('#ns').append(e); });
function word(t){ const c=document.createElement('canvas'); c.width=W*.7; c.height=H*.7; const x=c.getContext('2d'); x.scale(.7,.7); x.fillStyle='#fff'; x.textAlign='center'; x.font='660 100px Grenze'; const m=x.measureText(t), s=W*.90/m.width, a=m.actualBoundingBoxAscent*s*1.45, y0=282; x.translate(W/2,y0+a); x.scale(s,s*1.45); x.fillText(t,0,0); E.word(c,{x0:.05*W/H,x1:.95*W/H,y0:1-(y0+a)/H,y1:1-y0/H,n:t.length},false); }
let c=null; const did={}; const rot=t=>{ let r=.42; for(let i=1;i<6;i++) r+=Math.PI/2*ss(i*BAR-.06,i*BAR+.62,t); return r-(t>6*BAR?0:0)+.10*Math.sin(t*1.7); };
function to(t){ if(c===null){ c=-1.6; E.colour(P.fjer,true); S.ink=P.fjer.pr; S.hold=0; word('19:00'); S.t=20; }
  while(c<t-1e-6){ for(let i=0;i<5;i++) if(!did[i]&&c>=(i?i*BAR:-.42)-1e-6){ did[i]=1; const k=IDS[i]; E.colour(P[k]); S.ink=P[k].pr; word(P[k].h); E.spray({dur:.22,power:.55}); S.jetLen=.24; S.writeT=9; S.tw=.10; S.loose=1.7; } if(!did.x&&c>=5.55*BAR){ did.x=1; S.hold=0; S.loose=1.2; S.wind=.35; S.breeze=2; } S.rot=[rot(c),0,0]; E.step(1/60); c+=1/60; } }
self.frame=async t=>{ to(t); S.rot=[rot(t),0,0]; const z=1+.05*Math.exp(-Math.pow(((t%BAR)-.02)/.16,2))*(t<5*BAR?1:0); S.view=[0,0,z*(1+.02*t/LEN)]; const up=ss(5.6*BAR,6.3*BAR,t); S.bc=[W/H/2,.428-.030*up]; E.draw(false); E.g.finish();
  IDS.forEach((k,i)=>{ $('#n-'+k).style.opacity=(i?ss(i*BAR+.10,i*BAR+.26,t):1)*(1-ss((i+1)*BAR-(i===4?-.45:.10),(i+1)*BAR+(i===4?.55:0),t)); }); const q=$('#q'); q.style.opacity=ss(5.75*BAR,6.05*BAR,t); q.style.transform=`translateY(${(1-ss(5.75*BAR,6.3*BAR,t))*40}px)`; };
self.moments=()=>1; self.ok=1;
