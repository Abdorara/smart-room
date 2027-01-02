// What the visitor chose, the prices, the three languages and the WhatsApp order. glasses.js listens for the "frame" event.
import { FRAMES } from './frames.js';
const T = {
  en: { skip: 'Skip to the frames', h1: 'Chouf means look.', sub: 'Move the glasses over the town.', on: 'Put them on', off: 'Take them off', h2: 'Pick your frame', shape: 'Shape', colour: 'Colour', lenses: 'Lenses', round: 'Round', square: 'Square', cat: 'Cat-eye', tortoise: 'Tortoise', black: 'Black', cherry: 'Cherry', sea: 'Sea blue', ivory: 'Ivory', clear: 'Clear', sun: 'Sun', order: 'Order on WhatsApp', suits: 'Which one suits you?', try: 'Try this one',
    w1: 'Angular face', d1: 'Round frames soften strong lines.', w2: 'Round face', d2: 'A lifted corner makes it look longer.', w3: 'Oval face', d3: 'Almost everything works. Square keeps it simple.', w4: 'Fine features', d4: 'Choose a light colour and a thin rim.',
    chart: [['Frames from', 7500], ['Single vision', 4500], ['Progressive lenses', 19000], ['Sun lenses', 2500], ['New screws and nose pads are free']], rx: 'Bring your prescription, or send a photo of it. Your glasses are ready in three days.', rxb: 'Send your prescription', visit: 'Come and try them on', open: 'Saturday to Thursday', hours: '9:00 to 18:30, closed on Friday', where: '12 Rue des Mouettes, Mostaganem', park: 'Parking in front of the shop', foot: 'Concept project by Abdenour Ralmia. The shop, address and prices are invented. Photos: Adobe Stock.', hi: 'Hello, I would like these glasses:', total: 'Total', later: 'I will send a photo of my prescription.', rxm: 'Hello, here is my prescription. How much would the lenses cost?' },
  fr: { skip: 'Aller aux montures', h1: 'Chouf veut dire regarde.', sub: 'Passez les lunettes sur la ville.', on: 'Mettez-les', off: 'Enlevez-les', h2: 'Choisissez la monture', shape: 'Forme', colour: 'Couleur', lenses: 'Verres', round: 'Ronde', square: 'Carrée', cat: 'Papillon', tortoise: 'Écaille', black: 'Noir', cherry: 'Cerise', sea: 'Bleu mer', ivory: 'Ivoire', clear: 'Clairs', sun: 'Solaires', order: 'Commander sur WhatsApp', suits: 'Laquelle vous va ?', try: 'Essayer celle-ci',
    w1: 'Visage anguleux', d1: 'Une monture ronde adoucit les traits.', w2: 'Visage rond', d2: 'Un coin relevé allonge le visage.', w3: 'Visage ovale', d3: 'Presque tout va. La carrée reste simple.', w4: 'Traits fins', d4: 'Prenez une couleur claire et un bord mince.',
    chart: [['Montures dès', 7500], ['Verres simples', 4500], ['Verres progressifs', 19000], ['Verres solaires', 2500], ['Vis et plaquettes offertes']], rx: 'Apportez votre ordonnance, ou envoyez-la en photo. Vos lunettes sont prêtes en trois jours.', rxb: 'Envoyer l’ordonnance', visit: 'Venez les essayer', open: 'Du samedi au jeudi', hours: 'De 9h00 à 18h30, fermé le vendredi', where: '12 rue des Mouettes, Mostaganem', park: 'Parking devant le magasin', foot: 'Projet de démonstration par Abdenour Ralmia. Le magasin, l’adresse et les prix sont inventés. Photos : Adobe Stock.', hi: 'Bonjour, je voudrais ces lunettes :', total: 'Total', later: 'J’enverrai une photo de mon ordonnance.', rxm: 'Bonjour, voici mon ordonnance. Combien coûteraient les verres ?' },
  ar: { skip: 'إلى الإطارات', h1: 'شوف مليح.', sub: 'مرّر النظارة فوق المدينة.', on: 'البسها', off: 'انزعها', h2: 'اختر الإطار', shape: 'الشكل', colour: 'اللون', lenses: 'العدسات', round: 'دائري', square: 'مربّع', cat: 'عين القطة', tortoise: 'صدفي', black: 'أسود', cherry: 'كرزي', sea: 'أزرق بحري', ivory: 'عاجي', clear: 'شفافة', sun: 'شمسية', order: 'اطلب عبر واتساب', suits: 'أيّها يناسبك؟', try: 'جرّب هذه',
    w1: 'وجه حادّ الملامح', d1: 'الإطار الدائري يلطّف الخطوط.', w2: 'وجه دائري', d2: 'الطرف المرفوع يطيل الوجه.', w3: 'وجه بيضوي', d3: 'يناسبه كل شيء تقريبًا، والمربّع أبسطها.', w4: 'ملامح ناعمة', d4: 'اختر لونًا فاتحًا وإطارًا رفيعًا.',
    chart: [['إطارات ابتداءً من', 7500], ['عدسات عادية', 4500], ['عدسات متدرّجة', 19000], ['عدسات شمسية', 2500], ['البراغي ووسادات الأنف مجانًا']], rx: 'أحضر الوصفة الطبية أو أرسل صورتها. نظارتك جاهزة في ثلاثة أيام.', rxb: 'أرسل الوصفة', visit: 'تعال وجرّبها', open: 'من السبت إلى الخميس', hours: 'من 9:00 إلى 18:30، مغلق يوم الجمعة', where: '12 شارع النوارس، مستغانم', park: 'موقف سيارات أمام المحل', foot: 'مشروع تجريبي من إنجاز عبد النور رالمية. المحل والعنوان والأسعار من الخيال. الصور: Adobe Stock.', hi: 'السلام عليكم، أريد هذه النظارة:', total: 'المجموع', later: 'سأرسل صورة الوصفة الطبية.', rxm: 'السلام عليكم، هذه وصفتي الطبية. كم سعر العدسات؟' }
};
const PRICE = { round: 7500, square: 8200, cat: 8900 }, SUN = 2500;
const COLOURS = { tortoise: 'radial-gradient(circle at 30% 35%,#3a1a08 0 16%,#0000 28%),radial-gradient(circle at 72% 62%,#2b1206 0 20%,#0000 32%),#b8681d', black: '#17181b', cherry: '#a3122c', sea: '#1b4e8f', ivory: '#efe5d0' };
const S = { shape: 'round', colour: 'tortoise', lenses: 'clear', lang: 'en', worn: false };
const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)];
const money = v => S.lang === 'ar' ? v.toLocaleString('en') + ' دج' : S.lang === 'fr' ? v.toLocaleString('fr-FR').replace(/\u202f/g, ' ') + ' DA' : v.toLocaleString('en') + ' DZD';
const wa = lines => 'https://wa.me/?text=' + encodeURIComponent(lines.join('\n'));
const line = (pts, s = 1) => 'M' + pts.map(([x, y]) => (x * s).toFixed(2) + ' ' + (-y).toFixed(2)).join('L') + 'Z';
const icon = k => `<svg viewBox="-7.4 -3.1 14.8 6.1" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="${line(FRAMES[k].f)}${line(FRAMES[k].l)}${line(FRAMES[k].l, -1)}"/></svg>`;
const radio = (name, k, inner, style = '') => `<div><input type="radio" name="${name}" id="${name}-${k}" value="${k}"><label for="${name}-${k}" ${style}>${inner}</label></div>`;
$('#shape').innerHTML = Object.keys(PRICE).map(k => radio('shape', k, icon(k) + `<span data-t="${k}"></span>`)).join('');
$('#col').innerHTML = Object.entries(COLOURS).map(([k, c]) => radio('colour', k, '', `style="--c:${c}"`)).join('');
$('#glass').innerHTML = ['clear', 'sun'].map(k => radio('lenses', k, `<span data-t="${k}"></span>`)).join('');
const WHO = [['m-round.jpg', 1, 'round', 'tortoise'], ['w-cat.jpg', 2, 'cat', 'black'], ['m-square.jpg', 3, 'square', 'black'], ['w-round.jpg', 4, 'round', 'ivory']];
$('#cards').innerHTML = WHO.map(([src, n, sh, co]) => `<article><img src="${src}" alt="" loading="lazy" width="900" height="1125"><h3 data-t="w${n}"></h3><p data-t="d${n}"></p><button type="button" data-try="${sh},${co}" data-t="try"></button></article>`).join('');

