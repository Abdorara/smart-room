// Sniwa. The page scroll is the number of pieces in the box; a tap moves the scroll by one piece.
const S = {
  baklawa: { price: 90, wall: '#8e1230', yaw: .5, loose: .35, fit: 1.06, big: 1, mid: 1, tip: .42, a: ['almond','gluten','milk'], en: ['Baklawa','Thin leaves, almonds and honey, one whole almond on top.'], fr: ['Baklawa','Feuilles fines, amandes et miel, une amande entière dessus.'], ar: ['بقلاوة','أوراق رقيقة، لوز وعسل، وحبة لوز كاملة فوقها.'], mat: { clearcoat: .45, clearcoatRoughness: .22 } },
  makroud: { price: 60, wall: '#0b5a5e', yaw: .62, loose: .2, fit: .94, big: .92, mid: 1, tip: .40, a: ['gluten'], en: ['Makroud','Semolina around date paste, fried, then dipped in honey.'], fr: ['Makroud','Semoule autour d’une pâte de dattes, frite puis plongée dans le miel.'], ar: ['مقروط','سميد محشي بالتمر، مقلي ومغموس في العسل.'], mat: { clearcoat: .85, clearcoatRoughness: .12 } },
  tcharek: { price: 80, wall: '#23318f', yaw: 0, loose: 6.2, fit: 1.12, big: 1.1, mid: .7, tip: .75, a: ['almond','gluten'], en: ['Tcharek','A crescent of almond paste, rolled twice in icing sugar.'], fr: ['Tcharek','Un croissant de pâte d’amande, roulé deux fois dans le sucre glace.'], ar: ['تشاراك','هلال محشي باللوز، يتمرغ زوج خطرات في السكر.'], mat: { envMapIntensity: 1 } },
  mkhabez: { price: 90, wall: '#a8230e', yaw: 0, loose: 6.2, fit: 1.05, big: .98, mid: .9, tip: .50, a: ['almond','egg'], en: ['Mkhabez','Ground almonds under a rose glaze, with a sugar flower.'], fr: ['Mkhabez','Amandes moulues sous un glaçage à la rose, avec une fleur en sucre.'], ar: ['مخبز','لوز مطحون تحت طلاء بالورد، وفوقه وردة تاع سكر.'], mat: { clearcoat: .7, clearcoatRoughness: .10 } },
  dziriette: { price: 100, wall: '#6a2c86', yaw: 0, loose: 6.2, fit: 1.02, big: .98, mid: 1.1, tip: .55, a: ['almond','pistachio','egg','gluten'], en: ['Dziriette','A thin pleated cup, almonds, honey and crushed pistachio.'], fr: ['Dziriette','Une coupelle plissée, amandes, miel et pistaches concassées.'], ar: ['دزيريات','كاس رقيق مكسّر، لوز وعسل وبيستاش مرحي.'], mat: { clearcoat: .25, clearcoatRoughness: .25 } },
  ghribia: { price: 40, wall: '#97400f', yaw: 0, loose: 6.2, fit: 1.08, big: 1, mid: .8, tip: .55, a: ['gluten','milk'], en: ['Ghribia','Flour, butter and a pinch of cinnamon. It melts first, then breaks.'], fr: ['Ghribia','Farine, beurre et une pincée de cannelle. Elle fond avant de casser.'], ar: ['غريبية','فرينة، زبدة وشوية قرفة. تذوب قبل ما تتكسر.'], mat: { envMapIntensity: 1.1 } }
};
const T = {
  en: { logo:'Sniwa', skip:'Skip the box', n1:'Sweets', n2:'Weddings', n3:'Find us', h1a:'Fill the box.', h1b:'It closes itself.', how:'Tap the sweet in the air, or just scroll.', howp:'Tap the sweet in the air, or scroll.', auto:'Fill it for me', stop:'Stop', back:'Take one out', who:'A name in gold on the lid', open:'Open it again', of:n => `of ${n}`, put:s => `Put ${s} in the box`, empty:'The box is empty. The first piece is yours.', swap:'Tap a piece in the box to swap it.', box:'Box and ribbon', cur:'DZD', send:'Order it on WhatsApp', hi:'Hello Sniwa, I would like this box:', name:'Name on the lid', tot:'Total', s0:'Six sweets, made by hand every morning', each:'a piece', has:'Contains', add:'Put it in the box', g0:'How many guests?', g1:'Sweets for each guest', g2:'Ask for the date on WhatsApp', gs:(p,b,d,m) => `${p} sweets in ${b} boxes, ${m}. Order ${d} days before.`, gh:(g,p,b,m) => `Hello Sniwa, I am having ${g} guests. ${p} sweets in ${b} boxes, about ${m}. Which dates are free?`, v0:'Come early. By evening the tray is empty.', v1:'Saturday to Thursday', v2:'Friday', v3:'Behind the old market', v4:'Delivery in town, 300 DZD', c1:'Concept website by Abdenour Ralmia. Sniwa is an invented shop.', c2:'Photos: Adobe Stock.', pick:'Sweet', al:{ almond:'almonds', gluten:'gluten', milk:'milk', egg:'egg', pistachio:'pistachio' }, ph:'Mama', sep:', ' },
  fr: { logo:'Sniwa', skip:'Passer la boîte', n1:'Gâteaux', n2:'Mariages', n3:'Nous trouver', h1a:'Remplis la boîte.', h1b:'Elle se ferme toute seule.', how:'Touche le gâteau en l’air, ou fais défiler.', howp:'Touche le gâteau en l’air, ou fais défiler.', auto:'Tout remplir', stop:'Stop', back:'En enlever un', who:'Un nom en or sur le couvercle', open:'La rouvrir', of:n => `sur ${n}`, put:s => `Mettre ${s} dans la boîte`, empty:'La boîte est vide. Le premier est pour toi.', swap:'Touche un gâteau dans la boîte pour le changer.', box:'Boîte et ruban', cur:'DA', send:'Commander sur WhatsApp', hi:'Bonjour Sniwa, je voudrais cette boîte :', name:'Nom sur le couvercle', tot:'Total', s0:'Six gâteaux, faits à la main chaque matin', each:'la pièce', has:'Contient', add:'Mettre dans la boîte', g0:'Combien d’invités ?', g1:'Gâteaux par invité', g2:'Demander la date sur WhatsApp', gs:(p,b,d,m) => `${p} gâteaux dans ${b} boîtes, ${m}. À commander ${d} jours avant.`, gh:(g,p,b,m) => `Bonjour Sniwa, j’aurai ${g} invités. ${p} gâteaux dans ${b} boîtes, environ ${m}. Quelles dates sont libres ?`, v0:'Viens tôt. Le soir, le plateau est vide.', v1:'Samedi à jeudi', v2:'Vendredi', v3:'Derrière l’ancien marché', v4:'Livraison en ville, 300 DA', c1:'Site concept d’Abdenour Ralmia. Sniwa est une boutique inventée.', c2:'Photos : Adobe Stock.', pick:'Gâteau', al:{ almond:'amandes', gluten:'gluten', milk:'lait', egg:'œuf', pistachio:'pistache' }, ph:'Mama', sep:', ' },
  ar: { logo:'سنيوة', skip:'تجاوز العلبة', n1:'الحلويات', n2:'الأعراس', n3:'وين رانا', h1a:'عمّر العلبة.', h1b:'تتغلق وحدها.', how:'المس الحبة اللي في الهوا، ولا هبّط الصفحة.', howp:'المس الحبة اللي في الهوا، ولا هبّط.', auto:'عمّرهالي', stop:'حبّس', back:'نحّي حبة', who:'اسم بالذهب فوق الغطا', open:'حلّها من جديد', of:n => `من ${n}`, put:s => `حط ${s} في العلبة`, empty:'العلبة فارغة. الحبة الأولى ليك.', swap:'المس حبة في العلبة باش تبدلها.', box:'العلبة والشريطة', cur:'دج', send:'اطلبها في واتساب', hi:'سلام سنيوة، نحب هاذ العلبة:', name:'الاسم فوق الغطا', tot:'المجموع', s0:'ست حلويات، مخدومين باليد كل صباح', each:'للحبة', has:'فيها', add:'حطها في العلبة', g0:'شحال من ضيف؟', g1:'شحال من حبة لكل ضيف', g2:'اسأل على التاريخ في واتساب', gs:(p,b,d,m) => `${p} حبة في ${b} علبة، ${m}. اطلب ${d} أيام من قبل.`, gh:(g,p,b,m) => `سلام سنيوة، عندي ${g} ضيف. ${p} حبة في ${b} علبة، تقريبا ${m}. واش من تاريخ فارغ؟`, v0:'اجي بكري. في العشية السنيوة تفرغ.', v1:'من السبت للخميس', v2:'الجمعة', v3:'مور السوق القديم', v4:'التوصيل في المدينة، 300 دج', c1:'موقع تجريبي من عمل عبد النور رالمية. سنيوة محل خيالي.', c2:'الصور: Adobe Stock.', pick:'الحلوى', al:{ almond:'لوز', gluten:'غلوتين', milk:'حليب', egg:'بيض', pistachio:'بيستاش' }, ph:'يما', sep:'، ' }
};
const KS = Object.keys(S), GOLD = '#e4a02a', BOXP = 200, N = 12, MIX = ['baklawa','tcharek','mkhabez','makroud','dziriette','ghribia','baklawa','tcharek','mkhabez','dziriette','makroud','ghribia'];
const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)], cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), root = document.documentElement, still = self.still, calm = matchMedia('(prefers-reduced-motion:reduce)').matches && !still;
const top = $('#top'), pin = $('#pin'), ink = '#fff';
let lang = 'en', W = 1, H = 1, box = null, flat = false, STEP = 200, cur = 0, want = 0, kinds = Array(N).fill(null), sel = null, cool = 0, wall = '', wallAt = 9, auto = 0, whom = '', phone = false, booted = false, fine = 1;
const money = v => `${v.toLocaleString(lang === 'fr' ? 'fr-FR' : 'en-US')} ${T[lang].cur}`, nextKind = () => kinds[cur] || sel || MIX[cur%N], loaded = k => !box || !!ready[k], ready = {};
const inBox = () => { const m = {}; for (let i = 0; i < cur; i++) m[kinds[i]] = (m[kinds[i]] || 0)+1; return m; }, cost = () => kinds.slice(0, cur).reduce((a, k) => a+S[k].price, 0);
const wa = t => 'https://wa.me/?text='+encodeURIComponent(t);

