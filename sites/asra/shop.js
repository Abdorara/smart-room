const F = {
  orange:{ y:90,  p:60,  juice:'#ff9d12', bg:'#ffb8cf', ink:'#5b0c2c', name:'#fff6ef', peel:['#f98a10','#ff9d1c'], long:.98, tip:0, pore:5.5, size:1, en:['Orange','orange','oranges','Sweet and round. The base of almost everything we pour.'], fr:['Orange','orange','oranges','Douce et ronde. La base de presque tout ce qu’on sert.'], ar:['برتقال','برتقال','','حلو ومليح. منو نبداو تقريبا كل كاس.'] },
  moro:  { y:75,  p:90,  juice:'#c01a2b', bg:'#ffb877', ink:'#5a0a10', name:'#fff3df', peel:['#f2701c','#d8331f'], long:.96, tip:0, pore:6.5, size:.98, en:['Moro','blood orange','blood oranges','Blood orange. Darker than it tastes, with a hint of raspberry.'], fr:['Sanguine','orange sanguine','oranges sanguines','La Moro. Plus sombre que son goût, avec une pointe de framboise.'], ar:['سانڨين','برتقال سانڨين','','لونو غامق كثر من بنتو، وفيه شوية ريحة تاع فرومبواز.'] },
  ruby:  { y:180, p:80,  juice:'#ff6158', bg:'#9fe3cd', ink:'#0a4034', name:'#f8fffb', peel:['#f7c04a','#f59a58'], long:.90, tip:0, pore:4.2, size:1.06, en:['Ruby','red grapefruit','red grapefruits','Red grapefruit. Bitter at the edges, sweet in the middle.'], fr:['Pomelo','pomelo rose','pomelos roses','Amer sur les bords, sucré au milieu.'], ar:['بومبلموس','بومبلموس','','مر شوية من الجناب، وحلو في الوسط.'] },
  lemon: { y:45,  p:70,  juice:'#ffd62e', bg:'#63bdf7', ink:'#062c50', name:'#f2faff', peel:['#ffd21e','#ffe04a'], long:1.24, tip:.22, pore:4.6, size:.95, en:['Lemon','lemon','lemons','Two of these wake the whole glass up.'], fr:['Citron','citron','citrons','Deux suffisent à réveiller tout le verre.'], ar:['ليمون','ليمون','','حبتين يفيقو الكاس كامل.'] },
  lime:  { y:30,  p:110, juice:'#b9d63a', bg:'#4c1a63', ink:'#f6e9ff', name:'#d9b3ff', peel:['#4f9a1e','#79bb2c'], long:1.10, tip:.09, pore:4.4, size:.93, en:['Lime','lime','limes','Sharp and green. Pour it last, and pour less than you think.'], fr:['Lime','citron vert','citrons verts','Vif et vert. À verser en dernier, et moins qu’on ne croit.'], ar:['ليم','ليم أخضر','','حامض وأخضر. زيدو في اللخر، وقليل يكفي.'] }
};
const IDS = Object.keys(F);
const HB = { orange:{ price:400, bg:'#ffb8cf', ink:'#5b0c2c' }, moro:{ price:550, bg:'#ffb877', ink:'#5a0a10' }, lime:{ price:350, bg:'#4c1a63', ink:'#f6e9ff' } };
const T = {
  en:{ cur:'DZD', hint:'Scroll to squeeze. Scroll back to drink.', me:'Squeeze 330 ml for me', order:'Order on WhatsApp', keep:'Add to crate', kept:'In the crate', and:' and ', ml:'ml', l:'1 L', unit:(f,y) => `${y} ml from one fruit`, per:p => `${p} DZD for 100 ml`, sq:'Squeeze this', add:'Add a bottle', hi:'Hello Asra! I would like:', tot:'Total', empty:'Nothing here yet. Squeeze a glass, or take a bottle.', go2:'Order the crate on WhatsApp', go0:'Squeeze a glass first', less:'One less', more:'One more', a:{ press:'Hold to squeeze', pick:'Fruit', size:'Amount', basket:'A hand picking an orange out of a basket full of oranges' },
    hb:{ orange:['Orange','Oranges and nothing else. Five and a half of them.'], moro:['Moro','Blood oranges, with a quarter of a red grapefruit.'], lime:['Lime','Lime, cold water, cane sugar and fresh mint.'] }, bot:'Bottle, 500 ml' },
  fr:{ skip:'Passer le verre', logo:'Asra', n1:'Fruits', n2:'Bouteilles', n3:'Nous trouver', crate:'Caisse', h1:'Asra, jus d’agrumes au millilitre', ml:'ml', f0:'Cinq fruits. Rien d’autre dans le verre.', b0:'Déjà en bouteille ce matin', b1:'Un demi-litre en verre, avec le fruit sur l’étiquette. 100 DA du prix sont une consigne : rapportez la bouteille et ils vous reviennent.', o0:'Votre caisse', o1:'Total', o2:'Pressé à la commande. À boire le jour même, ou à garder deux jours au frais.', v0:'À côté du marché aux fruits, là où arrivent les cageots', v1:'Samedi à jeudi', v2:'Vendredi', v3:'Livraison', v4:'En ville, 200 DA, dans l’heure', c1:'Site concept par Abdenour Ralmia. Asra est une boutique inventée.', c2:'Photos : Adobe Stock.',
    cur:'DA', hint:'Défilez pour presser. Remontez pour boire.', me:'Pressez-moi 330 ml', order:'Commander sur WhatsApp', keep:'Dans la caisse', kept:'C’est dedans', and:' et ', l:'1 L', unit:(f,y) => `${y} ml par fruit`, per:p => `${p} DA les 100 ml`, sq:'Presser', add:'Ajouter une bouteille', hi:'Bonjour Asra ! Je voudrais :', tot:'Total', empty:'Rien pour l’instant. Pressez un verre ou prenez une bouteille.', go2:'Commander la caisse sur WhatsApp', go0:'Pressez d’abord un verre', less:'Un de moins', more:'Un de plus', a:{ press:'Maintenir pour presser', pick:'Fruit', size:'Quantité', basket:'Une main prend une orange dans un panier plein d’oranges' },
    hb:{ orange:['Orange','Des oranges, rien d’autre. Cinq et demie.'], moro:['Sanguine','Oranges sanguines, avec un quart de pomelo rose.'], lime:['Lime','Citron vert, eau fraîche, sucre de canne et menthe.'] }, bot:'Bouteille, 500 ml' },
  ar:{ skip:'فوت الكاس', logo:'عصرة', n1:'الفواكه', n2:'القراعي', n3:'وين رانا', crate:'الصندوق', h1:'عصرة، عصير حوامض بالملي', ml:'مل', f0:'خمس فواكه. وما كاين والو آخر في الكاس.', b0:'معمرين من الصباح', b1:'نص لتر في قرعة زجاج، والفاكهة على الليكيت. فيها 100 دج رهن: رجع القرعة ونرجعوهملك.', o0:'الصندوق تاعك', o1:'المجموع', o2:'نعصروه كي تطلب. اشربو نفس النهار، ولا خليه يومين في الثلاجة.', v0:'حدا سوق الفاكهة، وين يوصلو الصنادق', v1:'من السبت للخميس', v2:'الجمعة', v3:'التوصيل', v4:'داخل المدينة، 200 دج، في ساعة', c1:'موقع تجريبي من تصميم عبد النور رالمية. عصرة حانوت خيالي.', c2:'الصور: Adobe Stock.',
    cur:'دج', hint:'اهبط باش تعصر. اطلع باش تشرب.', me:'اعصرلي 330 مل', order:'اطلب في واتساب', keep:'زيدو للصندوق', kept:'راه في الصندوق', and:'، ', l:'1 لتر', unit:(f,y) => `${y} مل من الحبة`, per:p => `${p} دج لكل 100 مل`, sq:'اعصرها', add:'زيد قرعة', hi:'السلام عصرة! حاب نطلب:', tot:'المجموع', empty:'مازال فارغ. اعصر كاس، ولا خوذ قرعة.', go2:'اطلب الصندوق في واتساب', go0:'اعصر كاس قبل', less:'نقص وحدة', more:'زيد وحدة', a:{ press:'خلي صبعك باش تعصر', pick:'الفاكهة', size:'الكمية', basket:'يد تهز برتقالة من سلة معمرة برتقال' },
    hb:{ orange:['برتقال','برتقال برك. خمس حبات ونص.'], moro:['سانڨين','برتقال سانڨين، مع ربع بومبلموس.'], lime:['ليم','ليم أخضر، ماء بارد، سكر القصب ونعناع طازج.'] }, bot:'قرعة، 500 مل' }
};
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], root = document.documentElement, still = self.still;
$$('[data-t]').forEach(e => T.en[e.dataset.t] = T.en[e.dataset.t] ?? e.textContent);
const cl = (x,a=0,b=1) => Math.min(b, Math.max(a, x)), ss = (x,a,b) => { x = cl((x-a)/(b-a)); return x*x*(3-2*x); };
const rgb = h => [1,3,5].map(i => parseInt(h.slice(i,i+2),16)/255), css = c => `rgb(${c.map(v => Math.round(v*255))})`, lum = c => .299*c[0]+.587*c[1]+.114*c[2];
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches && !still, topS = $('#top'), pin = $('#pin'), canvas = $('#gl');
let lang = 'en', W = 1, H = 1, phone = false, glass = null, flat = false, px = 4, busy = 0;

