// Shapes of a real watch movement, in millimetres. Nothing here is drawn: every wheel has the number of teeth it needs.
import { BufferGeometry, Float32BufferAttribute, ShapeUtils, Vector2 } from 'three';
export const TAU = Math.PI*2, { cos, sin, abs, min, max, hypot, atan2, floor, PI } = Math;
export const clamp = (x, a = 0, b = 1) => min(b, max(a, x)), mix = (a, b, k) => a+(b-a)*k, smooth = (a, b, x) => { x = clamp((x-a)/(b-a)); return x*x*(3-2*x); };

// The train. Wheel over pinion, one behind the other: 80/10 x 75/10 = 60, so the fourth wheel turns sixty times while the centre wheel turns once.
export const TEETH = { barrel: 76, centreP: 12, centre: 80, thirdP: 10, third: 75, fourthP: 10, fourth: 70, escapeP: 7, escape: 15 };
const M = { b: .17, c: .16, t: .135, f: .12 };
const at = (p, d, a) => [p[0]+d*cos(a), p[1]+d*sin(a)], R = a => a*PI/180;
const C = [0, 0], F = [0, -7.8], dCT = M.c*(80+10)/2, dTF = M.t*(75+10)/2, dFE = M.f*(70+7)/2;
const ty = (dTF*dTF-dCT*dCT-F[1]*F[1])/(-2*F[1]), TH = [Math.sqrt(dCT*dCT-ty*ty), ty];
const E = at(F, dFE, R(200)), LINE = R(138), P = at(E, 3.002, LINE), BAL = at(P, 4.35, LINE), B = at(C, M.b*(76+12)/2, R(72));
export const POS = { centre: C, fourth: F, third: TH, escape: E, pallet: P, balance: BAL, barrel: B }, AXIS = LINE, MOD = M;
export const Z = { plate: 0, barrel: .7, centre: 1.5, third: 2.25, fourth: 1.05, escape: 1.55, pallet: 1.5, balance: 2.75, bridge: 3.05, dial: 5.1, hour: 5.75, minute: 6.1, second: 5.6 };