// ---------- words on the page
function say() {
  const t = T[lang], m = inBox(), full = cur === N; $('#n').textContent = cur; $('#of').textContent = t.of(N); $('#price').textContent = money(cost()); const list = Object.entries(m).map(([k, q]) => `${q} ${S[k][lang][0]}`).join(t.sep); $('#what').textContent = cur ? (cur < 3 && !phone ? `${list}. ${t.swap}` : list) : phone ? t.howp : t.empty; $('#back').disabled = !cur;
  const k = nextKind(); $('#drop').setAttribute('aria-label', t.put(S[k][lang][0])); $('#drop').hidden = full; $$('#pick button').forEach(b => b.setAttribute('aria-checked', b.dataset.k === k)); $('#slip .fill').hidden = full; $('#slip .done').hidden = !full; pin.classList.toggle('full', full); $('#auto').textContent = auto ? t.stop : t.auto;
  if (full) { const tot = cost()+BOXP; $('#sum').innerHTML = ''; const a = document.createElement('span'), b = document.createElement('b'); a.textContent = `${list}. ${t.box} ${money(BOXP)}.`; b.textContent = money(tot); $('#sum').append(a, b); $('#go').textContent = t.send; $('#go').href = wa(`${t.hi}\n${Object.entries(m).map(([k, q]) => `• ${q} × ${S[k][lang][0]} = ${money(q*S[k].price)}`).join('\n')}\n• ${t.box} = ${money(BOXP)}${whom ? `\n${t.name}: ${whom}` : ''}\n${t.tot}: ${money(tot)}`); }
}
function tiles() {
  const t = T[lang]; $('#tiles').innerHTML = ''; KS.forEach(k => { const d = S[k], a = document.createElement('article'); a.style.setProperty('--c', d.wall); a.innerHTML = `<h3></h3><img src="${k}-t.webp" width="720" height="720" loading="lazy" alt=""><p class="t"></p><p class="al"></p><div><b></b><button type="button"></button></div>`; a.querySelector('h3').textContent = d[lang][0]; a.querySelector('img').alt = ''; a.querySelector('.t').textContent = d[lang][1]; a.querySelector('.al').textContent = `${t.has}${lang === "fr" ? " " : ""}: ${d.a.map(x => t.al[x]).join(t.sep)}`; a.querySelector('b').textContent = `${money(d.price)} ${t.each}`; const b = a.querySelector('button'); b.textContent = t.add; b.setAttribute('aria-label', t.put(d[lang][0])); b.onclick = () => { choose(k); if (cur >= N) { kinds[N-1] = null; jump(N-1); cur = Math.min(cur, N); } scrollTo({ top: top.offsetTop+Math.min(want, N-1)*STEP, behavior: 'instant' }); setTimeout(() => add(k), calm ? 0 : 420); }; $('#tiles').append(a); });
}
function guests() {
  const t = T[lang], g = +$('#gr').value, p = guests.p, n = g*p, b = Math.ceil(n/12), d = b > 60 ? 7 : b > 25 ? 5 : 3, avg = Math.round(KS.reduce((a, k) => a+S[k].price, 0)/6*12)+BOXP, m = money(b*avg); $('#gn').textContent = g; $('#gr').style.setProperty('--f', (g-20)/380); $$('.per button').forEach(x => x.setAttribute('aria-pressed', +x.dataset.p === p)); $('#gs').textContent = t.gs(n, b, d, m); $('#gw').href = wa(t.gh(g, n, b, m)); pile(b);
}
guests.p = 3;
function setLang(l) {
  lang = l; root.lang = l; root.dir = l === 'ar' ? 'rtl' : 'ltr'; const t = T[l]; $$('[data-t]').forEach(e => { const v = t[e.dataset.t] ?? T.en[e.dataset.t]; if (typeof v === 'string') e.textContent = v; }); $$('[data-a]').forEach(e => e.setAttribute('aria-label', t[e.dataset.a])); $$('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === l)); $('#who').placeholder = t.ph;
  $$('#pick button').forEach(b => { b.setAttribute('aria-label', S[b.dataset.k][l][0]); b.querySelector('span').textContent = S[b.dataset.k][l][0]; }); tiles(); say(); guests(); if (booted) { layout(); paintWall(true); stamp(); } try { localStorage.setItem('sniwa', l); } catch {}
}

// ---------- the wall: colour and sugar letters follow the sweet in the air
function paintWall(now) {
  const full = cur === N, k = nextKind(), key = (full ? 'full' : k)+lang; if (key === wall || (!now && (wallAt < .45 || (!full && cur !== want)))) return; wall = key; wallAt = 0; const col = full ? GOLD : S[k].wall, txt = full ? T[lang].logo : S[k][lang][0]; root.style.setProperty('--wall', col); root.style.setProperty('--ink', full ? '#3b0410' : '#fff'); $('meta[name=theme-color]').content = col;
  if (box) { const h = box.handAt(); box.word(txt, col, full ? [box.view.box[0], box.view.box[2]] : [h[0], h[2]], full ? 2 : 1); } else if (flat) { $('#flat b').textContent = txt; $('#big').src = full ? 'box.webp' : `${k}-t.webp`; }
}
const stamp = () => box && box.name(whom, T[lang].logo);

// ---------- pieces
function put(k, quick) { kinds[cur] = k; if (box) box.put(cur, k, quick || calm); cur++; if (flat) cells(); say(); }
function cells() { if (!flat) return; $('#cells').innerHTML = ''; for (let i = 0; i < N; i++) { const s = document.createElement('button'); s.type = 'button'; if (i < cur) { s.innerHTML = `<img src="${kinds[i]}-t.webp" alt="">`; s.setAttribute('aria-label', S[kinds[i]][lang][0]); s.onclick = () => swap(i); } else { s.tabIndex = -1; s.setAttribute('aria-hidden', 'true'); s.onclick = () => add(); } $('#cells').append(s); } $('#flat').classList.toggle('full', cur === N); }
function swap(i) { const k = nextKind(); if (i >= cur || cur === N) return; if (kinds[i] === k) { const q = KS[(KS.indexOf(k)+1)%6]; kinds[i] = q; } else kinds[i] = k; if (box && ready[kinds[i]]) box.put(i, kinds[i], calm); cells(); say(); }
const jump = n => { want = n; if (still) return; scrollTo({ top: top.offsetTop+n*STEP, behavior: 'instant' }); };
function add(k) { if (want >= N || want > cur+2) return; if (k) kinds[want] = k; else if (sel) kinds[want] = sel; jump(want+1); }
function choose(k) { sel = k; for (let i = cur; i < N; i++) kinds[i] = null; hand(); say(); }
function hand() { if (!box) return; if (cur === N) return box.hold(null); const k = nextKind(); if (ready[k]) box.hold(k); }
function roll() { if (still) return; const y = scrollY-top.offsetTop; want = cl(Math.floor(y/STEP+.5), 0, N); }
function step(dt) {
  cool -= dt; wallAt += dt; if (auto) { auto -= dt; if (auto <= 0) { auto = want < N ? .24 : 0; if (want < N && want <= cur) { sel = null; jump(want+1); } if (!auto) say(); } }
  if (cur < want && cool <= 0) { const k = nextKind(); if (loaded(k)) { const q = cur; put(k); cool = want-cur > 4 ? .06 : .10; hand(); if (cur === N) setTimeout2(.5, () => { if (cur === N) { box?.close(); stamp(); } }); } }
  else if (cur > want && cool <= 0) { if (box && box.shut > 0) { box.open(); if (box.shut > .15) return; } cur--; box?.take(cur, calm); cells(); say(); cool = .07; hand(); }
  if (timers.length) timers = timers.filter(t => (t[0] -= dt) > 0 || (t[1](), false)); paintWall(); if (box) { if (cur < N && box.shut > 0) box.open(); }
}
let timers = []; const setTimeout2 = (s, f) => timers.push([s, f]);

// ---------- sizes: where the box, the sweet and the letters stand
function layout() {
  W = pin.clientWidth; H = pin.clientHeight; phone = W/H < .8; STEP = Math.round(H*.20); top.style.height = `${H+STEP*N+Math.round(H*.95)}px`; if (!box) return; const o = box.orbit, r = W/H, rtl = lang === 'ar';
  let v; if (phone) { const z = Math.max(1, .462/r)*(r > .5 ? .86+.14*Math.min(1, .5/r) : 1); v = { fov: 24, lift: 1.22, big: 1.72, hand: [0, 8, -6.9], word: [0, -14.0, 20.6, 10.5], box: [0, 0, 3.7], lid: [2, 46, -14], word2: [4.2, -14.2, 18.5, 9], a: o([0, 0, 1.4], 58, 0, 108*z), b: o([-.9, 0, 10.8], 50, -20, 131*z) }; }
  else { const z = Math.max(1, 1.62/r), m = rtl ? -1 : 1; v = { fov: 24, lift: 1.36, big: 2.45, hand: [0, 9, -8.2], word: [0, -14.4, 61, 20], box: [0, 0, 8.4], lid: [-4, 46, -10], word2: [4.5*m, -13.2, 50, 17], a: o([(z-1)*7*m, 0, -1.0], 53, 0, 84*z), b: o([5.0*m, 0, 8.6], 41, -24, 80*z) }; }
  box.size(W, H, still ? (typeof still === 'number' ? still : 1) : Math.max(.8, Math.min(devicePixelRatio || 1, phone ? 2 : 1.75)*fine), v);
}

// ---------- wedding boxes: a pile that grows
const pc = $('#stack'), px = pc.getContext('2d'); let pileN = 0, pileT = 0, img = null; const seen = [];
function pile(n) { pileT = n; if (calm || still) { pileN = n; drawPile(); } }
function drawPile() {
  if (!img || !pile.m) return; const w = pc.clientWidth, h = pc.clientHeight, d = Math.min(devicePixelRatio || 1, 2); if (!w) return; if (pc.width !== Math.round(w*d)) { pc.width = Math.round(w*d); pc.height = Math.round(h*d); } px.setTransform(d, 0, 0, d, 0, 0); px.clearRect(0, 0, w, h);
  // twelve boxes on each level, drawn from the back to the front
  const A = pile.m, C = 3, R = 4, per = C*R, L = Math.max(5, Math.ceil(pileT/per)), wid = 1+(C-1)*A.ex[0]-(R-1)*A.ey[0], hei = A.ih-(C-1)*A.ex[1]-(R-1)*A.ey[1]+(L-1)*A.h, goal = Math.min(w*.99/wid, (h-16)/hei); drawPile.u = drawPile.u && !still ? drawPile.u+(goal-drawPile.u)*.2 : goal; const u = drawPile.u;
  const x0 = w/2-u*((C-1)*A.ex[0]+(R-1)*A.ey[0])/2, y0 = h-8-u*(A.ih-A.cy), f = Math.floor(pileN), part = pileN-f, show = Math.ceil(pileN);
  for (let l = 0; l*per < show; l++) { const S0 = []; for (let q = 0; q < Math.min(per, show-l*per); q++) { const r = l%2 ? q : per-1-q; S0.push([r%C, Math.floor(r/C), l*per+q]); } S0.sort((a, b) => (b[0]+b[1])-(a[0]+a[1])); for (const [c, r, id] of S0) { const e = id === f ? 1-part : 0; px.globalAlpha = id === f ? cl(part*3) : 1; px.drawImage(img, x0+u*(c*A.ex[0]+r*A.ey[0]-A.cx), y0+u*(c*A.ex[1]+r*A.ey[1]-A.cy-l*A.h)-e*e*70, u, A.ih*u); } } px.globalAlpha = 1;
}

// ---------- hands
$('#pick').innerHTML = KS.map(k => `<button type="button" role="radio" data-k="${k}"><img src="${k}-t.webp" width="96" height="96" alt=""><span></span></button>`).join('');
$$('#pick button').forEach((b, i, L) => { b.onclick = () => choose(b.dataset.k); b.onkeydown = e => { const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (!d) return; e.preventDefault(); const n = L[(i+d+6)%6]; n.focus(); choose(n.dataset.k); }; });
$$('.lang button').forEach(b => b.onclick = () => setLang(b.dataset.l)); $('#auto').onclick = () => { if (auto) auto = 0; else { sel = null; auto = .01; } say(); }; $('#back').onclick = () => { auto = 0; if (want) jump(want-1); }; $('#open').onclick = () => { jump(N-1); $('#back').focus({ preventScroll: true }); };
$('#drop').onclick = e => { auto = 0; const r = pin.getBoundingClientRect(), i = box && e.detail ? box.at(e.clientX-r.left, e.clientY-r.top) : -1; if (i >= 0 && i < cur) swap(i); else add(); }; $('#who').oninput = e => { whom = e.target.value.trim(); say(); clearTimeout(stamp.t); stamp.t = setTimeout(stamp, 140); }; $('#gr').oninput = guests; $$('.per button').forEach(b => b.onclick = () => { guests.p = +b.dataset.p; guests(); });
if (!still) addEventListener('pointermove', e => { if (box && e.pointerType === 'mouse') box.tilt(e.clientX/W-.5, e.clientY/H-.5); }, { passive: true });

// ---------- start
let last = 0, on = true, slow = 0; function loop(t) { const raw = t-last, dt = Math.min(.05, raw/1000 || 0); last = t;
  // a slow device gets fewer points, not fewer pictures a second
  if (on && box && raw < 500) { slow = raw > 27 ? slow+1 : Math.max(0, slow-2); if (slow > 40 && fine > .5) { fine *= .8; slow = 0; layout(); } }
  if (on) { roll(); step(dt); if (box) { box.tick(calm ? Math.min(dt, .05) : dt); box.draw(); } } if (Math.abs(pileN-pileT) > .001 || drawPile.go) { drawPile.go = Math.abs(pileN-pileT) > .001 ? 24 : Math.max(0, (drawPile.go || 0)-1); const d = pileT-pileN; pileN = Math.abs(d) < .04 ? pileT : pileN+Math.sign(d)*Math.min(Math.abs(d), Math.max(5, Math.abs(d)*4)*dt); drawPile(); } requestAnimationFrame(loop); }
let first = 'en'; try { first = localStorage.getItem('sniwa') || 'en'; } catch {} const hs = location.hash.slice(1); if (T[hs]) first = hs; pile.m = null;
const go = (async () => {
  setLang(first); fetch(new URL('box.json', import.meta.url)).then(r => r.json()).then(m => { pile.m = m; const i = new Image(); i.onload = () => { img = i; drawPile(); }; i.src = 'box.webp'; }).catch(() => {});
  try { await document.fonts.load('80px Rakkas', 'Bak'); await document.fonts.load('80px Rakkas', 'بقلاوة'); } catch {}
  try { const TH = await import('three'), G = await import('./box.js'); box = G.makeBox(TH, $('#gl'), S, { still }); await box.load('baklawa'); ready.baklawa = 1; } catch (e) { console.warn('no 3D here', e); box = null; }
  if (!box) { flat = true; $('#gl').hidden = true; $('#flat').hidden = false; pin.classList.add('no3d'); }
  layout(); booted = true; if (!still) roll(); const deep = want; if (deep > 1 && box) { await Promise.all(KS.map(k => box.load(k).then(() => ready[k] = 1))); while (cur < deep) put(nextKind(), true); if (cur === N) box.snap(2); } else if (deep && flat) while (cur < deep) put(nextKind(), true); cells(); hand(); say(); stamp(); paintWall(true); if (box) { box.tick(0); box.draw(); } pin.classList.add('ready');
  if (box && deep <= 1) { const rest = Promise.all(MIX.slice(1, 6).map(k => box.load(k).then(() => { ready[k] = 1; hand(); }))); if (still) await rest; }
  addEventListener('resize', () => { if (pin.clientWidth !== W || Math.abs(pin.clientHeight-H) > 90) { const w = want; layout(); jump(w); wall = ''; paintWall(true); } drawPile(); }); new IntersectionObserver(e => on = e[0].isIntersecting || still).observe(top); if (!still) requestAnimationFrame(loop);
})();
self.sniwa = { ready: go, get box() { return box; }, get cur() { return cur; }, get want() { return want; }, kinds, S, choose, add, set: n => { want = n; }, whom: s => { whom = s; $('#who').value = s; stamp(); say(); }, tick: dt => { step(dt); box?.tick(dt); }, paint: () => box?.draw(), pile: n => { pileN = pileT = n; drawPile(); }, auto: () => $('#auto').click() };
