# where things are on each picture: python meta.py name -> tex json
import sys, json, numpy as np; from pack import rd
sys.path.insert(0, 'car')
for name in sys.argv[2:]:
    A = rd(f'plates/{name}_data.exr'); I = np.round(A['pid.X']).astype(int); X, Y, Z = (A['Position.'+k] for k in 'XYZ'); H, W = I.shape; car = (I != 7) & (I != 0); o = dict(pw=W//2, ph=H//2)
    bb = lambda m: [round(float(v), 4) for v in ((lambda y, x: (x.min()/W, y.min()/H, x.max()/W, y.max()/H))(*np.where(m)))]; o['car'] = bb(car); L = []
    for s in (1, -1):
        m = (I == 4) & (np.hypot(Y-s*.553, Z-.672) < .11) & (X > 1.5)
        if m.sum() > 300: y, x = np.where(m); o.setdefault('lensr', round(float((np.percentile(y, 99.8)-np.percentile(y, .2))/2/H), 5)); L.append([round(float(x.mean()/W), 4), round(float(y.mean()/H), 4)])
    if len(L) == 2: o['lamps'] = L
    if name == 'eye': o['lx'], o['ly'] = L[0]
    if name.startswith('rear'): o['win'] = bb((I == 2) & (X < -.6) & (np.abs(Y) < .55))
    if not __import__('os').path.exists(f'{sys.argv[1]}/{name}-z.json'): json.dump(o, open(f'{sys.argv[1]}/{name}-meta.json', 'w')); print(name, o); continue
    z = json.load(open(f'{sys.argv[1]}/{name}-z.json')); o['w'], o['h'], o['z'] = z['w'], z['h'], z['z']; g = np.array([int(c) for c in z['z']]).reshape(z['h'], z['w']); C = []
    for k in (1, 2, 3, 4): y, x = np.where(g == k); C.append([round(float(np.median(x)+.5)/z['w'], 3), round(1-float(np.median(y)+.5)/z['h'], 3)] if len(x) else [.5, .5])
    o['c'] = C; json.dump(o, open(f'{sys.argv[1]}/{name}-meta.json', 'w')); print(name, {k: v for k, v in o.items() if k != 'z'})
