// The table, the sugar letters, the box and the sweets. Everything moves with tick(seconds), nothing moves by itself.
import { phone, weak, shadows, plain, upload, finer } from './light.js';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x-a)/(b-a)); return x*x*(3-2*x); }, mix = (a, b, t) => a+(b-a)*t;
const outBack = (x, k = 1.5) => 1+(k+1)*Math.pow(x-1, 3)+k*Math.pow(x-1, 2), inOut = x => x < .5 ? 4*x*x*x : 1-Math.pow(-2*x+2, 3)/2;
const seeded = s => () => (s = (s*16807)%2147483647)/2147483647;

export function makeBox(T, canvas, S, { still = false, fontA = 'Rakkas', max = 8192 } = {}) {
  const gl = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!still });
  gl.toneMapping = T.NeutralToneMapping; gl.toneMappingExposure = 1.02; gl.shadowMap.enabled = true; gl.shadowMap.type = T.PCFSoftShadowMap;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(24, 1, 5, 400), aniso = Math.min(weak ? 2 : 8, gl.capabilities.getMaxAnisotropy());
  // ---------- light: a small studio for the reflections, one lamp for the shadows
  { const e = new T.Scene(), add = (w, h, x, y, z, c, k) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); e.add(m); };
    e.add(new T.Mesh(new T.SphereGeometry(60, 24, 16), new T.MeshBasicMaterial({ color: '#8a7264', side: T.BackSide }))); add(26, 18, -18, 28, -16, '#fff3df', 7.5); add(60, 13, 6, 17, -34, '#ffe9cc', 3.1); add(6, 30, 32, 14, 4, '#ffe2c0', 4.2); add(34, 6, 0, 12, 32, '#fff', 2.4); add(18, 14, 10, 34, 10, '#fff', 1.9); add(70, 70, 0, -20, 0, '#4a322a', 1);
    const p = new T.PMREMGenerator(gl); scene.environment = p.fromScene(e, .02).texture; scene.environmentIntensity = .72; p.dispose(); }
  const sun = new T.DirectionalLight('#fff0d8', 3.1); sun.position.set(-20, 56, -15); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.bias = -.0004; sun.shadow.normalBias = .09; scene.add(sun, sun.target); const shade = phone ? shadows(T, gl, sun, 1024, 1.3) : null;
  // ---------- noise
  const NZ = (() => { const n = 256, d = new Uint8Array(n*n*4), r = seeded(77), oct = (k) => { const g = Array.from({ length: k*k }, r); return (x, y) => { const u = x/n*k, v = y/n*k, i = u|0, j = v|0, f = u-i, h = v-j, a = f*f*(3-2*f), b = h*h*(3-2*h), q = (p, s) => g[(s%k)*k+p%k]; return mix(mix(q(i, j), q(i+1, j), a), mix(q(i, j+1), q(i+1, j+1), a), b); }; }, o = [4, 8, 16, 32].map(oct), p = [64, 128].map(oct);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = (y*n+x)*4; d[i] = 255*cl((o[0](x, y)*.5+o[1](x, y)*.27+o[2](x, y)*.15+o[3](x, y)*.08-.5)*1.7+.5); d[i+1] = 255*(p[0](x, y)*.45+p[1](x, y)*.55); d[i+2] = 255*r(); d[i+3] = 255; }
    const t = new T.DataTexture(d, n, n); t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; return t; })();
  // ---------- the table with letters of icing sugar
  const black = new T.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); black.needsUpdate = true;
  const U = { uA: { value: new T.Color() }, uB: { value: new T.Color() }, uF: { value: 200 }, uC: { value: new T.Vector2() }, t0: { value: black }, t1: { value: black }, r0: { value: new T.Vector4(0, 0, 1, 1) }, r1: { value: new T.Vector4(0, 0, 1, 1) }, a0: { value: 0 }, a1: { value: 0 }, w0: { value: 0 }, uN: { value: NZ } };
  const table = new T.Mesh(new T.PlaneGeometry(300, 300).rotateX(-Math.PI/2), phone ? new T.MeshLambertMaterial() : new T.MeshStandardMaterial({ roughness: .94, metalness: 0, envMapIntensity: .62 })); table.receiveShadow = true; scene.add(table);
  table.material.onBeforeCompile = s => { Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvWP=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vWP; uniform vec3 uA,uB; uniform float uF,a0,a1,w0; uniform vec2 uC; uniform sampler2D t0,t1,uN; uniform vec4 r0,r1; float sgH; float sgC;
      vec2 at(vec2 q,vec4 r){return vec2((q.x-r.x)/r.z+.5,.5-(q.y-r.y)/r.w);}
      float sugar(sampler2D t,vec2 u,float a,float g,float gg,out float hh){ vec4 m=texture2D(t,u); if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)m=vec4(0.); float c=smoothstep(-.10,.16,m.r*1.32*a-(.12+.88*g)); float far=smoothstep(0.,.05,m.g*.20*a-(1.-gg)); hh=c*(.55+.45*smoothstep(.35,1.,m.r)); return max(c,far*.9); }
      vec3 bump(vec3 p,vec3 n,vec2 d){vec3 sx=dFdx(p),sy=dFdy(p),a=cross(sy,n),b=cross(n,sx);float e=dot(sx,a);vec3 g=sign(e)*(d.x*a+d.y*b);return normalize(abs(e)*n-g);}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      vec2 q=vWP.xz; float lo=texture2D(uN,q*.0131).r, g=.5, h0=0.,h1=0.,s0=0.,s1=0.;
      vec3 base=mix(uB,uA,smoothstep(uF-2.5,uF+2.5,length(q-uC)+(lo-.5)*16.)); base*=.955+.09*texture2D(uN,q*.11).g;
      vec2 n1=abs(at(q,r1)-.5); bool near=a1>.002&&max(n1.x,n1.y)<.5; if(a0>.002||near){ float b1=texture2D(uN,q*.052+.11).b; g=texture2D(uN,q*.047).g*.62+texture2D(uN,q*.021+.37).g*.38;
        if(a0>.002){vec2 wv=vec2(lo-.35,texture2D(uN,q*.017+.5).r-.62); s0=sugar(t0,at(q-vec2(9.,-5.)*w0*w0-wv*26.*w0,r0),a0,g,b1,h0);} if(near)s1=sugar(t1,at(q,r1),a1,g,b1,h1); }
      sgC=max(s0,s1); sgH=max(h0,h1)*(.42+.34*lo+.16*g); diffuseColor.rgb=mix(base,vec3(.955,.925,.885)*(.93+.10*g),sgC);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(roughness,.96,sgC);')
      .replace('#include <normal_fragment_maps>', 'normal=bump(-vViewPosition,normal,vec2(dFdx(sgH),dFdy(sgH))*.62);').replace('#include <aomap_fragment>', phone ? '#include <aomap_fragment>\nreflectedLight.indirectDiffuse += diffuseColor.rgb*vec3(.74,.70,.66)+.0125;' : '#include <aomap_fragment>'); };
  // ---------- materials
  const foil = new T.MeshPhysicalMaterial({ color: '#ffc861', metalness: 1, roughness: .34, side: T.DoubleSide }), card = new T.MeshPhysicalMaterial({ color: '#5a0716', roughness: .42, clearcoat: .35, clearcoatRoughness: .35, sheen: .2 }), felt = new T.MeshStandardMaterial({ color: '#2e030b', roughness: .95 });
  const satin = new T.MeshPhysicalMaterial({ color: '#f2b23a', metalness: .22, roughness: .40, sheen: .8, sheenRoughness: .4, sheenColor: '#ffe6b0', side: T.DoubleSide });
  if (phone) foil.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', T.ShaderChunk.lights_fragment_maps.replace('iblIrradiance += getIBLIrradiance( geometryNormal );', 'iblIrradiance += vec3(1.75,1.35,1.05);')); };
  // ---------- sweets
  const kinds = {}, tl = new T.TextureLoader(), base = new URL('.', import.meta.url);
  const pic = (u, s) => new Promise((ok, no) => tl.load(new URL(u, base).href, t => { t.anisotropy = aniso; if (s) t.colorSpace = T.SRGBColorSpace; ok(t); }, undefined, no));
  function load(k) {
    return kinds[k] ??= (async () => {
      const [b, map, rel] = await Promise.all([fetch(new URL(k+'.bin', base)).then(r => { if (!r.ok) throw Error(k); return r.arrayBuffer(); }), pic(k+(phone ? '-p' : '')+'.webp', 1), pic(k+(phone ? '-pn' : '-n')+'.webp')]); const [nv, ni] = new Uint32Array(b, 0, 2); let o = 8;
      const P = new Int16Array(b, o, nv*3); o += nv*6; const u16 = new Uint16Array(b.slice(o, o+nv*4)); o += nv*4; const I = new Uint16Array(b.slice(o, o+ni*2)); o += ni*2; const N = new Int8Array(b, o, nv*3), n4 = new Int8Array(nv*4), p = new Float32Array(nv*3); for (let i = 0; i < nv; i++) { n4[i*4] = N[i*3]; n4[i*4+1] = N[i*3+1]; n4[i*4+2] = N[i*3+2]; } for (let i = 0; i < nv*3; i++) p[i] = P[i]/32767*4;
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('normal', new T.BufferAttribute(n4, 4, true)); g.setAttribute('uv', new T.BufferAttribute(u16, 2, true)); g.setIndex(new T.BufferAttribute(I, 1)); g.computeBoundingSphere();
      const c = S[k].mat || {}, m = new T.MeshPhysicalMaterial({ map, normalMap: rel, roughness: 1, envMapIntensity: 1.3, ...c });
      m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <roughnessmap_fragment>', 'float roughnessFactor=roughness*texture2D(normalMap,vNormalMapUv).b;').replace('#include <normal_fragment_maps>', 'vec2 nq=texture2D(normalMap,vNormalMapUv).xy*2.-1.; vec3 mapN=vec3(nq,sqrt(max(.04,1.-dot(nq,nq)))); normal=normalize(tbn*mapN);'); };
      m.customProgramCacheKey = () => 'sweet'; if (phone) { plain(new T.Mesh(g, m)); upload(gl, [map, rel]); finer(gl, [[map, new URL(k+'.webp', base).href], [rel, new URL(k+'-n.webp', base).href]], () => { poke = time; }, 2500); } return kinds[k].v = { g, m };
    })();
  }
  const sweet = k => { const { g, m } = kinds[k].v, o = new T.Mesh(g, m); o.castShadow = o.receiveShadow = true; return o; };
  // ---------- the box
  const root = new T.Group(); scene.add(root); let cols = 4, rows = 3, BW = 1, BD = 1; const CELL = 5.05, WALL = .42, BH = 3.35, LH = 2.65; let box = null, lid = null, cups = null, rib = null, spot = [];
  const rr = (w, d, r, P = T.Shape) => { const s = new P(), x = w/2, y = d/2; s.moveTo(-x+r, -y); s.lineTo(x-r, -y); s.quadraticCurveTo(x, -y, x, -y+r); s.lineTo(x, y-r); s.quadraticCurveTo(x, y, x-r, y); s.lineTo(-x+r, y); s.quadraticCurveTo(-x, y, -x, y-r); s.lineTo(-x, -y+r); s.quadraticCurveTo(-x, -y, -x+r, -y); return s; };
  const ring = (w, d, t, h, r, y) => { const s = rr(w, d, r); s.holes.push(rr(w-2*t, d-2*t, Math.max(.05, r-t), T.Path)); return new T.ExtrudeGeometry(s, { depth: h, bevelEnabled: false, curveSegments: 6 }).rotateX(-Math.PI/2).translate(0, y, 0); };
  const M = (g, m, c = true, r = true) => { const o = new T.Mesh(g, m); o.castShadow = c; o.receiveShadow = r; return o; };
  function cupGeo() {
    const A = 44*4, R = 9, p = [], ix = []; for (let i = 0; i <= R; i++) { const t = i/R; for (let j = 0; j <= A; j++) { const a = j/A*Math.PI*2, f = Math.cos(a*44), r = 1.80+.62*Math.pow(t, .9)+f*(.035+.075*t), y = .06+1.55*t+(i === R ? .05*Math.cos(a*5+1)+.03*Math.cos(a*11) : 0); p.push(r*Math.cos(a), y, r*Math.sin(a)); } }
    for (let i = 0; i < R; i++) for (let j = 0; j < A; j++) { const a = i*(A+1)+j, b = a+1, c = a+A+1; ix.push(a, c, b, b, c, c+1); } const n = p.length/3; p.push(0, .06, 0); for (let j = 0; j < A; j++) ix.push(n, j, j+1);
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); return g;
  }
  const cupG = cupGeo();
  // gold print on the lid: border, eight-pointed stars, the shop and the name
  let lidC, lidX, mrC, mrX, lidT, mrT, forWhom = '', shop = 'Sniwa';
  function print() {
    const w = lidC.width, h = lidC.height, u = w/1024*(BW > BD ? 1 : 1.28), g = lidX, f = mrX; g.fillStyle = '#5a0716'; g.fillRect(0, 0, w, h); f.fillStyle = 'rgb(0,108,0)'; f.fillRect(0, 0, w, h);
    const both = fn => { g.strokeStyle = g.fillStyle = '#ffc95f'; f.strokeStyle = f.fillStyle = 'rgb(255,84,255)'; fn(g); fn(f); };
    const star = (c, x, y, r) => { c.beginPath(); for (let i = 0; i <= 16; i++) { const a = i*Math.PI/8, q = i%2 ? r*.765 : r; c[i ? 'lineTo' : 'moveTo'](x+q*Math.cos(a), y+q*Math.sin(a)); } c.stroke(); };
    both(c => { const b = 26*u, s = 58*u; c.lineJoin = 'round'; c.lineWidth = 5*u; c.strokeRect(b, b, w-2*b, h-2*b); c.lineWidth = 2.5*u; const i = b+s+9*u; c.strokeRect(i, i, w-2*i, h-2*i); c.strokeRect(b+9*u, b+9*u, w-2*b-18*u, h-2*b-18*u);
      const nx = Math.round((w-2*b-s)/s), ny = Math.round((h-2*b-s)/s), sx = (w-2*b-s-9*u)/nx, sy = (h-2*b-s-9*u)/ny, x0 = b+(s+9*u)/2, r = 21*u; c.lineWidth = 3*u; const pt = (x, y) => { star(c, x, y, r); star(c, x, y, r*.46); c.beginPath(); c.arc(x, y, 3.4*u, 0, 7); c.fill(); };
      for (let k = 0; k <= nx; k++) { pt(x0+k*sx, x0); pt(x0+k*sx, h-x0); } for (let k = 1; k < ny; k++) { pt(x0, x0+k*sy); pt(w-x0, x0+k*sy); } c.lineWidth = 2*u; for (let k = 0; k < nx; k++) for (const y of [x0, h-x0]) { c.beginPath(); c.moveTo(x0+k*sx+r, y); c.lineTo(x0+(k+1)*sx-r, y); c.stroke(); } for (let k = 0; k < ny; k++) for (const x of [x0, w-x0]) { c.beginPath(); c.moveTo(x, x0+k*sy+r); c.lineTo(x, x0+(k+1)*sy-r); c.stroke(); }
      c.textAlign = 'center'; c.textBaseline = 'alphabetic'; const wide = BW > BD, cx = wide ? w*.645 : w*.60, cy = wide ? h*.40 : h*.34, room = wide ? w*.44 : w*.50; const fit = (t, z) => { c.font = `${z}px ${fontA}`; const m = c.measureText(t).width; return m > room ? z*room/m : z; };
      if (forWhom) { const z = fit(forWhom, 170*u); c.font = `${z}px ${fontA}`; c.fillText(forWhom, cx, cy+z*.22); c.font = `${46*u}px ${fontA}`; c.fillText(shop, cx, h-150*u); } else { const z = fit(shop, 210*u); c.font = `${z}px ${fontA}`; c.fillText(shop, cx, cy+z*.24); } });
    lidT.needsUpdate = mrT.needsUpdate = true;
  }
  const strip = (n) => { const g = new T.BufferGeometry(), ix = [], K = 7; g.setAttribute('position', new T.BufferAttribute(new Float32Array((n+1)*K*3), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array((n+1)*K*3), 3)); for (let i = 0; i < n; i++) for (let j = 0; j < K-1; j++) { const a = i*K+j; ix.push(a, a+K, a+1, a+1, a+K, a+K+1); } g.setIndex(ix); g.userData = { n, K }; return g; };
  // point(s) gives the middle of the ribbon, side(s) its direction across, w(s) its width, c(s) how much it is rounded
  const lay = (g, point, side, w, c = () => .06) => { const { n, K } = g.userData, p = g.attributes.position.array, a = new T.Vector3(), b = new T.Vector3(), d = new T.Vector3(), s = new T.Vector3(), up = new T.Vector3(); let o = 0; for (let i = 0; i <= n; i++) { const t = i/n; point(t, a); point(Math.min(1, t+.004), b); point(Math.max(0, t-.004), d); b.sub(d).normalize(); side(t, s); up.crossVectors(b, s).normalize(); const ww = w(t), cc = c(t); for (let j = 0; j < K; j++) { const e = j/(K-1)*2-1; p[o++] = a.x+s.x*e*ww/2+up.x*cc*(1-e*e)*ww; p[o++] = a.y+s.y*e*ww/2+up.y*cc*(1-e*e)*ww; p[o++] = a.z+s.z*e*ww/2+up.z*cc*(1-e*e)*ww; } } g.attributes.position.needsUpdate = true; g.computeVertexNormals(); g.computeBoundingSphere(); };
  function build(portrait) {
    if (box) { root.remove(box, lid, cups); [box, lid].forEach(o => o.traverse(x => x.geometry && x.geometry.dispose())); }
    cols = portrait ? 3 : 4; rows = portrait ? 4 : 3; BW = cols*CELL+.35+2*WALL; BD = rows*CELL+.35+2*WALL; box = new T.Group(); lid = new T.Group(); root.add(box, lid);
    box.add(M(ring(BW, BD, WALL, BH, .5, 0), card), M(ring(BW+.02, BD+.02, WALL+.02, .05, .5, BH), foil, false)); const fl = M(new T.PlaneGeometry(BW-.2, BD-.2).rotateX(-Math.PI/2).translate(0, .14, 0), felt, false); box.add(fl);
    cups = new T.InstancedMesh(cupG, foil, cols*rows); cups.castShadow = cups.receiveShadow = true; box.add(cups); spot = []; for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) spot.push([(c-(cols-1)/2)*CELL, (r-(rows-1)/2)*CELL]); shake.length = 0; spot.forEach((_, i) => { shake[i] = 0; cup(i); });
    const LW = BW+.55, LD = BD+.55, y0 = -LH+.2; lid.add(M(ring(LW, LD, .24, LH-.2, .62, y0), card)); lid.add(M(new T.ExtrudeGeometry(rr(LW-.16, LD-.16, .55), { depth: .16, bevelSize: .08, bevelThickness: .08, bevelSegments: 3, curveSegments: 6 }).rotateX(-Math.PI/2).translate(0, .08, 0), card)); lid.add(M(ring(LW+.03, LD+.03, .05, .10, .62, y0), foil, false));
    const k = 1024/Math.max(LW, LD)*(weak ? 1 : 1.5); lidC = document.createElement('canvas'); mrC = document.createElement('canvas'); lidC.width = mrC.width = Math.round(LW*k); lidC.height = mrC.height = Math.round(LD*k); lidX = lidC.getContext('2d'); mrX = mrC.getContext('2d'); lidT?.dispose(); mrT?.dispose(); lidT = new T.CanvasTexture(lidC); lidT.colorSpace = T.SRGBColorSpace; mrT = new T.CanvasTexture(mrC); lidT.anisotropy = mrT.anisotropy = aniso;
    const g = new T.ShapeGeometry(rr(LW-.2, LD-.2, .5), 6), P = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < P.count; i++) uv.setXY(i, P.getX(i)/LW+.5, P.getY(i)/LD+.5); g.rotateX(-Math.PI/2).translate(0, .325, 0); const top = M(g, new T.MeshPhysicalMaterial({ map: lidT, metalnessMap: mrT, roughnessMap: mrT, bumpMap: mrT, bumpScale: 1.6, metalness: 1, roughness: 1, clearcoat: .22, clearcoatRoughness: .3 }), false); lid.add(top); print();
    // ribbon
    rib = new T.Group(); lid.add(rib); const wide = BW > BD, X = wide ? -LW*.29 : -LW*.24, Z = LD*.19, w = 2.0, top0 = .36, X2 = LW/2+.05, Z2 = LD/2+.05, dn = -LH-.75, path = (a, dir) => { const L = [[-a, dn], [-a, top0-.25], [-a+.25, top0], [a-.25, top0], [a, top0-.25], [a, dn]], q = L.map((p, i) => i ? Math.hypot(p[0]-L[i-1][0], p[1]-L[i-1][1]) : 0), s = q.reduce((r, v) => [...r, (r.at(-1) || 0)+v], []); return (t, o) => { let d = t*s.at(-1), i = 1; while (i < L.length-1 && d > s[i]) i++; const f = cl((d-s[i-1])/(q[i] || 1)), x = mix(L[i-1][0], L[i][0], f), y = mix(L[i-1][1], L[i][1], f); dir ? o.set(X, y, -x) : o.set(x, y, Z); }; };
    const b1 = strip(90), b2 = strip(90); lay(b1, path(X2, 0), (t, s) => s.set(0, 0, 1), () => w, () => .012); lay(b2, path(Z2, 1), (t, s) => s.set(1, 0, 0), () => w, () => .012); b2.translate(0, .012, 0); const m1 = M(b1, satin), m2 = M(b2, satin); rib.add(m1, m2);
    const bow = new T.Group(); bow.position.set(X, top0+.05, Z); rib.add(bow); const lp = [0, 1].map(() => M(strip(64), satin)), tails = [0, 1].map(() => M(strip(40), satin)), knot = M(new T.SphereGeometry(1, 24, 16), satin); knot.scale.set(.78, .52, .92); knot.position.y = .5; bow.add(...lp, ...tails, knot);
    rib.userData = { m1, m2, bow, lp, tails, knot, last: -1 }; ribbon(0, true); if (phone) plain(root);
  }
  function ribbon(t, force) { // 0 nothing, .55 both bands lie, 1 the bow is open
    const r = rib.userData; if (!force && Math.abs(t-r.last) < 1e-4) return; r.last = t; rib.visible = t > .001; const n1 = r.m1.geometry.index.count, a = ss(0, .38, t), b = ss(.18, .56, t), o = t < .5 ? 0 : outBack(cl((t-.5)/.5), 1.2); r.m1.geometry.setDrawRange(0, Math.floor(a*90)*36); r.m2.geometry.setDrawRange(0, Math.floor(b*90)*36); r.bow.visible = o > .01; if (!r.bow.visible) return; r.knot.scale.set(.78*cl(o*2), .52*cl(o*2), .92*cl(o*2));
    r.lp.forEach((m, i) => { const s = i ? -1 : 1, yaw = s > 0 ? -.42 : Math.PI-.10, L = 4.7*o+.01, h = 2.5*o, cx = Math.cos(yaw), sz = Math.sin(yaw); lay(m.geometry, (u, p) => { const f = u*Math.PI*2, x = L/2*(1-Math.cos(f)), y = .5+h*.5*Math.sin(f)*(.55+.45*x/L)+h*.34*Math.pow(x/L, 1.4)+.10*Math.sin(u*9+i); p.set(cx*x, y, sz*x); }, (u, v) => { const k = .22*Math.sin(u*Math.PI*2); v.set(-sz, k, cx).normalize(); }, u => .75+1.75*Math.pow(Math.sin(u*Math.PI), .7), u => .10*Math.cos(u*6)); });
    r.tails.forEach((m, i) => { const yaw = i ? 2.18 : .92, L = (i ? 4.6 : 5.2)*cl(o)+.01, cx = Math.cos(yaw), sz = Math.sin(yaw); lay(m.geometry, (u, p) => { const x = u*L; p.set(cx*x-sz*.35*Math.sin(u*3.4), .46*(1-u)+.10+.30*Math.sin(u*Math.PI*1.9)*Math.sin(u*Math.PI*1.9)*(1-u*.4), sz*x+cx*.35*Math.sin(u*3.4)); }, (u, v) => v.set(-sz, .10*Math.sin(u*7), cx).normalize(), u => .8+1.1*ss(0, .4, u), () => .05); });
  }
  // ---------- dust and falling sugar
  const mkDust = (n, size) => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(n*3).fill(-99), 3)); g.setAttribute('a', new T.BufferAttribute(new Float32Array(n), 1)); const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { px: { value: 1 }, sz: { value: size } }, vertexShader: 'attribute float a;varying float v;uniform float px,sz;void main(){v=a;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=sz*px/-p.z;}', fragmentShader: 'varying float v;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(1.,.97,.93,v*smoothstep(.5,.15,d));if(gl_FragColor.a<.01)discard;}' }); const p = new T.Points(g, m); p.frustumCulled = false; scene.add(p); return { g, m, n, list: [], i: 0 }; };
  const puff = mkDust(260, .34), rain = mkDust(700, .17), rnd = seeded(4242);
  const dust = (x, y, z, n = 14, v = 1) => { for (let i = 0; i < n; i++) { const a = rnd()*6.28, s = (2+rnd()*5)*v; puff.list.push({ x: x+Math.cos(a)*1.6, y, z: z+Math.sin(a)*1.6, vx: Math.cos(a)*s, vy: 3+rnd()*7*v, vz: Math.sin(a)*s, t: 0, l: .45+rnd()*.5 }); } while (puff.list.length > puff.n) puff.list.shift(); };
  const flow = (d, dt) => { const p = d.g.attributes.position.array, a = d.g.attributes.a.array; d.list = d.list.filter(q => (q.t += dt) < q.l); for (let i = 0; i < d.n; i++) { const q = d.list[i]; if (!q) { a[i] = 0; p[i*3+1] = -99; continue; } if (q.t > 0) { q.vy -= q.g ?? 26*dt; q.x += q.vx*dt; q.y += q.vy*dt; q.z += q.vz*dt; } if (q.y < .05) { q.y = .05; q.vy *= -.1; q.vx *= .7; q.vz *= .7; } p[i*3] = q.x; p[i*3+1] = q.t > 0 ? q.y : -99; p[i*3+2] = q.z; a[i] = (q.b || .9)*(1-ss(.6, 1, q.t/q.l)); } d.g.attributes.position.needsUpdate = d.g.attributes.a.needsUpdate = true; };
  // ---------- words of sugar
  const words = { old: null, now: null, tO: 9, tN: 9 }; let rect = [0, -13, 46, 14];
  const kept = {}; function writeWord(txt) { return kept[txt] ??= makeWord(txt); }
  function makeWord(txt) {
    const w = weak ? 1024 : phone ? 1536 : 2048, k2 = w/2048, c = document.createElement('canvas'), x = c.getContext('2d'), F = `${fontA}`; let z = 600; x.font = `${z}px ${F}`; let m = x.measureText(txt), tw = m.actualBoundingBoxLeft+m.actualBoundingBoxRight, th = m.actualBoundingBoxAscent+m.actualBoundingBoxDescent; const pad = 110*k2, k = (w-2*pad)/tw; z *= k; th *= k; c.width = w; c.height = Math.round(th+2*pad); x.fillStyle = '#000'; x.fillRect(0, 0, w, c.height); x.font = `${z}px ${F}`; m = x.measureText(txt); const px = pad+m.actualBoundingBoxLeft, py = pad+m.actualBoundingBoxAscent; x.globalCompositeOperation = 'lighter';
    x.shadowOffsetX = 9000; x.shadowColor = '#f00'; x.shadowBlur = 16*k2; x.fillStyle = '#000'; x.fillText(txt, px-9000, py); x.shadowColor = '#0f0'; x.shadowBlur = 130*k2; x.fillText(txt, px-9000, py); const t = new T.CanvasTexture(c); t.anisotropy = aniso; t.wrapS = t.wrapT = T.ClampToEdgeWrapping;
    // where grains may fall
    const s = document.createElement('canvas'); s.width = 160; s.height = Math.max(8, Math.round(160*c.height/w)); const sx = s.getContext('2d', { willReadFrequently: true }); sx.drawImage(c, 0, 0, s.width, s.height); const d = sx.getImageData(0, 0, s.width, s.height).data, spots = []; for (let i = 0; i < d.length; i += 4) if (d[i] > 120) spots.push([(i/4%s.width+.5)/s.width-.5, (Math.floor(i/4/s.width)+.5)/s.height-.5]); return { t, r: c.height/w, spots };
  }
  function place(w) { const [x, z, W, H] = rect; let ww = W, hh = W*w.r*view.lift; if (hh > H) { ww *= H/hh; hh = H; } return new T.Vector4(x, z, ww, hh); }
  function word(txt, col, at, slot = 1) { rect = slot > 1 ? view.word2 : view.word; words.slot = slot;
    const same = words.now && words.now.txt === txt; if (!same) { words.old = words.now; words.tO = 0; if (words.old) { U.t0.value = words.old.t; U.r0.value.copy(U.r1.value); words.from = U.a1.value; } const n = { ...writeWord(txt), txt }; words.now = n; U.t1.value = n.t; U.r1.value.copy(place(n)); words.tN = still === 'cut' ? 9 : 0; U.a1.value = 0;
      if (n.spots.length) for (let i = 0; i < 420; i++) { const s = n.spots[rnd()*n.spots.length|0], v = U.r1.value; rain.list.push({ x: v.x+s[0]*v.z+rnd()*.4, y: 9+rnd()*7, z: v.y+s[1]*v.w+rnd()*.4, vx: 0, vy: -14-rnd()*9, vz: 0, t: -rnd()*.75, l: .85, b: .85 }); } while (rain.list.length > rain.n) rain.list.shift(); }
    if (col) { const c = new T.Color(col); if (!U.uB.value.equals(c) || !flood.on) { U.uA.value.copy(flood.on ? U.uB.value : c); U.uB.value.copy(c); U.uC.value.set(...(at || [0, 0])); flood.t = flood.on ? 0 : 9; flood.on = true; } }
  }
  const flood = { t: 9, on: false };
  // ---------- pieces: flights and landings
  const cell = [], shake = [], hand = new T.Group(); scene.add(hand); let held = null, heldK = null, handT = 9, next = null, kick = 0; const q0 = new T.Quaternion(), q1 = new T.Quaternion(), e0 = new T.Euler(), v0 = new T.Vector3(), mx = new T.Matrix4(), one = new T.Vector3(1, 1, 1);
  const turnOf = i => ((i*2654435761>>>0)%1000/1000-.5);
  function cup(i) { const s = shake[i], a = 1+s*.10; mx.compose(v0.set(spot[i][0], .12, spot[i][1]), q0.setFromEuler(e0.set(0, turnOf(i)*2, 0)), new T.Vector3(a, 1-s*.16, a)); cups.setMatrixAt(i, mx); cups.instanceMatrix.needsUpdate = true; }
  const home = (i, k, p, q) => { const s = S[k]; p.set(spot[i][0], .42, spot[i][1]); q.setFromEuler(e0.set(0, (s.yaw || 0)+turnOf(i+3)*(s.loose ?? .5), 0)); return s.fit || .95; };
  function hold(k) { if (heldK === k && held) return; next = k; if (!held) lift(); else if (handT > .25) handT = -.16; }
  function lift() { if (held) hand.remove(held); held = null; heldK = next; if (!next || !kinds[next]?.v) return; held = sweet(next); hand.add(held); handT = 0; }
  const live = o => { if (!o.mesh.parent) root.add(o.mesh); };
  function put(i, k, quick) {
    if (cell[i]) { cell[i].dead = true; root.remove(cell[i].mesh); } const o = { k, i, t: quick ? 9 : 0, mesh: sweet(k), from: new T.Vector3(), fq: new T.Quaternion(), fs: 2, land: quick }; cell[i] = o; const s = home(i, k, v0, q1); o.s = s;
    if (!quick) { root.worldToLocal(o.from.copy(hand.position)); if (held && heldK === k && handT > .1) { o.fq.copy(held.quaternion); o.fs = hand.scale.x*held.scale.x*(S[k].big || 1); } else { o.from.y += 5; o.fs = view.big*.8; } if (held) { hand.remove(held); held = null; heldK = null; } handT = 9; }
    live(o); pose(o, 0); return o;
  }
  function take(i, quick) { const o = cell[i]; if (!o) return; cell[i] = null; if (quick) { root.remove(o.mesh); return; } o.out = 0; gone.push(o); } const gone = [];
  function pose(o, dt) {
    const m = o.mesh, s = home(o.i, o.k, v0, q1); if (o.out !== undefined) { o.out += dt; const u = cl(o.out/.34), e = u*u; m.position.set(v0.x, v0.y+e*17, v0.z-e*4); m.scale.setScalar(s*(1-ss(.5, 1, u))); return; }
    o.t += dt; const D = .50, u = cl(o.t/D); if (u < 1) { const e = u*u*(1.6-.6*u), hop = Math.sin(Math.PI*u)*2.2*(1-u); m.position.lerpVectors(o.from, v0, ss(0, 1, u)*.45+e*.55); m.position.y = mix(o.from.y, v0.y, e)+hop; m.quaternion.slerpQuaternions(o.fq, q1, ss(.1, .9, u)); m.scale.setScalar(mix(o.fs, s, ss(0, .85, u))); return; }
    if (!o.land) { o.land = true; shake[o.i] = 1; kick = Math.min(1, kick+.7); const w = root.localToWorld(v0.clone()); dust(w.x, 2.2, w.z, 16); api.onland?.(o.i, o.k); cell.forEach((n, j) => { if (n && n !== o && n.land) { const d = Math.hypot(spot[j][0]-spot[o.i][0], spot[j][1]-spot[o.i][1]); if (d < CELL*1.6) n.hop = .22; } }); }
    const a = o.t-D, sq = Math.exp(-a*11)*Math.cos(a*34)*.20; if (o.hop > 0) o.hop -= dt; const hp = o.hop > 0 ? Math.sin(Math.PI*(1-o.hop/.22))*.34 : 0; m.position.set(v0.x, v0.y+hp, v0.z); m.quaternion.copy(q1); m.scale.set(s*(1+sq*.5), s*(1-sq), s*(1+sq*.5));
  }
  // ---------- closing: 0 open, 1 the lid lies, 2 ribbon and bow
  let shut = 0, shutTo = 0, thud = false, nameT = 9;
  const LIDT = 1, RIBT = 1.05;
  function lidPose() { const u = cl(shut), top = BH+.02+.0; const e = u < 1 ? 1-Math.pow(1-u, 2.2) : 1, air = ss(.62, 1, u); lid.visible = u > .004; lid.position.set(mix(view.lid[0], 0, ss(0, .75, e)), mix(view.lid[1], top+1.4*(1-air), ss(0, .7, u))-(0), mix(view.lid[2], 0, ss(0, .75, e))); lid.rotation.set(mix(-.55, 0, ss(.05, .72, e)), mix(.5, 0, ss(0, .7, e)), mix(.30, 0, ss(.05, .72, e))); ribbon(cl(shut-1)); }
  // ---------- view
  const view = { p: false, lift: 1.3, big: 2.1, hand: [0, 10, -8], lid: [-6, 40, -10], a: null, b: null }, look = new T.Vector3(), eye = new T.Vector3(); let poke = -9, W = 1, H = 1, tiltX = 0, tiltY = 0, tx = 0, ty = 0, time = 0, swing = 0;
  const orbit = (t, el, az, d) => ({ t: new T.Vector3(...t), el: el*Math.PI/180, az: az*Math.PI/180, d });
  function size(w, h, dpr, o) {
    W = w; H = h; const p = w/h < .8, first = !box; if (first || p !== view.p) { view.p = p; const keep = cell.map(c => c && c.k); cell.forEach(c => c && root.remove(c.mesh)); cell.length = 0; build(p); keep.forEach((k, i) => k && put(i, k, true)); } Object.assign(view, o); gl.setPixelRatio(dpr); gl.setSize(w, h, false); cam.aspect = w/h; cam.fov = view.fov; cam.updateProjectionMatrix(); root.position.set(...view.box); rect = words.slot > 1 ? view.word2 : view.word; if (words.now) U.r1.value.copy(place(words.now)); [puff, rain].forEach(d => d.m.uniforms.px.value = h*dpr/Math.tan(cam.fov*Math.PI/360)*.5);
    const s = view.p ? 27 : 36; Object.assign(sun.shadow.camera, { left: -s, right: s, top: s, bottom: -s, near: 5, far: 130 }); sun.shadow.camera.updateProjectionMatrix();
  }
  function tick(dt) {
    dt = Math.min(dt, .05); time += dt; words.tO += dt; words.tN += dt; flood.t += dt; { const u = cl(words.tO/.85); U.w0.value = u; U.a0.value = (words.from ?? 1)*(1-ss(.05, .9, u)); U.a1.value = ss(.05, 1.15, words.tN); U.uF.value = flood.t > 1.2 ? 260 : 86*Math.pow(cl(flood.t/1.1), 1.35)-4; }
    for (const o of cell) if (o) pose(o, dt); for (let i = gone.length; i--;) { pose(gone[i], dt); if (gone[i].out > .34) { root.remove(gone[i].mesh); gone.splice(i, 1); } } for (let i = 0; i < shake.length; i++) if (shake[i] > .001) { shake[i] = shake[i] < .01 ? 0 : shake[i]*Math.exp(-dt*9); cup(i); }
    // the sweet in the air
    handT += dt; if (next && next !== heldK && (!held || handT >= 0) && shutTo === 0) { if (!held || handT >= 0) lift(); } const [hx, hy, hz] = view.hand, up = handT < 0 ? 1-(-handT/.16) : 0, inn = handT < 0 ? 1 : outBack(cl(handT/.42), 1.7); hand.position.set(hx, hy+Math.sin(time*1.5708)*.35+(1-cl(inn))*14, hz); hand.scale.setScalar(Math.max(.001, view.big*inn*(1-up)*(1-ss(0, .5, shut)))); if (held) { const s = S[heldK]; held.scale.setScalar(s.big || 1); held.rotation.set((s.tip ?? .30)+tiltY*.35, time*.5236+(s.yaw || 0)+tiltX*.8, .10*Math.sin(time*1.0472)); held.position.y = -(s.mid ?? 1)*(s.big || 1); } hand.visible = !!held && shut < .5;
    // lid
    if (shut !== shutTo) { const sp = shut < 1 || (shut === 1 && shutTo === 0) ? 1/LIDT : 1/RIBT, d = shutTo > shut ? 1 : -2.2, was = shut; shut += d*sp*dt; if (d > 0 && was < 1 && shut >= 1) { kick = 1.6; for (let i = 0; i < 26; i++) { const a = i/26*6.28, x = Math.cos(a), z = Math.sin(a); dust(root.position.x+x*BW*.52, 1, root.position.z+z*BD*.52, 3, 1.3); } api.onshut?.(); } if (d > 0 ? shut >= shutTo : shut <= shutTo) { shut = shutTo; if (shut === 2) api.onready?.(); } } lidPose();
    flow(puff, dt); flow(rain, dt); kick *= Math.exp(-dt*9); tiltX += (tx-tiltX)*(1-Math.exp(-dt*5)); tiltY += (ty-tiltY)*(1-Math.exp(-dt*5));
    const u = inOut(cl(shut/1.75)), A = view.a, B = view.b, el = mix(A.el, B.el, u)-tiltY*.05, az = mix(A.az, B.az, u)+tiltX*.09+swing, d = mix(A.d, B.d, u); look.lerpVectors(A.t, B.t, u); eye.set(Math.sin(az)*Math.cos(el), Math.sin(el), Math.cos(az)*Math.cos(el)).multiplyScalar(d).add(look); cam.position.copy(eye); cam.position.y -= kick*.22*Math.sin(time*60); cam.lookAt(look); sun.target.position.set(view.box[0]*.5, 0, view.box[2]*.5); sun.position.set(-20, 56, -15);
  }
  const ray = new T.Raycaster(), pl = new T.Plane(new T.Vector3(0, 1, 0), -2.2);
  const api = { ahead(list) { const q = list.filter(w => !kept[w]), go = () => { const w = q.shift(); if (!w) return; gl.initTexture(writeWord(w).t); setTimeout(go, 120); }; setTimeout(go, 300); }, dpr(d) { gl.setPixelRatio(d); gl.setSize(W, H, false); [puff, rain].forEach(o => o.m.uniforms.px.value = H*d/Math.tan(cam.fov*Math.PI/360)*.5); },
    // 2 something moves, 1 only the sweet in the air turns, 0 nothing
    get live() { return shut !== shutTo || time-poke < .4 || words.tN < 1.3 || flood.t < 1.25 || handT < .5 || puff.list.length || rain.list.length || gone.length || Math.abs(tx-tiltX)+Math.abs(ty-tiltY) > .004 || cell.some(o => o && o.t < 1.35) || shake.some(v => v > .01) ? 2 : hand.visible ? 1 : 0; }, load, size, tick, draw() { if (shade) shade.look(scene, api.live > 1 ? 1 : 2, shake.reduce((a, v) => a+v, 0)); gl.render(scene, cam); }, word, hold, put, take, orbit, view, print, get n() { return cols*rows; }, get cols() { return cols; }, get shut() { return shut; }, cell, gl, cam, scene, U,
    close() { shutTo = 2; }, open() { shutTo = 0; }, snap(v) { shut = shutTo = v; }, name(t, s) { if (t === forWhom && s === shop) return; forWhom = t; shop = s; poke = time; if (box) print(); }, tilt(x, y) { tx = x; ty = y; }, swing(v) { swing = v; },
    at(x, y) { ray.setFromCamera(new T.Vector2(x/W*2-1, 1-y/H*2), cam); const p = ray.ray.intersectPlane(pl, new T.Vector3()); if (!p) return -1; root.worldToLocal(p); const c = Math.floor(p.x/CELL+cols/2), r = Math.floor(p.z/CELL+rows/2); return c < 0 || r < 0 || c >= cols || r >= rows ? -1 : r*cols+c; },
    screen(v) { const p = new T.Vector3(...v).project(cam); return [(p.x+1)/2*W, (1-p.y)/2*H]; }, warm() { gl.compile(scene, cam); }, lid: () => [lidC, mrC], handAt() { return hand.position.toArray(); } };
  return api;
}