// --- a flat part with a real edge: wall, polished bevel, top
export class Bag {
  constructor() { this.p = []; this.n = []; this.u = []; }
  tri(a, b, c, na, nb, nc, u = [0, 0]) { this.p.push(...a, ...b, ...c); this.n.push(...na, ...nb, ...nc); this.u.push(...u, ...u, ...u); }
  quad(a, b, c, d, na, nb, nc, nd, u) { this.tri(a, b, c, na, nb, nc, u); this.tri(a, c, d, na, nc, nd, u); }
  add(o) { for (const k of ['p', 'n', 'u']) for (const x of o[k]) this[k].push(x); return this; }
  move(x, y, z = 0) { for (let i = 0; i < this.p.length; i += 3) { this.p[i] += x; this.p[i+1] += y; this.p[i+2] += z; } return this; }
  map(f, g = f) { for (let i = 0; i < this.p.length; i += 3) { const a = f(this.p[i], this.p[i+1], this.p[i+2]), b = g(this.n[i], this.n[i+1], this.n[i+2]); for (let j = 0; j < 3; j++) { this.p[i+j] = a[j]; this.n[i+j] = b[j]; } } return this; }
  geo() { const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new Float32BufferAttribute(this.u, 2)); return g; }
}
const area = q => { let s = 0; for (let i = 0, n = q.length; i < n; i++) { const a = q[i], b = q[(i+1)%n]; s += a[0]*b[1]-b[0]*a[1]; } return s/2; };
export function plate(outer, holes, z0, z1, b = .05, { seg = 2, under = false, soft = .78 } = {}) {
  const g = new Bag(), rings = [outer, ...holes].map((q, k) => { q = q.filter((p, i) => { const o = q[(i+1)%q.length]; return hypot(p[0]-o[0], p[1]-o[1]) > 1e-5; }); return (area(q) > 0) === (k === 0) ? q : q.slice().reverse(); });
  const info = rings.map(q => { const n = q.length, e = q.map((p, i) => { const o = q[(i+1)%n], l = hypot(o[0]-p[0], o[1]-p[1]); return [(o[1]-p[1])/l, -(o[0]-p[0])/l]; });
    return q.map((p, i) => { const a = e[(i+n-1)%n], c = e[i], d = a[0]*c[0]+a[1]*c[1], k = 1/max(.45, 1+d), m = [(a[0]+c[0])*k, (a[1]+c[1])*k], l = hypot(...m) || 1, s = [m[0]/l, m[1]/l]; return { p, m, a: d > soft ? s : a, c: d > soft ? s : c }; }); });
  const prof = []; for (let j = 0; j <= seg; j++) { const a = j/seg*PI/2; prof.push([b*(1-cos(a)), z1-b+b*sin(a), cos(a), sin(a)]); }
  const rows = under ? [...prof.slice().reverse().map(([i, z, c, s]) => [i, z0+(z1-z), c, -s]), ...prof] : [[0, z0, 1, 0], ...prof];
  const pt = (v, r) => [v.p[0]-v.m[0]*r[0], v.p[1]-v.m[1]*r[0], r[1]], nn = (h, r) => [h[0]*r[2], h[1]*r[2], r[3]];
  for (const v of info) for (let i = 0, n = v.length; i < n; i++) { const a = v[i], c = v[(i+1)%n]; for (let j = 0; j < rows.length-1; j++) { const r = rows[j], t = rows[j+1]; g.quad(pt(a, r), pt(c, r), pt(c, t), pt(a, t), nn(a.c, r), nn(c.a, r), nn(c.a, t), nn(a.c, t), [1, 0]); } }
  const v2 = info.map(v => v.map(a => new Vector2(a.p[0]-a.m[0]*b, a.p[1]-a.m[1]*b))), all = v2.flat();
  for (const [i, j, k] of ShapeUtils.triangulateShape(v2[0], v2.slice(1))) { const q = [all[i], all[j], all[k]], s = (q[1].x-q[0].x)*(q[2].y-q[0].y)-(q[1].y-q[0].y)*(q[2].x-q[0].x); if (s < 0) q.reverse(); const u = [0, 0, 1], d = [0, 0, -1];
    g.tri(...q.map(p => [p.x, p.y, z1]), u, u, u); if (under) { q.reverse(); g.tri(...q.map(p => [p.x, p.y, z0]), d, d, d); } }
  return g;
}
export const circle = (r, n = 64, x = 0, y = 0, a0 = 0) => Array.from({ length: n }, (_, i) => [x+r*cos(a0+i/n*TAU), y+r*sin(a0+i/n*TAU)]);
// a wheel turned on a lathe: [radius, height] from the outside to the middle
export function lathe(prof, n = 96, { sharp = .7 } = {}) {
  const g = new Bag(), m = prof.length, e = []; for (let i = 0; i < m-1; i++) { const a = prof[i], b = prof[i+1], l = hypot(b[0]-a[0], b[1]-a[1]) || 1; e.push([(b[1]-a[1])/l, -(b[0]-a[0])/l]); }
  const nor = (i, side) => { const a = e[max(0, i-1)], c = e[min(m-2, i)]; if (a[0]*c[0]+a[1]*c[1] > sharp) { const s = [a[0]+c[0], a[1]+c[1]], l = hypot(...s); return [s[0]/l, s[1]/l]; } return side ? c : a; };
  for (let i = 0; i < m-1; i++) for (let k = 0; k < n; k++) { const a = k/n*TAU, b = (k+1)/n*TAU, p = (q, t) => [q[0]*cos(t), q[0]*sin(t), q[1]], nn = (q, t) => [q[0]*cos(t), q[0]*sin(t), q[1]], A = prof[i], D = prof[i+1], x = nor(i, 1), y = nor(i+1, 0); g.quad(p(A, a), p(A, b), p(D, b), p(D, a), nn(x, a), nn(x, b), nn(y, b), nn(y, a)); }
  return g;
}
// teeth with round tops, as they are cut for watches
export const teeth = (z, m, { add = 1.08, ded = 1.3, fat = .25 } = {}) => { const r = z*m/2, p = TAU/z, q = []; for (let i = 0; i < z; i++) for (const [a, h] of [[-.5, -ded], [-fat-.035, -ded*.92], [-fat, -.12], [-fat+.035, .32], [-.115, .84], [0, add], [.115, .84], [fat-.035, .32], [fat, -.12], [fat+.035, -ded*.92]]) { const t = (i+a)*p; q.push([(r+h*m)*cos(t), (r+h*m)*sin(t)]); } return q; };
// windows between the arms of a wheel
export const arms = (n, r0, r1, w, { turn = 0, round = .35, curve = 0 } = {}) => Array.from({ length: n }, (_, k) => { const a0 = turn+k/n*TAU, a1 = a0+TAU/n, q = [], S = 16, o = (r, s) => Math.asin(min(.95, w/2/r))*s, bend = r => curve*(r-r0)/(r1-r0);
  const A = (r, s) => s > 0 ? a0+o(r, 1)+bend(r) : a1-o(r, 1)+bend(r), c = min(round, (r1-r0)*.4);
  for (let i = 0; i <= S; i++) { const f = i/S, lo = A(r1, 1)+c/r1, hi = A(r1, 0)-c/r1, t = mix(lo, hi, f); q.push([r1*cos(t), r1*sin(t)]); }
  for (let i = 1; i < 5; i++) { const r = mix(r1-c*.35, r0+c*.35, i/5), t = A(r, 0); q.push([r*cos(t), r*sin(t)]); }
  for (let i = 0; i <= 8; i++) { const lo = A(r0, 0)-c*.5/r0, hi = A(r0, 1)+c*.5/r0; if (lo <= hi) { const t = (lo+hi)/2; if (i === 4) q.push([r0*cos(t), r0*sin(t)]); continue; } const t = mix(lo, hi, i/8); q.push([r0*cos(t), r0*sin(t)]); }
  for (let i = 1; i < 5; i++) { const r = mix(r0+c*.35, r1-c*.35, i/5), t = A(r, 1); q.push([r*cos(t), r*sin(t)]); }
  return q; });
