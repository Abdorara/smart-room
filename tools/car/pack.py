# python pack.py name : EXR layers -> pictures for the shader. D: light on white (3 lamps). S: chrome, glass, reflections (3 lamps). M: dust, mud, paint. N: roof, glass, car. T: colour of lenses and leather
import OpenEXR, numpy as np, sys, os, json
from scipy.ndimage import map_coordinates, gaussian_filter, zoom
from PIL import Image
def rd(f):
    o = {}
    for p in OpenEXR.File(f, separate_channels=True).parts:
        for k, c in p.channels.items(): o[k.split('.', 1)[1]] = c.pixels.astype(np.float32)
    return o
R_ = np.random.default_rng(5); VOL = R_.random((64, 64, 64)).astype(np.float32); VV = R_.random((32, 32, 32, 4)).astype(np.float32)
def vn(p, f, s=(1, 1, 1), o=0):
    q = p*np.float32(f)*np.array(s, np.float32)+np.float32(7.3+o); i = np.floor(q); t = q-i; t = t*t*t*(t*(t*6-15)+10); i = i.astype(np.int64) & 63; j = (i+1) & 63; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                r = r+VOL[(j if a else i)[..., 0], (j if b else i)[..., 1], (j if c else i)[..., 2]]*(t[..., 0] if a else 1-t[..., 0])*(t[..., 1] if b else 1-t[..., 1])*(t[..., 2] if c else 1-t[..., 2])
    return r
def fbm(p, f, n=4, s=(1, 1, 1), o=0): return sum(vn(p, f*2.03**k, s, o+k*11)*.5**k for k in range(n))/(2-2*.5**n)
def drops(p, f, o=0): # marks of dried rain: distance to the nearest of scattered points, and its size
    q = p*np.float32(f)+np.float32(3.1+o); i = np.floor(q); best = np.full(p.shape[:-1], 9, np.float32); sz = np.zeros(p.shape[:-1], np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                j = i+np.array([a, b, c], np.float32); h = VV[(j[..., 0].astype(int)) & 31, (j[..., 1].astype(int)) & 31, (j[..., 2].astype(int)) & 31]; r = .10+.32*h[..., 3]**2; d = np.sqrt(((j+.15+.7*h[..., :3]-q)**2).sum(-1))/r; m = d < best; best[m] = d[m]; sz[m] = r[m]
    return best, sz
sst = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def dust(p, n, car): # how much lies where: more on top, runs of rain on the sides, splashes low down
    up = np.clip(n[..., 2], 0, 1); a = fbm(p, 5, 4); b = fbm(p, 34, 3, o=40); c = vn(p, 260, o=5); z = p[..., 2]
    d = .70+.24*up+.34*(a-.5)+.20*(b-.5)+.10*(c-.5)
    run = fbm(p, 24, 3, (1, 1, .10), 60); side = 1-sst(.55, .9, up); d = d-side*.55*sst(.55, .78, run)*(.45+.55*sst(.3, 1.0, z))
    r, sz = drops(p, 26); ring = np.exp(-((r-.86)/.13)**2)*.30-.34*np.exp(-(r/.62)**4); d = d+ring*sst(.16, .3, sz)*(.55+.45*up); r2, s2 = drops(p, 61, 9); d = d+(np.exp(-((r2-.8)/.2)**2)*.16-.2*np.exp(-(r2/.55)**4))*(b > .45)
    mz = z+.16*(fbm(p, 7, 3, o=80)-.5); mud = sst(.56, .20, mz)*sst(.40, .62, fbm(p, 30, 4, o=90)+.30*sst(.5, .22, mz)); s, sm = drops(p, 19, 21); mud = np.maximum(mud, sst(1.05, .8, s)*(sm > .2)*sst(.85, .45, z))
    g = fbm(p, 1.7, 5, o=120)*.5+fbm(p, 60, 3, o=130)*.3+.2*vn(p, 330, o=7); dg = .86+.5*(g-.5); return np.clip(np.where(car, d+mud*.35, dg), 0, 1.2)/1.2, np.where(car, mud, .25*sst(.5, .7, fbm(p, 3, 4, o=140)))
def ds(x): h, w = x.shape[0]//2, x.shape[1]//2; return x[:h*2, :w*2].reshape(h, 2, w, 2, *x.shape[2:]).mean((1, 3))
def save(a, f, q=78, sub='4:4:4', size=None):
    im = Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)); im = im.resize(size, Image.LANCZOS) if size else im
    if f.endswith('.avif'): im.save(f, quality=q, subsampling=sub, speed=3)
    else: im.save(f, quality=q, method=6) if f.endswith('.webp') else im.save(f, quality=q, subsampling=0) if f.endswith('.jpg') else im.save(f)
    return os.path.getsize(f)
