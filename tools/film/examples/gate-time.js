const { ease, prog, mix } = self.U, st = self.S.st, B = 60 / 104, tx = document.getElementById('tx'), V3 = self.S.THREE.Vector3;
// text line with a masked rise
const line = (y, px, cls, rows, t, a, b) => { if (t < a || t > b + .3) return ''; return `<div class="l ${cls}" style="top:${y}px;font-size:${px}px">` + rows.map((r, i) => { const k = a < 0 ? 1 : ease.o5(prog(t, a + i * .09, a + .5 + i * .09)), o = ease.s(prog(t, b, b + .22)); return `<span><i style="transform:translateY(${((1 - k) * 118 - o * 118).toFixed(2)}%)">${r}</i></span>`; }).join('') + '</div>'; };
self.DUR = 16 * B;
const C = [0, 6 * B, 8 * B, 10 * B, 13 * B, 16 * B];
self.passes = t => t >= C[1] && t < C[3] ? 14 : 10;
self.at = t => {
  const open = ease.back(prog(t, 1.05, 2.35), .7), bloom = prog(t, 1.25, 2.75) * 1.1, pt = t - 1.4; let h = '';
  const kd = (x, y, z) => st.keyDir.set(x, y, z);
  st.aperture = 0; st.keyI = 2.6;
  if (t < C[1]) { // the closed door, light moves over it, it opens
    pose({ open, bloom, petals: pt, floorOn: ease.o(prog(t, 1.7, 2.3)), sway: t });
    const s = ease.io(prog(t, 0, 1.0)), k = ease.io(prog(t, .35, 2.5)); kd(mix(-1.25, -.55, s), mix(.8, .9, s), mix(.55, .8, s));
    look(mix(-1.9, .0, k), mix(1.7, 2.7, k), mix(12.2, 17.2, k), 0, mix(1.36, 1.55, k), 0, 21);
    h += line(264, 80, '', ['A flower box that', 'opens like a door'], t, -1, 3.0);
  } else if (t < C[2]) { const k = prog(t, C[1], C[2]), e = ease.s(k); pose({ petals: 9, sway: t }); kd(mix(.5, -.2, e), .85, 1); st.aperture = .035; st.focus = 3.9; look(mix(.1, .9, e), mix(1.25, 1.35, e), mix(4.1, 3.6, e), mix(-1.12, -.42, e), mix(1.12, 1.2, e), .1, 26); }
  else if (t < C[3]) { const k = prog(t, C[2], C[3]), e = ease.s(k); pose({ petals: 9, sway: t }); kd(mix(-.2, -.6, e), .85, 1); st.aperture = .035; st.focus = 3.9; look(mix(-.9, -.1, e), mix(1.35, 1.25, e), mix(3.6, 4.1, e), mix(.42, 1.14, e), mix(1.2, 1.12, e), .1, 26); }
  else { const k = ease.o(prog(t, C[3], C[5])), l = ease.s(prog(t, C[3], C[4] + .6)); pose({ petals: 9, sway: t }); kd(mix(1.1, -.4, l), mix(.7, .9, l), mix(.8, 1.0, l));
    look(mix(-5.4, .7, k), mix(1.6, 2.7, k), mix(15.4, 16.6, k), 0, mix(1.76, 1.8, k), 0, 21);
    h += line(264, 80, '', ['Packaging for', 'a flower shop'], t, C[3] + .05, C[4] - .12);
    h += line(258, 92, '', ['Send me', 'a message'], t, C[4] + .08, 99);
    h += line(488, 34, 's', ['Websites and design by Abdenour Ralmia'], t, C[4] + .3, 99) + line(540, 25, 's', ['Bab Nouar is an invented shop. Photos: Adobe Stock'], t, C[4] + .4, 99); }
  tx.innerHTML = h;
};
self.timed = true;
