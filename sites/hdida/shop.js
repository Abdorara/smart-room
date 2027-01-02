import { makeBar, KG } from './bar.js';
import { phone as touch, weak, pace, shadows, lean, plain, upload, finer } from './light.js';
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], root = document.documentElement, still = !!self.still, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x-a)/(b-a)); return x*x*(3-2*x); }, mix = (a, b, t) => a+(b-a)*t;
const IDS = ['p5', 'p10', 'p15', 'p20', 'p25'], BASE = 2500, PRICE = { p20: 1000, p25: 3000, p15: 1200, p10: 800, p5: 400 }, MONTHS = { 1: 1, 3: .9, 12: .8 };
const SKIN = { base: ['#151516', '#ffffff', '#ffcc00'], p20: ['#1d3fe0', '#ffffff', '#ffffff'], p25: ['#e3231b', '#ffffff', '#1c0202'], p15: ['#ffcc00', '#151516', '#151516'], p10: ['#0a9a50', '#ffffff', '#00210e'], p5: ['#eae7de', '#151516', '#151516'] };
const L = {
  en: { cur: 'DZD', per: 'a month', all: 'for', hint: 'Tap a plate', up: 'Swipe up and lift it', upd: 'Scroll and lift it', off: n => `Take off the ${n} kg plate`, add: n => `Put the ${n} kg plate on the bar`, base: 'Three visits a week', rack: 'Plates', time: 'How long', lang: 'Language', chalk: 'A man claps chalk into his hands before a lift',
    p20: ['Every day', 'Come every day, not only three times a week.'], p25: ['Coach', 'A coach for you alone, twice a week.'], p15: ['Classes', 'All the classes of the week.'], p10: ['Meals', 'A meal plan, written again every month.'], p5: ['Towel', 'A locker and a clean towel.'],
    say: { base: 'Three visits a week', p20: 'Every day', p25: 'a coach twice a week', p15: 'all the classes', p10: 'a meal plan', p5: 'locker and towel' }, baseLong: ['The bar', 'Three visits a week, all the equipment, a coach on the floor.'],
    lvl: ['The empty bar', 'Warm-up', 'Working set', 'Heavy set', 'The full bar'], good: 'Good lift.', m: { 1: '1 month', 3: '3 months', 12: '1 year' }, hi: 'Hello Hdida! I want to join.', kg: 'kg on the bar', wk: 'My classes:', free: 'Hello Hdida! Please keep me a place on Friday at 16:00. It is my first time.',
    rows: { a: ['Legs before work', 'Sunday, Tuesday'], b: ['Women on the bar', 'Saturday, Monday, Wednesday'], c: ['The three big lifts', 'Sunday, Tuesday, Thursday'], d: ['Heavy circle, 45 minutes', 'Monday, Wednesday'], e: ['Stretch and breathe', 'Thursday'] } },
  fr: { cur: 'DA', per: 'par mois', all: 'pour', hint: 'Touchez un disque', up: 'Glissez vers le haut pour soulever', upd: 'Faites défiler pour soulever', off: n => `Enlever le disque de ${n} kg`, add: n => `Mettre le disque de ${n} kg sur la barre`, base: 'Trois séances par semaine', rack: 'Disques', time: 'Durée', lang: 'Langue', chalk: 'Un homme frappe ses mains pleines de magnésie avant de soulever',
    p20: ['Illimité', 'Venez tous les jours, pas seulement trois fois par semaine.'], p25: ['Coach', 'Un coach pour vous seul, deux fois par semaine.'], p15: ['Cours', 'Tous les cours de la semaine.'], p10: ['Repas', 'Un plan de repas, réécrit chaque mois.'], p5: ['Serviette', 'Un casier et une serviette propre.'],
    say: { base: 'Trois séances par semaine', p20: 'Tous les jours', p25: 'coach deux fois par semaine', p15: 'tous les cours', p10: 'plan de repas', p5: 'casier et serviette' }, baseLong: ['La barre', 'Trois séances par semaine, tout le matériel, un coach dans la salle.'],
    lvl: ['La barre à vide', 'Échauffement', 'Série de travail', 'Série lourde', 'La barre pleine'], good: 'Essai réussi.', m: { 1: '1 mois', 3: '3 mois', 12: '1 an' }, hi: 'Bonjour Hdida ! Je veux m’inscrire.', kg: 'kg sur la barre', wk: 'Mes cours :', free: 'Bonjour Hdida ! Gardez-moi une place vendredi à 16:00. C’est ma première fois.',
    rows: { a: ['Les jambes avant le travail', 'Dimanche, mardi'], b: ['Les femmes à la barre', 'Samedi, lundi, mercredi'], c: ['Les trois grands mouvements', 'Dimanche, mardi, jeudi'], d: ['Circuit lourd, 45 minutes', 'Lundi, mercredi'], e: ['Étirer et respirer', 'Jeudi'] },
    t: { skip: 'Passer la barre', n1: 'Disques', n2: 'Cours', n3: 'Nous trouver', h1: 'Hdida, la salle où vous composez votre abonnement sur la barre', go: 'S’inscrire sur WhatsApp', p0: 'Chaque disque a son rôle.', p1: 'Retour à la barre', w0: 'Choisissez vos heures.', w1: 'Les cours viennent avec le disque jaune. Cochez-en un et le disque se met tout seul sur votre barre.', f0: 'Jamais touché une barre ?', f1: 'Le vendredi à 16:00, la salle est aux débutants. Une heure, une barre légère et un coach à côté de vous. La première fois est gratuite.', f2: 'Gardez-moi une place', v0: 'Cherchez la porte jaune.', v1: 'Tous les jours', v2: 'Femmes seulement, samedi à mercredi', v3: 'Où', v4: 'Ville haute, Mostaganem', v5: 'À apporter', v6: 'Des chaussures propres. La magnésie est chez nous.', z0: 'Site concept par Abdenour Ralmia. Hdida est une salle inventée.', z1: 'Photo : Adobe Stock.' } },
  ar: { cur: 'دج', per: 'في الشهر', all: 'تاع', hint: 'اضغط على ديسك', up: 'اطلع بصبعك وارفد الباره', upd: 'اهبط في الصفحة وارفد الباره', off: n => `نحي ديسك ${n} كيلو`, add: n => `حط ديسك ${n} كيلو في الباره`, base: 'ثلث مرات في السيمانة', rack: 'الديسكات', time: 'شحال تقعد', lang: 'اللغة', chalk: 'رجل يضرب يديه بالطباشير قبل ما يرفد',
    p20: ['كل يوم', 'تجي كل يوم، ماشي غير ثلث مرات في السيمانة.'], p25: ['مدرب', 'مدرب ليك وحدك، زوج مرات في السيمانة.'], p15: ['حصص', 'حصص السيمانة كامل.'], p10: ['ماكلة', 'برنامج ماكلة يتكتب من جديد كل شهر.'], p5: ['منشفة', 'خزانة بالمفتاح ومنشفة نقية.'],
    say: { base: 'ثلث مرات في السيمانة', p20: 'كل يوم', p25: 'مدرب زوج مرات في السيمانة', p15: 'الحصص كامل', p10: 'برنامج ماكلة', p5: 'خزانة ومنشفة' }, baseLong: ['الباره', 'ثلث مرات في السيمانة، الماتيريال كامل، ومدرب في القاعة.'],
    lvl: ['الباره فارغة', 'تسخين', 'سيري تاع خدمة', 'سيري ثقيلة', 'الباره معمرة'], good: 'رفدة مليحة.', m: { 1: 'شهر', 3: '3 شهور', 12: 'عام' }, hi: 'السلام حديدة! حاب نسجل.', kg: 'كيلو في الباره', wk: 'الحصص تاعي:', free: 'السلام حديدة! خليولي بلاصة نهار الجمعة على 16:00. أول مرة نجي.',
    rows: { a: ['الرجلين قبل الخدمة', 'الأحد، الثلاثاء'], b: ['النسا والباره', 'السبت، الاثنين، الأربعاء'], c: ['الثلث رفدات الكبار', 'الأحد، الثلاثاء، الخميس'], d: ['سيركوي ثقيل، 45 دقيقة', 'الاثنين، الأربعاء'], e: ['تمديد وتنفس', 'الخميس'] },
    t: { skip: 'فوت الباره', n1: 'الديسكات', n2: 'الحصص', n3: 'وين رانا', h1: 'حديدة، قاعة تركب فيها الاشتراك تاعك على الباره', go: 'سجل في واتساب', p0: 'كل ديسك وخدمتو.', p1: 'ارجع للباره', w0: 'خير الساعة تاعك.', w1: 'الحصص يجيو مع الديسك الأصفر. علّم على وحدة، والديسك يروح للباره وحدو.', f0: 'عمرك ما مسيت باره؟', f1: 'نهار الجمعة على 16:00 القاعة للي يبداو. ساعة وحدة، باره خفيفة، ومدرب معاك. أول مرة باطل.', f2: 'خليولي بلاصة', v0: 'حوس على الباب الأصفر.', v1: 'كل يوم', v2: 'للنسا برك، من السبت للأربعاء', v3: 'وين', v4: 'فوق المدينة، مستغانم', v5: 'واش تجيب معاك', v6: 'صباط نقي. الطباشير عندنا.', z0: 'موقع تجريبي من تصميم عبد النور رالمية. حديدة قاعة خيالية.', z1: 'الصورة: Adobe Stock.' } } };
