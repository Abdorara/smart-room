PZ.G.position.set(.72, .06, 1.95); PZ.G.scale.setScalar(1.22);
const { mix } = self.U, f = [.42, .46, .44, .48, .44];
const wd = fold(f, -2.27, -.95, .035);
pull(1.15, (t, g) => { const k = Math.min(1, t / 1.0), e = k * k * (3 - 2 * k); g.set(-.78 * e, .50 * e, .34 * e); });
look(.05, 2.75, 12.0, .05, 1.0, .2, 26.4); self.S.st.aperture = 0;
self.passes = () => 24; self.at = () => {}; self.timed = self.ready = true;
