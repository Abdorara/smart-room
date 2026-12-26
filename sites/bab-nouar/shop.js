'use strict';
// Bouquet state, prices, language and the WhatsApp order. bouquet.js listens for the "bouquet" event and draws it.
const T = {
  en: { skip:'Skip the bouquet builder', logo:'Bab Nouar', h1:'Build your bouquet', sub:'Tap a flower to add it. Drag the bouquet to turn it around.', card:'Write the card', paper:'Paper colour', canvas:'Your bouquet in 3D. Drag to turn it.', order:'Order on WhatsApp', ready:'Ready this morning', r1:'Market armful', r1d:'Whatever was best at the market today, wrapped in kraft paper.', r2:'Daisy and rose', r2d:'Pink roses, daisies and white berries.', r3:'Peony box', r3d:'White peonies in a striped box. No vase needed.', get:'Order this one', far:'Living abroad? Send flowers home', f1:'Build the bouquet here and write the card.', f2:'Send it on WhatsApp with the address and the day.', f3:'We send you a photo of your bouquet before it leaves the shop.', come:'Come and smell them', c1:'Shop', c1d:'12, rue des Jasmins, Mostaganem', c2:'Hours', c2d:'Every day, 8:00 to 20:00. Friday until noon.', c3:'Delivery', c3d:'Same day in town if you order before 16:00.', back:'Build a bouquet', foot:'Concept project by Abdenour Ralmia. The shop, address and prices are invented. Photos: Adobe Stock.',
    pink:'Peony rose', garden:'Garden rose', orange:'Orange rose', red:'Red peony', white:'White rose', kraft:'Kraft', blush:'Pink', snow:'White', green:'Green', n:n => n === 1 ? '1 flower' : n + ' flowers', less:'Remove one', add:'Add one', hi:'Hello, I would like this bouquet:', p:'Paper', c:'Card', t:'Total', max:'The bouquet is full' },
  fr: { skip:'Passer la composition du bouquet', logo:'Bab Nouar', h1:'Composez votre bouquet', sub:'Touchez une fleur pour l’ajouter. Faites tourner le bouquet avec le doigt.', card:'Écrivez la carte', paper:'Couleur du papier', canvas:'Votre bouquet en 3D. Faites-le tourner.', order:'Commander sur WhatsApp', ready:'Prêts ce matin', r1:'Brassée du marché', r1d:'Les plus belles fleurs du marché aujourd’hui, dans du papier kraft.', r2:'Marguerites et roses', r2d:'Roses, marguerites et baies blanches.', r3:'Boîte de pivoines', r3d:'Pivoines blanches dans une boîte rayée. Pas besoin de vase.', get:'Commander', far:'Vous vivez à l’étranger\u00a0? Offrez des fleurs au pays', f1:'Composez le bouquet ici et écrivez la carte.', f2:'Envoyez-le sur WhatsApp avec l’adresse et le jour.', f3:'Vous recevez une photo du bouquet avant son départ.', come:'Venez les sentir', c1:'Boutique', c1d:'12, rue des Jasmins, Mostaganem', c2:'Horaires', c2d:'Tous les jours de 8 h à 20 h. Vendredi jusqu’à midi.', c3:'Livraison', c3d:'Le jour même en ville pour une commande avant 16 h.', back:'Composer un bouquet', foot:'Projet concept d’Abdenour Ralmia. Boutique, adresse et prix inventés. Photos : Adobe Stock.',
    pink:'Rose pivoine', garden:'Rose de jardin', orange:'Rose orange', red:'Pivoine rouge', white:'Rose blanche', kraft:'Kraft', blush:'Rose', snow:'Blanc', green:'Vert', n:n => n === 1 ? '1 fleur' : n + ' fleurs', less:'En retirer une', add:'En ajouter une', hi:'Bonjour, je voudrais ce bouquet :', p:'Papier', c:'Carte', t:'Total', max:'Le bouquet est complet' },
  ar: { skip:'تجاوز تركيب الباقة', logo:'باب نوّار', h1:'ركّب باقتك', sub:'اضغط على زهرة لتضيفها. حرّك الباقة لتدور.', card:'اكتب البطاقة', paper:'لون الورق', canvas:'باقتك بالأبعاد الثلاثة. اسحب لتدور.', order:'اطلب عبر واتساب', ready:'جاهزة هذا الصباح', r1:'باقة السوق', r1d:'أجمل ما وجدناه في السوق اليوم، ملفوفة بورق الكرافت.', r2:'أقحوان وورد', r2d:'ورد زهري وأقحوان وحبّات بيضاء.', r3:'علبة الفاوانيا', r3d:'فاوانيا بيضاء في علبة مخطّطة. لا تحتاج إلى مزهرية.', get:'اطلب هذه', far:'تعيش في الخارج؟ أرسل الورد إلى أهلك', f1:'ركّب الباقة هنا واكتب البطاقة.', f2:'أرسلها عبر واتساب مع العنوان واليوم.', f3:'نرسل لك صورة باقتك قبل أن تخرج من المحل.', come:'تعال وشمّها بنفسك', c1:'المحل', c1d:'12، شارع الياسمين، مستغانم', c2:'التوقيت', c2d:'كل يوم من 8:00 إلى 20:00. الجمعة حتى منتصف النهار.', c3:'التوصيل', c3d:'في اليوم نفسه داخل المدينة إذا طلبت قبل 16:00.', back:'ركّب باقة', foot:'مشروع تجريبي من إنجاز عبد النور رالمية. المحل والعنوان والأسعار من الخيال. الصور: Adobe Stock.',
    pink:'ورد الفاوانيا', garden:'ورد الحدائق', orange:'ورد برتقالي', red:'فاوانيا حمراء', white:'ورد أبيض', kraft:'كرافت', blush:'زهري', snow:'أبيض', green:'أخضر', n:n => n === 1 ? 'زهرة واحدة' : n === 2 ? 'زهرتان' : n <= 10 ? n + ' زهرات' : n + ' زهرة', less:'أزل واحدة', add:'أضف واحدة', hi:'السلام عليكم، أريد هذه الباقة:', p:'الورق', c:'البطاقة', t:'المجموع', max:'الباقة ممتلئة' }
};
const PRICE = { pink:400, garden:350, orange:300, red:450, white:300 }, WRAP = 400, MAX = 24;
const PAPER = { kraft:'#c08d55', blush:'#f39ab0', snow:'#f7f4ef', green:'#7fa98a' };
const S = { stems:['garden','red','pink','white','orange','garden','pink','red','white','garden','orange','pink','garden','white','pink'], paper:'kraft', msg:'', lang:'en' };
const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)];
const money = v => S.lang === 'ar' ? v.toLocaleString('en') + ' دج' : S.lang === 'fr' ? v.toLocaleString('fr-FR').replace(/\u202f/g, ' ') + ' DA' : v.toLocaleString('en') + ' DZD';
const sep = () => S.lang === 'fr' ? ' : ' : ': ';
const count = k => S.stems.filter(s => s === k).length;
const wa = lines => 'https://wa.me/?text=' + encodeURIComponent(lines.join('\n'));