L.en.t = {}; $$('[data-t]').forEach(e => L.en.t[e.dataset.t] = e.textContent);
const ROWS = [['a', '07:00'], ['b', '10:00'], ['c', '18:00'], ['d', '19:30'], ['e', '20:30']];

let lang = 'en', months = 1, picks = new Set(), B = null, S = null, W = 1, H = 1, small = false, Lpx = 1, geo = {}, stack = [], shown = 0, price0 = BASE, priceT = 1, done = false, goodAt = -1, touched = false, pd = 0, wasP = 0, lastV = 0;
const pin = $('#pin'), slabsEl = $('#slabs'), rack = $('#rack'), card = $('#card'), desk = $('#desk'), hint = $('#hint'), off = $('#off');
const T = () => L[lang], fmt = n => Math.round(n).toLocaleString('en-US'), kg = () => 20+stack.reduce((a, k) => a+2*KG[k], 0), monthly = () => BASE+stack.reduce((a, k) => a+PRICE[k], 0), level = k => k <= 20 ? 0 : k <= 60 ? 1 : k <= 110 ? 2 : k < 170 ? 3 : 4;
const rtl = () => lang === 'ar' ? -1 : 1, money = n => `<bdi dir="ltr">${fmt(n)}</bdi>`;

/* ---------- the page is loaded like the bar: one slab of colour for each plate ---------- */
const slabs = []; // { k, el, num, x, v, to }
const fits = {};
function fitNum(el, n) { // the type gains weight with the bar, and always fills the page
  const key = [n, W, H, lang === 'ar'].join(); const f = fits[key] || (fits[key] = (() => {
    const w = Math.round(120+780*cl((n-20)/150)), room = small ? W-46 : W*.92, fs0 = small ? Math.min(H*.33, W*.86) : H*.76; el.style.fontSize = fs0+'px'; el.style.fontWeight = w; const wide = s => { el.style.fontStretch = s+'%'; return el.getBoundingClientRect().width; };
    const was = el.style.transform; el.style.transform = 'none'; let a = 50, b = 150, fs = fs0; if (wide(150) < room) a = 150; else if (wide(50) > room) { a = 50; fs = fs0*room/wide(50); } else for (let i = 0; i < 9; i++) { const m = (a+b)/2; wide(m) < room ? a = m : b = m; } const ww = wide(a)*fs/fs0; el.style.transform = was; return { w, s: a, fs, ww }; })());
  el.style.fontSize = f.fs+'px'; el.style.fontWeight = f.w; el.style.fontStretch = f.s+'%'; el._f = f;
}
function dress(s, n) { s.n = n; s.num.textContent = n; fitNum(s.num, n); const f = s.num._f, cap = f.fs*.70, top = small ? geo.numTop : Math.max(64, (H-cap)*.19), x = small ? (rtl() > 0 ? 30 : 16) : (W-f.ww)/2; s.num.style.left = x+'px'; s.num.style.top = (top-f.fs*.095)+'px'; s.kg.style.cssText = small ? `font-size:20px;left:${x+f.ww-39}px;top:${top+cap+10}px` : `font-size:${H*.038}px;left:${x+f.ww-H*.082}px;top:${top+cap+H*.022}px`; }
function makeSlab(k) { const el = document.createElement('div'), [b, , n] = SKIN[k]; el.className = 'slab'; el.style.setProperty('--b', b); el.style.setProperty('--n', n); el.innerHTML = '<b class="num"></b><b class="kg">KG</b>'; slabsEl.append(el); const s = { k, el, num: el.children[0], kg: el.children[1], x: W*1.1, v: 0, q: 0, qv: 0 }; slabs.push(s); return s; }
const strip = k => small ? .8+.2*KG[k] : (1.5+.52*KG[k])*W/1440;
function layout() { let x = 0; slabs.forEach(s => { s.to = x; x += s.k === 'base' ? (small ? 5 : 11*W/1440) : strip(s.k); }); }
function paintSlabs() { const r = rtl(); slabs.forEach(s => { s.el.style.transform = `translate3d(${(r*s.x).toFixed(2)}px,0,0)`; const inner = -r*s.x, on = s.lead ?? 1; s.num.style.transform = `translate3d(${(inner*on).toFixed(2)}px,0,0) scale(${(1+s.q*.10).toFixed(4)},${(1-s.q*.16).toFixed(4)})`; s.kg.style.transform = `translate3d(${(inner*on).toFixed(2)}px,0,0)`; }); }
function ink() { const [b, i] = SKIN[slabs[slabs.length-1].k]; pin.style.setProperty('--ink', i); pin.style.setProperty('--bg', b); if (B) S.page.set(b); if (scrollY < Lpx+H*.5) $('meta[name=theme-color]').content = b; }

