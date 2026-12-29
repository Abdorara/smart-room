import { makeBar } from '../site/hdida/bar.js'; import { dark } from './dark.js';
const $ = s => document.querySelector(s), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x-a)/(b-a)); return x*x*(3-2*x); }, mix = (a, b, t) => a+(b-a)*t, eo = t => 1-Math.pow(1-t, 3);
self.still = 1; await document.fonts.load('900 100px Anybody'); export const LEN = 16, HIT = 8;
const F = await makeBar($('#f'), { base: 'hi/', seg: 150, hi: true, aniso: true, aa: false }), S = F.S; F.size(1080, 1920, 1); const D = dark(F);
const fr = $('#w'); await new Promise(r => { const k = () => fr.contentWindow.hdida ? r() : setTimeout(k, 50); k(); }); const w = fr.contentWindow, H = w.hdida; await H.ready; H.set([]); H.touch(1);
{ const st = w.document.createElement('style'); st.textContent = 'html{scroll-behavior:auto!important}*{transition:none!important}'; w.document.head.append(st); }
const COL = { base: '#151516', p20: '#1d3fe0', p25: '#e3231b', p15: '#ffcc00' };
/* the wall takes the colour that the page has just left */
const wall = []; const wd = (c, x) => { const e = document.createElement('div'); e.style.background = c; $('#wall').append(e); wall.push({ e, x, v: 0, to: 0 }); }; wd('#151516', 0);
S.rack = Object.fromEntries(['p5', 'p10', 'p15', 'p20', 'p25'].map((k, i) => [k, { x: 700+i*40, y: 2350, d: 520, yaw: .4 }])); S.rackShow = 0;
const PLAN = { hits: [[8, 'p20'], [12, 'p25'], [12.8, 'p15']] }, FL = .49, UP1 = [8.95, 9.95], DOWN = [10.86, 11.22], UP2 = [13.30, 14.75];
function scroll(t) { const L = H.state().L; if (t < DOWN[0]) return L*ss(UP1[0], UP1[1], t); if (t < 12.95) return L*(1-Math.pow(cl((t-DOWN[0])/(DOWN[1]-DOWN[0])), 2.2)); return L*(cl((t-UP2[0])/(UP2[1]-UP2[0]))**1.35); }
let c = null, did = {}; const once = (k, a, f) => { if (c >= a-1e-6 && !did[k]) { did[k] = 1; f(); } };
function run(t) { // one clock for the page and for the bar behind it
  if (c === null) { c = 6.6; }
  while (c < t-1e-6) { for (const [h, k] of PLAN.hits) once(k, h-FL, () => { H.toggle(k); F.add(k); }); for (const [h, k] of PLAN.hits) once('w'+k, h-.17, () => { wd(k === 'p20' ? '#151516' : k === 'p25' ? COL.p20 : COL.p25, 1200); });
    w.scrollTo(0, scroll(c)); H.tick(1/120); const q = H.S; S.lift = q.lift; S.lock = q.lock; S.tremble = q.tremble; if (q.lift < .1 && S.was > .13) { } S.was = q.lift; if (q.hit !== S.lastHit && q.hit && Math.abs(q.sv) > 0 && did.p20 && c > 10.9 && c < 11.6 && !did.thud) { did.thud = 1; F.thud(1); self.thudAt = c; } S.lastHit = q.hit; F.step(1/120);
    wall.forEach(o => { if (o.x > 0 || o.v) { if (!o.in) { o.t = (o.t || 0)+1/120; o.x = 1200*(1-Math.pow(cl(o.t/.17), 3)); if (o.t >= .17) { o.in = 1; o.v = -420; o.x = 0; } } else { o.v += (-o.x*900-o.v*34)*(1/120); o.x += o.v/120; } } }); c += 1/120; }
}
const T = [['#t0', 0, 2.25], ['#t1', 2.45, 3.92], ['#t2', 4.05, 5.52], ['#t3', 5.65, 7.05], ['#t4', 7.2, 7.86], ['#t5', 9.95, 11.12], ['#t6', 11.35, 12.62], ['#t7', 12.75, 14.05], ['#t8', 14.15, 15.42]];
const Z0 = 1080/500;
const FAST = [[7.93, 8.04], [11.53, 11.74], [11.86, 12.02], [12.33, 12.54], [12.66, 12.82]]; self.moments = t => FAST.some(([a, b]) => t > a && t < b) ? 14 : t > 9.08 && t < 9.98 ? 9 : t > 10.84 && t < 11.24 ? 7 : t < 7.94 ? (t > 2.4 && t < 5.6 ? 8 : 6) : (t > 15.52 ? 6 : (t < 8.35 || (t > 8.9 && t < 10.05) || (t > 10.8 && t < 11.5) || (t > 11.55 && t < 12.2) || (t > 12.35 && t < 13.05) || (t > 13.4 && t < 14.8)) ? 4 : 3);
const J = i => { const h = (b, n) => { let f = 1, r = 0; while (n > 0) { f /= b; r += f*(n%b); n = Math.floor(n/b); } return r; }; const a = h(2, i+1)*6.2832, r = Math.sqrt(h(3, i+1)); return [Math.cos(a)*r, Math.sin(a)*r, h(5, i+1)*2-1, h(7, i+1)*2-1, h(2, i+1)-.5, h(3, i+1)-.5]; };
self.frame = async (t, i = 0, n = 1) => {
  for (const [s, a, b] of T) { const e = $(s), k = ss(a, a+.10, t)*(1-ss(b-.09, b, t)); e.style.opacity = s === '#t0' ? (t < 2.4 ? 1-ss(2.12, 2.25, t) : ss(15.62, 15.8, t)) : k; e.style.transform = s === '#t0' ? '' : `translateY(${(1-eo(cl((t-a)/.22)))*30}px)`; }
  const j = J(i), dk = t < 7.94 || t > 15.52; $('#dev').style.visibility = t < 7.94 || t > 15.72 ? 'hidden' : 'visible'; $('#wall').style.visibility = $('#dev').style.visibility; $('#off').style.opacity = 0; $('#flash').style.opacity = 0;
  if (t < 7.94) { D.mode(true); D.shot(t, j); return; }
  run(t); { const q = t > 9.93 ? 1.42 : 2.77; if (S.pq !== q) { S.pq = q; H.B.size(390, 844, q); } } H.paint(); $('#tap').style.opacity = 0;
  if (t > 15.52) { const u = t-LEN; D.mode(true); D.shot(u, j); $('#f').style.opacity = ss(15.60, 15.85, t); $('#dev').style.visibility = $('#wall').style.visibility = 'hidden'; $('#off').style.opacity = 0; return; }
  $('#f').style.opacity = 1; D.mode(false); D.show(false);
  // the big bar behind the phone
  S.view = null; F.place(); const b = { x: .84, y: .225 }, h = S.h || 0; S.view = { az: 31, el: 7, d: 3.25, fov: 17, x: b.x, y: b.y+h*.90, sx: .238, sy: -.115 }; S.jit = [j[4], j[5]]; S.page.set(wall.length > 3 ? COL.p25 : wall.length > 2 ? COL.p20 : '#151516'); 
  const e = ss(9.12, 9.92, t), hidden = e <= 0; F.R.domElement.style.visibility = hidden ? 'hidden' : 'visible'; if (!hidden) F.draw(); S.jit = null;
  wall.forEach(o => o.e.style.transform = `translateX(${o.x}px)`);
  // from the whole picture to the phone
  const z = Math.exp(mix(Math.log(Z0), 0, e)), q = (z-1)/(Z0-1), k = z, x = mix(70, 0, q), y = mix(600, -262, q), sh = S.shake*7; $('#dev').style.transform = `translate(${x-70*k}px,${y-600*k+sh}px) scale(${k})`; $('#scr').style.borderRadius = 70*ss(9.12, 9.35, t)+'px'; $('#gls').style.opacity = ss(9.6, 10.1, t); $('#ph').style.opacity = ss(9.12, 9.2, t);
  // one finger
  const tap = $('#tap'), U = (px, py) => [70+px*1.28206, 600+py*1.28206]; let P = null, op = 0, sc = 1; const R = H.R, sl = (a, b2, y0, y1, pw = 1) => { if (t > a-.30 && t < b2+.22) { const u = ss(a, b2, t); P = U(mix(208, 222, u), mix(y0, y1, u)); op = ss(a-.30, a-.12, t)*(1-ss(b2, b2+.2, t)); sc = 1+.35*(1-ss(a-.3, a-.08, t)); } };
  sl(UP1[0], UP1[1]-.12, 640, 250); sl(DOWN[0], DOWN[1]-.05, 330, 690); sl(UP2[0], UP2[1]-.1, 660, 220);
  for (const [h2, k2] of PLAN.hits.slice(1)) { const a = h2-FL, u = t-a; if (u > -.24 && u < .24) { const r = R[k2]; P = U(r.x+(1-ss(-.24, -.03, u))*50, r.y+(1-ss(-.24, -.03, u))*60); op = ss(-.24, -.10, u)*(1-ss(.08, .24, u)); sc = 1-.2*Math.exp(-((u/.06)**2)); } }
  if (P) { tap.style.left = P[0]+'px'; tap.style.top = P[1]+'px'; tap.style.opacity = op; tap.style.transform = `scale(${sc})`; }
  $('#flash').style.opacity = t < 8.12 ? .55*Math.exp(-Math.max(0, t-8)/.035)*(t >= 8 ? 1 : 0) : 0; $('#off').style.opacity = t > 15.42 ? ss(15.44, 15.52, t) : 0;
};
self.F = F; self.H = H; self.ok = 1;