/* ---------- what is in the glass: layers of fruit, the last one is being squeezed ---------- */
// m0, v0: where the layer begins (scroll, millilitres). am, av: from where this fruit is being pressed. k: number of the fruit in the hand.
const layer = (f, m, v, k) => ({ f, m0:m, v0:v, am:m, av:v, k });
let segs = [layer('orange', 0, 0, 0)], raw = 0, vis = 0, peak = 0, auto = null, hold = false, press = 0, swap = null, name = null, wave = null, curKey = 0, curQ = .4;
const TOP = 1010, disp = q => ss(q,.42,.86), last = () => segs[segs.length-1];
function look(m, s = last()) { const Y = F[s.f].y, u = (m-s.am)/Y+.40, n = Math.floor(u), q = u-n; return { n, q, ml:Math.min(1000, s.av+Y*(n+disp(q))) }; }
function rawFor(ml) { const s = last(); if (ml < vis) { if (ml >= s.v0) return s.m0+(raw-s.m0)*(ml-s.v0)/Math.max(vis-s.v0,.001); const l = segs.filter(x => x.v0 <= ml).pop() || segs[0], n = segs[segs.indexOf(l)+1]; return l.m0+(n.m0-l.m0)*(ml-l.v0)/Math.max(n.v0-l.v0,.001); }
  let a = raw, b = TOP; for (let k = 0; k < 40; k++) { const m = (a+b)/2; look(m).ml >= ml-.4 ? b = m : a = m; } return b; }
