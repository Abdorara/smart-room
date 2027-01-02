// A loaf that can be cut anywhere. The crust and the crumb are photographs, the shape is one smooth function.
import * as T from 'three';
const H = .945, ZC = .36, N1 = 2.15, N2 = 2.9, L = 1.62, TF = .28, TAU = Math.PI*2;
const pw = (t, p, q) => Math.pow(Math.max(0, 1-Math.pow(Math.abs(t), p)), 1/q);
const mix = (a, b, k) => a+(b-a)*k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { x = clamp((x-a)/(b-a)); return x*x*(3-2*x); };
// one point of the skin: t along the loaf (-1 tail, 1 head), a around it, o how far the crust has moved on
function skin(t, a, o, v) {
  const c = Math.cos(a), s = Math.sin(a), n = s >= 0 ? N1 : N2, w = pw(t, 2.4, 2.95), h = pw(t, 3.35, 2.3), u = (t-TF)*L+o;
  let y = Math.sign(c)*Math.pow(Math.abs(c), 2/n), z = Math.sign(s)*Math.pow(Math.abs(s), 2/n)*(s >= 0 ? 1-ZC : ZC);
  const r = 1+(.016*Math.sin(3*a+2.1*u+1)+.011*Math.sin(5*a-3.3*u)+.008*Math.sin(9*a+6*u+2))*smooth(-.95, -.3, s); y *= r; z = ZC+z*r;
  return v.set(y*w, H*.165*(1-h)+z*H*h, (t-TF)*L);
}
export const BREADS = { // the crust: colour, contrast, shine, flour. lo and hi are the depth of the holes in the photo
  qamh: { c: [1, 1, 1], g: 1, r: .74, f: 0, lo: .30, hi: .60, m: [1, .985, .93] }, dar: { c: [1.22, 1.16, 1.02], g: .9, r: .72, f: .10, lo: .52, hi: .86, m: [.99, 1, .97] },
  smid: { c: [1.25, 1.02, .62], g: .92, r: .62, f: 0, lo: .45, hi: .80, m: [1, .985, .88] }, jouz: { c: [.70, .50, .44], g: 1.06, r: .40, f: 0, lo: .28, hi: .72 },
  khal: { c: [.30, .235, .24], g: 1.02, r: .55, f: 0, lo: .08, hi: .42 }, khmir: { c: [1, .92, .9], g: 1, r: .85, f: .8, lo: .25, hi: .66 }
};
export async function makeBread(canvas, { base = '', size: kind = '', small = false, still = false, shadow = 2048, onLand = () => {} } = {}) {
  const R = new T.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: still });
  R.setClearColor(0, 0); R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = 1; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
  const S = new T.Scene(), cam = new T.PerspectiveCamera(20, 1, 1, 60), aniso = Math.min(kind ? 4 : 8, R.capabilities.getMaxAnisotropy());
  const load = (n, srgb) => new Promise((ok, no) => new T.TextureLoader().load(base+n, t => { t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = aniso; ok(t); }, undefined, no));
  const ids = Object.keys(BREADS), [crust, bump, ...faces] = await Promise.all([load(`crust${kind}.webp`, 1), load('bump.webp'), ...ids.map(b => load(`f-${b}${kind}.webp`, 1))]);
  for (const t of [crust, bump]) { t.wrapS = T.MirroredRepeatWrapping; t.wrapT = T.RepeatWrapping; }
  const tex = Object.fromEntries(ids.map((b, i) => [b, faces[i]]));
  // the room: one large soft lamp behind on the left, a weak one in front, a dark floor of warm light
  { const E = new T.Scene(), lamp = (w, h, x, y, z, I, c = 0xffffff) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(I), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); E.add(m); };
    E.add(new T.Mesh(new T.SphereGeometry(20, 32, 16), new T.ShaderMaterial({ side: 1, vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;void main(){float y=p.y*.5+.5;gl_FragColor=vec4(mix(vec3(.27,.21,.17),vec3(.62,.60,.58),smoothstep(.25,.9,y)),1.);}' })));
    lamp(9, 7, -7, 9, -5, 6.5, 0xfff4e4); lamp(7, 9, 9, 5, 6, 1.5, 0xfff0e0); lamp(10, 3, -2, 3, 12, 1.1); lamp(1.6, 12, -11, 3, 5, 5); lamp(16, 4.5, 1, -2.2, 13, 1.5, 0xf6f4f2); lamp(9, 1.1, 2, 1.4, 12, 3.2);
    const P = new T.PMREMGenerator(R); S.environment = P.fromScene(E, .02).texture; P.dispose(); S.environmentIntensity = .92; }
  const key = new T.DirectionalLight(0xfff8ee, 1.7); key.position.set(-3.5, 5.2, 1.7); key.castShadow = true; key.shadow.mapSize.set(shadow, shadow); key.shadow.bias = -.0004; key.shadow.normalBias = .018; key.shadow.radius = 5;
  Object.assign(key.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 1, far: 14 }); S.add(key, key.target); const front = new T.DirectionalLight(0xfff0e0, .95); front.position.set(1.2, 1.5, 6); S.add(front);
  const loaf = new T.Group(); S.add(loaf);
  // ---- crust
  const NA = small ? 84 : 128, NT = small ? 44 : 64, A = new T.Vector3(), Bv = new T.Vector3(), C = new T.Vector3(), D = new T.Vector3();
  function skinGeo(t0, t1, nt, o, ease) {
    const g = new T.BufferGeometry(), n = (nt+1)*(NA+1), p = new Float32Array(n*3), N = new Float32Array(n*3), uv = new Float32Array(n*2), ix = []; let k = 0;
    for (let i = 0; i <= nt; i++) { let e = i/nt; if (ease) e = 1-Math.pow(1-e, 1); const t = ease ? -Math.cos((1-e)*0+e*Math.acos(-t1)) : mix(t0, t1, e);
      for (let j = 0; j <= NA; j++, k++) { const a = j/NA*TAU, tt = clamp(t, -.9985, .9985); skin(tt, a, o, A); skin(Math.min(.999, tt+.004), a, o, Bv).sub(skin(Math.max(-.999, tt-.004), a, o, C)); skin(tt, a+.01, o, C).sub(skin(tt, a-.01, o, D)); C.cross(Bv).normalize(); A.toArray(p, k*3); C.toArray(N, k*3); uv[k*2] = (t+1)/2; uv[k*2+1] = 1-a/TAU; } }
    for (let i = 0; i < nt; i++) for (let j = 0; j < NA; j++) { const a = i*(NA+1)+j, b = a+NA+1; ix.push(a, a+1, b, b, a+1, b+1); }
    g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 3)); g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setIndex(ix); return g;
  }
  const NR = 10; function capGeo(t, o, dir, z) { // the cut: flat, with the plane of the photo on it
    const g = new T.BufferGeometry(), p = [], uv = [], N = [], ix = [], w = pw(t, 2.4, 2.95), h = pw(t, 3.35, 2.3), y0 = H*.165*(1-h), c = [0, .42*H*h+y0];
    for (let i = 0; i <= NR; i++) for (let j = 0; j <= NA; j++) { skin(t, j/NA*TAU, o, A); const k = i/NR, x = mix(c[0], A.x, k), y = mix(c[1], A.y, k); p.push(x, y, z); N.push(0, 0, dir);
      // the crust of the photo follows the crust of the loaf
      const a = j/NA*TAU, s = Math.sin(a), co = Math.cos(a), n = s >= 0 ? N1 : N2, yy = Math.sign(co)*Math.pow(Math.abs(co), 2/n), zz = ZC+Math.sign(s)*Math.pow(Math.abs(s), 2/n)*(s >= 0 ? 1-ZC : ZC); uv.push((mix(0, yy, k)+1.03)/2.06, (mix(.42, zz, k)+.03)/1.06); }
    for (let i = 0; i < NR; i++) for (let j = 0; j < NA; j++) { const a = i*(NA+1)+j, b = a+NA+1; dir > 0 ? ix.push(a, b, a+1, b, b+1, a+1) : ix.push(a, a+1, b, b, a+1, b+1); }
    g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(ix); return g;
  }
  function crustMat(id) {
    const m = new T.MeshStandardMaterial({ map: crust, bumpMap: bump, bumpScale: 4.2, roughness: 1, metalness: 0 }), b = BREADS[id];
    const U = m.U = { cA: { value: new T.Vector3(...b.c) }, cB: { value: new T.Vector3(...b.c) }, kA: { value: new T.Vector3(b.g, b.r, b.f) }, kB: { value: new T.Vector3(b.g, b.r, b.f) }, wave: { value: 9 }, off: { value: 0 } };
    m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float off; varying float vZ; varying float vUp;').replace('#include <uv_vertex>', '#include <uv_vertex>\n vMapUv.x += off; vBumpMapUv.x += off; vZ = position.z; vUp = normal.y;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 cA,cB,kA,kB; uniform float wave; varying float vZ; varying float vUp; vec3 gK;')
        .replace('#include <map_fragment>', `vec4 tx = texture2D(map, vMapUv); float wv = smoothstep(-.22, .22, vZ-wave+.35*(tx.g-.35)); gK = mix(kA, kB, wv); vec3 gC = mix(cA, cB, wv);
          vec3 cr = pow(tx.rgb, vec3(gK.x*1.12))*gC*.90; cr = mix(vec3(dot(cr, vec3(.3,.6,.1))), cr, .86); float fl = gK.z*smoothstep(.10, .34, tx.g+.10*tx.r)*smoothstep(-.1, .75, vUp); cr = mix(cr, vec3(.90,.83,.72), fl*.85); diffuseColor.rgb = cr;`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gK.y+.12*(tx.g-.3);'); };
    return m;
  }
  function faceMat(id) {
    const m = new T.MeshStandardMaterial({ map: tex[id], roughness: .96, metalness: 0 }), b = BREADS[id], U = m.U = { lim: { value: new T.Vector2(b.lo, b.hi) }, dim: { value: new T.Vector3(...(b.m || [1, 1, 1])) } };
    m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vT;').replace('#include <begin_vertex>', '#include <begin_vertex>\n { vec3 c = (inverse(modelMatrix)*vec4(cameraPosition,1.)).xyz-position; vT = vec3(c.x, c.y, c.z*normal.z); }');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vT; uniform vec2 lim; uniform vec3 dim; float dp;`)
        .replace('#include <map_pars_fragment>', `#include <map_pars_fragment>
        float hole(vec2 u){ vec3 c = sqrt(textureLod(map, u, 2.6).rgb); float l = dot(c, vec3(.3,.6,.1)); return 1.-smoothstep(lim.x, lim.y, l); }`)
        .replace('#include <map_fragment>', `vec3 w = normalize(vT); vec2 st = -w.xy/max(.25, w.z)*vec2(.485, 1.)*.060; vec2 u = vMapUv; float lay = 0., h0 = hole(u), hp = h0; 
          for(int i=0;i<9;i++){ if(lay >= h0) break; hp = h0-lay; lay += .111; u += st*.111; h0 = hole(u); } { float a = lay-h0, k = clamp(a/max(.001, a+hp), 0., 1.); u -= st*.111*k; }
          dp = hole(u); vec4 tx = texture2D(map, u); diffuseColor.rgb = tx.rgb*(1.-.34*dp*dp)*dim;`)
        .replace('#include <normal_fragment_maps>', `{ vec2 e = vec2(.0022, 0.); float gx = hole(u+e)-hole(u-e), gy = hole(u+e.yx*2.)-hole(u-e.yx*2.); vec3 q0 = normalize(dFdx(-vViewPosition)), q1 = normalize(dFdy(-vViewPosition)); vec2 d0 = dFdx(vMapUv), d1 = dFdy(vMapUv); float det = d0.x*d1.y-d0.y*d1.x; vec3 tu = normalize((q0*d1.y*length(dFdx(-vViewPosition))-q1*d0.y*length(dFdy(-vViewPosition)))*sign(det)); vec3 tv = cross(normal, tu); normal = normalize(normal+(tu*gx+tv*gy)*.85); }`); };
    return m;
  }
  // ---- knife: a bread knife of no brand
  const knife = new T.Group(); { const LEN = 3.05, HT = .31, s = new T.Shape(), N = 46; s.moveTo(0, 0); for (let i = 0; i < N; i++) { const x0 = -i/N*LEN, x1 = -(i+1)/N*LEN; s.quadraticCurveTo((x0+x1)/2, .030, x1, 0); } s.quadraticCurveTo(-LEN-.13, .02, -LEN-.10, .13); s.quadraticCurveTo(-LEN+.05, HT*.96, -LEN+.42, HT); s.lineTo(0, HT); s.closePath();
    const g = new T.ExtrudeGeometry(s, { depth: .008, bevelEnabled: true, bevelSize: .010, bevelThickness: .007, bevelSegments: 2, curveSegments: 5 }); g.translate(0, 0, -.004);
    const steel = new T.MeshStandardMaterial({ color: 0xe6e9ee, metalness: 1, roughness: .24, envMapIntensity: 1.7 }); steel.onBeforeCompile = q => { q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO = position;'); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vO; float hh(float x){return fract(sin(x*91.7)*437.5);}').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness+.10*hh(floor(vO.x*260.))+.16*smoothstep(.10,.02,vO.y);'); };
    const blade = new T.Mesh(g, steel); blade.castShadow = true; knife.add(blade);
    const wood = new T.MeshStandardMaterial({ color: 0x2b1710, roughness: .46 }), hs = new T.Shape(); hs.moveTo(0, .02); hs.quadraticCurveTo(.5, -.02, .95, .03); hs.quadraticCurveTo(1.22, .04, 1.25, .18); hs.quadraticCurveTo(1.24, .33, 1.02, .335); hs.quadraticCurveTo(.5, .40, 0, HT); hs.closePath();
    const hg = new T.ExtrudeGeometry(hs, { depth: .075, bevelEnabled: true, bevelSize: .035, bevelThickness: .035, bevelSegments: 5, curveSegments: 14 }); hg.translate(.03, 0, -.0375); const hd = new T.Mesh(hg, wood); hd.castShadow = true; knife.add(hd);
    const bolster = new T.Mesh(new T.BoxGeometry(.10, HT+.03, .075), steel); bolster.position.set(.0, HT/2, 0); knife.add(bolster); for (const x of [.28, .62, .96]) { const r = new T.Mesh(new T.CylinderGeometry(.036, .036, .158, 20), steel); r.rotation.x = Math.PI/2; r.position.set(x, .185, 0); knife.add(r); } }
  loaf.add(knife);
  // ---- shadow on the table, and the dark line where something touches it
  const floor = new T.Mesh(new T.PlaneGeometry(8.4, 7), new T.ShadowMaterial({ opacity: .34, color: 0x1a0700 })); floor.rotation.x = -Math.PI/2; floor.receiveShadow = true; floor.position.set(1.1, 0, -.1); S.add(floor);
  const blobs = Array.from({ length: 6 }, () => new T.Vector4(0, 0, 0, 0)), blobs2 = blobs.map(() => new T.Vector4(0, 1, 0, 0));
  const ao = new T.Mesh(new T.PlaneGeometry(7.6, 7), new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { b: { value: blobs }, q: { value: blobs2 } }, vertexShader: 'varying vec2 p;void main(){vec4 w=modelMatrix*vec4(position,1.);p=w.xz;gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader: 'uniform vec4 b[6],q[6];varying vec2 p;void main(){float a=1.;for(int i=0;i<6;i++){if(q[i].z<=0.)continue;vec2 d=p-b[i].xy;d=vec2(d.x*q[i].y-d.y*q[i].x,d.x*q[i].x+d.y*q[i].y);vec2 e=abs(d)-b[i].zw;float s=length(max(e,0.))+min(max(e.x,e.y),0.);a*=1.-q[i].z*(.62*exp(-max(s+.02,0.)*9.)+.20*exp(-max(s,0.)*2.4));}gl_FragColor=vec4(vec3(.07,.02,.0),1.-a);}' })); ao.rotation.x = -Math.PI/2; ao.position.y = .002; ao.renderOrder = -1; S.add(ao);
  const blob = (i, x, z, w, d, rot, k) => { blobs[i].set(x, z, w, d); blobs2[i].set(Math.sin(rot), Math.cos(rot), k, 0); };
  // ---- crumbs
  const NC = small ? 44 : 80, cg = new T.IcosahedronGeometry(1, 1), cp = cg.attributes.position; for (let i = 0; i < cp.count; i++) { const v = A.fromBufferAttribute(cp, i), r = 1+.34*Math.sin(v.x*5.1+v.y*3.7)*Math.cos(v.z*4.3+v.y*2); cp.setXYZ(i, v.x*r, v.y*r*.7, v.z*r); } cg.computeVertexNormals();
  const crumbs = new T.InstancedMesh(cg, new T.MeshStandardMaterial({ roughness: 1 }), NC), cr = Array.from({ length: NC }, () => ({ s: 0, a: 9, p: new T.Vector3(0, -9, 0), v: new T.Vector3(), r: new T.Euler(), w: new T.Vector3() })); crumbs.castShadow = true; crumbs.frustumCulled = false; S.add(crumbs); for (let i = 0; i < NC; i++) crumbs.setColorAt(i, new T.Color(1, 1, 1));
  let ci = 0, seed = 7; const rnd = () => (seed = (seed*16807)%2147483647)/2147483647;
  const TINT = { qamh: [0xc79a6c, 0x9a4f1e], dar: [0xf2dfba, 0xc9802f], smid: [0xf3cd78, 0xca7f22], jouz: [0xd9b48b, 0x6b2b16], khal: [0x6a4127, 0x3a1d10], khmir: [0xd8c6a2, 0x9a5524] };
  function drop(n, x, y, z, id, kick = 1) { for (let i = 0; i < n; i++) { const c = cr[ci = (ci+1)%NC]; c.s = .010+.026*rnd()**2; c.a = 0; c.p.set(x+(rnd()-.5)*.16, y, z+(rnd()-.5)*.06); c.v.set((rnd()-.5)*1.5*kick, rnd()*1.0*kick, (.25+rnd()*1.5)*kick); c.w.set(rnd()*14-7, rnd()*14-7, rnd()*14-7); loaf.localToWorld(c.p); c.v.applyEuler(loaf.rotation); crumbs.setColorAt(ci, new T.Color(TINT[id][rnd() < .6 ? 0 : 1])); } crumbs.instanceColor.needsUpdate = true; }
  // ---- the loaf itself and its slices
  const body = new T.Group(); loaf.add(body); let moved = 0, nowId = 'qamh', nextId = 'dar', slice = null, back = 0; const down = [];
  const bodySkin = new T.Mesh(skinGeo(-1, TF, NT, 0, true), crustMat('qamh')), bodyFace = new T.Mesh(capGeo(TF, 0, 1, 0), faceMat('qamh')); for (const m of [bodySkin, bodyFace]) { m.castShadow = m.receiveShadow = true; body.add(m); }
  const uOff = () => moved/(2*L);
  const M = {}; ids.forEach(b => M[b] = faceMat(b)); bodyFace.material = M.qamh;
  const grade = (u, k, id) => { const b = BREADS[id]; u['c'+k].value.set(...b.c); u['k'+k].value.set(b.g, b.r, b.f); };
  const SNT = 5;
  function begin(id, th) { // the knife is put down: in front of it there is a slice now
    if (slice) return; nextId = id; const t0 = TF-th/L, g = new T.Group(), sk = new T.Mesh(skinGeo(t0, TF, SNT, 0), crustMat(nowId)); sk.material.U.off.value = -uOff(); const fa = new T.Mesh(capGeo(TF, 0, 1, 0), M[nowId]), ba = new T.Mesh(capGeo(t0, 0, -1, -th), M[nowId]);
    for (const m of [sk, fa, ba]) { m.castShadow = m.receiveShadow = true; m.position.z = 0; g.add(m); } loaf.add(g); slice = { g, sk, fa, ba, th, a: 0, w: 0, id: nowId, t: 0, y: 0, x: 0, z: 0, land: 0 };
    moved += th; back = th; body.position.z = -th; bodySkin.material.U.off.value = -uOff(); bodyFace.material = M[id]; grade(bodySkin.material.U, 'A', nowId); grade(bodySkin.material.U, 'B', id); bodySkin.material.U.wave.value = 9; ST.wave = 9;
    for (const d of down) d.go = 1; // the older slices make room
  }
  const ST = { p: 0, saw: 0, lift: 1, kx: 0, hx: 0, hy: 0, wave: 9, cut: 0, th: .127, t: 0, yaw: 0, tilt: 0 };
  function finish() { if (!slice) return; slice.fall = 1; slice.w = .9; down.unshift(slice); ST.cut = 1; drop(small ? 10 : 18, 0, .1, -.02, slice.id, .8); ST.wave = .1; const s = slice; slice = null; nowId = nextId; ST.lift = 0; if (down.length > 2) { const o = down.pop(); loaf.remove(o.g); o.g.children.forEach(m => m.geometry.dispose()); o.sk.material.dispose(); } return s; }
  function set(id) { nowId = nextId = id; bodyFace.material = M[id]; grade(bodySkin.material.U, 'A', id); grade(bodySkin.material.U, 'B', id); bodySkin.material.U.wave.value = 9; ST.wave = 9; }
  // ---- camera
  let W = 1, Hh = 1, view = { yaw: -.52, el: .46, d: 13, fov: 20, x: 0, y: 0 };
  function size(w, h, dpr) { W = w; Hh = h; R.setPixelRatio(dpr); R.setSize(w, h, false); cam.aspect = w/h; frame(); }
  const aim = new T.Vector3(), home = new T.Vector3(0, .42, -.25); // ST.eye brings the camera close: k 1 is there, 0 is the usual place
  function frame() { const v = view, e = ST.eye, k = e ? e.k : 0, yaw = mix(v.yaw+ST.yaw, e ? e.yaw : 0, k), el = mix(v.el+ST.tilt, e ? e.el : 0, k), d = e ? v.d*Math.pow(e.d/v.d, k) : v.d; cam.fov = v.fov; cam.near = Math.min(1, d*.12); aim.copy(home); if (e) aim.lerp(P0.set(...e.to), 1-Math.pow(1-k, 3)); cam.position.set(Math.sin(yaw)*Math.cos(el), Math.sin(el), Math.cos(yaw)*Math.cos(el)).multiplyScalar(d).add(aim); cam.lookAt(aim); cam.setViewOffset(W, Hh, -v.x*W*(1-k), -v.y*Hh*(1-k), W, Hh); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
  const P0 = new T.Vector3();
  const P = new T.Vector3(), edge = (x, y, z) => { P.set(x, y, z); knife.localToWorld(P); P.project(cam); return [(P.x*.5+.5)*W, (.5-P.y*.5)*Hh]; };
  function line() { knife.updateWorldMatrix(true, false); const a = edge(-2.6, .0, 0), b = edge(-.3, .0, 0); return [...a, ...b]; }
  const spot = (x, y, z) => { P.set(x, y, z); loaf.localToWorld(P); P.project(cam); return [(P.x*.5+.5)*W, (.5-P.y*.5)*Hh]; };
  function tick(dt) { // one moment further. gives 2 while something moves
    let busy = 0; ST.t += dt;
    if (slice) { slice.a += (ST.p*.085-slice.a)*Math.min(1, dt*14); slice.g.rotation.x = slice.a; if (ST.p > 0) busy = 2; }
    for (let i = 0; i < down.length; i++) { const s = down[i], g = s.g, F = Math.PI/2;
      if (s.fall) { busy = 2; for (let n = 0, h = dt/4; n < 4; n++) { s.w += (3.1+15*Math.sin(s.a))*h; s.a += s.w*h; s.z += h*.55; const lim = F-(s.rest = down.length > 1 && i === 0 ? 0 : 0); if (s.a > lim) { s.a = lim; if (!s.land) { s.land = 1; onLand(s); drop(small ? 8 : 14, 0, .03, s.z+.55, s.id, 1); } s.w *= -.16; if (Math.abs(s.w) < .25) { s.fall = 0; s.w = 0; } } } }
      if (s.go) { const tx = i ? 6.5 : (ST.sx ?? .10), tz = i ? 1.1 : .24, k = 1-Math.exp(-dt*(i ? 3.2 : 6)); s.x += (tx*1-s.x)*k; s.z += (tz-s.z)*k; s.ry = (s.ry || 0)+((i ? -.5 : -.05)-(s.ry || 0))*k; if (Math.abs(tx-s.x)+Math.abs(tz-s.z) > .004) busy = 2; }
      g.position.set(s.x, 0, s.z); g.rotation.set(s.a, 0, 0); g.rotation.order = 'YXZ'; g.rotation.y = s.ry || 0; if (i) g.position.y = -.001*i; }
    if (back > .0005 && !slice) { back *= Math.exp(-dt*7); body.position.z = -back; busy = 2; } else if (!slice && back) { back = 0; body.position.z = 0; }
    if (ST.wave < 8) { ST.wave -= dt*3.4; bodySkin.material.U.wave.value = ST.wave; busy = 2; if (ST.wave < -2.6) { ST.wave = 9; set(nowId); } }
    for (const c of cr) { if (!c.s) continue; c.a += dt; if (c.v.lengthSq() > 1e-5) { busy = 2; c.v.y -= 9*dt; c.p.addScaledVector(c.v, dt); c.r.x += c.w.x*dt; c.r.y += c.w.y*dt; if (c.p.y < c.s*.6) { c.p.y = c.s*.6; if (c.v.y < -.5) { c.v.y *= -.28; c.v.x *= .6; c.v.z *= .6; } else c.v.set(0, 0, 0); } } if (c.a > 7) { c.s = Math.max(0, c.s-dt*.02); busy = Math.max(busy, 1); } }
    // the knife waits over the loaf, or goes through it
    ST.out = (ST.out === undefined ? 1 : ST.out)+((ST.p > 0 ? 0 : 1)-(ST.out === undefined ? 1 : ST.out))*Math.min(1, dt*(ST.p > 0 ? 13 : 3.6)); ST.lift += ((ST.p > 0 ? 0 : 1)-ST.lift)*Math.min(1, dt*(ST.p > 0 ? 16 : 5)); ST.kx += (ST.saw-ST.kx)*Math.min(1, dt*22);
    const y = ST.p > 0 ? mix(H+.05, -.012, ST.p) : 0, hov = H+.17+.025*Math.sin(ST.t*1.9)+ST.hy, gone = ST.cut > 0 ? 1 : 0;
    ST.ky = ST.p > 0 ? mix(y, hov, ST.lift*(1-ST.p)) : (ST.ky === undefined ? hov : ST.ky+(hov-ST.ky)*Math.min(1, dt*6.5)); if (ST.p <= 0 && Math.abs(hov-ST.ky) > .02) busy = 2; if (ST.cut) ST.cut = Math.max(0, ST.cut-dt*2);
    const th = slice ? slice.th : ST.th, zk = slice ? -th : mix(-ST.th, -back-ST.th, 0); ST.kz = ST.kz === undefined ? zk : ST.kz+(zk-ST.kz)*Math.min(1, dt*(slice ? 40 : 9));
    knife.position.set(1.42+ST.kx+ST.hx*(1-ST.p)+ST.out*(ST.side ?? 1.15), ST.ky, slice ? zk : ST.kz); knife.rotation.set(slice ? 0 : .10*ST.lift, 0, mix(.0, -.11, ST.lift)+ST.kx*.02); knife.visible = !ST.noKnife; if (ST.free) { knife.position.set(...ST.free.p); knife.rotation.set(...ST.free.r); }
    return busy;
  }
  function paint() { loaf.updateMatrixWorld(true); const c = Math.cos(loaf.rotation.y), s0 = Math.sin(loaf.rotation.y); let i = 0; const bz = body.position.z; blob(i++, 0, bz-.80, .64, .72, loaf.rotation.y, .95);
    if (slice) blob(i++, 0, -slice.th/2, .70, slice.th/2, 0, .8); for (const s of down) { const k = Math.sin(s.a); blob(i++, s.x+Math.sin(s.ry || 0)*.45*k, s.z+.46*k, .82, .05+.42*k, s.ry || 0, .9); } for (; i < 6; i++) blobs2[i].z = 0;
    for (let j = 0; j < NC; j++) { const c = cr[j]; A.setScalar(Math.max(1e-5, c.s)); cm.compose(c.p, cq.setFromEuler(c.r), A); crumbs.setMatrixAt(j, cm); } crumbs.instanceMatrix.needsUpdate = true; frame(); R.render(S, cam); }
  const cm = new T.Matrix4(), cq = new T.Quaternion();
  grade(bodySkin.material.U, 'A', 'qamh'); ids.forEach(b => R.initTexture(tex[b]));
  return { T, R, scene: S, cam, loaf, knife, key, view, ST, tex, crust, floor, ao, begin, finish, set, size, tick, paint, line, spot, drop, get slice() { return slice; }, get down() { return down; }, get id() { return nowId; }, clear() { for (const c of cr) c.s = 0; for (const d of down.splice(0)) loaf.remove(d.g); if (slice) { loaf.remove(slice.g); slice = null; } back = 0; body.position.z = 0; }, busy: () => !!slice || back > .0005 || down.some(d => d.fall) };
}
