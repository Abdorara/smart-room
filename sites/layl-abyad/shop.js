// Five perfumes, five hours of one night. b0, b1: the night. fog: the mist. liq: the perfume. key: the lamp. p: price of 30, 50 and 100 ml
const P = {
  ghroub:{ h:'19:00', b0:'#2c0522', b1:'#a3283f', fog:'#ffc27a', liq:'#ff6a3c', key:'#fff0e0', lk:'#ff8a5a', card:'#ffd0b0', cp:1.3, ink:'#ffeedd', deep:'#2c0522', btn:'#ffc27a', on:'#3a0620', pr:[.10,.0,.02], p:[2900,4200,6800], pos:'56% 40%',
    en:['Ghroub','Orange blossom, saffron, warm skin','The street cools down and somebody waters the orange tree.',['Orange blossom, bergamot','Saffron, apricot','Amber, cedar']],
    fr:['Ghroub','Fleur d’oranger, safran, peau chaude','La rue refroidit et quelqu’un arrose l’oranger.',['Fleur d’oranger, bergamote','Safran, abricot','Ambre, cèdre']],
    ar:['غروب','زهر، زعفران وجلدة دافية','الزنقة تبرد، وكاش واحد يسقي في الشينة.',['زهر، برغموت','زعفران، مشماش','عنبر، خشب الأرز']] },
  samar:{ h:'22:00', b0:'#0f0429', b1:'#4d1c98', fog:'#ffb067', liq:'#ff9a1f', key:'#fff1df', lk:'#ff9a4a', card:'#ffd9a0', cp:1.3, ink:'#fff0dc', deep:'#0f0429', btn:'#ffb067', on:'#22083f', pr:[.02,.0,.05], p:[2900,4200,6800], pos:'38% 50%',
    en:['Samar','Honey, cardamom, amber','The teapot goes round a third time and nobody wants to go home.',['Cardamom, black tea','Honey, beeswax','Amber, benzoin']],
    fr:['Samar','Miel, cardamome, ambre','La théière fait un troisième tour et personne ne veut rentrer.',['Cardamome, thé noir','Miel, cire d’abeille','Ambre, benjoin']],
    ar:['سمر','عسل، هيل وعنبر','البراد دار للمرة الثالثة، وحتى واحد ما حاب يروح.',['هيل، أتاي أسود','عسل، شمع النحل','عنبر، جاوي']] },
  qamra:{ h:'00:00', b0:'#050720', b1:'#22308e', fog:'#dbe2ff', liq:'#960c38', key:'#eef0ff', lk:'#9fb0ff', card:'#ffd2dc', cp:1.7, ink:'#eceeff', deep:'#050720', btn:'#dbe2ff', on:'#0a0e35', pr:[.75,.72,.85], p:[3500,4900,7900], pos:'50% 50%', thick:1,
    en:['Qamra','Black rose, oud, incense','The moon is bright enough to read by. The roses are still awake.',['Pink pepper, rose','Damask rose, oud','Oud, incense']],
    fr:['Qamra','Rose noire, oud, encens','La lune éclaire assez pour lire. Les roses ne dorment pas encore.',['Baies roses, rose','Rose de Damas, oud','Oud, encens']],
    ar:['قمرة','ورد أكحل، عود وبخور','القمرة تضوي حتى تقدر تقرا بيها، والورد مازال فايق.',['فلفل وردي، ورد','ورد دمشقي، عود','عود، بخور']] },
  nada:{ h:'04:00', b0:'#021d1f', b1:'#0d6a60', fog:'#c4ffe2', liq:'#a6d468', key:'#f2fff6', lk:'#7dffd0', card:'#e6ffd0', cp:1.3, ink:'#e4fff2', deep:'#021d1f', btn:'#c4ffe2', on:'#022c26', pr:[.0,.06,.05], p:[2900,4200,6800], pos:'45% 50%',
    en:['Nada','Jasmine, fig leaf, wet stone','Jasmine smells strongest at night, when nobody is looking.',['Fig leaf, mint','Night jasmine','Wet stone, white musk']],
    fr:['Nada','Jasmin, feuille de figuier, pierre mouillée','Le jasmin sent plus fort la nuit, quand personne ne regarde.',['Feuille de figuier, menthe','Jasmin de nuit','Pierre mouillée, musc blanc']],
    ar:['ندى','ياسمين، ورق الكرمة وحجر مبلول','الياسمين يعطي ريحتو في الليل، كي ما يكون حتى واحد يشوف.',['ورق الكرمة، نعناع','ياسمين الليل','حجر مبلول، مسك أبيض']] },
  fjer:{ h:'05:30', b0:'#8f6fd6', b1:'#ffbfae', fog:'#fffaf2', liq:'#f29ad8', key:'#ffffff', lk:'#ffe0d0', card:'#ffffff', cp:1.0, ink:'#26094f', deep:'#a98be0', btn:'#26094f', on:'#fff0dc', pr:[.10,.02,.20], p:[2900,4200,6800], pos:'50% 60%', thick:.8,
    en:['Fjer','Iris, clean linen, musk','First light on white sheets. The quietest one we make.',['Iris, pear','Iris, cotton','White musk, sandalwood']],
    fr:['Fjer','Iris, linge propre, musc','La première lumière sur des draps blancs. Le plus discret de tous.',['Iris, poire','Iris, coton','Musc blanc, santal']],
    ar:['فجر','سوسن، قش نقي ومسك','أول ضو على إيزار أبيض. هذا هو أهدى واحد عندنا.',['سوسن، إجاص','سوسن، قطن','مسك أبيض، صندل']] }
};
const IDS = Object.keys(P), ML = [30,50,100], FIVE = 2400;
const T = {
  en:{ cur:'DZD', ml:'ml', from:'From', hi:'Hello Layl Abyad! I would like:', tot:'Total', set:'The five small bottles, 5 ml each', empty:'Nothing in here yet. Press a bottle and see which hour is yours.', back:'Back to the bottle', order:'Order on WhatsApp', kept:'It is in the bag', less:'One less', more:'One more', st:['First ten minutes','For two hours','The next morning'], sp:'Spray this one', a:{ hours:'Hour of the night', sizes:'Size' } },
  fr:{ skip:'Passer le flacon', logo:'Layl Abyad', n1:'La nuit', n2:'Essayer les cinq', n3:'Nous trouver', bag:'Sac', h1:'Layl Abyad, un parfum pour chaque heure de la nuit', pump:'Vaporiser le parfum', hint:'Appuyez sur le flacon', keep:'Ajouter au sac', order:'Commander sur WhatsApp', t0:'Un site ne sent rien.', t1:'Alors commencez petit. Cinq flacons de 5 ml, un pour chaque heure. Portez-en un par soirée. Quand vous savez lequel est le vôtre, le prix du coffret est déduit de votre premier grand flacon.', t2:'Ajouter les cinq au sac', o0:'Votre sac', o1:'Total', o2:'Livraison partout en Algérie en 2 à 4 jours. Vous payez à la réception.', v0:'Nous ouvrons quand le jour finit.', v1:'Tous les jours', v2:'Où', v3:'Front de mer, Mostaganem', v4:'Venez les sentir', v5:'Les mouillettes sont offertes, le thé aussi', f0:'Site concept par Abdenour Ralmia. Layl Abyad est une boutique inventée.', f1:'Photos : Adobe Stock.',
    cur:'DA', ml:'ml', from:'Dès', hi:'Bonjour Layl Abyad ! Je voudrais :', tot:'Total', set:'Les cinq petits flacons, 5 ml chacun', empty:'Rien pour l’instant. Appuyez sur un flacon et trouvez votre heure.', back:'Retour au flacon', kept:'C’est dans le sac', less:'Un de moins', more:'Un de plus', st:['Les dix premières minutes','Pendant deux heures','Le lendemain matin'], sp:'Vaporiser celui-ci', a:{ hours:'Heure de la nuit', sizes:'Contenance' } },
  ar:{ skip:'فوت القرعة', logo:'ليل أبيض', n1:'الليلة', n2:'جرب الخمسة', n3:'وين رانا', bag:'الساشي', h1:'ليل أبيض، عطر لكل ساعة من الليل', pump:'رش العطر', hint:'اضغط على القرعة', keep:'زيدو للساشي', order:'اطلب في واتساب', t0:'السيت ما عندوش ريحة.', t1:'على هذا ابدا بالقليل. خمس قراعي تاع 5 مل، وحدة لكل ساعة. كل ليلة البس وحدة. وكي تعرف شمن وحدة تاعك، ثمن العلبة ننقصوه من أول قرعة كبيرة تشريها.', t2:'زيد الخمسة للساشي', o0:'الساشي تاعك', o1:'المجموع', o2:'التوصيل لكامل الجزائر من يومين لأربع أيام. تخلص كي توصلك.', v0:'نحلو كي يخلص النهار.', v1:'كل يوم', v2:'وين', v3:'على البحر، مستغانم', v4:'أرواح شمهم', v5:'ورق التجربة باطل، والأتاي ثاني', f0:'موقع تجريبي من تصميم عبد النور رالمية. ليل أبيض حانوت من الخيال.', f1:'الصور: Adobe Stock.',
    cur:'دج', ml:'مل', from:'من', hi:'السلام ليل أبيض! حاب نطلب:', tot:'المجموع', set:'الخمس قراعي الصغار، 5 مل الوحدة', empty:'مازال ما كاين والو. اضغط على القرعة وشوف شمن ساعة تاعك.', back:'ارجع للقرعة', kept:'راه في الساشي', less:'نقص وحدة', more:'زيد وحدة', st:['أول عشر دقايق','ساعتين من بعد','غدوة الصباح'], sp:'رش هذا', a:{ hours:'ساعة من الليل', sizes:'الحجم' } }
};
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], root = document.documentElement, still = self.still, el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x !== undefined) e.textContent = x; return e; };
$$('[data-t]').forEach(e => T.en[e.dataset.t] = T.en[e.dataset.t] ?? e.textContent);
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches && !still, cl = (x,a=0,b=1) => Math.min(b, Math.max(a, x)), top_ = $('#top'), cv = $('#gl'), pump = $('#pump'), hint = $('#hint'), flat = $('#flat');
let lang = 'en', id = 'samar', ml = 1, W = 0, H = 0, phone = false, E = null, beat = null, G = {}, spin = 0, spinTo = .42, spinV = 0, scale = 1, drag = null, wake = 0, pressed = false;
const money = v => `${v.toLocaleString(lang === 'fr' ? 'fr-FR' : 'en-US')} ${T[lang].cur}`, size = i => `${ML[i]} ${T[lang].ml}`;