const parts = () => { const o = {}; segs.forEach((s,i) => { const d = (segs[i+1] ? segs[i+1].v0 : vis)-s.v0; if (d > .5) o[s.f] = (o[s.f]||0)+d; }); return o; };
const round = x => Math.round(x/10)*10, cost = p => round(Object.entries(p).reduce((a,[f,m]) => a+m*F[f].p/100, 0));
function blend() { const p = parts(); let t = 0; const c = [0,0,0]; for (const f in p) { const j = rgb(F[f].juice); t += p[f]; j.forEach((v,k) => c[k] += v*v*p[f]); } return t < 1 ? rgb(F[last().f].juice) : c.map(v => Math.sqrt(v/t)); }
const goRaw = m => { raw = m; scrollTo({ top:topS.offsetTop + m*px, behavior:'instant' }); };
function pour(ml, d) { auto = { a:raw, b:rawFor(ml), t:0, d:d ?? cl(Math.abs(ml-vis)/260, .7, 2.6) }; if (calm) { goRaw(auto.b); auto = null; read(); } }
function pick(f) {
  auto = null; const s = last(); if (s.f === f) { wave = [0,.4,-2.6]; return; }
  const k = curKey+1; swapNow(s.f, curKey);
  if (vis-s.v0 < 4) { segs.pop(); const u = last(); if (u && u.f === f) { u.am = raw = vis; u.av = vis; u.k = k; } else segs.push(layer(f, s.m0, s.v0, k)); }
  else segs.push(layer(f, vis, vis, k));
  const n = last(); vis = Math.max(n.v0, Math.min(vis, n.av)); goRaw(n.am); peak = raw; read(); say();
}
function swapNow(id, key) { swap = { id, key, q:Math.max(curQ,.885), t:0 }; }
function letGo(s) { s.am = raw; s.av = vis; s.k = curKey; if (curQ > .6 && !swap) { swapNow(s.f, curKey); s.k++; } } // the hand opens: scrolling back is drinking, not squeezing backwards
function read() { // from the scroll position to the glass
  const was = raw; raw = cl((scrollY-topS.offsetTop)/px, 0, TOP); let s = last(); if (raw-was > 300 && !still) { s.am = raw; s.av = vis; s.k = curKey; peak = raw; } // back from further down the page: the glass is as it was
  while (segs.length > 1 && raw < s.m0-.5) { segs.pop(); const u = last(); swapNow(s.f, curKey); u.am = s.m0; u.av = s.v0; u.k = ++curKey; curQ = .4; vis = Math.min(vis, s.v0); peak = 0; s = u; }
  if (raw > peak) peak = raw; else if (raw > s.am && raw < peak-10) { letGo(s); peak = raw; }
  if (raw < s.am) { vis = s.v0+(raw-s.m0)*(s.av-s.v0)/Math.max(s.am-s.m0,.001); s.am = raw; s.av = vis; peak = raw; if (raw < .5 && segs.length === 1) vis = s.av = 0; }
  const l = look(raw, s); vis = l.ml; return l;
}