/* ---------- words and prices ---------- */
const has = () => [stack.includes('p20') ? 'p20' : 'base', ...stack.filter(k => k !== 'p20')]; // every day takes the place of three visits
function text() {
  const n = kg(), t = T(), list = has().map(k => t.say[k]), j = lang === 'ar' ? '، ' : ', '; $('#lvl').textContent = t.lvl[level(n)]; $('#what').textContent = list.join(j)+'.'; $('#good').textContent = t.good;
  $('#sum').innerHTML = `<b>${n} ${t.kg}</b>${lang === 'ar' ? '، ' : ', '}${t.lvl[level(n)]}. ${list.join(j)}.`; const tot = monthly()*months*MONTHS[months]; $('#price2').innerHTML = `${money(tot)}<small>${t.cur} ${months === 1 ? t.per : t.all+' '+t.m[months]}</small>`;
  $$('#time button').forEach(b => { const m = +b.dataset.m; b.setAttribute('aria-pressed', m === months); b.innerHTML = t.m[m]+(MONTHS[m] < 1 ? `<small>−${Math.round((1-MONTHS[m])*100)}%</small>` : ''); });
  const cls = [...picks].filter(() => stack.includes('p15')).map(r => { const q = ROWS.find(x => x[0] === r); return `  ${q[1]} ${t.rows[r][0]}`; });
  $('#go').href = 'https://wa.me/?text='+encodeURIComponent([t.hi, `${n} ${t.kg} (${t.lvl[level(n)]})`, ...has().map(k => `• ${t.say[k]}`), ...(cls.length ? [t.wk, ...cls] : []), `${t.m[months]}: ${fmt(tot)} ${t.cur}`].join('\n')); $('#free').href = 'https://wa.me/?text='+encodeURIComponent(t.free);
  $$('#rack button').forEach(b => { const on = stack.includes(b.dataset.k); b.setAttribute('aria-pressed', on); b.setAttribute('aria-label', `${on ? t.off(KG[b.dataset.k]) : t.add(KG[b.dataset.k])}: ${t[b.dataset.k][1]} ${fmt(PRICE[b.dataset.k])} ${t.cur}`); }); $$('#list .tick').forEach(b => b.setAttribute('aria-pressed', stack.includes(b.dataset.k))); $$('.row').forEach(b => b.setAttribute('aria-pressed', picks.has(b.dataset.r) && stack.includes('p15')));
  const last = stack[stack.length-1]; off.hidden = !last; if (last) off.firstChild.textContent = t.off(KG[last]); hint.textContent = touched || stack.length > 1 ? (matchMedia('(pointer:coarse)').matches || small ? t.up : t.upd) : t.hint; hint.className = hint.textContent === t.hint ? 'tap' : '';
  try { localStorage.setItem('hdida', JSON.stringify({ stack, months, picks: [...picks], lang })); } catch {}
}
function roll(dt) { if (priceT >= 1) return false; priceT = Math.min(1, priceT+dt/.34); shown = mix(price0, monthly(), 1-Math.pow(1-priceT, 3)); show(); return true; }
function show() { $('#price').innerHTML = `${money(Math.round(shown/10)*10)}<small>${T().cur} ${T().per}</small>`; }
function say() { $('#say').textContent = `${kg()} ${T().kg}. ${fmt(monthly())} ${T().cur} ${T().per}.`; }

