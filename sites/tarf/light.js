// A phone gets the picture of the computer and stays quick. All points while the picture rests, nearly all while it only
// breathes, and fewer only in the middle of a movement, where nobody can count them. Computers and films are not touched.
export const phone = !self.still && matchMedia('(pointer:coarse)').matches && Math.min(innerWidth, innerHeight) < 900;
const net = navigator.connection || {}, kept = k => { try { return +localStorage.getItem(k) || 0; } catch { return 0; } };
// a chip that was too slow even with the fewest points, in the last three days: it leaves out what costs most
export const weak = phone && ((navigator.deviceMemory || 8) <= 2 || Date.now()-kept('light-weak') < 2592e5);

const faint = () => { try { localStorage.setItem('light-weak', Date.now()); } catch {} later.splice(0).forEach(bare); };

// set(points) gives the picture its size, points for each css pixel
export function pace(set, { cap = 2, rest = 3 } = {}) {
  const real = Math.max(1, devicePixelRatio || 1), most = Math.sqrt(3e6/(innerWidth*innerHeight)), MOVE = [1, .88, .77, .67], CALM = [2.5, 2.25, 2, 1.75], REST = [1, 1, .87, .75], key = 'light:'+location.pathname;
  let lv = 0, mode = 2, prev = 0, lastDraw = 0, moved = 0, rested = 0, warm = 0, win = [], first = 0, good = 0, locked = false, heavy = 0; const fails = [0, 0, 0, 0]; try { lv = Math.min(3, +sessionStorage.getItem(key) || 0); } catch {}
  const dpr = () => Math.min(real, most, mode === 2 ? cap*MOVE[lv] : mode === 1 ? Math.max(cap*MOVE[lv], CALM[lv]) : rest*REST[lv]);
  const to = n => { lv = n; good = 0; set(dpr()); try { sessionStorage.setItem(key, lv); } catch {} }, go = m => { mode = m; win = []; set(dpr()); };
  function judge(t, d) { // slower than forty-five pictures a second: fewer points. Quick again for a while: more points, twice at most
    if (!warm) warm = t+1100; if (locked || t < warm) return; if (d > 160) { if (d < 1500 && ++heavy > 3) { heavy = 0; if (lv < 3) to(3); else faint(); } return; } heavy = 0; win.push(d); if (win.length < 18) return; win.sort((a, b) => a-b); const m = win.slice(0, 16).reduce((a, b) => a+b)/16; win = [];
    if (m > 22.5) { good = 0; if (!lv) first = m; if (lv < 3) { fails[lv]++; to(Math.min(3, lv+(m > 34 ? 2 : 1))); } else if (first && m > first*.92) { locked = true; to(0); } else if (m > 30) faint(); }
    else if (lv && m < 17.6 && ++good > 4 && fails[lv-1] < 2) to(lv-1);
  }
  return {
    get dpr() { return dpr(); }, get level() { return lv; }, get mode() { return mode; },
    // live: 2 something moves, 1 the picture only breathes, 0 nothing changes. true: draw now
    draw(t, live) {
      const d = t-prev; prev = t; if (live) rested = t;
      if (live === 2) { moved = t; if (mode !== 2) go(2); if (t-lastDraw < 12) return false; judge(t, t-lastDraw); lastDraw = t; return true; }
      if (live === 1) { if (mode !== 1 && t-moved > 320) { go(1); lastDraw = t; return true; } if (mode === 1) judge(t, d); if (t-lastDraw < (mode === 2 ? 12 : 30)) return false; lastDraw = t; return true; }
      if (!mode) return false; if (t-rested < 240) return t-rested < 60; go(0); lastDraw = t; return true;
    }
  };
}

