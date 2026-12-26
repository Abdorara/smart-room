const $ = i => document.getElementById(i), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), root = document.documentElement;
const calm = matchMedia('(prefers-reduced-motion:reduce)');
let en = false;

// Coffees and basket
const COFFEE = [
  { id: 'guji', img: 'bag-guji.webp', price: 1900, ar: ['غوجي، إثيوبيا', 'توت أزرق وياسمين وعسل. تحميص فاتح يليق بالقهوة المقطّرة.'], en: ['Guji, Ethiopia', 'Blueberry, jasmine and honey. A light roast made for filter coffee.'], ry: 10 },
  { id: 'huila', img: 'bag-huila.webp', price: 1600, ar: ['هويلا، كولومبيا', 'كراميل وتفاح أحمر وكاكاو. تحميص متوسط لكل الطرق.'], en: ['Huila, Colombia', 'Caramel, red apple and cocoa. A medium roast that suits every method.'], ry: 0 },
  { id: 'haraz', img: 'bag-haraz.webp', price: 2200, ar: ['حراز، اليمن', 'تمر وقرفة وزبيب. تحميص داكن للإسبريسو.'], en: ['Haraz, Yemen', 'Date, cinnamon and raisin. A dark roast for espresso.'], ry: -10 },
];
let cart = { guji: 1 };
try { const c = JSON.parse(localStorage.getItem('nawat-cart')); if (c && typeof c === 'object') cart = Object.fromEntries(COFFEE.map(c2 => [c2.id, clamp(+c[c2.id] || 0, 0, 20)])); } catch {}
const money = n => en ? n.toLocaleString('en') + ' DZD' : n.toLocaleString('en') + ' د.ج';
function goods() {
  $('goods').innerHTML = COFFEE.map(c => { const [n, d] = en ? c.en : c.ar; return `<article style="--ry:${c.ry}deg"><div class="stage"><img src="${c.img}" width="700" height="970" loading="lazy" alt="${en ? 'Bag of ' + n : 'كيس قهوة ' + n}"></div><h3>${n}</h3><p>${d}</p><div class="row"><b>${money(c.price)}</b><button class="btn" data-add="${c.id}">${en ? 'Add to basket' : 'أضف إلى السلة'}</button></div></article>`; }).join('');
}
function basket() {
  const rows = COFFEE.filter(c => cart[c.id] > 0), n = rows.reduce((s, c) => s + cart[c.id], 0);
  $('lines').innerHTML = rows.map(c => { const t = (en ? c.en : c.ar)[0]; return `<li><span>${t}</span><button data-less="${c.id}" aria-label="${en ? 'One less' : 'أنقص واحدًا'}: ${t}">−</button><i>${cart[c.id]}</i><button data-add="${c.id}" aria-label="${en ? 'One more' : 'زد واحدًا'}: ${t}">+</button></li>`; }).join('') || `<li><span>${en ? 'Nothing here yet. Pick a coffee above.' : 'لا شيء بعد. اختر قهوة من الأعلى.'}</span></li>`;
  $('total').textContent = money(rows.reduce((s, c) => s + cart[c.id] * c.price, 0));
  $('bag').textContent = (en ? 'Basket' : 'السلة') + (n ? ` (${n})` : ''); $('order').disabled = !n; $('order').style.opacity = n ? 1 : .45;
  try { localStorage.setItem('nawat-cart', JSON.stringify(cart)); } catch {}
}
$('shop').addEventListener('click', e => { const b = e.target.closest('[data-add],[data-less]'); if (!b) return; const id = b.dataset.add || b.dataset.less, act = b.dataset.add ? 'add' : 'less', list = b.closest('#lines'); cart[id] = clamp((cart[id] || 0) + (b.dataset.add ? 1 : -1), 0, 20); basket(); if (list) (list.querySelector(`[data-${act}="${id}"]`) || $('order')).focus({ preventScroll: true }); });
$('bag').addEventListener('click', () => $('basket').scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth', block: 'center' }));
$('order').addEventListener('click', () => { $('done').textContent = en ? 'Order noted. On the live shop we would call you to confirm it.' : 'سجّلنا الطلب. في المتجر الحقيقي نتصل بك لتأكيده.'; });

// Roast levels, shared with the 3D bean
const LEVEL = [
  [0, 'خضراء', 'لم تدخل النار بعد. رائحتها عشب جاف ولا تُشرب هكذا.', 'Raw', 'It has not met the fire yet. It smells of dry grass and is not for drinking.'],
  [22, 'فاتحة', 'حموضة الفاكهة في المقدّمة. اخترها للقهوة المقطّرة.', 'Light', 'Bright and fruity. Choose it for filter coffee.'],
  [50, 'متوسطة', 'توازن بين الحلاوة والقوام. تناسب كل الطرق.', 'Medium', 'Sweetness and body in balance. It suits every method.'],
  [80, 'داكنة', 'كاكاو ودخان خفيف وزيت على السطح. اخترها للإسبريسو.', 'Dark', 'Cocoa, light smoke and oil on the surface. Choose it for espresso.'],
];
const roast = self.roast = { deg: 0, touched: false, show() { let r = LEVEL[0]; for (const l of LEVEL) if (this.deg >= l[0]) r = l; const [t, d] = en ? [r[3], r[4]] : [r[1], r[2]]; if ($('rn').textContent !== t) { $('rn').textContent = t; $('rt').textContent = d; } } };
$('deg').addEventListener('input', e => { roast.deg = +e.target.value; roast.touched = true; roast.show(); self.wakeBeans?.(); });

// Language
const nodes = [...document.querySelectorAll('[data-en]')].map(e => [e, e.innerHTML, e.dataset.en]), alts = [...document.querySelectorAll('[data-en-alt]')].map(e => [e, e.alt, e.dataset.enAlt]);
$('lang').addEventListener('click', () => {
  en = !en; root.lang = en ? 'en' : 'ar'; root.dir = en ? 'ltr' : 'rtl'; for (const [e, a, b] of nodes) e.innerHTML = en ? b : a; for (const [e, a, b] of alts) e.alt = en ? b : a;
  $('lang').textContent = en ? 'العربية' : 'English'; $('lang').lang = en ? 'ar' : 'en'; document.querySelector('header b').textContent = en ? 'Nawat' : 'نواة'; $('goods').ariaLabel = en ? 'Coffees on sale' : 'القهوة المتاحة';
  goods(); basket(); roast.show(); self.placeBeans?.(); step();
});
goods(); basket(); roast.show();

// Scroll scenes. Every value follows the scroll with a little weight.
const top_ = $('top'), ph = top_.querySelector('.ph'), say = top_.querySelector('.say'), near = [...top_.querySelectorAll('.near')], figs = [...document.querySelectorAll('#story figure')], vis = $('visit'), vimg = vis.querySelector('img');
let y = scrollY, on = false;
function draw() {
  const h = innerHeight, t = clamp(y / (h * .9), 0, 1.4);
  ph.style.transform = `scale(${1 + t * .16})`; say.style.transform = `translateY(${-t * h * .28}px)`; say.style.opacity = clamp(1.15 - t * 1.5); say.style.visibility = t > .8 ? 'hidden' : '';
  for (const n of near) n.style.transform = `translateY(${-t * h * .5 * n.dataset.s}px) rotate(${t * 34 * (n.dataset.s - 1.8)}deg)`;
  const s = $('story'), p = clamp((y - s.offsetTop) / (s.offsetHeight - h)) * 3.35;
  figs.forEach((f, i) => {
    const k = i ? clamp((p - (i - 1) - .22) / .62) : 1, e = k * k * (3 - 2 * k), out = i < 3 ? clamp((p - i - .1) / .9) : clamp(p - 3);
    f.style.visibility = k ? '' : 'hidden'; f.style.setProperty('--clip', k >= 1 ? 'none' : `ellipse(${e * 112}% ${e * 122}% at ${f.dataset.at})`);
    f.lastElementChild.style.opacity = i < 3 ? 1 - clamp((p - i - .2) / .3) : 1;
    f.firstElementChild.style.transform = `scale(${(i ? 1.3 - .3 * e : 1) + out * .1})`;
  });
  if (!roast.touched) { const r = $('roast'), q = clamp((y - r.offsetTop + h * .1) / (r.offsetHeight - h) * 1.05); roast.deg = q * 100; $('deg').value = roast.deg; roast.show(); }
  const inside = i => { const e = $(i); return y + 40 > e.offsetTop && y + 40 < e.offsetTop + e.offsetHeight; }; const hd = document.querySelector('header'), inR = inside('roast'); hd.classList.toggle('ink', inside('shop') || (inR && !self.roastDark)); hd.style.setProperty('--hb', inR ? 'var(--rb)' : 'var(--milk)');
  const v = vis.offsetTop - y; if (Math.abs(v) < h * 1.6) vimg.style.transform = `translateY(${v / h * -7}%)`;
}
function step() { const d = scrollY - y; y = calm.matches || Math.abs(d) < .4 ? scrollY : y + d * .16; self.softY = y; draw(); self.wakeBeans?.(); if (y !== scrollY) requestAnimationFrame(step); else on = false; }
const kick = () => { if (!on) { on = true; requestAnimationFrame(step); } };
addEventListener('scroll', kick, { passive: true }); addEventListener('resize', kick); addEventListener('load', kick); self.softY = y; draw();
if (location.hash === '#en') $('lang').click();