/* ---------- plates come and go ---------- */
function change() { price0 = shown; priceT = 0; text(); say(); tall(); }
function toggle(k, from) {
  touched = true; const on = stack.includes(k); if (scrollY > 4 && scrollY < Lpx+H*.4 && !still) scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' });
  if (on) stack.splice(stack.indexOf(k), 1); else stack.push(k); if (on && k === 'p15') picks.clear();
  if (!B || calm || (from === 'list' && scrollY > Lpx)) { settle(); return; } on ? B.remove(k) : B.add(k); change();
}
function settle() { // everything in its place at once
  if (B) { S.stack.splice(0, 9, ...stack); for (const k of IDS) { B.pl[k].tr = null; B.pl[k].on = stack.includes(k); } S.page.set(SKIN[stack[stack.length-1] || 'base'][0]); }
  slabs.splice(0).forEach(s => s.el.remove()); let n = 20; for (const k of ['base', ...stack]) { const s = makeSlab(k); if (k !== 'base') n += 2*KG[k]; dress(s, n); } layout(); slabs.forEach(s => { s.x = s.to; s.v = 0; }); ink(); paintSlabs(); price0 = shown = monthly(); priceT = 1; show(); text(); say(); tall(); flat(); beat && (kick = 1);
}
const flyers = []; let kick = 0, beat = null;
function onLand(k, dir, now) {
  if (now) return; const c = B.clock;
  if (dir) { const s = slabs.find(q => q.k === k); if (s) { s.x = s.to; s.v = -(small ? 260 : 620); s.coming = 0; s.q = .0; s.qv = 13; } slabs.forEach(q => { if (q !== s) q.v -= small ? 90 : 220; }); renum(); ink(); }
  else { const i = slabs.findIndex(q => q.k === k); if (i < 0) return; const s = slabs[i], top = i === slabs.length-1; slabs.splice(i, 1); layout(); if (top) { s.gone = c; flyers.push(s); } else { s.shut = c; flyers.push(s); } renum(); ink(); }
}
function renum() { let n = 20; slabs.forEach(s => { if (s.k !== 'base') n += 2*KG[s.k]; if (s.n !== n) dress(s, n); }); const t = slabs[slabs.length-1]; t.qv += 7; }
const eIn = t => t*t*t;
function stepSlabs(dt) {
  let live = flyers.length > 0; const c = B ? B.clock : 0;
  for (const k of IDS) { const tr = B && B.pl[k].tr; if (tr && tr.kind === 'in') { live = true; let s = slabs.find(q => q.k === k); const t = c-tr.t0; if (!s) { s = makeSlab(k); let n = 20; slabs.forEach(q => { if (q.k !== 'base') n += 2*KG[q.k]; }); dress(s, n); layout(); s.coming = 1; } s.x = mix(W*1.06, s.to, eIn(cl((t-.29)/.20))); } }
  slabs.forEach(s => { if (s.coming) return; const a = (s.to-s.x)*620-s.v*31; s.v += a*dt; s.x += s.v*dt; const b = -s.q*520-s.qv*17; s.qv += b*dt; s.q += s.qv*dt; if (Math.abs(s.v)+Math.abs(s.qv)*40 > 2) live = true; });
  for (let i = flyers.length-1; i >= 0; i--) { const s = flyers[i]; if (s.gone !== undefined) { const u = cl((c-s.gone)/.34); s.x = mix(s.x0 ?? (s.x0 = s.x), W*1.1, u*u*(3-2*u)); if (u >= 1) { s.el.remove(); flyers.splice(i, 1); } } else { s.el.remove(); flyers.splice(i, 1); } if (s.el.isConnected) s.el.style.transform = `translate3d(${rtl()*s.x}px,0,0)`; }
  return live;
}

