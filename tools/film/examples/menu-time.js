const { ease, prog, mix, THREE } = self.U, B = 60 / 168 * 3, h2 = B / 2, tx = document.getElementById('tx'), st = self.S.st;
self.DUR = B * 8; self.passes = t => 8;
const lerp3 = (a, b, k) => a.map((v, i) => mix(v, b[i], k));
// camera stops: position, target, field of view
const C = [[0, [-.05, 1.75, 7.4], [-.05, 1.33, 0], 29], [B * .5, [-.05, 1.85, 7.6], [-.02, 1.33, 0], 29], [B * 2.4, [.05, 3.0, 13.3], [.0, 1.25, .2], 30], [B * 3.25, [.1, 3.0, 13.1], [.0, 1.12, .4], 30], [B * 4.6, [.45, 3.2, 7.2], [.35, .62, 1.2], 30], [B * 5.9, [-.45, 2.8, 6.9], [.1, .70, 1.2], 30], [B * 6.8, [.1, 3.2, 13.4], [.0, 1.72, .3], 30], [B * 8, [.0, 3.1, 13.1], [.0, 1.74, .3], 30]];
const word = (t, px, y, a, w0, w1) => { const k = ease.o5(prog(t, a, a + .55)), e = ease.back(prog(t, a, a + .75), 1.2); if (t < a) return ''; return `<div style="top:${y}px;font-size:${px}px;font-stretch:${mix(w0, w1, e).toFixed(1)}%;opacity:${prog(t, a, a + .08)};transform:scaleY(${mix(1.25, 1, k).toFixed(3)})">`; };
self.at = t => {
  // the menu opens one letter on each strong beat
  const O = i => ease.back(prog(t, h2 * (.55 + i) , h2 * (.55 + i) + .62), 1.15), closed = 1.46, cl = ease.io(prog(t, B * 5.9, B * 6.9)), open = [.74, .78, .76, .80, .76].map(o => mix(o, o + .04, cl)), f = open.map((o, i) => mix(closed, o, O(Math.max(0, i - 1)))), g = O(0), all = (O(0) + O(1) + O(2) + O(3)) / 4;
  fold(f, mix(mix(-.51, -1.82, ease.io(prog(t, h2 * .5, h2 * 4.4))), -1.74, cl), mix(0, -.95, all), mix(closed, .035, Math.min(1, g)));
  // the pizza slides in, then one slice is pulled until the strings snap
  const inn = ease.o5(prog(t, B * 2.45, B * 3.2)); PZ.G.position.set(mix(5.5, .40, inn), .06, 1.7); PZ.G.scale.setScalar(1.0); PZ.G.rotation.y = mix(1.4, 0, inn);
  pull(t, (c, g) => { const a = B * 3.55, k = prog(c, a, B * 4.5), e = k * k * (3 - 2 * k), m = ease.s(prog(c, B * 4.5, B * 5.95)), z = ease.back(prog(c, B * 6, B * 6 + .4), 1.6); g.set(-.62 * e - .46 * m - .05 * z, .40 * e + .30 * m + .06 * z, .26 * e + .12 * m); });
  let i = 0; while (i < C.length - 2 && t > C[i + 1][0]) i++; const a = C[i], b = C[i + 1], k = ease.s(prog(t, a[0], b[0])), p = lerp3(a[1], b[1], k), q = lerp3(a[2], b[2], k); look(...p, ...q, mix(a[3], b[3], k)); st.target.set(q[0], .8, .4); st.radius = 5.4;
  let h = ''; const w1 = word(t, 172, 262, B * 6.42, 50, 112); if (w1) h += w1 + 'Send me</div>'; const w2 = word(t, 172, 412, B * 6.62, 50, 82); if (w2) h += w2 + 'a message</div>';
  if (t > B * 6.9) h += `<div style="top:592px;font:500 34px Schibsted;opacity:${prog(t, B * 7.0, B * 7.2)}">Menu for Tira Tira, an invented pizzeria</div>`; tx.innerHTML = h; };
self.timed = self.ready = true;