/* ---------- words ---------- */
const nm = (f,k) => { const w = F[f][lang]; return lang === 'ar' ? `${w[1]} ×${k}` : `${k} ${k > 1 ? w[2] : w[1]}`; };
const money = v => `${v.toLocaleString(lang === 'fr' ? 'fr-FR' : 'en-US')} ${T[lang].cur}`, amount = v => v >= 1000 ? T[lang].l : `${v} ${T[lang].ml}`;
const fruits = p => Object.entries(p).map(([f,m]) => nm(f, Math.max(1, Math.round(m/F[f].y)))).join(lang === 'ar' ? '، ' : ', ').replace(/, ([^,]*)$/, T[lang].and+'$1');
const mixLine = p => { const e = Object.entries(p).map(([f,m]) => [f,round(m)]).filter(x => x[1]); return e.map(([f,m]) => `${F[f][lang][lang === 'ar' ? 1 : 1]} ${m} ${T[lang].ml}`).join(lang === 'ar' ? '، ' : ', '); };
// What comes back from the browser's memory is not trusted: only known fruits, real amounts and whole numbers come in, and the price is counted again
const known = c => { const q = Math.trunc(c?.q); if (!(q > 0 && q < 100)) return null; if (Object.hasOwn(HB, c.h)) return { h:c.h, q }; const p = Object.fromEntries(Object.entries(c.p || {}).filter(([f,m]) => Object.hasOwn(F, f) && typeof m === 'number' && m > 0 && m <= 1000)), ml = Number(c.ml); const due = cost(p); return Object.keys(p).length && ml > 0 && ml <= 1000 ? { p, ml, price:typeof c.price === 'number' && Math.abs(c.price-due) <= 30 ? c.price : due, c:/^(#[0-9a-f]{3,8}|rgba?\([\d.,\s%]+\))$/i.test(c.c) ? c.c : F[Object.keys(p)[0]].juice, q } : null; };
let crate = []; try { const c = JSON.parse(localStorage.getItem('asra-crate')); if (Array.isArray(c)) crate = c.map(known).filter(Boolean).slice(0, 40); } catch {}
const lineOf = c => c.h ? [`${T[lang].bot}: ${T[lang].hb[c.h][0]}`, HB[c.h].price] : [`${amount(c.ml)}: ${mixLine(c.p)}`, c.price];
const wa = (list, total) => 'https://wa.me/?text=' + encodeURIComponent(`${T[lang].hi}\n${list.map(([t,p,q]) => `• ${q} × ${t} = ${money(p*q)}`).join('\n')}\n${T[lang].tot}: ${money(total)}`);
let shown = '', seen = -1, livT = 0;
function say(force) {
  const t = T[lang], ml = Math.round(vis), r = round(vis), p = parts(), key = ml+lang+last().f+crate.length; if (!force && key === shown) return; shown = key;
  $('#ml').textContent = ml; $('#price').textContent = vis < 8 ? t.per(F[last().f].p) : money(cost(p)); $('#slip').classList.toggle('nil', vis < 8); $('#what').textContent = vis < 8 ? t.hint : fruits(p);
  const go = $('#go'), keep = $('#keep'), can = r >= 100; go.textContent = can ? t.order : t.me; if (can) { const m = [`${amount(r)}: ${mixLine(p)}`, cost(p), 1]; go.href = wa([m, ...crate.map(c => [...lineOf(c), c.q])], cost(p)+sum()); go.target = '_blank'; } else { go.removeAttribute('target'); go.href = '#top'; }
  keep.hidden = !can; if (force || keep._t !== ml) keep.textContent = t.keep; keep._t = ml;
  $$('.sizes button').forEach(b => b.setAttribute('aria-pressed', Math.abs(+b.dataset.ml-vis) < 3)); $$('#pick button').forEach(b => b.setAttribute('aria-checked', b.dataset.f === last().f)); livT = 0;
}
const sum = () => crate.reduce((a,c) => a+lineOf(c)[1]*c.q, 0);
function crateSay() {
  const t = T[lang], n = crate.reduce((a,c) => a+c.q, 0); $('#count').textContent = n; $('#total').textContent = money(sum()); const box = $('#items'); box.innerHTML = '';
  if (!n) { const p = document.createElement('p'); p.className = 'none'; p.textContent = t.empty; box.append(p); }
  crate.forEach((c,i) => { const [tx,pr] = lineOf(c), d = document.createElement('div'); d.className = 'item'; d.innerHTML = `<i></i><span></span><div class="q"><button type="button" aria-label="${t.less}">−</button><b></b><button type="button" aria-label="${t.more}">+</button></div><em></em>`; d.children[1].textContent = tx; d.querySelector('b').textContent = c.q; d.querySelector('em').textContent = money(pr*c.q); d.firstChild.style.background = c.h ? F[c.h].juice : c.c; const [a,b] = d.querySelectorAll('button'); a.onclick = () => { if (!--c.q) crate.splice(i,1); save(); ($$('#items button')[Math.min(i*2,$$('#items button').length-1)]||$('#go2')).focus(); }; b.onclick = () => { c.q++; save(); $$('#items button')[i*2+1].focus(); }; box.append(d); });
  const g = $('#go2'); g.textContent = n ? t.go2 : t.go0; if (n) { g.href = wa(crate.map(c => [...lineOf(c), c.q]), sum()); g.target = '_blank'; } else { g.href = '#top'; g.removeAttribute('target'); }
}
const save = () => { try { localStorage.setItem('asra-crate', JSON.stringify(crate)); } catch {} crateSay(); say(true); };
const plusOne = c => { const s = crate.find(x => x.h ? x.h === c.h : JSON.stringify(x.p) === JSON.stringify(c.p)); s ? s.q++ : crate.push({ ...c, q:1 }); save(); $('.crate').animate?.([{ transform:'scale(1)' },{ transform:'scale(1.14)' },{ transform:'scale(1)' }], { duration:calm ? 0 : 320 }); };

/* ---------- lists ---------- */
IDS.forEach(f => { const b = document.createElement('button'); b.type = 'button'; b.role = 'radio'; b.dataset.f = f; b.innerHTML = `<img src="${f}.webp" alt="" width="64" height="64"><span></span>`; b.onclick = () => pick(f); $('#pick').append(b); });
$('#pick').addEventListener('keydown', e => { const l = $$('#pick button'), i = l.indexOf(document.activeElement), d = { ArrowRight:1, ArrowDown:1, ArrowLeft:-1, ArrowUp:-1 }[e.key]; if (d && i >= 0) { e.preventDefault(); const n = l[(i+d*(root.dir === 'rtl' && e.key.length > 9 ? -1 : 1)+l.length)%l.length]; n.focus(); n.click(); } });
for (let m = 0; m <= 1000; m += 50) { const i = document.createElement('i'); i.dataset.m = m; if (m % 250 === 0) { i.className = 'maj'; i.append(document.createElement('span')); } $('#marks').append(i); }
IDS.forEach(f => { const a = document.createElement('article'), c = F[f]; a.dataset.f = f; a.style.cssText = `--b:${c.bg};--i:${c.ink};--n:${c.name}`; a.innerHTML = `<h3></h3><div class="track"><img src="${f}.webp" alt="" loading="lazy" width="300" height="300"></div><div class="txt"><p></p><small></small><div class="r"><b></b><button type="button"></button></div></div>`; a.querySelector('button').onclick = () => { goRaw(raw); setTimeout(() => { pick(f); pour(Math.min(1000, vis+Math.max(F[f].y, 100))); }, calm ? 0 : 250); }; $('#rows').append(a); });
Object.keys(HB).forEach(f => { const a = document.createElement('article'), c = HB[f]; a.dataset.f = f; a.style.cssText = `--b:${c.bg};--i:${c.ink};--n:${F[f].name}`; a.innerHTML = `<div class="pic"><img src="bottle-${f}.webp" loading="lazy" width="640" height="1100" alt=""></div><h3></h3><p></p><div class="r"><b></b><button type="button"></button></div>`; a.querySelector('button').onclick = () => plusOne({ h:f }); $('#shelf').append(a); });
function setLang(l) {
  lang = l; root.lang = l; root.dir = l === 'ar' ? 'rtl' : 'ltr'; const t = T[l]; $$('[data-t]').forEach(e => e.textContent = t[e.dataset.t] ?? T.en[e.dataset.t]); $$('[data-a]').forEach(e => e.setAttribute('aria-label', t.a[e.dataset.a])); $('[data-alt]').alt = t.a.basket; document.title = $('#h1').textContent; $$('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === l));
  $$('#pick button').forEach(b => { b.lastChild.textContent = F[b.dataset.f][l][0]; b.setAttribute('aria-label', F[b.dataset.f][l][1]); });
  $$('#rows article').forEach(a => { const c = F[a.dataset.f]; a.querySelector('h3').textContent = c[l][0]; a.querySelector('p').textContent = c[l][3]; a.querySelector('small').textContent = t.unit(0,c.y); a.querySelector('b').textContent = t.per(c.p); a.querySelector('button').textContent = t.sq; a.querySelector('button').setAttribute('aria-label', `${t.sq}: ${c[l][1]}`); });
  $$('#shelf article').forEach(a => { const f = a.dataset.f; a.querySelector('h3').textContent = t.hb[f][0]; a.querySelector('p').textContent = t.hb[f][1]; a.querySelector('b').textContent = money(HB[f].price); a.querySelector('button').textContent = t.add; a.querySelector('button').setAttribute('aria-label', `${t.add}: ${t.hb[f][0]}`); });
  $$('.sizes button').forEach(b => b.textContent = amount(+b.dataset.ml)); $$('#marks i.maj').forEach(i => i.firstChild.textContent = +i.dataset.m ? amount(+i.dataset.m) : '0');
  crateSay(); say(true); if (glass) rename(true); try { localStorage.setItem('asra', l); } catch {}
}
$$('.lang button').forEach(b => b.onclick = () => setLang(b.dataset.l));

/* ---------- hands ---------- */
$$('.sizes button').forEach(b => b.onclick = () => pour(+b.dataset.ml));
$('#go').addEventListener('click', e => { if (round(vis) < 100) { e.preventDefault(); pour(330, 1.9); } });
$('#keep').onclick = () => { const p = {}; Object.entries(parts()).forEach(([f,m]) => { if (round(m)) p[f] = round(m); }); plusOne({ p, ml:round(vis), price:cost(parts()), c:css(blend()) }); $('#keep').textContent = T[lang].kept; $('#keep')._t = Math.round(vis); };
const btn = $('#press'); btn.addEventListener('pointerdown', e => { hold = true; auto = null; if (e.pointerType !== 'touch') btn.setPointerCapture(e.pointerId); }); ['pointerup','pointercancel','lostpointercapture'].forEach(k => btn.addEventListener(k, () => hold = false)); btn.addEventListener('contextmenu', e => e.preventDefault()); btn.addEventListener('click', e => { if (!e.detail) pour(Math.min(1000, vis+F[last().f].y), .8); });
$$('.logo,#go2').forEach(a => a.addEventListener('click', e => { if (a.getAttribute('href') === '#top') { e.preventDefault(); goRaw(raw); } }));
addEventListener('wheel', () => auto = null, { passive:true }); addEventListener('touchmove', () => { auto = null; }, { passive:true });
if (!still) addEventListener('pointermove', e => { if (glass && e.pointerType === 'mouse') glass.tilt((e.clientX/W-.5)*.5, (e.clientY/H-.4)*.35); }, { passive:true });

/* ---------- frame ---------- */
const marks = $$('#marks i'), meta = $('meta[name=theme-color]'); let lastInk = '';
function rename(pop) { const f = last().f, k = f+lang+W+'x'+H; if (k === name) return; const same = name && name.startsWith(f+lang); name = k; [...glass.words].forEach(w => same || pop === 'cut' ? glass.kill(w) : glass.drown(w)); glass.word(F[f][lang][0].toUpperCase(), F[f].name, lang === 'ar', pop && !same && pop !== 'cut'); }
function step(dt, geo = true) {
  if (auto) { auto.t += dt/auto.d; const t = cl(auto.t), e = t < .5 ? 2*t*t : 1-Math.pow(-2*t+2,2)/2; goRaw(auto.a+(auto.b-auto.a)*e); if (t >= 1) auto = null; }
  press += ((hold ? 1 : 0)-press)*(1-Math.exp(-dt*12)); if (hold && raw < TOP) goRaw(Math.min(TOP, raw+190*dt));
  const l = read(), s = last(), f = F[s.f]; let q = l.q, key = s.k+l.n, q2 = null, id2 = null, key2 = null;
  if (swap) { swap.t += dt/(calm ? .01 : .66); if (swap.t >= 1) swap = null; else { const e = swap.t; q = Math.min(q, -.13+.53*(1-Math.pow(1-e,1.7))); q2 = swap.q+(1.07-swap.q)*cl(e*1.7); id2 = swap.id; key2 = swap.key; if (key2%2 === key%2) key2 = key+1; } }
  if (!swap) { if (q > .86) { q2 = q-1; id2 = s.f; key2 = key+1; } else if (q < .06) { q2 = q+1; id2 = s.f; key2 = key-1; } }
  curKey = key; curQ = q; const avg = blend(), dp = avg.map(v => v*.93);
  if (glass) { rename(true); glass.step(dt, { ml:vis, id:s.f, key, q, q2, id2, key2, inC:rgb(f.juice), avg, deep:dp, bg:rgb(f.bg), geo, ink:s.f === 'lime' ? '#12001c' : f.ink, press, wave }); wave = null; }
  livT += dt; if (livT > .9 && seen !== shown) { seen = shown; $('#say').textContent = vis < 8 ? '' : `${amount(round(vis))}, ${fruits(parts())}, ${money(cost(parts()))}`; }
}
function paint() {
  say(); const f = F[last().f], bg = glass ? glass.bg : rgb(f.bg), dp = glass ? glass.deep : blend().map(v => v*.93), k = css(bg)+css(dp)+f.ink; if (k !== lastInk) { lastInk = k; root.style.setProperty('--bg', css(bg)); root.style.setProperty('--deep', css(dp)); root.style.setProperty('--ink', f.ink); root.style.setProperty('--on', lum(dp) > .48 ? '#3a0a12' : '#fff1e6'); meta.content = css(bg); }
  const lv = glass ? glass.level : vis, g = glass ? glass.g : flatG; if (!g) return; const S = m => (g.L0+(g.L1-g.L0)*m/1000)*H, y0 = S(lv);
  if (paint.l !== Math.round(lv)+k+W) { paint.l = Math.round(lv)+k+W; marks.forEach(i => { const m = +i.dataset.m; i.style.color = m <= lv+4 ? 'var(--on)' : 'var(--ink)'; }); }
  if (glass) { glass.draw(); const c = glass.scr(glass.g.C.x, glass.g.C.y, 0), r = glass.g.fs*H/glass.g.visH*1.05; btn.style.transform = `translate(${c[0]-r}px,${c[1]-r}px)`; btn.style.width = btn.style.height = 2*r+'px'; }
  else if (flat) { const l = look(raw), sq = ss(l.q,.4,.6)*(1-ss(l.q,.84,.93)), r = Math.min(H*.27, W*.38)*(1-.2*lv/1000), cy = Math.min(H*(phone ? .335 : .40), y0-r*1.35); const tx = f[lang][0].toUpperCase(), nb = flatEl.children[0]; if (nb.textContent !== tx) { nb.textContent = tx; const c = document.createElement('canvas').getContext('2d'); c.font = lang === 'ar' ? '900 100px Alexandria' : '100px Gasoek'; nb._w = c.measureText(tx).width/100; } const fs = Math.min(W*.92/nb._w, H*.36), sy = lang === 'ar' ? 1 : cl(H*(phone ? .22 : .36)/(fs*.77), 1, 2.5); nb.style.cssText = `color:${f.name};top:${y0}px;font-size:${fs}px;transform:translateY(-82%) scaleY(${sy})`; const im = flatEl.children[1]; if (im._f !== last().f) { im._f = last().f; im.src = im._f+'.webp'; } im.style.cssText = `width:${2*r}px;height:${2*r}px;transform:translate(${W/2-r}px,${cy-r}px) scale(${1-.42*sq},${1+.12*sq})`; flatEl.children[2].style.cssText = `top:${y0}px;background:${css(blend())}`; btn.style.cssText = `width:${2*r}px;height:${2*r}px;transform:translate(${W/2-r}px,${cy-r}px)`; }
}
function roll() { // the halves roll along their row as the page moves
  $$('#rows article').forEach(a => { const r = a.getBoundingClientRect(); if (r.bottom < -80 || r.top > H+80) return; const im = a.querySelector('img'), tr = a.querySelector('.track'), d = im.offsetWidth, p = calm ? .5 : cl(1-(r.top+r.height/2)/(H*1.06)), run = tr.clientWidth-d, dir = root.dir === 'rtl' ? -1 : 1, x = phone ? (1-ss(p,0,.55))*d*1.1 : run*ss(p,.02,.98); im.style.transform = `translateX(${dir*x}px) rotate(${dir*x/(d/2)*57.3}deg)`; });
}
const flatEl = $('#flat'); let flatG = null;
function size() {
  const w = pin.clientWidth, hh = pin.clientHeight; if (w === W && Math.abs(hh-H) < 2) return; W = w; H = hh; phone = W < 900; const keepRaw = raw; px = H*(phone ? .0040 : .0044); topS.style.height = H + TOP*px + 'px';
  flatG = { L0:phone ? .705 : .845, L1:phone ? .40 : .46 }; if (glass) { glass.size(W, H, still ? (typeof still === 'number' ? still : 1) : beat ? beat.dpr : Math.min(devicePixelRatio||1, phone ? 1.75 : 1.6), still ? .5 : beat && light.weak ? .28 : .4); rename('cut'); }
  marks.forEach(i => i.style.top = (flatG.L0+(flatG.L1-flatG.L0)*i.dataset.m/1000)*H+'px'); if (keepRaw) goRaw(keepRaw); roll();
}
let first = 'en'; try { first = localStorage.getItem('asra') || 'en'; } catch {} const hs = location.hash.slice(1); if (Object.hasOwn(T, hs)) first = hs; else if (!Object.hasOwn(T, first)) first = 'en';
let light = null, beat = null; const ready = Promise.all([import('three').catch(() => null), import('./glass.js').catch(() => null), document.fonts.load('100px Gasoek'), document.fonts.load('900 100px Alexandria','عصر').catch(() => 0)]).then(async ([TH,G]) => {
  light = await import('./light.js').catch(() => null); if (light && light.phone) beat = light.pace(d => glass && glass.dpr(d));
  if (TH && G) try { glass = G.makeGlass(TH, canvas, F, { still, light:still ? null : light }); await glass.ready('orange'); } catch (e) { console.warn('no 3D here', e); glass = null; }
  if (!glass) { flat = true; flatEl.hidden = false; canvas.hidden = true; }
  history.scrollRestoration = 'manual'; W = 0; size(); setLang(first); if (T[hs] || !hs) scrollTo(0,0); read(); for (let i = 0; i < 60; i++) step(1/60, i === 59); paint(); pin.classList.add('on'); if (glass) setTimeout(() => glass.warm(IDS), 60);
  let last = 0, owed = 0, seenRaw = -1, busy = 0; const loop = t => { const dt = Math.min(.05, (t-last)/1000 || .016); last = t; if (scrollY < topS.offsetTop+topS.offsetHeight) { if (beat && glass) { owed = Math.min(.05, owed+dt); if (raw !== seenRaw || hold || auto || swap || press > .01 || glass.flow > .02) { seenRaw = raw; busy = t; } if (beat.draw(t, t-busy < 700 ? 2 : 1)) { const n = Math.ceil(owed/.017); for (let i = 0; i < n; i++) step(owed/n, i === n-1); owed = 0; paint(); } } else { const n = Math.ceil(dt/.0095); for (let i = 0; i < n; i++) step(dt/n, i === n-1); paint(); } } requestAnimationFrame(loop); };
  if (!still) requestAnimationFrame(loop); addEventListener('scroll', roll, { passive:true }); addEventListener('resize', () => { if (pin.clientWidth !== W || Math.abs(pin.clientHeight-H) > 90) { size(); paint(); } roll(); });
});
self.asra = { ready, pick, pour, paint, F, tick(dt) { const n = Math.ceil(dt/.0085); for (let i = 0; i < n; i++) step(dt/n, i === n-1); }, to(ml) { goRaw(rawFor(ml)); }, raw(m) { goRaw(m); }, rawFor, look, blend, press(v) { hold = v; }, setLang, reset() { segs = [layer('orange',0,0,curKey+1)]; vis = 0; peak = 0; goRaw(0); read(); }, state:() => ({ raw, vis, segs:segs.map(s => ({ ...s })), q:curQ, parts:parts(), crate, flat, drops:glass && glass.drops }), get glass() { return glass; } };