/* ---------- places on the screen ---------- */
function tall() { const n = kg(); Lpx = Math.round(calm ? H*.5 : H*(.55+.95*(n-20)/150)); $('#top').style.setProperty('--L', Lpx+'px'); }
function size() {
  W = pin.clientWidth; H = pin.clientHeight; small = W < 900; const short = H < 700; tall();
  if (small) { const w = Math.min(W, 620), d = Math.min(w*.150, H*.085), a0 = rtl() > 0 ? 32 : 14, gap = (W-46-d*5)/4, y = H-(short ? 60 : 78)-d/2-(short ? 28 : 34); geo = { numTop: 68, r: Math.min(W*.40, H*.205), cy: H*.455, d, y };
    IDS.forEach((k, i) => spot(k, a0+d/2+(rtl() > 0 ? i : 4-i)*(d+gap), y, d)); const pt = y-d/2-(short ? 104 : 120), cap = Math.min(H*.33, W*.86)*.70, bot = pt-6, r = Math.min(W*.40, (bot-geo.numTop-cap*.74)/2); geo.fit = { d: .225*1.10*H/(2*r*Math.tan(8.5*Math.PI/180)), sy: .5-(bot-r)/H }; $('#plan').style.top = pt+'px'; Object.assign(hint.style, { left: 0, right: 0, bottom: short ? '8px' : '16px', top: 'auto', width: '100%' }); }
  else { const d = Math.min(H*.115, W*.078), gap = d*.62, y = H-Math.max(136, H*.182), x1 = W-parseFloat(getComputedStyle(root).getPropertyValue('--pad') || 0); const pad = $('#plan').offsetLeft && rtl() > 0 ? $('#plan').offsetLeft : W-$('#plan').offsetLeft-$('#plan').offsetWidth, tot = d*5+gap*4; geo = { r: H*.24, cy: H*.5, d, y };
    IDS.forEach((k, i) => spot(k, rtl() > 0 ? W-pad-tot+d/2+i*(d+gap) : pad+tot-d/2-i*(d+gap), y, d)); const mid = rtl() > 0 ? W-pad-tot/2 : pad+tot/2; Object.assign(hint.style, { left: (mid-200)+'px', right: 'auto', width: '400px', bottom: Math.max(14, H*.026)+'px', top: 'auto' }); $('#plan').style.top = 'auto'; }
  slabs.forEach(s => dress(s, s.n)); layout(); slabs.forEach(s => { if (!s.coming) s.x = s.to; }); paintSlabs(); if (B) S.fit = small ? geo.fit : null; if (B) { B.size(W, H, still ? self.still : beat ? beat.dpr : Math.min(devicePixelRatio || 1, 2)); B.place(); circle(); } flat(); kick = 1;
}
const R = {}; function spot(k, x, y, d) { const b = rack.querySelector(`[data-k=${k}]`), h = small ? 40 : 46, w = small ? Math.max(Math.min((W-46)/5-2, d+40), 62) : d*1.6; b.style.cssText = `left:${x-w/2}px;top:${y-d/2-6}px;width:${w}px;height:${d+h+6}px`; const i = b.querySelector('i'); i.style.cssText = `width:${d*.9}px;height:${d*.9}px;left:${(w-d*.9)/2}px;top:${6+d*.05}px`; R[k] = Object.assign(R[k] || { z: 1, zv: 0, yaw: .5 }, { x, y, d0: d*(k === 'p5' ? .98 : 1.06) }); if (B) S.rack = R; R[k].d = R[k].d0*R[k].z; }
function circle() { const c = B.project(B.outer(), .225, 0), e = B.project(B.outer(), .45, 0), r = Math.abs(c[1]-e[1]); Object.assign(off.style, { left: c[0]-r+'px', top: c[1]-r+'px', width: 2*r+'px', height: 2*r+'px' }); }
function flat() { const f = $('#flat'); if (!B && root.classList.contains('flat')) $$('#rack button').forEach(b => { if (!b.querySelector('img')) b.insertAdjacentHTML('afterbegin', `<img src="plate-${b.dataset.k}.webp" alt="">`); }); if (B) { f.hidden = true; return; } f.hidden = false; const n = 'still-'+(stack[stack.length-1] || 'base')+'.webp'; if (!f.src.endsWith(n)) f.src = n; const w = small ? Math.min(W*2.1, H*1.05) : H*1.3; Object.assign(f.style, { width: w+'px', height: w+'px', left: (small ? W*.52-w*.70 : (W-w)/2)+'px', top: (small ? H*.47 : H*.46)-w/2+'px' }); }

