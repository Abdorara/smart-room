const { ease, prog, mix } = self.U, st = self.S.st, B = 60 / 104, tx = document.getElementById('tx'), { bq, wall, phone, order, paint, curBg, ST, P, slotY } = K;
const C = [0, 4, 8, 12, 16, 20, 23, 27].map(n => n * B); self.CUT = C; self.DUR = C[7]; self.passes = t => 8;
const E = [ // same taps as on the filmed page
  [C[1] + .36, 's0p', 'a1', 'orange', 'add'], [C[1] + .36 + B, 'a1p', 'a2', 'orange', 'add'], [C[1] + .36 + 2 * B, 'a2p', 'a3', 'orange', 'add'],
  [C[2] + .3, 'a3', 'p-green', 'green', 'paper'], [C[2] + .3 + 2 * B, 'p-green', 'p-blush', 'blush', 'paper'] ];
const MSG = 'For you, Mama', T0 = C[3] + .22, TS = .085; for (let i = 1; i <= MSG.length; i++) E.push([T0 + i * TS, 'm' + (i - 1), 'm' + i, i === 1 ? 'msg' : '', 'msg']);
E.push([C[4] + .42, 'm-press', 'm-end', 'order', 'order']);
const PAPER = { kraft: '#c08d55', blush: '#f39ab0', snow: '#f7f4ef', green: '#7fa98a' }, detail = (n, what) => ({ ...ST[n], what, colour: PAPER[ST[n].paper] });
const line = (y, px, cls, rows, t, a, b, col) => { if (t < a || t > b + .25) return ''; return `<div class="l ${cls}" style="top:${y}px;font-size:${px}px;color:${col}">` + rows.map((r, i) => { const k = a < 0 ? 1 : ease.o5(prog(t, a + i * .07, a + .42 + i * .07)), o = ease.s(prog(t, b, b + .18)); return `<span><i style="transform:translateY(${((1 - k) * 118 - o * 118).toFixed(2)}%)">${r}</i></span>`; }).join('') + '</div>'; };
let clock = -1, done = 0;
function sim(t) { // step the bouquet up to t with a fixed step, firing the taps on the way
  if (clock < 0 || t < clock - 1e-6) { bq.change(detail('s0', 'ready'), true); K.now = 0; for (let i = 0; i < 240; i++) bq.step(1 / 60); K.resetBg('#0f4d3a'); clock = 0; done = 0; }
  while (clock < t - 1e-6) { const d = Math.min(1 / 120, t - clock); clock += d; K.now = clock; while (done < E.length && E[done][0] <= clock) { const e = E[done++]; if (e[4] !== 'order') bq.change(detail(e[2], e[4])); } bq.step(d); }
}
const tag = (txt, t, a, b, col) => { if (t < a || t > b + .2) return ''; const k = ease.back(prog(t, a, a + .4), 1.5), o = ease.s(prog(t, b, b + .16)); return `<div class="tag" style="color:${col};transform:translateX(-50%) translateY(${((1 - Math.min(1, k)) * -60).toFixed(1)}px) rotate(-1.6deg) scale(${(Math.max(0, .6 + .4 * k) * (1 - o * .3)).toFixed(3)});opacity:${(Math.min(1, prog(t, a, a + .1)) * (1 - o)).toFixed(3)}">${txt}</div>`; };
const YEL = '#ffcf3f', PNK = '#f49bb1', GRN = '#8ccaa6', SKY = '#8fc7ea', DK = '#0c3f30', BUR = '#4a0d26';
self.at = t => {
  sim(t); let h = ''; order.visible = false; phone.visible = true; bq.holder.visible = true; phone.rotation.set(0, 0, 0); bq.tilt(0); st.keyDir.set(-.55, .34, 1); st.target.set(0, 0, 0); st.radius = 7; st.aperture = 0;
  // screen
  let last = 's0', touch = []; for (const e of E) { if (t >= e[0]) last = e[2]; else if (t > e[0] - .09 && /p$|press/.test(e[1])) last = e[1]; if (e[3] && t > e[0] - .3 && t < e[0] + .32) { const k = ease.o(prog(t, e[0] - .3, e[0] - .06)), o = 1 - prog(t, e[0] + .08, e[0] + .32), p = P[e[3]]; touch.push([p[0] + (1 - k) * 26, p[1] + (1 - k) * 40, mix(30, 21, ease.s(prog(t, e[0] - .1, e[0]))) + (1 - o) * 14, k * o]); } }
  const place = (s, z, y = 0, dx = 0) => { bq.holder.scale.setScalar(s); bq.holder.position.set(dx, slotY + y, z); };
  if (t < C[1]) { const k = prog(t, 0, C[1]), e = ease.s(k); wall.material.color.set(YEL);
    const d = ease.s(prog(t, -.12, 2.0)); bq.spin(-.35 + d * 6.283); touch = t < 2.05 ? [[mix(70, 330, d), 395, 22, Math.min(1, prog(t, 0, .12) * 1) * (1 - prog(t, 1.85, 2.05))]] : [];
    place(1.09, 1.75 + Math.sin(t * 2) * .05, -.02); scatter([[-2.95, 1.9, 1.7, 0], [3.0, -.2, 1.55, 1], [-2.75, -3.2, 1.5, 2], [2.9, 3.05, 1.45, 3.4], [2.75, -4.3, 1.7, 4]], [[-2.2, 4.2, 1.6, 1.1], [2.5, 1.0, 1.5, -1.2], [-2.4, -.9, 1.4, 2.2]]);
    look(mix(-3.4, 2.0, e), mix(.6, 1.4, e), mix(17.4, 16.8, e), .0, 1.86, .4, 32, mix(-.045, .03, e));
    h += line(252, 82, '', ['Build a bouquet you', 'can turn around'], t, -1, C[1] - .16, DK); }
  else if (t < C[2]) { const k = prog(t, C[1], C[2]), e = ease.io(prog(t, C[1] + .1, C[2] - .5)); wall.material.color.set(PNK); bq.spin(-.35 + (t - C[1]) * .35); place(1.0, 1.3, .62);
    scatter([[2.95, -2.7, 1.5, 1, 'orange'], [-3.0, -.6, 1.6, 2, 'garden'], [2.9, 2.2, 1.4, .4, 'white']], [[-2.3, 1.9, 1.5, 1.2], [2.4, .2, 1.3, -1.3]]);
    look(mix(2.4, -.4, e), mix(-2.4, .2, e), mix(12.4, 14.4, e), mix(.1, 0, e), mix(-.1, .9, e), mix(.1, .6, e), 32, mix(.06, 0, e));
    h += tag('Tap to add a flower', t, C[1] + .02, C[2] - .14, BUR); }
  else if (t < C[3]) { const k = prog(t, C[2], C[3]), e = ease.s(k); wall.material.color.set(GRN); bq.spin(.1 + ease.s(k) * 2.2); place(1.12, 1.5, .4);
    scatter([[-3.0, 2.9, 1.6, 1, 'red'], [3.0, 1.6, 1.5, 2, 'pink'], [-2.9, -2.5, 1.5, .4, 'orange']], [[2.4, -1.8, 1.5, -1.2]]);
    look(mix(-4.6, -1.0, e), mix(-2.6, -1.4, e), mix(12.6, 13.6, e), mix(-.1, 0, e), mix(.1, .25, e), .8, 32, mix(-.07, .0, e));
    h += tag('Change the paper', t, C[2] + .02, C[3] - .14, DK); }
  else if (t < C[4]) { const k = prog(t, C[3], C[4]), e = ease.io(prog(t, C[3] + .15, C[4] - .5)); wall.material.color.set(SKY); bq.spin(mix(.0, .28, e)); place(1.12, 1.5, .4);
    scatter([[3.0, 2.2, 1.6, 1, 'garden'], [-2.95, -1.6, 1.5, 2, 'white']], [[-2.3, 2.6, 1.5, 1.2]]); st.aperture = .05 * e; st.focus = mix(12, 7.6, e);
    look(mix(2.2, -.5, e), mix(-3.2, .9, e), mix(10.4, 9.4, e), mix(.35, -.36, e), mix(-1.0, 1.05, e), mix(.2, 1.6, e), 32, mix(.06, -.03, e));
    h += tag('Write the card', t, C[3] + .02, C[4] - .14, DK); }
  else if (t < C[5]) { const k = prog(t, C[4], C[5]), e = ease.s(k); wall.material.color.set(YEL); bq.spin(.28 + (t - C[4]) * .22); const f = ease.back(prog(t, C[4] + .5, C[4] + 1.12), .9), g = ease.o(prog(t, C[4] + .5, C[4] + 1.0));
    place(mix(1.12, .84, g), mix(1.35, 1.0, g), mix(.4, 1.5, g)); order.visible = t > C[4] + .48; order.scale.setScalar(Math.max(.02, mix(.12, .68, f))); order.position.set(mix(.8, .0, f), mix(-3.4, .02, f), mix(.2, 3.75, f)); order.rotation.set(mix(-.5, -.04, f), mix(.4, 0, f), mix(-.25, -.035, f));
    scatter([[-3.0, 1.2, 1.6, 1, 'pink'], [3.0, 2.8, 1.5, 2, 'red'], [2.95, -3.6, 1.6, .2, 'garden']], [[-2.4, 3.4, 1.5, 1.2]]);
    look(mix(2.8, -.7, e), mix(-2.4, .4, e), mix(12.0, 17.0, ease.io(prog(t, C[4] + .3, C[4] + 1.3))), 0, mix(-1.2, 1.7, ease.io(prog(t, C[4] + .3, C[4] + 1.3))), .4, 32, mix(.06, -.01, e));
    h += tag('The order writes itself', t, C[4] + .02, C[5] - .14, DK); }
  else if (t < C[6]) { const k = prog(t, C[5], C[6]), e = ease.s(k); wall.material.color.set(PNK); bq.holder.visible = false; const s = ease.io(prog(t, C[5] + .12, C[6] - .1)) * 2290;
    paint({ bg: '#fff', scroll: s }); scatter([[-3.05, 3.1, 1.6, 1, 'orange'], [3.0, .3, 1.6, 2, 'garden'], [-2.95, -2.3, 1.6, .2, 'red'], [2.9, -3.9, 1.5, 3, 'white']], [[2.4, 3.3, 1.6, -1.1], [-2.3, .3, 1.4, 1.3]]);
    look(mix(-5.6, -3.4, e), mix(-2.4, -1.4, e), mix(15.4, 15.0, e), 0, mix(1.95, 1.9, e), 0, 32, mix(-.1, -.05, e));
    h += line(262, 80, '', ['In English, French', 'and Arabic'], t, C[5] + .03, C[6] - .16, BUR); }
  else { const k = prog(t, C[6], C[7]), e = ease.o(k); wall.material.color.set(YEL); phone.visible = false; bq.spin(.5 + (t - C[6]) * .75); bq.holder.scale.setScalar(1.5); bq.holder.position.set(0, -2.2, 3.0); st.radius = 8.5;
    scatter([[-3.3, -4.9, 1.9, 1, 'garden'], [3.4, -5.1, 1.8, 2, 'orange']], []);
    look(mix(1.6, -.8, e), mix(1.4, 2.0, e), mix(17.0, 18.6, e), 0, 1.0, .6, 32, 0);
    h += line(258, 92, '', ['Want a website', 'like this?'], t, C[6] + .02, 99, DK) + line(486, 36, 's', ['Websites and design by Abdenour Ralmia'], t, C[6] + .22, 99, DK) + line(540, 25, 's', ['Bab Nouar is an invented shop. Photos: Adobe Stock'], t, C[6] + .32, 99, DK); }
  if (t < C[5] || t >= C[6]) paint({ bg: curBg(), a: last, touch });
  bq.sync(); tx.innerHTML = h;
};
self.timed = true; self.ready = true;