/* ---------- the bag ---------- */
// What comes back from the browser's memory is not trusted: only known perfumes, known sizes and whole numbers come in
const known = c => { const q = Math.trunc(c?.q); return !(q > 0 && q < 100) ? null : c.f ? { f:1, q } : Object.hasOwn(P, c.id) && Number.isInteger(c.s) && c.s in P[c.id].p ? { id:c.id, s:c.s, q } : null; };
let bag = []; try { const b = JSON.parse(localStorage.getItem('layl-bag')); if (Array.isArray(b)) bag = b.map(known).filter(Boolean).slice(0, 40); } catch {}
const lineOf = c => c.f ? [T[lang].set, FIVE] : [`${P[c.id][lang][0]}, ${size(c.s)}`, P[c.id].p[c.s]];
const sum = () => bag.reduce((a,c) => a+lineOf(c)[1]*c.q, 0);
const wa = list => { const t = list.reduce((a,c) => a+lineOf(c)[1]*c.q, 0); return 'https://wa.me/?text='+encodeURIComponent(`${T[lang].hi}\n${list.map(c => `• ${c.q} × ${lineOf(c)[0]} = ${money(lineOf(c)[1]*c.q)}`).join('\n')}\n${T[lang].tot}: ${money(t)}`); };
const same = (a,b) => a.f ? b.f : a.id === b.id && a.s === b.s;
function add(c) { const s = bag.find(x => same(x,c)); s ? s.q++ : bag.push({ ...c, q:1 }); save(); if (!calm) $('.bag').animate?.([{ transform:'scale(1)' },{ transform:'scale(1.16)' },{ transform:'scale(1)' }], { duration:320 }); }
const save = () => { try { localStorage.setItem('layl-bag', JSON.stringify(bag)); } catch {} bagSay(); say(); };
function bagSay() {
  const t = T[lang], n = bag.reduce((a,c) => a+c.q, 0), box = $('#items'); $('#count').textContent = n; $('#total').textContent = money(sum()); box.innerHTML = ''; if (!n) box.append(el('p','none',t.empty));
  bag.forEach((c,i) => { const [x,p] = lineOf(c), d = el('div','item'), k = el('i'), q = el('div','q'), a = el('button','','−'), b = el('button','','+'); k.style.cssText = c.f ? '--c:#b58cff;background-image:url(dot-fjer.webp)' : `--c:${P[c.id].liq};background-image:url(dot-${c.id}.webp)`; a.type = b.type = 'button'; a.setAttribute('aria-label', `${t.less}: ${x}`); b.setAttribute('aria-label', `${t.more}: ${x}`); a.onclick = () => { if (!--c.q) bag.splice(i,1); save(); }; b.onclick = () => { c.q++; save(); }; q.append(a, el('b','',c.q), b); d.append(k, el('span','',x), q, el('em','',money(p*c.q))); box.append(d); });
  const g = $('#go2'); g.textContent = n ? t.order : t.back; if (n) { g.href = wa(bag); g.target = '_blank'; g.rel = 'noopener'; } else { g.href = '#top'; g.removeAttribute('target'); }
}

