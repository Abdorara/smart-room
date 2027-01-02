'use strict';
const F = {
  fig:       { bg:'#8c2766', ink:'#ffe6f4', n:'#f59bd2', en:['Fig','Ripe figs with their seeds left in. The one the shop is named after.'], fr:['Figue','Des figues mûres, graines comprises. C’est elle qui donne son nom à la maison.'], ar:['كرموس','كرموس طايب بالزريعة تاعو. هو اللي عطى الاسم للحانوت.'] },
  strawberry:{ bg:'#ff4f78', ink:'#4a0014', n:'#ffd3dc', en:['Strawberry','Strawberries crushed the same morning, with a little lemon.','Straw','berry'], fr:['Fraise','Des fraises écrasées le matin même, avec un peu de citron.'], ar:['فراولة','فراولة مهروسة نفس الصباح، مع شوية ليمون.'] },
  pistachio: { bg:'#6fae2c', ink:'#112a00', n:'#e2ffb8', en:['Pistachio','Roasted pistachios and a pinch of salt.','Pista','chio'], fr:['Pistache','Des pistaches grillées et une pincée de sel.','Pista','che'], ar:['بيستاش','بيستاش محمص وشوية ملح.'] },
  lemon:     { bg:'#ffc814', ink:'#3f2a00', n:'#fff7c4', en:['Lemon','Juice and zest. Very cold, very sharp.'], fr:['Citron','Le jus et le zeste. Très froid, très vif.'], ar:['ليمون','العصير والقشرة. بارد بزاف وحامض.'] },
  caramel:   { bg:'#d9731a', ink:'#331100', n:'#ffe0b8', en:['Caramel','Sugar cooked almost too far, then cream.','Cara','mel'], fr:['Caramel','Du sucre cuit presque trop loin, puis de la crème.','Cara','mel'], ar:['كراميل','سكر طايب على الحد، ومن بعد الكريمة.'] },
  coconut:   { bg:'#0fa7b5', ink:'#00282d', n:'#ffffff', en:['Coconut','Coconut milk, sugar and nothing else.','Coco','nut'], fr:['Coco','Du lait de coco, du sucre, rien d’autre.'], ar:['كوكو','حليب الكوكو والسكر، وما كاين والو آخر.'] },
  blueberry: { bg:'#3f55cf', ink:'#eef1ff', n:'#b9c6ff', en:['Blueberry','Blueberries and milk. It turns your tongue blue.','Blue','berry'], fr:['Myrtille','Des myrtilles et du lait. La langue devient bleue.','Myr','tille'], ar:['توت أزرق','توت وحليب. اللسان يولي أزرق.'] },
  chocolate: { bg:'#4f2212', ink:'#ffe6d4', n:'#d08a62', en:['Chocolate','Dark chocolate, 70 percent cocoa.','Choco','late'], fr:['Chocolat','Du chocolat noir, 70 % de cacao.','Choco','lat'], ar:['شوكولاطة','شوكولاطة كحلة، 70 بالمية كاكاو.'] }
};
const IDS = Object.keys(F), PRICE = [0,150,260,350], TUB = {0:0,500:900,1000:1600};
const T = {
  fr:{skip:'Aller aux parfums',n1:'Parfums',n2:'À emporter',n3:'Nous trouver',h1:'Karmousa, glaces à la boule',go:'Commander sur WhatsApp',t1:'Le même mélange à la maison',t2:'Ce qui est sur votre cornet va dans le bac, en parts égales. Il se garde un mois au congélateur.',s0:'Cornet seul',s2:'1 litre',v1:'Au bout de la promenade',d1:'Samedi à jeudi',d2:'Vendredi',d3:'Où',d4:'Face à la mer, après le dernier banc',f1:'Site concept par Abdenour Ralmia. Karmousa est une boutique inventée.',f2:'Photos : Adobe Stock.'},
  ar:{skip:'روح للنكهات',n1:'النكهات',n2:'للدار',n3:'وين رانا',h1:'كرموسة، كريمة بالكورة',go:'اطلب في واتساب',t1:'نفس الخلطة للدار',t2:'واش كاين في الكورني تاعك يروح للعلبة، بالتساوي. تتحفظ شهر في الكونجيلاتور.',s0:'كورني برك',s1:'500 مل',s2:'1 لتر',v1:'في آخر الكورنيش',d1:'من السبت للخميس',d2:'الجمعة',d3:'وين',d4:'قدام البحر، بعد آخر كرسي',f1:'موقع تجريبي من تصميم عبد النور رالمية. كرموسة حانوت خيالي.',f2:'الصور: Adobe Stock.'}
};
const U = { en:{cur:'DZD',empty:'Your cone is empty',pick:'Tap a flavour to start again.',add:n=>`Add ${n} to the cone`,eat:n=>`Take ${n} off`,two:'Order the cone and the tub',one:'Order the cone',hi:'Hello Karmousa!',cone:'One cone',tub:'Tub',hands:'Two hands holding three waffle cones in front of a pink wall',wheel:'Flavours',size:'Tub size'},
  fr:{cur:'DA',empty:'Votre cornet est vide',pick:'Touchez un parfum pour recommencer.',add:n=>`Ajouter ${n} au cornet`,eat:n=>`Enlever ${n}`,two:'Commander le cornet et le bac',one:'Commander le cornet',hi:'Bonjour Karmousa !',cone:'Un cornet',tub:'Bac',hands:'Deux mains tiennent trois cornets devant un mur rose',wheel:'Parfums',size:'Taille du bac'},
  ar:{cur:'دج',empty:'الكورني فارغ',pick:'اضغط على نكهة وابدا من جديد.',add:n=>`زيد ${n} للكورني`,eat:n=>`نحي ${n}`,two:'اطلب الكورني والعلبة',one:'اطلب الكورني',hi:'السلام كرموسة!',cone:'كورني واحد',tub:'علبة',hands:'زوج يدين رافدين ثلث كورنيات قدام حيط وردي',wheel:'النكهات',size:'قد العلبة'} };
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const EN = {}; $$('[data-t]').forEach(e => EN[e.dataset.t] = e.textContent);
const root = document.documentElement, top_ = $('#top'), cone = $('#cone'), stackEl = $('#stack'), flyEl = $('#fly'), wheelEl = $('#wheel');
const nOld = $('.name.old'), nNew = $('.name.new');
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
let lang = 'en', tub = 0, W = 1, H = 1, phone = false, g = {}, idle = 0, clock = 0;
let stack = [], fly = [], off = [], cur = 'fig', melt = null, order = ['fig'];
const zoom = { x:1, v:0 }, rot = { x:0, v:0 }, wh = { x:0, v:0, to:0 }, lean = { to:0 };
const spring = (s, to, k, c, dt) => { s.v += ((to - s.x) * k - s.v * c) * dt; s.x += s.v * dt; };
const ease = t => t < .5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3)/2, cl = (x,a=0,b=1) => Math.min(b, Math.max(a, x));
const hex = h => [1,3,5].map(i => parseInt(h.slice(i, i+2), 16)), mix = (a,b,t) => `rgb(${hex(a).map((v,i) => Math.round(v + (hex(b)[i]-v)*t))})`;
const name = id => F[id][lang][0];