// any shape that is given as a distance (bridges): the outline is read out of a grid
export function outline(f, [x0, y0, x1, y1], h = .12) {
  const nx = Math.ceil((x1-x0)/h), ny = Math.ceil((y1-y0)/h), v = new Float32Array((nx+1)*(ny+1)); for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) v[j*(nx+1)+i] = f(x0+i*h, y0+j*h);
  const g = (i, j) => v[j*(nx+1)+i], next = new Map(), pos = new Map(), key = (i, j, d) => (j*(nx+1)+i)*2+d;
  const pt = (i, j, d) => { const k = key(i, j, d); if (!pos.has(k)) { const a = g(i, j), b = d ? g(i, j+1) : g(i+1, j), t = a/(a-b); pos.set(k, d ? [x0+i*h, y0+(j+t)*h] : [x0+(i+t)*h, y0+j*h]); } return k; };
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = g(i, j) < 0, b = g(i+1, j) < 0, c = g(i+1, j+1) < 0, d = g(i, j+1) < 0, k = a|b<<1|c<<2|d<<3; if (!k || k === 15) continue;
    const S = () => pt(i, j, 0), N = () => pt(i, j+1, 0), W = () => pt(i, j, 1), O = () => pt(i+1, j, 1), go = (x, y) => next.set(x, y);
    switch (k) { case 1: go(S(), W()); break; case 2: go(O(), S()); break; case 3: go(O(), W()); break; case 4: go(N(), O()); break; case 5: go(S(), W()); go(N(), O()); break; case 6: go(N(), S()); break; case 7: go(N(), W()); break; case 8: go(W(), N()); break; case 9: go(S(), N()); break; case 10: go(O(), S()); go(W(), N()); break; case 11: go(O(), N()); break; case 12: go(W(), O()); break; case 13: go(S(), O()); break; case 14: go(W(), S()); break; } }
  const loops = []; while (next.size) { let [k] = next.keys(), q = []; while (next.has(k)) { const n = next.get(k); next.delete(k); q.push(pos.get(k)); k = n; } if (q.length > 8) loops.push(q); }
  const clean = q => { for (let r = 0; r < 3; r++) q = q.map((p, i) => { const a = q[(i+q.length-1)%q.length], b = q[(i+1)%q.length]; return [(a[0]+2*p[0]+b[0])/4, (a[1]+2*p[1]+b[1])/4]; }); const o = [q[0]]; for (const p of q) { const l = o[o.length-1]; if (hypot(p[0]-l[0], p[1]-l[1]) > h*.8) o.push(p); } return o; };
  return loops.map(clean);
}
export const cap = (a, b, r0, r1 = r0) => (x, y) => { const dx = b[0]-a[0], dy = b[1]-a[1], t = clamp(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)); return hypot(x-a[0]-dx*t, y-a[1]-dy*t)-mix(r0, r1, t); };
export const disc = (c, r) => (x, y) => hypot(x-c[0], y-c[1])-r;
export const join = (k, ...f) => (x, y) => { let d = f[0](x, y); for (let i = 1; i < f.length; i++) { const e = f[i](x, y), h = clamp(.5+.5*(e-d)/k); d = mix(e, d, h)-k*h*(1-h); } return d; };
export const less = (f, ...g) => (x, y) => { let d = f(x, y); for (const h of g) d = max(d, -h(x, y)); return d; };
// a part made of an outline that may fall into several pieces with holes
export function cutout(f, box, z0, z1, b, h, o) { const L = outline(f, box, h), g = new Bag(), inside = (p, q) => { let c = false; for (let i = 0, j = q.length-1; i < q.length; j = i++) { const a = q[i], d = q[j]; if ((a[1] > p[1]) !== (d[1] > p[1]) && p[0] < (d[0]-a[0])*(p[1]-a[1])/(d[1]-a[1])+a[0]) c = !c; } return c; };
  const out = L.filter(q => area(q) > 0), inn = L.filter(q => area(q) < 0); for (const q of out) g.add(plate(q, inn.filter(i => inside(i[0], q)), z0, z1, b, o)); return g; }

