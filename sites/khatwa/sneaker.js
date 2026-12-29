// The sneaker in twelve parts. Every part is its own solid with its own colour; opening, turning and the floods of colour are worked out here.
export const PARTS = ['laces','eyestay','tongue','lining','quarter','vamp','saddle','toe','heel','insole','midsole','outsole'];
const FROM = { laces:'laces', eyestay:'eyestay', tongue:'tongue', collar:'lining', quarter:'quarter', vamp:'vamp', sideL:'saddle', sideR:'saddle', toe:'toe', heel:'heel', insole:'insole', midsole:'midsole', outsole:'outsole' };
// where a part goes when the shoe opens: [x to the toe, y up, z to the inner side, turn x, y, z] for a tall screen and for a wide one
const OPEN = {
  laces:  { t:[.42,1.90,0, .05,.10,.16],  w:[.80,1.20,0, .05,.12,.10] },
  eyestay:{ t:[.30,1.36,0, .03,-.05,.06], w:[1.10,.66,0, .04,-.06,-.04] },
  tongue: { t:[-.36,1.58,0, 0,.12,-.10],  w:[-.30,1.06,0, 0,.14,-.10] },
  collar: { t:[-.40,1.00,0, .02,.06,-.05],w:[-1.12,.80,0, .02,.08,-.08] },
  quarter:{ t:[-.36,.50,0, 0,-.05,.02],   w:[-1.16,.10,0, 0,-.08,.03] },
  vamp:   { t:[.40,.62,0, 0,.06,-.05],    w:[1.06,.14,0, 0,.08,-.07] },
  sideL:  { t:[-.02,.04,-.92, .06,.03,.02], w:[-.02,.16,-1.05, .05,.04,.03] },
  sideR:  { t:[.02,.16,.86, -.06,.0,0],   w:[.06,.40,1.10, -.06,.0,0] },
  toe:    { t:[.44,-.10,0, 0,.10,-.10],   w:[1.86,-.20,0, 0,.14,-.12] },
  heel:   { t:[-.44,-.06,0, 0,-.12,.08],  w:[-1.86,-.14,0, 0,-.16,.10] },
  insole: { t:[0,-.52,0, .02,.0,.05],     w:[-.10,-.46,0, .02,.0,.04] },
  midsole:{ t:[0,-.92,0, .0,.0,.02],      w:[.04,-.78,0, 0,0,-.02] },
  outsole:{ t:[0,-1.36,0, -.02,0,-.02],   w:[.0,-1.10,0, -.03,0,.03] } };
