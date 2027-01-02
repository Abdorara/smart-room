// Five bicycles as numbers. Every bike has the same parts with the same number of points, so one can turn into the other.
// Metres. x forward, y up, z to the right side of the rider, where the chain is. The middle between the two axles is x = 0.
const rad = d => d*Math.PI/180, add = (a, b, k = 1) => [a[0]+b[0]*k, a[1]+b[1]*k, (a[2] || 0)+(b[2] || 0)*k], mix = (a, b, k) => a.map((v, i) => v+((b[i] || 0)-v)*k);
const teeth = n => n*.0127/(2*Math.PI);

const BARS = {
  city: { p: [[0, 0, 0], [.012, 0, .03], [.040, .014, .09], [.034, .036, .17], [-.040, .046, .235], [-.120, .044, .262], [-.200, .040, .275]], g: [.72, 1], rg: .0165, hood: [[.022, .044, .20], [.030, .040, .212], [.034, .034, .222], [.030, .028, .232]], rh: [.007, .009, .008, .005], lev: [[.026, .036, .225], [-.010, .008, .262], [-.070, .000, .280], [-.125, .004, .284]] },
  drop: { p: [[0, 0, 0], [0, 0, .09], [0, 0, .178], [.045, 0, .200], [.083, -.034, .203], [.056, -.104, .208], [-.046, -.122, .214]], g: [.30, 1], rg: .0158, hood: [[.040, .002, .200], [.082, .012, .202], [.116, .030, .203], [.130, .054, .202]], rh: [.014, .0175, .0165, .009], lev: [[.118, .022, .204], [.128, -.028, .208], [.108, -.072, .213], [.088, -.098, .216]] },
  flare: { p: [[0, 0, 0], [0, .002, .09], [-.002, .004, .190], [.040, 0, .214], [.074, -.034, .222], [.048, -.098, .240], [-.050, -.114, .262]], g: [.30, 1], rg: .0165, hood: [[.036, .002, .214], [.076, .012, .217], [.110, .032, .218], [.124, .058, .216]], rh: [.014, .018, .017, .0095], lev: [[.112, .022, .219], [.121, -.026, .227], [.100, -.070, .237], [.080, -.096, .243]] },
  rise: { p: [[0, 0, 0], [0, .001, .045], [-.002, .014, .10], [-.006, .026, .17], [-.016, .029, .25], [-.029, .031, .32], [-.043, .033, .388]], g: [.66, 1], rg: .0168, hood: [[-.014, .029, .215], [.004, .024, .222], [.018, .018, .230], [.026, .012, .238]], rh: [.008, .012, .010, .006], lev: [[.022, .014, .238], [.040, .004, .262], [.046, -.002, .292], [.040, -.004, .322]] },
  kid: { p: [[0, 0, 0], [0, .006, .03], [-.006, .066, .085], [-.014, .122, .150], [-.032, .134, .200], [-.055, .137, .242], [-.078, .138, .282]], g: [.68, 1], rg: .0175, hood: [[-.026, .132, .175], [-.010, .126, .180], [.002, .120, .186], [.008, .114, .192]], rh: [.006, .009, .008, .005], lev: [[.004, .116, .192], [.016, .106, .212], [.010, .102, .238], [-.004, .102, .258]] }
};
// saddle from the back to the nose: half width, height of the top, thickness
const SEATS = {
  city: { L: .262, w: [.060, .096, .108, .104, .082, .054, .036, .028, .020], h: [.006, .012, .010, .002, -.004, -.005, -.004, -.004, -.010], t: [.030, .046, .050, .046, .040, .036, .032, .028, .018] },
  race: { L: .262, w: [.046, .070, .073, .064, .044, .028, .021, .019, .014], h: [.006, .008, .004, -.001, -.003, -.003, -.002, -.002, -.008], t: [.016, .026, .028, .028, .026, .024, .021, .019, .012] },
  kid: { L: .215, w: [.046, .070, .076, .069, .050, .034, .026, .024, .018], h: [.014, .016, .010, .001, -.004, -.004, -.003, -.004, -.012], t: [.026, .038, .042, .040, .034, .030, .027, .024, .016] }
};
export const BIKES = {
  houma: { R: .352, w: .044, knob: 0, rim: .022, cs: .455, drop: .062, sta: 70.5, stl: .47, hta: 69.5, htl: .175, reach: .385, stack: .610, rake: .058, sh: .690, tt: [.34, .50, -.030], ss: .80, tube: { tt: [.0165, .0165], dt: [.0175, .0175], st: [.0155, .0155], ht: .021, cs: [.011, .008], ss: [.0085, .007], fk: [.0135, .0085] }, fork: .0, bar: 'city', stem: [.030, .075, .020], seat: 'city', ring: 38, cog: 18, big: 28, n: 7, crank: .170, rotor: 0, cage: .055,
    tread: '#3a3632', side: '#f6ead0', rimC: '#d9dade', rimM: [1, .24], grip: '#7a4526', saddle: '#7a4526', metal: '#d4d6da', metalR: .22 },
  rih: { R: .338, w: .029, knob: 0, rim: .046, cs: .410, drop: .072, sta: 73.5, stl: .500, hta: 73, htl: .140, reach: .388, stack: .552, rake: .045, sh: .745, tt: [.93, .10, 0], ss: .84, tube: { tt: [.0165, .020], dt: [.0225, .0245], st: [.0165, .0165], ht: .0235, cs: [.0135, .009], ss: [.0085, .0065], fk: [.0165, .0085] }, fork: 0, bar: 'drop', stem: [.100, .012, .018], seat: 'race', ring: 50, cog: 17, big: 30, n: 11, crank: .172, rotor: .070, cage: .056,
    tread: '#2a2a2d', side: '#d3a06a', rimC: '#232529', rimM: [.1, .26], grip: '#f4efe6', saddle: '#1c1c1f', metal: '#34373d', metalR: .36 },
  jbel: { R: .370, w: .060, knob: 1, rim: .020, cs: .436, drop: .052, sta: 74, stl: .415, hta: 65.5, htl: .112, reach: .440, stack: .632, rake: .044, sh: .705, tt: [.90, .16, .012], ss: .78, tube: { tt: [.019, .0215], dt: [.0265, .0275], st: [.0175, .0175], ht: .026, cs: [.0135, .0105], ss: [.0095, .0085], fk: [.0235, .0205] }, fork: 1, bar: 'rise', stem: [.045, .020, .016], seat: 'race', ring: 32, cog: 21, big: 50, n: 12, crank: .172, rotor: .090, cage: .088,
    tread: '#29292c', side: '#303034', rimC: '#27292e', rimM: [.1, .32], grip: '#16161a', saddle: '#1a1a1d', metal: '#303238', metalR: .40 },
  trab: { R: .356, w: .045, knob: .45, rim: .030, cs: .430, drop: .074, sta: 73, stl: .495, hta: 70.5, htl: .150, reach: .394, stack: .590, rake: .051, sh: .740, tt: [.92, .12, 0], ss: .82, tube: { tt: [.017, .0195], dt: [.0215, .0235], st: [.0165, .0165], ht: .0235, cs: [.0135, .0095], ss: [.0090, .0070], fk: [.0180, .0100] }, fork: 0, bar: 'flare', stem: [.085, .016, .018], seat: 'race', ring: 40, cog: 19, big: 42, n: 11, crank: .172, rotor: .080, cage: .075,
    tread: '#2e2b29', side: '#dcae74', rimC: '#27292d', rimM: [.15, .3], grip: '#8a5230', saddle: '#8a5230', metal: '#36383e', metalR: .38 },
  sghir: { R: .254, w: .050, knob: .25, rim: .018, cs: .330, drop: .008, sta: 69, stl: .270, hta: 68.5, htl: .105, reach: .292, stack: .395, rake: .036, sh: .430, tt: [.80, .30, -.014], ss: .74, tube: { tt: [.0155, .0155], dt: [.0175, .0175], st: [.0150, .0150], ht: .0215, cs: [.0105, .008], ss: [.0085, .0075], fk: [.0135, .0100] }, fork: 0, bar: 'kid', stem: [.036, .060, .020], seat: 'kid', ring: 28, cog: 16, big: 16, n: 1, crank: .127, rotor: 0, cage: 0,
    tread: '#33312d', side: '#f3efe4', rimC: '#ffffff', rimM: [0, .3], grip: '#e6342a', saddle: '#e6342a', metal: '#dfe1e4', metalR: .2 }
};