if __name__ == '__main__':
    name = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else 'tex'; q = int(sys.argv[3]) if len(sys.argv) > 3 else 66; os.makedirs(out, exist_ok=True)
    A = rd(f'plates/{name}_data.exr'); P = np.stack([A['Position.'+k] for k in 'XYZ'], -1); N = np.stack([A['Normal.'+k] for k in 'XYZ'], -1); I = np.round(A['pid.X']).astype(int); TI = np.stack([A['tint.'+k] for k in 'RGB'], -1); del A
    if len(sys.argv) > 4: P = P[::2, ::2].copy(); N = N[::2, ::2].copy()
    car = (I != 7) & (I != 0)
    fast = len(sys.argv) > 4; P1, N1, c1 = (P, N, car[::2, ::2]) if fast else (P, N, car); d = np.empty(c1.shape, np.float32); m = np.empty(c1.shape, np.float32)
    for y in range(0, len(c1), 250): d[y:y+250], m[y:y+250] = dust(P1[y:y+250], N1[y:y+250], c1[y:y+250])
    dd = (lambda x: x) if fast else ds
    C = rd(f'plates/{name}_clay.exr'); D = np.stack([C['Combined.'+k] for k in 'RGB'], -1)/.8; C = rd(f'plates/{name}_spec.exr'); Sp = np.stack([C['Combined.'+k] for k in 'RGB'], -1)
    print(name, D.shape, 'D 99%', np.percentile(D, 99, (0, 1)), 'S 99.5%', np.percentile(Sp, 99.5, (0, 1)))
    sz = {}
    sz['D'] = save((np.clip(D/3.0, 0, 1))**(1/2.2), f'{out}/{name}-d.avif', q+18); sz['S'] = save((np.clip(Sp/6.0, 0, 1))**(1/2.6), f'{out}/{name}-s.avif', q+14)
    f = lambda c: ds(c.astype(np.float32))
    sz['M'] = save(np.stack([dd(d), dd(m), f(I == 1)], -1), f'{out}/{name}-m.avif', max(50, q-14)); sz['N'] = save(np.stack([f(I == 8), f(I == 2), f(car)], -1), f'{out}/{name}-n.avif', q)
    W, H = D.shape[1], D.shape[0]; zone = np.zeros(I.shape, np.uint8); zone[(I == 1) | (I == 8) | (I == 5) | (I == 9) | (I == 10)] = 1; zone[I == 2] = 2; zone[(I == 3)] = 3; zone[I == 4] = 4
    if name in ('phone', 'desk'): # round lamps count with their ring: grow them a little
        from scipy.ndimage import binary_dilation; lm = binary_dilation(I == 4, iterations=max(4, W//130)) & car; zone[lm & (zone != 2)] = 4
    gw = 72; gh = round(gw*H/W); zz = np.array([[np.bincount(zone[int(y*2*H/gh):int((y+1)*2*H/gh), int(x*2*W/gw):int((x+1)*2*W/gw)].ravel(), minlength=5).argmax() for x in range(gw)] for y in range(gh)]); s = ''.join(map(str, zz.ravel())); json.dump(dict(w=gw, h=gh, z=s), open(f'{out}/{name}-z.json', 'w'))
    f_ = f'plates/{name}_lamp.exr'
    if os.path.exists(f_): C = rd(f_); L = np.stack([C['Combined.'+k] for k in 'RGB'], -1); print('L 99.9%', np.percentile(L, 99.9, (0, 1)), L.max((0, 1))); sz['L'] = save(np.sqrt(L/(L+1.5)), f'{out}/{name}-l.avif', 72, '4:4:4', (W//2, H//2))
    sz['Z'] = save(np.stack([f(zone == 2), f(zone == 3), f(zone == 4)], -1), f'{out}/{name}-z.avif', 60, '4:4:4', (W//2, H//2))
    TT = ds(np.where(((I == 4) | (I == 10))[..., None], TI, 1.)); sz['T'] = save(np.clip(TT, 0, 1)**(1/2.2), f'{out}/{name}-t.webp', 80, None, (W//2, H//2))
    # colour of the lenses and of the leather behind the glass
    print(sz, [int((zz == k).sum()) for k in range(5)])