const WHEN = { outsole:0, midsole:.05, insole:.09, collar:.13, vamp:.17, quarter:.20, tongue:.24, sideL:.28, sideR:.28, toe:.33, heel:.36, eyestay:.40, laces:.46 };
const cl = (x,a=0,b=1) => Math.min(b, Math.max(a, x)), mix = (a,b,k) => a+(b-a)*k;
export async function makeSneaker(THREE, canvas, opt = {}) {
  const still = opt.still, base = opt.base || '', { phone, weak, shadows } = opt.light || {};
  const R = new THREE.WebGLRenderer({ canvas, antialias:true, alpha:true, powerPreference:'high-performance', preserveDrawingBuffer:!!still });
  R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.02; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.setClearColor(0,0);
  const [head, bin, leather, mesh, braid] = await Promise.all([fetch(base+'sneaker.json').then(r => r.json()), fetch(base+'sneaker.bin').then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }), ...['leather','mesh','braid'].map(n => new THREE.TextureLoader().loadAsync(base+n+'.webp'))]);
  for (const t of [leather, mesh, braid]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; t.colorSpace = THREE.NoColorSpace; }
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(22, 1, 1, 60), root = new THREE.Group(), tilt = new THREE.Group(); scene.add(tilt); tilt.add(root);
  // a small studio for the reflections
  { const s = new THREE.Scene(), box = (w,h,x,y,z,v) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w,h), new THREE.MeshBasicMaterial({ color:new THREE.Color(v,v,v), side:THREE.DoubleSide })); m.position.set(x,y,z); m.lookAt(0,0,0); s.add(m); };
    s.background = new THREE.Color(.46,.47,.50); box(9,6,-5,8,4,4.2); box(3,9,9,2,3,2.6); box(10,3,0,5,-9,2.2); box(14,14,0,-9,0,.34); const g = new THREE.PMREMGenerator(R); scene.environment = g.fromScene(s,.04).texture; g.dispose(); }
  scene.environmentIntensity = .50;
  const key = new THREE.DirectionalLight('#fffaf2', 2.35), hemi = new THREE.HemisphereLight('#ffffff', '#1430ff', .62), rim = new THREE.DirectionalLight('#ffffff', .7); key.position.set(-4.2,7.5,6); rim.position.set(6,3,-5); scene.add(key, key.target, hemi, rim);
  key.castShadow = true; const px = weak ? 1024 : 2048; key.shadow.mapSize.set(px,px); key.shadow.bias = -.0006; key.shadow.normalBias = .018; key.shadow.radius = 4; Object.assign(key.shadow.camera, { left:-3, right:3, top:3, bottom:-3, near:1, far:20 }); key.shadow.camera.updateProjectionMatrix(); const shade = phone ? shadows(THREE, R, key, 1024, 2) : null;
  // ---- materials: the grain is laid on from three sides, the new colour spreads from the point that was touched
  const U = { open:{ value:0 } }, colour = {}, mats = {};
  for (const p of PARTS) colour[p] = { a:{ value:new THREE.Color('#f4f4f1') }, b:{ value:new THREE.Color('#f4f4f1') }, o:{ value:new THREE.Vector3() }, f:{ value:9 }, hex:'#f4f4f1' };
  const KIND = { main:{ rough:.46, tex:leather, k:1/.20, amp:.55, cav:.10 }, mesh:{ rough:.86, tex:mesh, k:1/.115, amp:1.1, cav:.5 }, lining:{ rough:.88, tex:mesh, k:1/.085, amp:.9, cav:.38 }, lace:{ rough:.86, tex:braid, uv:true, amp:1., cav:.42 }, rubber:{ rough:.52 }, sole:{ rough:.45 }, stitch:{ rough:.7, fixed:'#ffffff' }, back:{ rough:.95, fixed:'#cfc7ba' }, dark:{ rough:.9, fixed:'#0c0d12' }, foam:{ rough:.95, fixed:'#e6e4dc' }, label:{ rough:.75, map:true }, insole:{ rough:.9, map:true } };
  function material(part, kind) {
    const id = part+kind; if (mats[id]) return mats[id]; const k = KIND[kind], c = colour[part], m = new THREE.MeshStandardMaterial({ roughness:k.rough, metalness:0, side:THREE.FrontSide }); m.shadowSide = THREE.FrontSide;
    if (k.map) m.map = maps[kind]; m.onBeforeCompile = s => {
      Object.assign(s.uniforms, { uOpen:U.open, cA:c.a, cB:c.b, cO:c.o, cF:c.f, tG:{ value:k.tex || null } });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 ao;varying vec2 vAo;varying vec3 vP,vN;'+(k.uv ? 'varying vec2 vU;' : '')).replace('#include <begin_vertex>', '#include <begin_vertex>\nvAo=ao;vP=position;vN=normal;'+(k.uv ? 'vU=uv;' : ''));
      let f = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec2 vAo;varying vec3 vP,vN;uniform float uOpen,cF;uniform vec3 cA,cB,cO;uniform sampler2D tG;uniform mat3 normalMatrix;${k.uv ? 'varying vec2 vU;' : ''}
        float n3(vec3 p){return sin(p.x*5.1+p.y*3.7)*sin(p.y*4.3-p.z*6.1)*sin(p.z*3.9+p.x*4.7);}`);
      const col = k.fixed || k.map ? (k.map ? '' : `diffuseColor.rgb=vec3(${new THREE.Color(k.fixed).toArray().map(v => v.toFixed(4))});`) : 'float fd=distance(vP,cO)+.16*n3(vP);diffuseColor.rgb=mix(cB,cA,smoothstep(cF-.012,cF+.012,fd));float rim_=exp(-pow((fd-cF)*16.,2.))*step(cF,5.)*step(.0,cF);';
      f = f.replace('#include <map_fragment>', '#include <map_fragment>\n'+col+(k.tex ? (k.uv ? 'vec3 g_=texture2D(tG,vU).xyz;' : `vec3 w_=pow(abs(normalize(vN)),vec3(5.));w_/=w_.x+w_.y+w_.z;vec3 q_=vP*${k.k.toFixed(3)};vec3 gx=texture2D(tG,q_.zy).xyz,gy=texture2D(tG,q_.xz).xyz,gz=texture2D(tG,q_.xy).xyz;float h_=gx.z*w_.x+gy.z*w_.y+gz.z*w_.z;`) + `diffuseColor.rgb*=1.-${k.cav.toFixed(2)}*(1.-${k.uv ? 'g_.z' : 'h_'});` : ''));
      if (k.tex) f = f.replace('#include <normal_fragment_maps>', k.uv ? `vec3 e1=dFdx(-vViewPosition),e2=dFdy(-vViewPosition);vec2 u1=dFdx(vU),u2=dFdy(vU);vec3 T_=normalize(e1*u2.y-e2*u1.y),B_=normalize(e2*u1.x-e1*u2.x);normal=normalize(normal+(T_*(g_.x*2.-1.)+B_*(g_.y*2.-1.))*${k.amp.toFixed(2)});` : `vec3 b_=vec3(0.,(gx.y*2.-1.),(gx.x*2.-1.))*w_.x+vec3((gy.x*2.-1.),0.,(gy.y*2.-1.))*w_.y+vec3((gz.x*2.-1.),(gz.y*2.-1.),0.)*w_.z;normal=normalize(normal+normalMatrix*b_*${k.amp.toFixed(2)});`);
      f = f.replace('#include <aomap_fragment>', 'float A_=mix(vAo.y,vAo.x,uOpen);A_=A_*A_*.8+A_*.2;reflectedLight.indirectDiffuse*=A_;reflectedLight.indirectSpecular*=A_*A_;reflectedLight.directDiffuse*=mix(1.,A_,.35);').replace('#include <opaque_fragment>', (k.fixed || k.map ? '' : 'outgoingLight+=cB*rim_*.35;')+'\n#include <opaque_fragment>');
      s.fragmentShader = f; }; m.customProgramCacheKey = () => kind; return mats[id] = m;
  }
  // the woven label and the printed insole are drawn, so they can carry a name
  const draw = (w,h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return [c.getContext('2d'), t]; };
  const [lx, lt] = draw(640,450), [ix, it] = draw(1024,390), maps = { label:lt, insole:it }; const print = { name:'', label:'#1430ff', insole:'#f4f4f1' };
  const bright = h => { const n = parseInt(h.slice(1),16); return (n>>16)*.299+(n>>8&255)*.587+(n&255)*.114 > 150; };
  function redraw() {
    let i = bright(print.label) ? '#0c1030' : '#ffffff'; lx.fillStyle = print.label; lx.fillRect(0,0,640,450); lx.strokeStyle = i; lx.globalAlpha = .45; lx.lineWidth = 6; lx.strokeRect(17,17,606,416); lx.globalAlpha = 1; lx.fillStyle = i; const s = 34, X = 262, Y = 46; lx.beginPath(); [[0,3],[0,2],[1,2],[1,1],[2,1],[2,0],[3.4,0],[3.4,3]].forEach(([a,b]) => lx.lineTo(X+a*s,Y+b*s)); lx.fill();
    const tx = print.name || 'Khatwa', ar = /[\u0600-\u06ff]/.test(tx); lx.textAlign = 'center'; lx.textBaseline = 'middle'; let fs = 190; do { fs -= 6; lx.font = ar ? `800 ${fs*.8}px Changa` : `900 ${fs}px Shoulders`; } while (lx.measureText(tx).width > 560); lx.fillText(tx,320,ar ? 280 : 290); lt.needsUpdate = true;
    i = bright(print.insole) ? '#1430ff' : '#ffffff'; ix.setTransform(-1,0,0,-1,1024,390); ix.fillStyle = print.insole; ix.fillRect(0,0,1024,390); ix.fillStyle = i; ix.textAlign = 'left'; ix.textBaseline = 'middle'; ix.font = '900 132px Shoulders'; ix.fillText('Khatwa',480,195); it.needsUpdate = true;
  }
  const P = {}, meshes = []; let I = 0;
  for (const h of head.pieces) {
    let at = h.at; const pad = n => (n+3)&~3, pos = new Int16Array(bin,at,h.n*3); at += pad(h.n*6); const nor = new Int8Array(bin,at,h.n*3); at += pad(h.n*3); const ao = new Uint8Array(bin,at,h.n*2); at += pad(h.n*2);
    const v = new Float32Array(h.n*3), n = new Float32Array(h.n*3), k = head.scale/32767; for (let i = 0; i < h.n; i++) { v[i*3] = pos[i*3]*k; v[i*3+1] = pos[i*3+2]*k; v[i*3+2] = -pos[i*3+1]*k; n[i*3] = nor[i*3]/127; n[i*3+1] = nor[i*3+2]/127; n[i*3+2] = -nor[i*3+1]/127; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(v,3)); g.setAttribute('normal', new THREE.BufferAttribute(n,3)); g.setAttribute('ao', new THREE.BufferAttribute(ao,2,true));
    if (h.uv) { const u = new Uint16Array(bin,at,h.n*2), w = new Float32Array(h.n*2); at += pad(h.n*4); for (let i = 0; i < w.length; i++) w[i] = u[i]/65535*h.us; g.setAttribute('uv', new THREE.BufferAttribute(w,2)); }
    g.setIndex(new THREE.BufferAttribute(h.w === 2 ? new Uint16Array(bin,at,h.t) : new Uint32Array(bin,at,h.t),1));
    if (!P[h.part]) { const o = new THREE.Group(), c = new THREE.Vector3(); root.add(o); P[h.part] = { o, id:FROM[h.part], c, x:0, vx:0, l:0, vl:0, r:new THREE.Vector3(), ph:(I++)*1.7 }; }
    g.computeBoundingBox(); const q = P[h.part]; if (['main','mesh','lining','lace','rubber','sole','insole'].includes(h.mat)) { const c = new THREE.Vector3(); g.boundingBox.getCenter(c); q.c.copy(c); }
    const m = new THREE.Mesh(g, material(FROM[h.part], h.mat)); m.castShadow = !['stitch','dark','label'].includes(h.mat); m.receiveShadow = true; m.frustumCulled = false; q.o.add(m); meshes.push(m);
  }
  redraw();
  // soft shadow under the finished shoe
  const [sx, st] = draw(256,128); { const g = sx.createRadialGradient(128,64,4,128,64,64); g.addColorStop(0,'rgba(0,0,0,.62)'); g.addColorStop(.45,'rgba(0,0,0,.30)'); g.addColorStop(1,'rgba(0,0,0,0)'); sx.save(); sx.translate(128,64); sx.scale(2,1); sx.translate(-128,-64); sx.fillStyle = g; sx.fillRect(0,0,256,128); sx.restore(); st.needsUpdate = true; }
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(3.7,1.75), new THREE.MeshBasicMaterial({ map:st, transparent:true, depthWrite:false, toneMapped:false })); blob.rotation.x = -Math.PI/2; blob.position.y = -.615; root.add(blob); blob.renderOrder = -1;
  // ---- state and movement
  const S = { W:1, H:1, wide:0, open:0, goal:0, vo:0, t:0, clock:0, dir:0, yaw:Math.PI-.46, vyaw:0, pitch:.20, px:0, py:0, tx:0, ty:0, pick:null, hover:null, spin:0, zoomA:1, zoomE:1, cx:0, cy:0, floods:[], pulse:{}, scale:1, hop:0, vhop:0, bob:1 };
  const v3 = new THREE.Vector3(), v4 = new THREE.Vector3(), q4 = new THREE.Quaternion(), hc = new THREE.Color('#1430ff'), hg = new THREE.Color('#1430ff');
  const api = { THREE, R, scene, cam, root, tilt, P, S, colour, U, hemi, key, meshes,
    size(W, H, dpr, lay) { S.W = W; S.H = H; R.setPixelRatio(dpr); R.setSize(W, H, false); cam.aspect = W/H; S.wide = lay.wide; S.zoomA = lay.a; S.zoomE = lay.e; S.cx = lay.x; S.cy = lay.y; S.cyE = lay.ye; cam.position.set(0,0,20); cam.fov = 2*Math.atan(H/200/20)*180/Math.PI; cam.updateProjectionMatrix(); /* one unit is 100 px at zoom 1 */ },
    open(v) { S.goal = v ? 1 : 0; S.dir = S.t; S.clock = 0; }, focus(p) { S.pick = p; }, over(p) { S.hover = p; }, turn(d) { S.vyaw = d; }, spin(a) { S.spin = a; },
    ground(h) { hg.set(h); },
    paint(p, hex, from, fast) { const c = colour[p]; c.a.value.set(c.hex); c.b.value.set(hex); c.hex = hex; if (from) c.o.value.copy(from); else for (const k in P) if (P[k].id === p) c.o.value.copy(P[k].c); c.f.value = fast ? 9 : 0; if (!fast) S.floods.push(p); if (p === 'tongue') { print.label = hex; redraw(); } if (p === 'insole') { print.insole = hex; redraw(); } },
    name(t) { print.name = t; redraw(); S.poke = S.t; }, redraw() { redraw(); S.poke = S.t; },
    step(dt) {
      S.clock += dt; S.t += dt; if (S.spin) { const d = S.spin*(1-Math.exp(-dt*5)); S.yaw += d; S.spin -= d; if (Math.abs(S.spin) < .001) S.spin = 0; } S.yaw += S.vyaw*dt; S.vyaw *= Math.exp(-dt*3.2);
      S.px += (S.tx-S.px)*(1-Math.exp(-dt*7)); S.py += (S.ty-S.py)*(1-Math.exp(-dt*7)); let sum = 0, n = 0;
      for (const k in P) { const q = P[k], w = S.goal ? (.46-WHEN[k])*.55 : WHEN[k]*.9, g = S.clock > w ? S.goal : q.g ?? 0; q.g = g; const was = q.x, st = g ? 90 : 210, dm = g ? 13 : 24; q.vx += ((g-q.x)*st-q.vx*dm)*dt; q.x += q.vx*dt; if (!g && was > .02 && q.x <= .02) { S.vhop -= .16; api.onland && api.onland(k); } if (!g && q.x < 0) { q.x = 0; q.vx *= -.2; }
        const l = S.pick === q.id && S.goal ? 1 : S.hover === q.id ? .32 : 0; q.vl += ((l-q.l)*120-q.vl*17)*dt; q.l += q.vl*dt; sum += q.x; n++; }
      S.open = sum/n; U.open.value = cl(S.open*1.6); S.vhop += (-S.hop*520-S.vhop*16)*dt; S.hop += S.vhop*dt; hc.lerp(hg, 1-Math.exp(-dt*6)); hemi.groundColor.copy(hc);
      for (let i = S.floods.length-1; i >= 0; i--) { const c = colour[S.floods[i]]; c.f.value += dt*(2.4+c.f.value*2.2); if (c.f.value > 4) { c.f.value = 9; S.floods.splice(i,1); } }
    },
    pose() {
      const o = cl(S.open), z = mix(S.zoomA, S.zoomE, o*o*(3-2*o)); tilt.scale.setScalar(z); tilt.position.set(S.cx/100, mix(S.cy, S.cyE, o)/100, 0); tilt.rotation.set(S.pitch+S.py*.16, S.px*.22, 0); root.rotation.y = S.yaw; root.position.y = S.hop+mix(.06, -.02, o);
      tilt.updateMatrixWorld(); q4.setFromRotationMatrix(root.matrixWorld).invert(); v4.set(0,0,1).applyQuaternion(q4);
      for (const k in P) { const q = P[k], a = OPEN[k].t, b = OPEN[k].w, w = S.wide, x = q.x, f = S.bob*x*.028*Math.sin(S.t*1.25+q.ph); const m = i => mix(a[i], b[i], w)*x; const push = S.pick && S.goal && S.pick !== q.id ? 1.07 : 1;
        const nr = S.pick === q.id ? 1-.42*q.l : push; q.o.position.set(m(0)*nr, m(1)*nr+f, m(2)*nr).addScaledVector(v4, q.l*1.5); const sc = 1+q.l*.05; v3.copy(q.c).multiplyScalar(1-sc); q.o.scale.setScalar(sc); q.o.position.add(v3); const y = Math.sin(S.t*.9+q.ph)*.035*x*S.bob; q.o.rotation.set(m(3)+y, m(4)+y*.6, m(5)-y*.5); v3.copy(q.c); v4b.copy(q.c).applyEuler(q.o.rotation); q.o.position.add(v3.sub(v4b)); }
      key.shadow.intensity = 1-.58*o; blob.material.opacity = cl(1-o*2.4)*.85; key.target.position.copy(tilt.position); key.position.set(-4.2,7.5,6).multiplyScalar(Math.max(1,z)).add(tilt.position); const r = 3.1*z; const c = key.shadow.camera; if (Math.abs(c.right-r) > .02) { c.left = c.bottom = -r; c.right = c.top = r; c.far = 30*Math.max(1,z); c.updateProjectionMatrix(); }
    },
    draw() { api.pose(); if (shade) shade.look(scene, api.live > 1 ? 1 : 3); R.render(scene, cam); },
    dpr(d) { R.setPixelRatio(d); R.setSize(S.W, S.H, false); },
    // 2 the shoe moves, 1 its parts only breathe, 0 it stands
    get live() { return S.clock < 2.4 || S.t-(S.poke ?? -9) < .4 || S.spin || Math.abs(S.vyaw) > .02 || S.floods.length || Math.abs(S.vhop) > .002 || Math.abs(S.tx-S.px)+Math.abs(S.ty-S.py) > .004 || Object.values(P).some(q => Math.abs(q.vl) > .02 || Math.abs(q.vx) > .02) ? 2 : S.goal && S.bob ? 1 : 0; },
    // which part is under a point (pixels), looking a little around it for fingers
    at(x, y, slack = 0) {
      api.pose(); if (!idT) { idT = new THREE.WebGLRenderTarget(17,17); idM = {}; PARTS.forEach((p,i) => idM[p] = new THREE.MeshBasicMaterial({ color:new THREE.Color().setRGB((i+1)/255,0,0,THREE.LinearSRGBColorSpace), toneMapped:false })); }
      const keep = meshes.map(m => m.material), b = blob.visible, bufl = new Uint8Array(17*17*4), sz = slack ? 17*2.2 : 17*.2; blob.visible = false; meshes.forEach(m => { m.material = idM[m.parent._id]; }); const sh = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false; const en = scene.environment; scene.environment = null; cam.setViewOffset(S.W, S.H, x-sz/2, y-sz/2, sz, sz); R.setRenderTarget(idT); R.clear(); R.render(scene, cam); R.readRenderTargetPixels(idT,0,0,17,17,bufl); R.setRenderTarget(null); cam.clearViewOffset(); scene.environment = en; R.shadowMap.autoUpdate = sh; blob.visible = b; meshes.forEach((m,i) => m.material = keep[i]);
      let best = 1e9, hit = null; for (let j = 0; j < 17; j++) for (let i = 0; i < 17; i++) { const v = bufl[(j*17+i)*4]; if (v) { const d = (i-8)**2+(j-8)**2; if (d < best) { best = d; hit = PARTS[v-1]; } } } return hit;
    },
    // the point of a part nearest to the camera under the finger, in the coordinates of the part: that is where its new colour begins
    touch(p, x, y) { ray.setFromCamera(v2.set(x/S.W*2-1, 1-y/S.H*2), cam); const l = ray.intersectObjects(meshes.filter(m => m.parent._id === p), false)[0]; return l ? l.object.parent.worldToLocal(l.point.clone()) : null; },
    screen(k) { v3.copy(P[k].c); P[k].o.localToWorld(v3); v3.project(cam); return [(v3.x+1)/2*S.W, (1-v3.y)/2*S.H]; }
  };
  const v4b = new THREE.Vector3(), v2 = new THREE.Vector2(), ray = new THREE.Raycaster(); let idT = null, idM = null; for (const k in P) P[k].o._id = P[k].id;
  return api;
}