// turns the numbers of one bike into points. lift: how much higher the saddle is than usual
export function shape(b, lift = 0) {
  const s = { b }, R = b.R, T = b.tube, yb = R-b.drop, rx = -Math.sqrt(b.cs*b.cs-b.drop*b.drop);
  const su = [-Math.cos(rad(b.sta)), Math.sin(rad(b.sta))], hd = [Math.cos(rad(b.hta)), -Math.sin(rad(b.hta))], hn = [Math.sin(rad(b.hta)), Math.cos(rad(b.hta))];
  let BB = [0, yb, 0]; const ht = add(BB, [b.reach, b.stack]), hb = add(ht, hd, b.htl), t = (hb[1]+b.rake*hn[1]-R)/-hd[1], F = add(add(hb, hd, t), hn, b.rake), sx = -(rx+F[0])/2;
  const mv = p => [p[0]+sx, p[1], p[2] || 0]; BB = mv(BB); const HT = mv(ht), HB = mv(hb), FA = mv(F), RA = [rx+sx, R, 0], ST = add(BB, su, b.stl);
  s.R = R; s.w = b.w; s.BB = BB; s.HT = HT; s.HB = HB; s.FA = FA; s.RA = RA; s.ST = ST; s.hd = hd; s.hn = hn; s.su = su;
  const P = s.p = {}, r = s.r = {}, tube = (n, pts, rr) => { P[n] = pts; r[n] = rr; }, line = (a, c, n = 4) => Array.from({ length: n }, (_, i) => mix(a, c, i/(n-1)));
  // main tubes
  const a = mix(BB, ST, b.tt[0]), c = mix(HT, HB, b.tt[1]), tt = line(a, c), up = [0, b.tt[2]]; tt[1] = add(tt[1], up); tt[2] = add(tt[2], up); tube('tt', tt, [T.tt[0], T.tt[0], T.tt[1], T.tt[1]]);
  tube('dt', line(BB, mix(HT, HB, .84)), [T.dt[0], T.dt[1], T.dt[1], T.dt[1]]); tube('st', line(BB, ST), [T.st[0], T.st[0], T.st[1], T.st[1]]); tube('ht', line(HT, HB), [T.ht, T.ht*.97, T.ht*.99, T.ht*1.06]);
  const zr = .066, sj = mix(BB, ST, b.ss);
  for (const k of [1, -1]) { const q = k > 0 ? 'R' : 'L', out = z => [0, 0, z*k];
    tube('cs'+q, [add(BB, [-.006, -.002, .020*k]), add(mix(BB, RA, .28), out(Math.max(.031, b.w/2+.010))), add(mix(BB, RA, .68), out(.058)), add(RA, out(zr))], [T.cs[0], T.cs[0], T.cs[1], T.cs[1]]);
    tube('ss'+q, [add(sj, out(.009)), add(mix(sj, RA, .22), out(Math.max(.027, b.w/2+.008))), add(mix(sj, RA, .66), out(.055)), add(RA, out(zr))], [T.ss[0], T.ss[0], T.ss[1], T.ss[1]]);
    const cr = add(HB, hd, .018), zf = Math.max(.040, b.w/2+.020), low = b.fork ? .44 : 0, at = (v, rk) => add(add(mix(cr, add(HB, hd, t), v), hn, b.rake*rk), out(zf+(.052-zf)*v));
    tube('fk'+q, [at(low, b.fork ? .85 : .05), at(Math.max(.34, low+.14), b.fork ? .9 : .10), at(.72, b.fork ? .95 : .42), add(FA, out(.054))], [T.fk[0], T.fk[0], (T.fk[0]+T.fk[1])/2, T.fk[1]]);
    tube('in'+q, b.fork ? [at(0, .80), at(.2, .82), at(.4, .84), at(.6, .88)] : [at(.1, .06), at(.2, .08), at(.3, .10), at(.4, .14)], Array(4).fill(b.fork ? .0175 : .002));
  }
  const zc = Math.max(.040, b.w/2+.020), cw = add(add(HB, hd, .016), hn, b.fork ? b.rake*.80 : .002); tube('crown', [[cw[0], cw[1]-.004, zc], add(cw, [0, .004, zc*.45]), add(cw, [0, .004, -zc*.45]), [cw[0], cw[1]-.004, -zc]], b.fork ? [.0235, .0235, .0235, .0235] : [T.fk[0], T.fk[0]*1.05, T.fk[0]*1.05, T.fk[0]]);
  // bars, stem, post
  const S = add(HT, hd, -b.stem[2]-.012), C = s.C = add(S, [b.stem[0], b.stem[1]]), B = BARS[b.bar]; tube('steer', line(add(HT, hd, .01), add(S, hd, -.012)), [.0172, .0172, .0172, .0165]); tube('stem', [add(S, [-.004, -.002]), mix(S, C, .35), mix(S, C, .7), add(C, [.004, 0])], [.0185, .0150, .0150, .0190]);
  tube('bar', [...B.p.slice(1).reverse().map(p => add(C, [p[0], p[1], -p[2]])), ...B.p.map(p => add(C, p))], Array(13).fill(0).map((_, i) => Math.abs(i-6) < 1.5 ? .0155 : .0115)); s.grip = B.g; s.rg = B.rg;
  for (const k of [1, -1]) { const q = k > 0 ? 'R' : 'L', f = p => add(C, [p[0], p[1], p[2]*k]); tube('hood'+q, B.hood.map(f), B.rh); tube('lev'+q, B.lev.map(f), [.0055, .0050, .0045, .0040]); }
  const Q = s.Q = add(BB, su, b.sh+lift-.052), se = SEATS[b.seat]; tube('post', line(add(ST, su, -.06), Q), [.0140, .0140, .0140, .0140]); s.seat = { o: add(Q, [.018, .052]), ...se };
  for (const k of [1, -1]) tube('rail'+(k > 0 ? 'R' : 'L'), [add(Q, [-.085, .032, .030*k]), add(Q, [-.040, .004, .022*k]), add(Q, [.045, .004, .022*k]), add(Q, [.120, .030, .010*k])], [.0035, .0035, .0035, .0035]);
  tube('clamp', line(add(Q, [-.022, .002]), add(Q, [.022, .002])), [.012, .0165, .0165, .012]); tube('collar', line(add(ST, su, -.020), add(ST, su, .002)), [T.st[0]*1.16, T.st[0]*1.2, T.st[0]*1.2, T.st[0]*1.12]); tube('shell', [add(BB, [0, 0, -.036]), add(BB, [0, 0, -.012]), add(BB, [0, 0, .012]), add(BB, [0, 0, .036])], Array(4).fill(Math.max(.0225, T.dt[0]*1.08)));
  // cables from the levers to the frame
  const h = B.hood, e = b.bar === 'drop' || b.bar === 'flare';
  for (const k of [1, -1]) { const q = k > 0 ? 'R' : 'L', o = e ? [.052, -.012, .196] : h[3]; tube('cab'+q, [add(C, [o[0], o[1], o[2]*k]), add(C, e ? [.075, -.040, .120*k] : [o[0]+.050, o[1]-.020, .110*k]), add(mix(HT, C, .45), [.070, -.030, .030*k]), add(mix(HT, HB, .55), [.030, 0, .024*k]), add(mix(HB, BB, .10), [0, .004, (T.dt[0]+.002)*k])], Array(5).fill(.0024)); }
  // drive
  s.ring = teeth(b.ring); s.cog = teeth(b.cog); s.big = teeth(b.big); s.crank = b.crank; const zch = .044, g = [RA[0]+.012, RA[1]-s.big-.024], n = [g[0]+.016, g[1]-b.cage]; s.pul = b.cage ? [g, n] : null; s.zc = zch;
  s.chain = belt(b.cage ? [[RA, s.cog, 1], [BB, s.ring, 1], [n, .0205, 1], [g, .0225, -1]] : [[RA, s.cog, 1], [BB, s.ring, 1]]);
  return s;
}