/* ---------- the melting colour ---------- */
const cv = $('#melt'), gl = cv.getContext('webgl', { premultipliedAlpha:true, alpha:true, antialias:false, preserveDrawingBuffer:!!self.still });
let U_ = null; const ND = 9;
const rnd = i => { const s = Math.sin(i*127.1 + 11.7)*43758.5453; return s - Math.floor(s); };
if (gl) {
  const sh = (t,s) => { const o = gl.createShader(t); gl.shaderSource(o,s); gl.compileShader(o); if(!gl.getShaderParameter(o,gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; };
  const p = gl.createProgram();
  gl.attachShader(p, sh(gl.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'));
  gl.attachShader(p, sh(gl.FRAGMENT_SHADER,`precision highp float;
uniform vec2 R;uniform vec3 C;uniform float B,K,S;uniform vec3 D[${ND}];uniform float P;
float sm(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float wave(float x){return sin(x*.0061*S+P)*16./S+sin(x*.0137*S+P*1.7+2.)*8./S;}
float sd(vec2 p){float d=(p.y-B-wave(p.x))*.92;
 for(int i=0;i<${ND};i++){vec3 q=D[i];float r=q.z;vec2 a=vec2(q.x,B-r*2.);float l=q.y+r*2.;vec2 v=p-a;float t=clamp(v.y/max(l,1.),0.,1.);
  float rr=mix(r*.74,r,smoothstep(.35,1.,t));d=sm(d,length(vec2(v.x,v.y-t*l))-rr,r*2.1);}
 return d;}
void main(){vec2 p=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y)/K;float d=sd(p);
 float e=1.2;vec2 gr=vec2(sd(p+vec2(e,0.))-d,sd(p+vec2(0.,e))-d)/e;
 float rim=27./S,k=clamp(1.+d/rim,0.,1.);vec3 n=normalize(vec3(gr*k,sqrt(max(1.-k*k,0.))+.12));
 vec3 L=normalize(vec3(-.5,-.72,.62)),V=vec3(0.,0.,1.),Hh=normalize(L+V);
 float df=max(dot(n,L),0.),f0=dot(vec3(0.,0.,1.),L);
 vec3 c=C*mix(1.,.62+.38*df/f0,step(.0001,k)*smoothstep(0.,.25,k));
 float sp=pow(max(dot(n,Hh),0.),70.)*smoothstep(.12,.4,k);c+=sp*.62;
 float bk=pow(max(dot(n,normalize(vec3(.35,.85,.42))),0.),7.)*smoothstep(.5,1.,k);c+=C*bk*.32;
 float a=smoothstep(.75,-.75,d*K);
 float s=sd(p-vec2(10.,20.)/S);float sha=.30*smoothstep(26./S,-14./S,s)*(1.-a);
 gl_FragColor=vec4(clamp(c,0.,1.)*a,a+sha);}`));
  gl.linkProgram(p); gl.useProgram(p); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(p,0,'a'); gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
  U_ = {}; for (const k of ['R','C','B','K','S','D','P']) U_[k] = gl.getUniformLocation(p,k);
}
const MELT = 1.45;
function drips(t) { // t 0..1 over the whole pour
  const S = phone ? 1.5 : 1, b = -.16*H + (1.34*H)*(t*t*(1.6 - .6*t)), out = [];
  for (let i = 0; i < ND; i++) {
    const n = phone ? 5 : ND, x = i < n ? (i + .5 + (rnd(i+melt.seed)-.5)*.7)*W/n : -9e3, r = (phone ? 25 : 38) + (phone ? 13 : 30)*rnd(i+melt.seed+40), late = rnd(i+melt.seed+80)*.2;
    const u = cl((t - late)/(1 - late)); out.push([x, H*(.05 + .36*Math.pow(rnd(i+melt.seed+20),1.3))*Math.pow(Math.sin(Math.PI*Math.pow(u,.72)), .85), r]);
  }
  return { S, b, out };
}
const wave = (x,S) => Math.sin(x*.0061*S + melt.phase)*16/S + Math.sin(x*.0137*S + melt.phase*1.7 + 2)*8/S;
function edge(q) { // lower edge of the liquid, a little inside, as a clip path for the new name
  const pts = ['0px -10px'], N = 48, inset = 34/q.S;
  for (let i = N; i >= 0; i--) { const x = W*i/N; let y = q.b + wave(x,q.S);
    pts.push(`${x.toFixed(1)}px ${(y - inset).toFixed(1)}px`); }
  pts.splice(1, 0, `${W}px -10px`); return `polygon(${pts.join(',')})`;
}

/* ---------- names ---------- */
const fit = {};
function setName(el, id) {
  const d = F[id][lang], two = phone && d[2] && lang !== 'ar', lines = two ? [d[2],d[3]] : [d[0]];
  el.innerHTML = ''; lines.forEach(l => { const s = document.createElement('span'); s.textContent = l; el.append(s); });
  el.style.setProperty('--n', F[id].n);
  const key = lang + id + W + 'x' + H;
  if (!fit[key]) { el.style.fontSize = '100px'; el.style.fontVariationSettings = '"YEAR" 1979'; const w = Math.max(...[...el.children].map(s => { s.style.display = 'inline-block'; const v = s.getBoundingClientRect().width; s.style.display = ''; return v; }));
    fit[key] = Math.min(100*(W*(phone ? .92 : .955))/w, phone ? H*(two ? .2 : .25) : H*.44); }
  el.style.fontSize = fit[key] + 'px'; el.style.paddingBottom = (phone ? H*(two ? .52 : .6) : H*.14) + 'px';
}
const year = (el,v) => el.style.fontVariationSettings = `"YEAR" ${v.toFixed(1)}`;

/* ---------- wheel of flavours ---------- */
const wb = IDS.map((id,i) => { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = `<img src="${id}.webp" alt="" draggable="false" width="600" height="600"><span></span>`; b.dataset.id = id; wheelEl.append(b); return b; });
const wrap = (d,n=IDS.length) => ((d % n) + n*1.5) % n - n/2;
function place(i) {
  const d = wrap(i - wh.x), a = d*g.step, side = root.dir === 'rtl' ? -1 : 1;
  const x = phone ? W/2 + g.R*Math.sin(a) : (side > 0 ? g.cx - g.R*Math.cos(a) : W - g.cx + g.R*Math.cos(a)), y = phone ? g.y0 + g.R - g.R*Math.cos(a) : H*.55 + g.R*Math.sin(a);
  return { x, y, a, d };
}
let queued = null; // one scoop in the air at a time, a second tap waits for it
function pick(id) {
  if (fly.length) { queued = id; return; } idle = 0;
  const i = IDS.indexOf(id), p = place(i); wh.to = wh.x + wrap(i - wh.x);
  const im = new Image(); im.src = id + '.webp'; im.alt = ''; flyEl.append(im);
  fly.push({ id, im, t:0, x:p.x, y:p.y, s:g.ds, spin: 200 + 160*rnd(i+3) });
  if (order.length >= 3) { const z = order.pop(); drop(z); } order.push(id); say();
  if (calm) land(fly.pop());
}
function drop() { const s = stack.pop(); if (!s) return; const p = tip(stack.length); s.el.remove(); const im = new Image(); im.src = s.id + '.webp'; im.alt = ''; flyEl.append(im); off.push({ im, x:p.x, y:p.y, s:414*u(), vx:(rnd(clock*3)-.5 > 0 ? 1 : -1)*W*.5, vy:-H*.75, r:0, vr:300 }); rot.v += 40; }
function eat(k) { if (fly.length || !stack[k]) return; idle = 0; const s = stack.splice(k,1)[0]; order.splice(k,1); s.el.remove(); const p = tip(k); const im = new Image(); im.src = s.id + '.webp'; im.alt=''; flyEl.append(im); off.push({ im, x:p.x, y:p.y, s:414*u(), gone:1 }); stack.slice(k).forEach(q => { q.lift = 200; q.lv = 0; }); if (stack.length) pour(stack[stack.length-1].id); say(); }
function land(f) {
  f.im.remove(); const el = document.createElement('button'); el.type = 'button'; el.innerHTML = `<img src="${f.id}.webp" alt="" draggable="false"><i class="sh"></i>`; stackEl.append(el);
  stack.push({ id:f.id, el, sq:.34, sv:0, lift:0, lv:0, spin: f.end || 0 }); stack.slice(0,-1).reverse().forEach((s,i) => s.sv += 3.4/(i+1)); zoom.v += .25; rot.v += (f.x > W/2 ? -1 : 1)*24; pour(f.id); say(); if (queued) { const q = queued; queued = null; pick(q); }
}
function pour(id) {
  if (melt) { melt.next = id; return; } if (id === cur) return;
  if (calm || !gl) { cur = id; finish(); return; }
  melt = { from:cur, to:id, t:0, seed: Math.floor(rnd(clock+IDS.indexOf(id))*50), phase: rnd(clock+2)*6 };
  top_.style.setProperty('--from', F[cur].bg); setName(nNew, id); nNew.style.clipPath = 'polygon(0 0,0 0,0 0)'; cur = id;
}
const head = $('header'), info = $('.info');
function skin(e, w) { const a = F[melt ? melt.from : cur], b = F[cur]; e.style.setProperty('--ink', mix(a.ink, b.ink, w)); e.style.setProperty('--bg', mix(a.bg, b.bg, w)); }
const ink = skin;
function finish() { const next = melt && melt.next; melt = null; skin(head,1); skin(info,1); top_.style.setProperty('--from', F[cur].bg); root.style.setProperty('--bg', F[cur].bg); root.style.setProperty('--ink', F[cur].ink); $('meta[name=theme-color]').content = F[cur].bg; setName(nOld, cur); nNew.textContent = ''; if (gl) { gl.clearColor(0,0,0,0); gl.clear(gl.COLOR_BUFFER_BIT); } if (next) pour(next); }

/* ---------- geometry ---------- */
const need = n => 412 + (Math.max(n,1)-1)*236, goal = () => { const n = stack.length + (fly.length ? 1 : 0); return Math.min(g.max, (g.lip - g.top)/need(cl(n,1,3))); };
const u = () => g.u0*zoom.x;
function tip(k) { const s = u(); let y = 105; for (let i = 0; i < k; i++) y -= 236; return { x:W/2, y:g.lip + (y - 310)*s }; }
function size() {
  W = top_.clientWidth; H = top_.clientHeight; phone = W < 900;
  g = phone ? { lip:H*.585, top:H*.16, max:W/560, R:Math.max(430,W*1.05), step:15.5*Math.PI/180, ds:Math.min(92,W*.236), y0:H-178, u0:1 }
            : { lip:H*.735, top:H*.12, max:H/940, R:H*.62, step:18.4*Math.PI/180, ds:H*.156, u0:1 };
  if (!phone) g.cx = W + g.R - Math.max(150, W*.115);
  const dpr = self.still ? (typeof self.still === 'number' ? self.still : 1) : Math.min(devicePixelRatio || 1, matchMedia('(pointer:coarse)').matches ? ((navigator.deviceMemory || 8) <= 2 ? 1 : 2) : 1.5);
  cv.width = Math.round(W*dpr); cv.height = Math.round(H*dpr); cv._k = dpr; if (gl) gl.viewport(0,0,cv.width,cv.height);
  wb.forEach(b => { b.style.width = b.style.height = g.ds + 'px'; const s = b.lastChild.style; if (phone) { s.left = '50%'; s.right = 'auto'; s.top = '102%'; s.transform = 'translateX(-50%)'; } else { const r = root.dir === 'rtl'; s.top = '50%'; s.transform = 'translateY(-50%)'; s.right = r ? 'auto' : 'calc(100% + 12px)'; s.left = r ? 'calc(100% + 12px)' : 'auto'; } });
  setName(nOld, melt ? melt.from : cur); if (melt) setName(nNew, cur); zoom.x = goal(); zoom.v = 0;
}

/* ---------- one step of time ---------- */
function step(dt) {
  clock += dt; idle += dt;
  spring(zoom, goal(), 70, 13, dt); spring(rot, lean.to, 90, 7.5, dt); if (!drag) spring(wh, wh.to, 90, 15, dt);
  for (const s of stack) { s.sv += (-s.sq*520 - s.sv*15)*dt; s.sq += s.sv*dt; s.lv += (-s.lift*200 - s.lv*18)*dt; s.lift += s.lv*dt; }
  for (const f of [...fly]) { f.t += dt/.56; if (f.t >= 1) { fly.splice(fly.indexOf(f),1); land(f); } }
  for (const o of [...off]) { if (o.gone) { o.s *= Math.exp(-14*dt); if (o.s < 6) { o.im.remove(); off.splice(off.indexOf(o),1); } } else { o.vy += H*3.6*dt; o.x += o.vx*dt; o.y += o.vy*dt; o.r += o.vr*dt; if (o.y > H + o.s) { o.im.remove(); off.splice(off.indexOf(o),1); } } }
  if (melt) { melt.t += dt/MELT*(melt.next && melt.next !== cur ? 2.4 : 1); if (melt.t >= 1) finish(); }
}
function paint() {
  const s = u(), r = rot.x + Math.sin(clock*1.1)*.5;
  cone.style.transform = `translate(${W/2}px,${g.lip}px) scale(${s}) rotate(${r*.35}deg) translate(-208px,-310px)`;
  let y = 0; stack.forEach((q,i) => { q.el.style.zIndex = i; q.el.lastChild.style.display = i < stack.length-1 ? 'block' : 'none';
    q.el.style.transformOrigin = '50% 92%'; q.el.style.transform = `translate(${Math.sin(clock*1.1+i)*i*2 + r*i*2.4}px,${y - q.lift}px) scale(${1 + q.sq*.42},${1 - q.sq*.8})`; q.el.firstChild.style.transform = `rotate(${q.spin}deg)`; y -= 236*(1 - q.sq*.55); });
  for (const f of fly) { const t = cl(f.t), e = t*t*(3-2*t), k = Math.min(stack.length, 2), p = tip(k), d = g.ds + (414*s - g.ds)*e, x = f.x + (p.x - f.x)*e, lift = Math.max(H*.12, f.y - p.y + H*.1);
    const yy = f.y + (p.y - f.y)*t - 4*t*(1-t)*lift*.42; f.end = 0; f.im.style.width = f.im.style.height = d + 'px'; f.im.style.transform = `translate(${x - d/2}px,${yy - d/2}px) rotate(${(e-1)*f.spin}deg)`; }
  for (const o of off) { o.im.style.width = o.im.style.height = o.s + 'px'; o.im.style.transform = `translate(${o.x - o.s/2}px,${o.y - o.s/2}px) rotate(${o.r||0}deg)`; }
  wb.forEach((b,i) => { const p = place(i), away = Math.abs(p.d) > (phone ? 3.6 : 2.55), near = cl(1 - Math.abs(p.d)), sc = 1 + .1*near;
    b.style.visibility = away ? 'hidden' : 'visible'; b.style.transform = `translate(${p.x - g.ds/2}px,${p.y - g.ds/2}px) scale(${sc})`; b.firstChild.style.transform = `rotate(${p.a*60}deg)`; b.style.opacity = phone ? 1 : cl((2.55 - Math.abs(p.d))*2.5); b.lastChild.style.opacity = phone ? cl((1.75 - Math.abs(p.d))*3) : 1; });
  if (melt) {
    const t = melt.t, q = drips(t), k = cv._k; nNew.style.clipPath = edge(q);
    gl.uniform2f(U_.R, cv.width, cv.height); gl.uniform1f(U_.K, k); gl.uniform1f(U_.S, q.S); gl.uniform1f(U_.B, q.b); gl.uniform1f(U_.P, melt.phase); gl.uniform3fv(U_.C, hex(F[melt.to].bg).map(v => v/255)); gl.uniform3fv(U_.D, q.out.flat()); gl.drawArrays(gl.TRIANGLES,0,3);
    year(nOld, 1979 + 71*cl(t*1.7)); year(nNew, 2050 - 71*ease(cl((t-.12)/.88)));
    ink(head, cl((q.b - 20)/30)); ink(info, cl((q.b - H*(phone ? .86 : .74))/40)); if (t > .8) skin(root, 1);
  } else year(nOld, 1979 + 71*Math.pow(cl((idle-5)/40), 1.2));
}

/* ---------- words, order ---------- */
function say() {
  const L = U[lang], list = order, n = list.length, last = list[n-1], names = list.map(name), sum = PRICE[n] + TUB[tub], f = v => v.toLocaleString(lang === 'fr' ? 'fr-FR' : 'en-US') + ' ' + L.cur, and = lang === 'ar' ? '، ' : ', ';
  $('#what').textContent = n ? F[last][lang][1] : L.pick; $('#mix').textContent = n ? names.join(and) : L.empty; $('#price').textContent = f(sum);
  const size = tub ? ` + ${L.tub} ${tub === 1000 ? '1 L' : '500 ml'}` : '', msg = `${L.hi} ${L.cone}: ${names.join(and)}${size}. ${f(sum)}`;
  ['#go','#go2'].forEach(k => { const a = $(k); if (n) a.href = 'https://wa.me/?text=' + encodeURIComponent(msg); else a.removeAttribute('href'); }); $$('.sizes button').forEach(b => { if (+b.dataset.s) b.lastChild.textContent = f(TUB[b.dataset.s]); }); $('#go2').textContent = `${tub ? L.two : L.one}, ${f(sum)}`;
  $('#mini').innerHTML = n ? list.map(id => `<img src="${id}.webp" alt="">`).join('') + `<span>${names.join(and)}</span>` : `<span>${L.empty}</span>`;
  stack.forEach(s => s.el.setAttribute('aria-label', L.eat(name(s.id)))); wb.forEach(b => { b.setAttribute('aria-label', L.add(name(b.dataset.id))); b.lastChild.textContent = name(b.dataset.id); b.lastChild.style.background = F[b.dataset.id].bg; b.lastChild.style.color = F[b.dataset.id].ink; });
}
function setLang(l) {
  lang = l; root.lang = l; root.dir = l === 'ar' ? 'rtl' : 'ltr'; const t = T[l] || EN; $$('[data-t]').forEach(e => e.textContent = t[e.dataset.t] || EN[e.dataset.t]);
  $$('[data-a]').forEach(e => e.setAttribute('aria-label', U[l][e.dataset.a])); $('[data-alt]').alt = U[l].hands; $$('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === l));
  document.title = t.h1; trays(); size(); say(); paint(); try { localStorage.setItem('karmousa', l); } catch {}
}
function trays() {
  $$('#trays article').forEach(a => a.remove());
  IDS.forEach(id => { const a = document.createElement('article'), f = F[id]; a.style.cssText = `--b:${f.bg};--i:${f.ink}`; a.innerHTML = `<h3>${f[lang][0]}</h3><p>${f[lang][1]}</p><button type="button" aria-label="${U[lang].add(f[lang][0])}"><img src="${id}.webp" alt="" loading="lazy" width="600" height="600"></button>`; a.lastChild.onclick = () => { scrollTo({ top:0 }); setTimeout(() => pick(id), calm ? 0 : 450); }; $('#trays').append(a); });
}

/* ---------- hands ---------- */
let drag = null;
wheelEl.addEventListener('pointerdown', e => { const b = e.target.closest('button'); if (!b) return; drag = { x:e.clientX, y:e.clientY, w:wh.x, b, m:0 }; });
addEventListener('pointermove', e => { if (drag) { const d = phone ? drag.x - e.clientX : (drag.y - e.clientY); drag.m = Math.max(drag.m, Math.abs(d)); if (drag.m > 6) { wh.x = drag.w + d/(g.R*g.step); wh.v = 0; idle = 0; } } else if (e.pointerType === 'mouse' && !self.still) lean.to = (e.clientX/W - .5)*9; });
const up = () => { if (!drag) return; const d = drag; drag = null; if (d.m <= 6) return; wh.to = Math.round(wh.x); d.b._no = performance.now(); };
addEventListener('pointerup', up); addEventListener('pointercancel', up);
wheelEl.addEventListener('click', e => { const b = e.target.closest('button'); if (b && !(b._no && performance.now() - b._no < 300)) pick(b.dataset.id); });
wheelEl.addEventListener('focusin', e => { const b = e.target.closest('button'); if (b && b.matches(':focus-visible')) wh.to = wh.x + wrap(IDS.indexOf(b.dataset.id) - wh.x); });
stackEl.addEventListener('click', e => { const k = stack.findIndex(s => s.el === e.target.closest('button')); if (k >= 0) eat(k); });
$$('.sizes button').forEach(b => b.onclick = () => { tub = +b.dataset.s; $$('.sizes button').forEach(x => x.setAttribute('aria-checked', x === b)); say(); });
$('.sizes').addEventListener('keydown', e => { const l = $$('.sizes button'), i = l.indexOf(document.activeElement), d = { ArrowRight:1, ArrowDown:1, ArrowLeft:-1, ArrowUp:-1 }[e.key]; if (d && i >= 0) { e.preventDefault(); const n = l[(i+d+l.length)%l.length]; n.focus(); n.click(); } });
$$('.lang button').forEach(b => b.onclick = () => setLang(b.dataset.l));

/* ---------- start ---------- */
let first = 'en'; try { first = localStorage.getItem('karmousa') || 'en'; } catch {} const hs = location.hash.slice(1); if (Object.hasOwn(U, hs)) first = hs; else if (!Object.hasOwn(U, first)) first = 'en';
order = []; W = top_.clientWidth; H = top_.clientHeight;
const ready = Promise.all([document.fonts.load('100px Climate'), document.fonts.load('800 100px Baloo'), document.fonts.load('800 40px Baloo', 'كرموس')]).catch(() => {}).then(() => {
  setLang(first); order = ['fig']; land({ id:'fig', im:document.createElement('i'), x:0 }); stack[0].sq = 0; rot.v = 0; zoom.x = goal(); zoom.v = 0; finish(); say(); paint();
  let last = 0; const loop = t => { const dt = Math.min(.05, (t - last)/1000 || .016); last = t; if (scrollY < H) { for (let i = 0, n = Math.ceil(dt/.009); i < n; i++) step(dt/n); paint(); } requestAnimationFrame(loop); };
  if (!self.still) requestAnimationFrame(loop);
  addEventListener('resize', () => { if (top_.clientWidth !== W || Math.abs(top_.clientHeight - H) > 90) { size(); paint(); } });
});
self.karmousa = { ready, pick, eat, paint, tick(dt) { for (let i = 0, n = Math.ceil(dt/.0085); i < n; i++) step(dt/n); }, setLang, wheel(i) { return place(i); }, state: () => ({ order:[...order], cur, n:stack.length }) };
