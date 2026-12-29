import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
// Offline-style renderer (wide: true for scenes about 7 units across or more, st.flat: true when the surface faces the camera): many passes per frame, each with one point of an area light, one direction of the sky, one point of the lens.
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
export function studio({ W, H, canvas, wide = false, shadow = 2048, soft = 2.2 }) {
  const R = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true }); R.setPixelRatio(1); R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = soft ? THREE.PCFShadowMap : THREE.BasicShadowMap; R.toneMapping = THREE.NoToneMapping;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, W / H, .1, 80);
  const env = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .03).texture;
  const mk = () => { const l = new THREE.DirectionalLight('#fff', 1); l.castShadow = true; l.shadow.mapSize.set(shadow, shadow); l.shadow.bias = wide ? -.0009 : -.00025; l.shadow.normalBias = wide ? .035 : 9 / shadow; l.shadow.radius = soft; scene.add(l, l.target); return l; };
  const key = mk(), sky = mk(); if (wide) { sky.shadow.radius = soft * 1.4; sky.shadow.normalBias = .06; sky.shadow.bias = -.0015; } else { sky.shadow.mapSize.set(shadow / 2, shadow / 2); sky.shadow.radius = soft * 2; sky.shadow.normalBias = 14 / shadow; }
  const st = { target: new THREE.Vector3(0, 1.3, 0), radius: 3.4, keyDir: new THREE.Vector3(-.55, .9, .8), keySize: .22, keyI: 2.6, keyC: '#fff4e2', skyI: 2.2, skyC: '#ffffff', bounceC: '#f3a6b8', bounceI: .9, flat: false, aperture: 0, focus: 6, exposure: 1 };
  const opt = { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true };
  const one = new THREE.WebGLRenderTarget(W, H, { ...opt, type: THREE.HalfFloatType }), acc = new THREE.WebGLRenderTarget(W, H, { ...opt, type: THREE.FloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  const vs = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
  const add = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: one.texture }, w: { value: 1 } }, vertexShader: vs, fragmentShader: 'uniform sampler2D t;uniform float w;varying vec2 v;void main(){vec4 c=texture2D(t,v);gl_FragColor=vec4(min(c.rgb,vec3(6.))*w,clamp(c.a,0.,1.)*w);}', blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false, transparent: true }));
  const out = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: acc.texture }, e: { value: 1 }, s: { value: 0 } }, vertexShader: vs, depthTest: false, depthWrite: false, fragmentShader: `uniform sampler2D t;uniform float e,s;varying vec2 v;
    vec3 neutral(vec3 c){float x=min(c.r,min(c.g,c.b));float o=x<.08?x-6.25*x*x:.04;c-=o*.6;float p=max(c.r,max(c.g,c.b));const float a=.76;if(p<a)return c;float d=1.-a;float n=1.-d*d/(p+d-a);c*=n/p;float g=1.-1./(.15*(p-n)+1.);return mix(c,vec3(n),g);}
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+s)*43758.5453);}
    void main(){vec4 a=texture2D(t,v);vec3 c=neutral(max(a.rgb/max(a.a,1e-4)*e,0.));c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));c+=(h(gl_FragCoord.xy)-.5)*.006;float A=clamp(a.a,0.,1.);gl_FragColor=vec4(c*A,A);}` }));
  const d = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), q = new THREE.Vector3(), base = new THREE.Vector3(), right = new THREE.Vector3(), up = new THREE.Vector3();
  const aim = (l, dir, wide = 1) => { l.position.copy(st.target).addScaledVector(dir, st.radius * 2.2); l.target.position.copy(st.target); l.target.updateMatrixWorld(); const c = l.shadow.camera, r = st.radius * wide; if (c.right !== r) { c.left = c.bottom = -r; c.right = c.top = r; c.near = .1; c.far = st.radius * 2.2 + 24; c.updateProjectionMatrix(); } };
  function render(N, seed = 0, step) {
    cam.updateMatrixWorld(); base.copy(cam.position); right.setFromMatrixColumn(cam.matrixWorld, 0); up.setFromMatrixColumn(cam.matrixWorld, 1);
    d.copy(st.keyDir).normalize(); a.set(0, 1, 0).cross(d).normalize(); b.copy(d).cross(a);
    R.autoClear = true; R.setRenderTarget(acc); R.setClearColor(0, 0); R.clear();
    for (let i = 0; i < N; i++) { if (step) { step((i + .5)/N - .5); cam.updateMatrixWorld(); base.copy(cam.position); right.setFromMatrixColumn(cam.matrixWorld, 0); up.setFromMatrixColumn(cam.matrixWorld, 1); }
      const k = i + 1, u = halton(k, 2), v = halton(k, 3), r = Math.sqrt(u) * st.keySize, t = v * 6.28318;
      q.copy(d).addScaledVector(a, r * Math.cos(t)).addScaledVector(b, r * Math.sin(t)).normalize(); aim(key, q); key.color.set(st.keyC); key.intensity = st.keyI;
      const low = i % 4 === 3, y = .2 + .8 * halton(k, 5), g = halton(k, 7) * 6.28318, s = Math.sqrt(1 - y * y); if (st.flat) q.set(s * Math.cos(g), s * Math.sin(g), low ? -y : y); else { q.set(s * Math.cos(g), low ? -y : y, s * Math.sin(g)); if (q.z < -.35) q.z *= -1; q.normalize(); } aim(sky, q, low ? 3.4 : 1); sky.color.set(low ? st.bounceC : st.skyC); sky.intensity = low ? st.bounceI * 4 : st.skyI * 4 / 3;
      const jx = halton(k, 11) - .5, jy = halton(k, 13) - .5, la = Math.sqrt(halton(k, 17)) * st.aperture, lt = halton(k, 19) * 6.28318, lx = la * Math.cos(lt), ly = la * Math.sin(lt);
      cam.position.copy(base).addScaledVector(right, lx).addScaledVector(up, ly); cam.updateProjectionMatrix(); const e = cam.projectionMatrix.elements; e[8] += -e[0] * lx / st.focus + jx * 2 / W; e[9] += -e[5] * ly / st.focus + jy * 2 / H; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld();
      R.autoClear = true; R.setRenderTarget(one); R.render(scene, cam);
      R.autoClear = false; R.setRenderTarget(acc); add.material.uniforms.w.value = 1 / N; add.render(R);
    }
    cam.position.copy(base); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    R.autoClear = true; R.setRenderTarget(null); out.material.uniforms.e.value = st.exposure; out.material.uniforms.s.value = seed % 7; out.render(R);
  }
  return { THREE, R, scene, cam, env, key, sky, st, render };
}
// a colour backdrop: floor that curves up into a wall
export function sweep(THREE, colour, z = -2.6, r = 2.2) { // seen from the front only
  const pts = []; for (let i = 0; i <= 1; i++) pts.push([14 - i * (14 - (z + r)), 0]); for (let i = 1; i <= 24; i++) { const a = i / 24 * Math.PI / 2; pts.push([z + r - Math.sin(a) * r, r - Math.cos(a) * r]); } pts.push([z, 16]);
  const g = new THREE.PlaneGeometry(1, 1, 1, pts.length - 1), p = g.attributes.position; pts.forEach(([zz, yy], j) => { p.setXYZ(j * 2, -22, yy, zz); p.setXYZ(j * 2 + 1, 22, yy, zz); }); g.setIndex(pts.slice(1).flatMap((_, j) => [j * 2, j * 2 + 1, j * 2 + 2, j * 2 + 1, j * 2 + 3, j * 2 + 2])); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: colour, side: THREE.DoubleSide })); m.receiveShadow = true; return m;
}
export const ease = { io: x => (x = Math.max(0, Math.min(1, x)), x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2), o: x => 1 - Math.pow(1 - Math.max(0, Math.min(1, x)), 3), o5: x => 1 - Math.pow(1 - Math.max(0, Math.min(1, x)), 5), s: x => (x = Math.max(0, Math.min(1, x)), x * x * (3 - 2 * x)), back: (x, k = 1.4) => { x = Math.max(0, Math.min(1, x)) - 1; return 1 + (k + 1) * x * x * x + k * x * x; } };
export const prog = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
export const mix = (a, b, k) => a + (b - a) * k;