function draw(what) {
  const t = T[S.lang], total = PRICE[S.shape] + (S.lenses === 'sun' ? SUN : 0);
  for (const n of ['shape', 'colour', 'lenses']) $$(`input[name=${n}]`).forEach(i => { i.checked = i.value === S[n]; if (n === 'colour') i.ariaLabel = i.nextElementSibling.title = t[i.value]; });
  $('#sum').textContent = money(total); $('#what').textContent = [t[S.shape], t[S.colour], t[S.lenses]].join(S.lang === 'ar' ? '، ' : ', ');
  $('#wear').textContent = S.worn ? t.off : t.on; $('#wear').ariaPressed = S.worn;
  const c = S.lang === 'fr' ? ' : ' : ': ';
  $('#order').href = wa([t.hi, t.shape + c + t[S.shape], t.colour + c + t[S.colour], t.lenses + c + t[S.lenses], t.total + c + money(total), t.later]); $('#send').href = wa([t.rxm]);
  dispatchEvent(new CustomEvent('frame', { detail: { ...S, what } }));
}
function speak(l) {
  S.lang = l; const t = T[l], h = document.documentElement; h.lang = l; h.dir = l === 'ar' ? 'rtl' : 'ltr';
  $$('[data-t]').forEach(e => e.textContent = t[e.dataset.t]); $$('[data-a]').forEach(e => e.ariaLabel = t[e.dataset.a]); $$('[data-l]').forEach(b => b.ariaPressed = b.dataset.l === l);
  $('#chart').innerHTML = t.chart.map(([n, p]) => `<li>${n}${p ? ` <b>${money(p)}</b>` : ''}</li>`).join('');
  try { localStorage.setItem('chouf-lang', l); } catch {} draw('lang');
}
document.addEventListener('change', e => { if (e.target.name in S) { S[e.target.name] = e.target.value; draw(e.target.name); } });
document.addEventListener('click', e => { const l = e.target.closest('[data-l]'), y = e.target.closest('[data-try]'); if (l) speak(l.dataset.l); if (y) { [S.shape, S.colour] = y.dataset.try.split(','); draw('try'); $('#frames').scrollIntoView(); } if (e.target.id === 'wear') { S.worn = !S.worn; draw('worn'); } });
addEventListener('takeoff', () => { if (S.worn) { S.worn = false; draw('worn'); } });
$('#cards').addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); e.currentTarget.scrollBy({ left: d * 300, behavior: 'smooth' }); } });
let first = 'en'; try { first = localStorage.getItem('chouf-lang') || (navigator.language || 'en').slice(0, 2); } catch {}
speak(Object.hasOwn(T, first) ? first : 'en');
addEventListener('ask', () => draw('ask'));