/* ---------- every moment ---------- */
const mouse = { x: 0, on: 0 }, turn = { x: 0, v: 0, to: 0, drag: null }; let azSoft = 0, camp = 0;
function lift(dt, snap) { // the finger moves the page, the bar follows, and a heavy bar follows late
  const p = cl(scrollY/Math.max(1, Lpx)), n = kg(); const k = calm || snap ? 1 : 1-Math.exp(-dt*(15/(1+(n-20)/70))); const was = pd; pd += (p-pd)*k; if (Math.abs(p-pd) < .0004) pd = p; const v = (pd-was)/Math.max(dt, .001); 
  if (B) { S.lift = ss(0, 1, pd)*.25+pd*.75; S.lock = ss(0, .10, pd); S.tremble = pd > .08 && pd < .999 ? cl(Math.abs(p-pd)*9+Math.abs(v)*.5)*(n-20)/150 : S.tremble*Math.exp(-dt*9); if (S.tremble < .004) S.tremble = 0; if (was > .13 && pd <= .13 && v < -.35 && !calm) B.thud(cl(-v*.5, .3, 1.3)); }
  const a = ss(.05, .30, pd); desk.style.opacity = 1-a; desk.style.transform = `translateY(${a*H*.22}px)`; desk.style.visibility = a > .99 ? 'hidden' : ''; if (B) { S.rackShow = 1-a; for (const q of IDS) R[q].y1 = a*H*.22; }
  const c = ss(.34, .93, pd); card.style.visibility = c > .01 ? 'visible' : 'hidden'; card.style.transform = `translateY(${((1-c)*105).toFixed(2)}%)`; off.style.visibility = pd > .02 ? 'hidden' : '';
  if (pd > .975 && !done) { done = true; goodAt = now; } if (pd < .93 && done) { done = false; $$('.lights i').forEach(i => i.classList.remove('on')); } if (done) $$('.lights i').forEach((i, q) => i.classList.toggle('on', calm || now-goodAt > .10+q*.13)); lastV = v; return Math.abs(pd-was) > 1e-5 || S?.tremble > 0 || (done && now-goodAt < .7);
}
let now = 0;
function tick(dt, snap) { let live = 0; const n = Math.max(1, Math.ceil(dt*90-.01)); for (let i = 0; i < n; i++) live = Math.max(live, one(dt/n, snap)); return live; } // springs want small steps, also on a slow phone
function one(dt, snap) { // moves the clock, draws nothing
  now += dt; let live = lift(dt, snap) ? 2 : 0; const goal = turn.drag ? turn.to : 0; turn.v += ((goal-turn.x)*(turn.drag ? 260 : 70)-turn.v*(turn.drag ? 30 : 11))*dt; turn.x += turn.v*dt; if (Math.abs(turn.v) > .02 || turn.drag) live = 2; const g = mouse.x*5; const d = (g-azSoft)*(1-Math.exp(-dt*7)); azSoft += d; if (Math.abs(d) > .002) live = 2;
  if (B) { S.az = turn.x+azSoft+(self.hdida?.az || 0); for (const k of IDS) { const r = R[k], h = r.hot ? 1 : 0; r.zv += ((1+h*.12-r.z)*300-r.zv*20)*dt; r.z += r.zv*dt; r.yaw += ((h ? .12 : .5)-r.yaw)*(1-Math.exp(-dt*12)); if (Math.abs(r.zv) > .004) live = 2; const Y = r.y+(r.y1 || 0); r.d = r.d0*r.z; r.yy = Y; } S.rack = Object.fromEntries(IDS.map(k => [k, { x: R[k].x, y: R[k].yy, d: R[k].d, yaw: R[k].yaw }])); if (B.step(dt)) live = 2; }
  if (stepSlabs(dt)) live = 2; if (roll(dt)) live = 2; if (S && Math.abs(S.shake) > .01) live = 2; return live;
}
function paint(draw = true) { paintSlabs(); const j = S ? S.shake : 0; slabsEl.style.transform = j ? `translate3d(0,${(j*(small ? 5 : 9)).toFixed(2)}px,0)` : ''; if (B && draw && scrollY < Lpx+H) B.draw(); }