for (const k in PRICE) $('#fl').insertAdjacentHTML('beforeend', `<div data-k="${k}"><button type="button" class="add"><img src="f-${k}.webp" alt="" width="74" height="74"><b></b></button><span class="n"></span><button type="button" class="less">−</button></div>`);
for (const k in PAPER) $('#pap').insertAdjacentHTML('beforeend', `<input type="radio" name="paper" id="p-${k}" value="${k}"${k === S.paper ? ' checked' : ''}><label for="p-${k}" style="--c:${PAPER[k]}"></label>`);

function draw(what) {
  const t = T[S.lang], total = S.stems.reduce((a, k) => a + PRICE[k], 0) + (S.stems.length ? WRAP : 0);
  $$('#fl>div').forEach(d => { const k = d.dataset.k, n = count(k); d.querySelector('b').textContent = t[k]; const q = d.querySelector('.n'); q.textContent = n; q.hidden = !n; const l = d.querySelector('.less'); l.disabled = !n || S.stems.length <= 3; l.ariaLabel = `${t.less}: ${t[k]}`; d.querySelector('.add').ariaLabel = `${t.add}: ${t[k]}, ${money(PRICE[k])}`; });
  $('#sum').textContent = money(total); $('#cnt').textContent = S.stems.length >= MAX ? t.max : t.n(S.stems.length);
  $$('#pap input').forEach(i => i.nextElementSibling.title = i.ariaLabel = t[i.value]);
  $('#order').href = wa([t.hi, ...Object.keys(PRICE).filter(count).map(k => `${count(k)} × ${t[k]}`), `${t.p}${sep()}${t[S.paper]}`, ...(S.msg ? [`${t.c}${sep()}${S.msg}`] : []), `${t.t}${sep()}${money(total)}`]);
  dispatchEvent(new CustomEvent('bouquet', { detail: { ...S, what, colour: PAPER[S.paper] } }));
}
function lang(l) {
  S.lang = l; const t = T[l], h = document.documentElement; h.lang = l; h.dir = l === 'ar' ? 'rtl' : 'ltr';
  $$('[data-t]').forEach(e => e.textContent = t[e.dataset.t]); $$('[data-a]').forEach(e => e.ariaLabel = t[e.dataset.a]); $$('[data-p]').forEach(e => e.placeholder = t[e.dataset.p]);
  $$('.lang button').forEach(b => b.ariaPressed = b.dataset.l === l); $$('[data-v]').forEach(b => b.textContent = money(+b.dataset.v));
  $$('[data-o]').forEach(a => a.href = wa([t.hi, t[a.dataset.o], `${t.t}${sep()}${money(+a.closest('.ln').querySelector('b').dataset.v)}`]));
  document.title = `${t.logo} | ${t.h1}`; draw('lang');
}
$('#fl').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const k = b.closest('div').dataset.k;
  if (b.className === 'add') { if (S.stems.length < MAX) S.stems.push(k); } else { const i = S.stems.lastIndexOf(k); if (i > -1 && S.stems.length > 3) S.stems.splice(i, 1); } draw(b.className === 'add' ? 'add' : 'less'); });
$('#pap').addEventListener('change', e => { S.paper = e.target.value; draw('paper'); });
$('#msg').addEventListener('input', e => { S.msg = e.target.value.trim(); draw('msg'); });
$('#pick').addEventListener('submit', e => e.preventDefault());
$$('.lang button').forEach(b => b.onclick = () => lang(b.dataset.l));
self.shopState = () => draw('ready');
const nav = (navigator.language || 'en').slice(0, 2); lang(T[nav] ? nav : 'en');
const far = $('.far>img'), calm = matchMedia('(prefers-reduced-motion:reduce)');
addEventListener('scroll', () => { if (calm.matches) return; const r = far.parentNode.getBoundingClientRect(); if (r.top < innerHeight && r.bottom > 0) far.style.transform = `translateY(${(r.top / innerHeight * 6).toFixed(2)}%)`; }, { passive: true });