/* ---------- words ---------- */
function say() {
  const p = P[id], t = T[lang], w = p[lang]; $('#name').textContent = w[0]; $('#notes').textContent = w[1]; $('#price').textContent = money(p.p[ml]);
  $$('#hours button').forEach(b => { const on = b.dataset.id === id; b.setAttribute('aria-checked', on); b.tabIndex = on ? 0 : -1; }); $$('.sizes button').forEach((b,i) => { b.setAttribute('aria-pressed', i === ml); b.textContent = size(i); });
  const me = { id, s:ml, q:1 }; $('#go').href = wa(bag.some(c => same(c,me)) ? bag : [...bag, me]);
}
function paper() { const p = P[id]; for (const [k,v] of [['--ink',p.ink],['--deep',p.deep],['--mid',p.b1],['--glow',p.fog],['--btn',p.btn],['--on',p.on]]) top_.style.setProperty(k, v); $('meta[name=theme-color]').content = p.b0; }
IDS.forEach(k => { const b = el('button'), i = el('i'), p = P[k]; b.type = 'button'; b.setAttribute('role','radio'); b.dataset.id = k; i.style.cssText = `--c:${p.liq};background-image:url(dot-${k}.webp)`; b.append(i, el('span','',p.h)); b.onclick = () => pick(k); $('#hours').append(b);
  const a = el('article','hour'); a.id = k; a.dataset.id = k; for (const [n,v] of [['--deep',p.deep],['--ink',p.ink],['--glow',p.fog],['--btn',p.btn],['--on',p.on],['--pos',p.pos]]) a.style.setProperty(n, v);
  a.innerHTML = `<picture><source media="(max-width:899px)" srcset="${k}-p.webp"><img src="${k}.webp" alt="" loading="lazy" width="1800" height="1200"></picture><div class="txt"><div><time>${p.h}</time><h3></h3></div><div><p class="t"></p><dl>${'<div><dt></dt><dd></dd></div>'.repeat(3)}</dl><p class="r"><button type="button" class="go"></button><b></b></p></div></div>`; a.querySelector('.go').onclick = () => { scrollTo({ top:0, behavior:calm ? 'auto' : 'smooth' }); setTimeout(() => pick(k), calm ? 0 : 520); }; $('#night').append(a);
  const m = el('img'); m.src = `mini-${k}.webp`; m.alt = ''; m.loading = 'lazy'; m.width = 520; m.height = 760; $('.five').append(m); });