// --- the escapement: 15 club teeth, two ruby stones 60 degrees apart, a fork that the balance pushes
export const ESC = { r: 2.6, lift: R(24), swing: R(5) };
export const clubs = () => { const q = [], n = 15, r = ESC.r, p = TAU/n; for (let i = 0; i < n; i++) { const a = i*p, o = (t, h) => q.push([h*cos(a+t), h*sin(a+t)]); // the wheel turns to the left: the front of the tooth leads
    o(-.30, r*.735); o(-.245, r*.74); o(-.19, r*.79); o(-.155, r*.86); o(-.135, r*.925); o(-.095, r*.985); o(0, r); o(-.012, r*.93); o(-.03, r*.85); o(-.04, r*.78); o(-.02, r*.745); o(.04, r*.735); } return q; };
// where everything stands for a swing of the balance: th is its angle, side which half of the beat we are in
const u = (a, b, x) => clamp((x-a)/(b-a));
export function beat(t) { // t in beats (five in a second): one tooth gets through in two beats
  const n = floor(t+.5), x = t-n, dir = n%2 ? -1 : 1, amp = R(268), th = amp*sin(PI*x), w = th/ESC.lift, k = clamp(w, -1, 1);
  const s = (k+1)/2, step = s < .16 ? -.03*sin(u(0, .16, s)*PI) : mix(0, .86, u(.16, .84, s))+.14*u(.84, .97, s);
  return { n, th: th*dir, fork: k*ESC.swing*dir, tooth: n-1+step }; }