// one light. The shadow is drawn again only when something has moved, and read nine times with a soft edge in place of
// twenty-five times (four on a weak chip). wide: how soft. Call it before the first picture
export function shadows(T, R, lamp, small = 1024, wide = 1) {
  const C = T.ShaderChunk, k = 'shadowmap_pars_fragment', a = 'shadow = texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z );', i = C[k].lastIndexOf(a), c = (x, y) => `texture2DCompare(shadowMap,(sC+vec2(${x}.,${y}.))*sT,shadowCoord.z)`, row = (w, y) => `sW${w}.y*(sW0.x*${c(-1, y)}+sW1.x*${c(0, y)}+sW2.x*${c(1, y)})`;
  if (i > 0) C[k] = C[k].slice(0, i)+(weak ? `vec2 sT = 1./shadowMapSize, sP = shadowCoord.xy*shadowMapSize-.5, sF = smoothstep(0., 1., fract(sP)), sB = (floor(sP)+.5)*sT;
    shadow = mix(mix(texture2DCompare(shadowMap, sB, shadowCoord.z), texture2DCompare(shadowMap, sB+vec2(sT.x, 0.), shadowCoord.z), sF.x), mix(texture2DCompare(shadowMap, sB+vec2(0., sT.y), shadowCoord.z), texture2DCompare(shadowMap, sB+sT, shadowCoord.z), sF.x), sF.y);`
    : `vec2 sT = ${wide.toFixed(2)}/shadowMapSize, sP = shadowCoord.xy/sT, sC = floor(sP)+.5, sF = sP-sC, sW0 = .5*(.5-sF)*(.5-sF), sW1 = .75-sF*sF, sW2 = .5*(.5+sF)*(.5+sF);
    shadow = ${row(0, -1)}+${row(1, 0)}+${row(2, 1)};`)+C[k].slice(i+a.length);
  lean(T); R.shadowMap.type = T.BasicShadowMap; if (lamp) { const s = weak ? small : Math.min(2048, lamp.shadow.mapSize.x); lamp.shadow.mapSize.set(s, s); } R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = true;
  let was = 0, n = 0;
  return { // every: draw the shadow only in each second or third picture
    look(root, every = 1, extra = 0) { let s = extra; root.traverseVisible(o => { if (!o.castShadow) return; const e = o.matrixWorld.elements; s += e[0]*1.3+e[1]*2.1+e[2]*3.7+e[4]*.7+e[5]*1.9+e[6]*2.3+e[8]*.9+e[12]*5.1+e[13]*7.3+e[14]*11.9+1; }); if (Math.abs(s-was) > 1e-4 && ++n >= every) { n = 0; was = s; R.shadowMap.needsUpdate = true; } }
  };
}

// only on a weak chip: the mirror of the room is read once in place of twice
export function lean(T) { if (!weak) return; const C = T.ShaderChunk, k = 'cube_uv_reflection_fragment'; C[k] = C[k].replace('float mipF = fract( mip );', 'mip = floor( mip+.5 ); float mipF = 0.;'); }

// only on a weak chip: no lacquer and no velvet, they are a second and a third set of reflections
const later = [], bare = root => root.traverse(o => { for (const m of [].concat(o.material || [])) if (m.isMeshPhysicalMaterial) { m.clearcoat = 0; m.sheen = 0; } });
export const plain = root => { if (weak) bare(root); else later.push(root); };

// pictures go to the chip one by one while nothing happens, not in the middle of a movement
const calm = f => (self.requestIdleCallback || (f => setTimeout(f, 60)))(f, { timeout: 400 });
export function upload(R, list) { const q = [...list], go = () => { const t = q.shift(); if (!t) return; if (t.image) R.initTexture(t); calm(go); }; go(); }

// the page opens with small pictures and gets the full ones as soon as they are here. list: [texture, address of the full picture]
export function finer(R, list, seen = () => {}, wait = 1200) {
  if (weak || net.saveData || /2g/.test(net.effectiveType || '')) return; const q = [...list], go = async () => { const e = q.shift(); if (!e) return; const [t, url] = e;
    try { const im = new Image(); im.crossOrigin = 'anonymous'; im.src = url; await im.decode(); await new Promise(calm); t.dispose(); t.image = im; t.needsUpdate = true; R.initTexture(t); if (!q.length) seen(); } catch {} setTimeout(go, 40); };
  setTimeout(go, wait);
}