/* ---------- languages ---------- */
function speak(l) { lang = L[l] ? l : 'en'; root.lang = lang; root.dir = lang === 'ar' ? 'rtl' : 'ltr'; const t = T(), w = { ...L.en.t, ...t.t }; $$('[data-t]').forEach(e => e.textContent = w[e.dataset.t]); $$('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === lang)); rack.setAttribute('aria-label', t.rack); $('#time').setAttribute('aria-label', t.time); $('.lang').setAttribute('aria-label', t.lang); $('[data-alt]').alt = t.chalk;
  rack.querySelectorAll('button').forEach(b => b.querySelector('span').innerHTML = `<bdi dir="ltr">${2*KG[b.dataset.k]} kg</bdi><small>${t[b.dataset.k][0]}</small>`);
  $('#list').innerHTML = ['base', 'p20', 'p25', 'p15', 'p10', 'p5'].map(k => { const [a, b] = k === 'base' ? t.baseLong : t[k]; return `<li><img src="plate-${k}.webp" alt="" width="360" height="360" loading="lazy"><h3>${a}<small>${b}</small></h3><b>${k === 'base' ? '' : '+ '}${money(k === 'base' ? BASE : PRICE[k])} ${t.cur}</b>${k === 'base' ? '<i></i>' : `<button type="button" class="tick" data-k="${k}" aria-label="${t.add(KG[k])}: ${a}"></button>`}</li>`; }).join('');
  $('#rows').innerHTML = ROWS.map(([r, h]) => `<button type="button" class="row" data-r="${r}"><time>${h}</time><span>${t.rows[r][0]}<small>${t.rows[r][1]}</small></span><i class="tick" aria-hidden="true"></i></button>`).join(''); show(); text(); size(); }

card.addEventListener('submit', e => e.preventDefault());
/* ---------- start ---------- */
rack.innerHTML = IDS.map(k => `<button type="button" data-k="${k}"><i></i><span></span></button>`).join(''); $('#time').innerHTML = [1, 3, 12].map(m => `<button type="button" data-m="${m}"></button>`).join('');
let saved = {}; if (!still) try { saved = JSON.parse(localStorage.getItem('hdida')) || {}; } catch {}
if (Array.isArray(saved.stack)) stack = saved.stack.filter((k, i, a) => Object.hasOwn(KG, k) && a.indexOf(k) === i); if (Object.hasOwn(MONTHS, saved.months)) months = saved.months; picks = new Set((Array.isArray(saved.picks) ? saved.picks : []).filter(r => ROWS.some(q => q[0] === r)));
W = pin.clientWidth; H = pin.clientHeight; small = W < 900; geo = { numTop: 68 };
const hash = () => location.hash.slice(1), first = Object.hasOwn(L, hash()) ? hash() : Object.hasOwn(L, saved.lang) ? saved.lang : 'en';
async function boot() {
  await Promise.all(['900 40px Anybody', '700 20px Changa'].map(f => document.fonts.load(f, 'Hdida حديدة').catch(() => {}))); shown = price0 = monthly(); const fresh = !stack.length && !still && !calm; settle(); speak(first);
  try { B = await makeBar($('#gl'), { size: touch ? '-p' : '', seg: weak ? 60 : still ? 160 : touch ? 96 : 112, aa: true, shadow: weak ? 1024 : 2048, aniso: !weak, onLand }); } catch (e) { B = null; console.warn('no 3D', e.message); root.classList.add('flat'); }
  if (B) { S = B.S; S.stack.push(...stack); stack.forEach(k => B.pl[k].on = true); S.rack = R; S.page.set(SKIN[stack[stack.length-1] || 'base'][0]);
    if (!still) { beat = pace(d => { B.size(W, H, d); }); if (!touch) beat = null; if (touch) { const lamp = B.key; B.shade = shadows(B.T, B.R, lamp, 1024); plain(B.scene); } } }
  size(); tick(0, true); paint(); $('#gl').addEventListener('webglcontextlost', () => { B = null; flat(); });
  if (!still) { let prev = performance.now(); const loop = t => { const dt = Math.max(0, Math.min(.05, (t-prev)/1000)); prev = t; let live = 0; if (scrollY < Lpx+H*1.02 || flyers.length || (B && B.busy())) { live = tick(dt); if (kick) { live = 2; kick = 0; } if (beat ? beat.draw(t, live) : live) { if (B && B.shade) { B.place(); B.shade.look(B.scene, 1); } paint(); } } requestAnimationFrame(loop); }; requestAnimationFrame(loop); if (B && touch) { const l = []; B.scene.traverse(o => o.material && [o.material.map, o.material.normalMap, o.material.roughnessMap].forEach(m => m && !l.includes(m) && l.push(m))); upload(B.R, l); finer(B.R, l.filter(m => /-p\.webp$/.test(m.name)).map(m => [m, m.name.replace('-p.webp', '.webp')]), () => { kick = 1; }); }
    if (fresh) setTimeout(() => { if (!touched && scrollY < 40) { if (B) { stack.push('p15'); B.add('p15'); change(); } else { stack.push('p15'); settle(); } } }, 700); }
}
/* ---------- fingers ---------- */
rack.addEventListener('click', e => { const b = e.target.closest('button'); if (b) toggle(b.dataset.k); });
for (const [ev, on] of [['pointerover', 1], ['pointerout', 0], ['focusin', 1], ['focusout', 0]]) rack.addEventListener(ev, e => { const b = e.target.closest('button'); if (b && R[b.dataset.k] && (e.pointerType === 'mouse' || !e.pointerType)) { R[b.dataset.k].hot = on; kick = 1; } });
let moved = 0; pin.addEventListener('pointerdown', e => { if (e.target.closest('#rack,#card,header')) return; turn.drag = e.clientX; turn.to = turn.x; moved = 0; });
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { mouse.x = cl(e.clientX/W*2-1, -1, 1); } if (turn.drag === null) return; const d = e.clientX-turn.drag; turn.drag = e.clientX; moved += Math.abs(d); turn.to = cl(turn.to-d*(small ? .22 : .10), -26, 26); }); for (const ev of ['pointerup', 'pointercancel']) addEventListener(ev, () => { turn.drag = null; });
off.addEventListener('click', () => { if (moved > 8) return; const k = stack[stack.length-1]; if (k) toggle(k); });
$('#time').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { months = +b.dataset.m; text(); } });
$('#list').addEventListener('click', e => { const b = e.target.closest('.tick'); if (b) toggle(b.dataset.k, 'list'); });
$('#rows').addEventListener('click', e => { const b = e.target.closest('.row'); if (!b) return; const r = b.dataset.r; if (picks.has(r) && stack.includes('p15')) picks.delete(r); else { picks.add(r); if (!stack.includes('p15')) { toggle('p15', 'list'); picks.add(r); } } text(); });
$$('.lang button').forEach(b => b.addEventListener('click', () => speak(b.dataset.l))); $('#lift').addEventListener('click', e => { e.preventDefault(); scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' }); });
let rs; addEventListener('resize', () => { clearTimeout(rs); rs = setTimeout(size, 80); }); addEventListener('scroll', () => { const m = $('meta[name=theme-color]'), c = scrollY < Lpx+H*.6 ? SKIN[stack[stack.length-1] || 'base'][0] : '#151516'; if (m.content !== c) m.content = c; }, { passive: true });
const ready = boot();
self.hdida = { ready, tick, paint, toggle, speak, get B() { return B; }, get S() { return S; }, R, state: () => ({ stack: [...stack], months, kg: kg(), price: monthly(), L: Lpx, pd, W, H }), set: (list) => { stack = [...list]; settle(); }, months: m => { months = m; text(); }, touch: v => { touched = v; text(); }, geo: () => geo, slabs, settle, size, hot: (k, v) => R[k].hot = v };
