// A phone has a small graphics chip. The page draws fewer points while the picture moves and all of them when it rests,
// thirty pictures a second when it only breathes, and shadows only when something has moved. Computers are not touched.
export const phone = !self.still && matchMedia('(pointer:coarse)').matches && Math.min(innerWidth, innerHeight) < 900;

// set(points) gives the picture its size, points for each css pixel
export function pace(set, { cap = 1.5, rest = 2 } = {}) {
  const real = devicePixelRatio || 1, LV = [1, .84, .7, .58, .46]; let lv = 0, sharp = false, seen = 0, prev = 0, lastDraw = 0, rested = 0, win = [], first = 0, locked = false; try { lv = Math.min(4, +sessionStorage.getItem('light') || 0); } catch {}
  const dpr = () => sharp ? Math.min(real, lv > 2 ? cap : rest) : Math.min(real, cap)*LV[lv];
  function judge(d) { // too slow for forty pictures a second: fewer points. If that does not help, the chip is not the reason
    if (locked || d > 200) return; win.push(d); if (win.length < 12) return; const m = win.sort((a, b) => a-b)[6]; win = [];
    if (m > 24 && lv < LV.length-1) { if (!lv) first = m; if (lv === 2 && m > first*.92) { lv = 0; locked = true; } else lv++; set(dpr()); try { sessionStorage.setItem('light', lv); } catch {} }
  }
  return {
    get dpr() { return dpr(); }, get level() { return lv; },
    // live: 2 something moves, 1 the picture only breathes, 0 nothing changes. true: draw now
    draw(t, live) {
      const d = t-prev; prev = t; if (live) { rested = t; if (sharp) { sharp = false; set(dpr()); win = []; seen = 0; } }
      if (live === 2) { if (t-lastDraw < 12) return false; if (seen++ > 3) judge(d); lastDraw = t; return true; }
      seen = 0; if (live === 1) { if (t-lastDraw < 30) return false; lastDraw = t; return true; }
      if (sharp) return false; if (t-rested < 450) return t-rested < 60; sharp = true; set(dpr()); lastDraw = t; return true;
    }
  };
}

// one light, a smaller map, four readings with a soft edge in place of twenty-five. Call it before the first picture
export function shadows(T, R, lamp, size = 1024) {
  const C = T.ShaderChunk, k = 'shadowmap_pars_fragment', a = 'shadow = texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z );', i = C[k].lastIndexOf(a);
  if (i > 0) C[k] = C[k].slice(0, i)+`vec2 sT = 1./shadowMapSize, sP = shadowCoord.xy*shadowMapSize-.5, sF = smoothstep(0., 1., fract(sP)), sB = (floor(sP)+.5)*sT;
    shadow = mix(mix(texture2DCompare(shadowMap, sB, shadowCoord.z), texture2DCompare(shadowMap, sB+vec2(sT.x, 0.), shadowCoord.z), sF.x), mix(texture2DCompare(shadowMap, sB+vec2(0., sT.y), shadowCoord.z), texture2DCompare(shadowMap, sB+sT, shadowCoord.z), sF.x), sF.y);`+C[k].slice(i+a.length);
  lean(T); R.shadowMap.type = T.BasicShadowMap; if (lamp) lamp.shadow.mapSize.set(size, size); R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = true;
  let was = 0, n = 0;
  return { // every: draw the shadow only in each second or third picture
    look(root, every = 1, extra = 0) { let s = extra; root.traverseVisible(o => { if (!o.castShadow) return; const e = o.matrixWorld.elements; s += e[0]*1.3+e[1]*2.1+e[2]*3.7+e[4]*.7+e[5]*1.9+e[6]*2.3+e[8]*.9+e[12]*5.1+e[13]*7.3+e[14]*11.9+1; }); if (Math.abs(s-was) > 1e-4 && ++n >= every) { n = 0; was = s; R.shadowMap.needsUpdate = true; } }
  };
}

// the mirror of the room: one reading in place of two
export function lean(T) { const C = T.ShaderChunk, k = 'cube_uv_reflection_fragment'; C[k] = C[k].replace('float mipF = fract( mip );', 'mip = floor( mip+.5 ); float mipF = 0.;'); }

// lacquer and velvet are a second and a third set of reflections: leave them out
export const plain = root => root.traverse(o => { for (const m of [].concat(o.material || [])) if (m.isMeshPhysicalMaterial) { m.clearcoat = 0; m.sheen = 0; } });

// pictures go to the chip one by one while nothing happens, not in the middle of a movement
export function upload(R, list) { const q = [...list], go = () => { const t = q.shift(); if (!t) return; if (t.image) R.initTexture(t); (self.requestIdleCallback || (f => setTimeout(f, 60)))(go, { timeout: 400 }); }; go(); }
