# python3 final8.py [sheet times]: joins the desert (A), the laptop (B), the storm that leads back to the start, and the words
import cv2, sys, os, numpy as np
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(min(1., max(0., (x-a)/(b-a)))); TX = [('t0', -.55, 2.02), ('t1', 2.32, 3.74), ('t2', 4.0, 5.36), ('t3', 5.62, 6.94), ('t4', 7.06, 7.70), ('t5', 8.10, 9.10), ('t6', 9.95, 11.98), ('t7', 12.10, 13.98), ('t8', 14.10, 15.36)]
P = {k: cv2.imread(f'T/texts-{k}.png', -1).astype(np.float32) for k, _, _ in TX}
def rd(d, f): return cv2.imread(f'{d}/{f+1000:05d}.jpg').astype(np.float32)/255
def grade(im, k): # the desert: deeper shadows, warmer light
    if k <= 0: return im
    y = np.clip(im, 0, 1)**1.42*1.42; l = y@np.float32([.11, .59, .30]); y = l[..., None]+(y-l[..., None])*.80; y = np.where(y > .8, .8+.2*(1-np.exp(-(y-.8)/.2)), y); return im*(1-k)+y*k
rng = np.random.default_rng(2); NZ = [cv2.resize(rng.random((h, w)).astype(np.float32), (3240, 1920), interpolation=cv2.INTER_CUBIC) for h, w in ((5, 6), (14, 13), (48, 30))]
def storm(im, k, t): # sand blown across the lens
    if k <= 0: return im
    n = 0
    for a, (N_, v, w) in enumerate(zip(NZ, (1500, 2300, 3300), (.5, .32, .18))): x = int(t*v) % 2160; n = n+N_[:, x:x+1080]*w
    a = np.clip(k*1.9-(1-n)*.9, 0, 1)[..., None]*min(1, k*1.6); c = np.float32([.33, .53, .70])*(.70+.55*n[..., None]); return im*(1-a)+c*a
def frame(f):
    t = f/30
    if t < 9.02: im = rd('A', f)
    elif t < 9.36: k = ss(9.02, 9.36, t); im = rd('A', f)*(1-k)+rd('B', f)*k
    elif t < 15.62: im = rd('B', f)
    else: im = rd('A', f-480)
    if t < 8.1 or t > 15.62: im = grade(im, 1-ss(7.84, 7.99, t) if t < 8.1 else 1)
    s = ss(14.95, 15.55, t)*(1-ss(15.66, 15.985, t)); im = storm(im, s, t)
    for k, a, b in TX:
        u = t-16 if k == 't0' and t > 10 else t; e = ss(a, a+.12, u)*(1-ss(b-.10, b, u))
        if k == 't0' and u < 0: e = ss(-.30, -.05, u)
        if e <= 0: continue
        q = P[k]; dy = 26*(1-min(1, max(0, (u-a)/.24)))**3 if k != 't0' else 0
        if dy > .3: q = cv2.warpAffine(q, np.float32([[1, 0, 0], [0, 1, dy]]), (1080, 1920))
        al = q[..., 3:]/255*e; im = im*(1-al)+q[..., :3]/255*al
    return (np.clip(im, 0, 1)*255+.5).astype(np.uint8)
if len(sys.argv) > 1: T_ = [float(x) for x in sys.argv[1].split(',')]; r = [cv2.resize(frame(round(t*30)), (324, 576), interpolation=cv2.INTER_AREA) for t in T_]; r += [r[0]*0]*(-len(r) % 8); cv2.imwrite('o/final.jpg', np.vstack([np.hstack(r[i:i+8]) for i in range(0, len(r), 8)]), [1, 92])
else:
    os.makedirs('F8', exist_ok=True)
    for f in range(480): cv2.imwrite(f'F8/{f:04d}.jpg', frame(f), [1, 97])