// a chain around wheels: [middle, radius, 1 inside the loop or -1 outside]
const N = 168;
function belt(w) {
  const seg = [], n = w.length; for (let i = 0; i < n; i++) { const [c1, r1, s1] = w[i], [c2, r2, s2] = w[(i+1)%n], dx = c2[0]-c1[0], dy = c2[1]-c1[1], L = Math.hypot(dx, dy), b = Math.atan2(dy, dx)+Math.asin((s2*r2-s1*r1)/L), nx = -Math.sin(b), ny = Math.cos(b); seg.push({ a: [c1[0]+nx*r1*s1, c1[1]+ny*r1*s1], b: [c2[0]+nx*r2*s2, c2[1]+ny*r2*s2], d: b }); }
  const pts = []; for (let i = 0; i < n; i++) { const A = seg[i], B = seg[(i+1)%n], [c, r, s] = w[(i+1)%n]; pts.push(A.a, A.b); let turn = A.d-B.d; turn = ((turn%(2*Math.PI))+2*Math.PI)%(2*Math.PI); if (s < 0) turn -= 2*Math.PI; if (Math.abs(turn) > 2*Math.PI-.02) turn = 0; const m = Math.ceil(Math.abs(turn)/.12), a0 = Math.atan2(A.b[1]-c[1], A.b[0]-c[0]); for (let j = 1; j < m; j++) pts.push([c[0]+Math.cos(a0-turn*j/m)*r, c[1]+Math.sin(a0-turn*j/m)*r]); }
  let len = 0; const at = [0]; for (let i = 1; i <= pts.length; i++) { const p = pts[i-1], q = pts[i%pts.length]; len += Math.hypot(q[0]-p[0], q[1]-p[1]); at.push(len); }
  const out = new Float32Array(N*2); let k = 0; for (let i = 0; i < N; i++) { const d = i/N*len; while (at[k+1] < d) k++; const p = pts[k], q = pts[(k+1)%pts.length], f = (d-at[k])/(at[k+1]-at[k] || 1); out[i*2] = p[0]+(q[0]-p[0])*f; out[i*2+1] = p[1]+(q[1]-p[1])*f; } return { p: out, len };
}
export const LINKS = N;