$('#hours').addEventListener('keydown', e => { const d = { ArrowRight:1, ArrowDown:1, ArrowLeft:-1, ArrowUp:-1 }[e.key]; if (!d) return; e.preventDefault(); const s = root.dir === 'rtl' && /Left|Right/.test(e.key) ? -d : d, k = IDS[(IDS.indexOf(id)+s+IDS.length)%IDS.length]; pick(k); $(`#hours [data-id=${k}]`).focus(); });
function setLang(l) {
  lang = l; root.lang = l; root.dir = l === 'ar' ? 'rtl' : 'ltr'; const t = T[l]; $$('[data-t]').forEach(e => e.textContent = t[e.dataset.t] ?? T.en[e.dataset.t]); $$('[data-a]').forEach(e => e.setAttribute('aria-label', t.a[e.dataset.a])); document.title = $('#h1').textContent; $$('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === l));
  $$('#hours button').forEach(b => b.setAttribute('aria-label', `${P[b.dataset.id][l][0]}, ${P[b.dataset.id].h}`)); $('#fiveprice').textContent = money(FIVE);
  $$('.hour').forEach(a => { const p = P[a.dataset.id], w = p[l]; a.querySelector('h3').textContent = w[0]; a.querySelector('.t').textContent = w[2]; a.querySelector('img').alt = w[1]; a.querySelectorAll('dt').forEach((e,i) => e.textContent = t.st[i]); a.querySelectorAll('dd').forEach((e,i) => e.textContent = w[3][i]); a.querySelector('.go').textContent = t.sp; a.querySelector('.go').setAttribute('aria-label', `${t.sp}: ${w[0]}`); a.querySelector('.r b').textContent = `${t.from} ${money(p.p[0])}`; });
  bagSay(); say(); if (W) { word(); if (E) { E.S.tw = 9; wake = 2; } place(); } try { localStorage.setItem('layl-lang', l); } catch {}
}
$$('.lang button').forEach(b => b.onclick = () => setLang(b.dataset.l));

/* ---------- the first screen ---------- */
function layout() { // where the name and the bottle stand
  const top = phone ? 58 : 84, foot = $('#desk').offsetHeight, room = H-top-foot, bs = phone ? Math.min(room*.42/1.0, W*.50) : Math.min(room*.50, W*.30);
  const base = H-foot-(phone ? 12 : 22); // the lowest point of the bottle
  G = { top, foot, bs, cy:base-bs*.60, name:{ y0:top+(phone ? 2 : 0), y1:phone ? base-bs*(.60+.98) : base-bs*(.60+.36) } };
}
const FT = () => lang === 'ar' ? '500 100px Marhey' : '640 100px Grenze';
function word() { // the letters that the mist will fill
  if (!W) return; const t = P[id][lang][0], c = document.createElement('canvas'), k = Math.min(2, 1400/Math.max(W,H)); c.width = Math.round(W*k); c.height = Math.round(H*k); const x = c.getContext('2d'); x.scale(k,k); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = FT(); const m = x.measureText(t), a = m.actualBoundingBoxAscent, d = m.actualBoundingBoxDescent, l = m.actualBoundingBoxLeft, r = m.actualBoundingBoxRight, w = l+r, h = a+d, bw = W*(phone ? lang === 'ar' ? .84 : .90 : lang === 'ar' ? .74 : .86), bh = G.name.y1-G.name.y0;
  let s = Math.min(bw/w, bh/h); const sy = lang === 'ar' ? 1 : cl(bh/(h*s), 1, phone ? 1.62 : 1.22), hh = h*s*sy, y0 = G.name.y0+(bh-hh)*(phone ? .62 : .5), cx = W/2; x.translate(cx+(l-r)/2*s, y0+a*s*sy); x.scale(s, s*sy); x.fillText(t, 0, 0);
  G.word = { x0:(cx-w*s/2)/H, x1:(cx+w*s/2)/H, y0:1-(y0+hh)/H, y1:1-y0/H, n:t.length }; if (E) { E.S.soft = (phone ? 2.4+Math.max(0,k-1) : 3.2)-(lang === 'ar' ? 1 : 0); E.word(c, G.word, lang === 'ar'); }
  const b = flat.children[0]; b.textContent = t; b.style.cssText = `font-size:${s*100}px;top:${y0}px`; }
function label() { const c = document.createElement('canvas'); c.width = 720; c.height = 180; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = lang === 'ar' && 0 ? '' : '520 122px Grenze'; x.fillText('Layl Abyad', 360, 122); E.label(c); }
function place() {
  const s = 1-(2-ml)*.09*(phone ? 1 : 1); G.sc = G.sc ?? s; const cx = W/2; if (E) { E.S.bs = G.bs*scale/H; E.S.bc = [cx/H, 1-(G.cy+(1-scale)*G.bs*.5+G.bob)/H]; }
  const w = G.bs*1.12*scale, t = G.cy-G.bs*.98*scale; pump.style.cssText = `width:${w}px;height:${G.bs*1.52*scale}px;transform:translate(${cx-w/2}px,${t}px)`; const im = flat.children[1]; im.style.height = G.bs*1.9+'px'; im.style.top = G.cy-G.bs*1.17+'px';
  { const l = root.dir === 'rtl', x = G.bs*(phone ? .24 : .72)*scale, y = G.cy-G.bs*(phone ? .93 : .74)*scale; hint.style.transform = `translate(${l ? cx-x-hint.offsetWidth : cx+x}px,${y}px)`; }
}
G.bob = 0;
function measure(force) {
  const w = top_.clientWidth, h = top_.clientHeight; if (!force && w === W && Math.abs(h-H) < 2) return; W = w; H = h; phone = W < 900; const bob = G.bob; layout(); G.bob = bob; if (E) E.size(W, H, still ? (typeof still === 'number' ? still : 1) : beat ? beat.dpr : Math.min(devicePixelRatio||1, 1.5)); word(); place(); if (E) { if (E.S.hold) E.S.tw = 9; wake = 3; }
}
function spray(o) { if (!E) { flat.animate?.([{ opacity:.2 },{ opacity:1 }], { duration:calm ? 0 : 700 }); return; } hint.classList.remove('on'); sprayed++; if (calm) { E.settle(); run(1.4); } else E.spray(o); wake = 3; }
let sprayed = 0;
function pick(k, quiet) { const was = id; id = k; paper(); say(); flat.children[1].src = `mini-${k}.webp`; if (E) { E.colour(P[k], quiet); E.S.ink = P[k].pr; } if (k !== was || quiet) word(); if (!quiet) { if (E && !calm && k !== was) spinV += (IDS.indexOf(k) > IDS.indexOf(was) ? 1 : -1)*7.4; spray(); $('#say').textContent = `${P[k][lang][0]}, ${P[k].h}. ${P[k][lang][1]}`; } }
$$('.sizes button').forEach((b,i) => b.onclick = () => { ml = i; say(); wake = 2; });
$('#keep').onclick = () => { add({ id, s:ml }); const b = $('#keep'); b.textContent = T[lang].kept; clearTimeout(b._t); b._t = setTimeout(() => b.textContent = T[lang].keep ?? T.en.keep, 1600); };
$('#five').onclick = () => { add({ f:1 }); const b = $('#five'); b.textContent = T[lang].kept; clearTimeout(b._t); b._t = setTimeout(() => b.textContent = T[lang].t2 ?? T.en.t2, 1600); };
pump.addEventListener('click', e => { if (drag && drag.far) return; spray(); $('#say').textContent = `${P[id][lang][0]}. ${P[id][lang][1]}`; });
pump.addEventListener('pointerdown', e => { drag = { x:e.clientX, s:spinTo, far:false, id:e.pointerId }; pressed = true; wake = 2; }); addEventListener('pointerup', () => { pressed = false; setTimeout(() => { if (drag) drag.id = null; }, 0); }); addEventListener('pointercancel', () => { pressed = false; if (drag) drag.id = null; });
// the finger, or the cursor, is wind
let lp = null; top_.addEventListener('pointermove', e => {
  if (!E) return; const r = top_.getBoundingClientRect(), x = e.clientX-r.left, y = e.clientY-r.top, t = e.timeStamp; if (drag && drag.id === e.pointerId) { const d = e.clientX-drag.x; if (Math.abs(d) > 9) drag.far = true; if (drag.far) { spinTo = drag.s-d/G.bs*1.5; pressed = false; wake = 2; } }
  if (lp && t-lp.t < 90 && t > lp.t) { const k = 1000/(t-lp.t)/H, vx = (x-lp.x)*k, vy = -(y-lp.y)*k, v = Math.hypot(vx,vy); if (v > .05) { const q = Math.min(1, 1.9/v)*.75; E.touch(x/H, 1-y/H, vx*q, vy*q, cl(v*1.6)); wake = 2; } } lp = { x, y, t }; if (e.pointerType === 'mouse' && !(drag && drag.id === e.pointerId)) tilt = [(x/W-.5)*.5, (y/H-.5)*.10];
}, { passive:true }); let tilt = [0,0];

/* ---------- time ---------- */
let clock = 0;
function step(dt) {
  clock += dt; const S = E.S, want = 1-(2-ml)*.10; scale += (want-scale)*(1-Math.exp(-dt*7)); G.bob = calm ? 0 : Math.sin(clock*.9)*G.bs*.010; spinV *= Math.exp(-dt*3.1); spinTo += spinV*dt; const goal = spinTo+tilt[0]+(calm ? 0 : Math.sin(clock*.35)*.10); spin += (goal-spin)*(1-Math.exp(-dt*9)); S.rot = [spin, .0+tilt[1], calm ? 0 : Math.sin(clock*.55)*.008]; if (pressed && S.down <= 0) S.down = .02; E.step(dt);
}
function run(s) { const n = Math.round(s*60); for (let i = 0; i < n; i++) step(1/60); }
function paint(sharp) { place(); E.draw(sharp); }
let first = 'en'; try { first = localStorage.getItem('layl-lang') || 'en'; } catch {} const hs = location.hash.slice(1); if (Object.hasOwn(T, hs)) first = hs; else if (!Object.hasOwn(T, first)) first = 'en';
const fonts = Promise.all([document.fonts.load('640 100px Grenze','Samar'), document.fonts.load('500 100px Marhey','سمر').catch(() => 0)]);
const ready = fonts.then(async () => {
  const light = await import('./light.js').catch(() => null); if (light && light.phone) beat = light.pace(d => { if (E) { E.size(W, H, d); } });
  try { const m = await import('./mist.js'); E = m.makeMist(cv, { still:!!still, phone:innerWidth < 900, aa:2 }); if (E) label(); } catch (e) { console.warn('no mist here', e); E = null; }
  if (!E) { flat.hidden = false; cv.hidden = true; hint.hidden = true; } history.scrollRestoration = 'manual'; setLang(first); measure(true); pick(id, true); if (Object.hasOwn(T, hs)) scrollTo(0,0);
  if (E) { run(.4); if (calm) spray(); paint(); top_.classList.add('on'); if (!still) { setTimeout(() => { if (!sprayed) spray(); setTimeout(() => { if (sprayed < 2) hint.classList.add('on'); }, 2600); }, 650); requestAnimationFrame(loop); } }
  addEventListener('resize', () => { if (top_.clientWidth !== W || Math.abs(top_.clientHeight-H) > 90) measure(); });
});
let last = 0, owed = 0;
function loop(t) {
  const dt = Math.max(0, Math.min(.05, (t-last)/1000 || .016)); last = t; requestAnimationFrame(loop); if (scrollY > H || document.hidden) return; owed = Math.min(.05, owed+dt); wake = Math.max(0, wake-dt); const busy = E.moving || wake > 0;
  if (calm) { if (busy) { step(owed); owed = 0; paint(); } return; }
  if (beat) { if (!beat.draw(t, busy ? 2 : 1)) return; }
  const n = owed > .028 ? 2 : 1; for (let i = 0; i < n; i++) step(owed/n); owed = 0; paint();
}
self.layl = { ready, P, pick, spray, setLang, step, run, paint, place, add, get E() { return E; }, get G() { return G; }, size(i) { ml = i; say(); }, touch(x,y,vx,vy,a) { E.touch(x/H, 1-y/H, vx/H, -vy/H, a); }, set spin(v) { spinTo = v; }, turn(v) { spinV += v; }, quiet() { hint.classList.remove('on'); }, hold(v) { pressed = v; }, state:() => ({ id, ml, bag, W, H, scale }) };
