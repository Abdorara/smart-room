# The body of the car as one smooth function G(p)=0: three views (side, top, front) cut out of a block with soft edges,
# then doors, windows, trims as small heights on it. Own design, no real model.
import numpy as np, sys, time
from scipy.interpolate import splprep, splev
from scipy.ndimage import map_coordinates, spline_filter, gaussian_filter
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
from skimage.draw import polygon2mask
def spline(P, n=4000, closed=True):
    P = np.array(P, float); P = np.vstack([P, P[:1]]) if closed else P
    d = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(P, axis=0), axis=1)))]
    t, _ = splprep(P.T, u=d/d[-1], s=0, per=closed, k=3); return np.array(splev(np.linspace(0, 1, n), t)).T
def rpoly(P, r, n=40): # polygon with round corners
    P = np.array(P, float); N = len(P); r = np.broadcast_to(r, N); o = []
    for i in range(N):
        a, b, c = P[i-1], P[i], P[(i+1) % N]; u = (a-b)/np.linalg.norm(a-b); w = (c-b)/np.linalg.norm(c-b); th = np.arccos(np.clip(u@w, -1, 1)); l = r[i]/np.tan(th/2)
        p, q = b+u*l, b+w*l; m = (u+w)/np.linalg.norm(u+w); C = b+m*r[i]/np.sin(th/2); a0 = np.arctan2(*(p-C)[::-1]); a1 = np.arctan2(*(q-C)[::-1]); da = (a1-a0+np.pi) % (2*np.pi)-np.pi; A = a0+da*np.linspace(0, 1, n); o.append(C+r[i]*np.stack([np.cos(A), np.sin(A)], 1))
    return np.vstack(o)
def dense(P, h=.0006, closed=True):
    P = np.vstack([P, P[:1]]) if closed else P; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], int(d[-1]/h)); return np.stack([np.interp(t, d, P[:, k]) for k in (0, 1)], 1)
class F2: # signed distance of a closed curve, or distance to an open one, as a smooth picture
    def __init__(s, P, box, h=.004, closed=True, sm=0):
        (x0, x1), (y0, y1) = box; s.o = np.array([x0, y0]); s.h = h; X = np.arange(x0, x1, h); Y = np.arange(y0, y1, h); g = np.stack(np.meshgrid(X, Y, indexing='ij'), -1); D = dense(np.array(P), h/4, closed); d = cKDTree(D).query(g.reshape(-1, 2), workers=2)[0].reshape(g.shape[:2])
        if closed: d = np.where(polygon2mask(g.shape[:2], (np.array(P)-s.o)/h), -d, d)
        if sm: d = gaussian_filter(d, sm, mode='nearest')
        s.c = spline_filter(d, order=3, mode='nearest'); s.n = np.array(d.shape)
    def __call__(s, a, b): return map_coordinates(s.c, [(a-s.o[0])/s.h, (b-s.o[1])/s.h], order=3, mode='nearest', prefilter=False)
smax = lambda a, b, k: np.maximum(a, b)+np.maximum(k-np.abs(a-b), 0)**2/(4*k)
smin = lambda a, b, k: -smax(-a, -b, k)
sst = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
SB, PB, FB = ((-2.1, 2.1), (-.1, 1.7)), ((-2.1, 2.1), (-1.1, 1.1)), ((-1.1, 1.1), (-.1, 1.7))
mir = lambda P: list(P)+[(x, -y) for x, y in P[::-1] if abs(y) > 1e-6]
mirf = lambda P: list(P)+[(-y, z) for y, z in P[::-1] if abs(y) > 1e-6]
S1 = F2(spline([(1.62, .30), (1.70, .42), (1.715, .56), (1.66, .70), (1.50, .795), (1.1, .872), (.62, .92), (0, .912), (-.7, .905), (-1.2, .865), (-1.52, .775), (-1.70, .63), (-1.75, .48), (-1.70, .34), (-1.5, .25), (0, .205), (1.42, .23)]), SB, sm=3.5)
P1 = F2(spline(mir([(1.715, 0), (1.70, .2), (1.62, .38), (1.36, .51), (.9, .635), (.5, .715), (.1, .745), (-.6, .742), (-1.2, .69), (-1.55, .56), (-1.70, .36), (-1.75, 0)])), PB, sm=3.5)
F1 = F2(spline(mirf([(0, .16), (.35, .17), (.60, .21), (.70, .34), (.745, .50), (.748, .62), (.725, .76), (.66, .88), (.50, .97), (0, 1.02)])), FB, sm=3.5)
S3 = F2(spline([(1.56, .28), (1.655, .42), (1.675, .58), (1.65, .74), (1.55, .835), (1.36, .872), (1.0, .855), (.62, .775), (.33, .655), (.24, .53), (.36, .40), (.56, .28), (.80, .20), (1.2, .19)]), SB, sm=3.5)
S4 = F2(spline([(-.72, .24), (-.54, .36), (-.47, .52), (-.60, .68), (-.86, .795), (-1.2, .84), (-1.5, .81), (-1.69, .70), (-1.745, .54), (-1.70, .36), (-1.58, .26), (-1.0, .2)]), SB, sm=3.5)
S2 = F2(spline([(.80, .66), (.665, .90), (.44, 1.155), (.24, 1.318), (.0, 1.378), (-.36, 1.392), (-.72, 1.345), (-1.0, 1.19), (-1.24, .97), (-1.42, .70), (-.3, .56)]), SB, sm=3.5)
F2_ = F2(spline(mirf([(0, .45), (.45, .48), (.655, .62), (.668, .88), (.625, 1.10), (.565, 1.26), (.44, 1.355), (.2, 1.40), (0, 1.408)])), FB, sm=3.5)
P2 = F2(spline(mir([(.80, 0), (.745, .33), (.60, .56), (.25, .655), (-.35, .668), (-.85, .635), (-1.2, .52), (-1.37, .28), (-1.42, 0)])), PB, sm=3.5)
# lines on the body
DOOR = F2(rpoly([(.515, .325), (.515, .945), (.185, 1.283), (-.325, 1.300), (-.345, .315)], [.10, .05, .09, .05, .09]), SB, .003)
W1 = F2(rpoly([(.435, .950), (.150, 1.242), (-.285, 1.262), (-.285, .950)], [.03, .055, .035, .035]), SB, .003)
W2 = F2(rpoly([(-.375, .950), (-.375, 1.262), (-.70, 1.218), (-.975, .965)], [.035, .035, .07, .035]), SB, .003)
A0 = np.array([.655, .910]); A1 = np.array([.235, 1.320]); TA = (A1-A0)/np.linalg.norm(A1-A0)
B0 = np.array([-1.285, .925]); B1 = np.array([-.75, 1.335]); TB = (B1-B0)/np.linalg.norm(B1-B0)
UB = ((-1.1, 1.1), (-.6, 1.2))
WF = F2(rpoly([(-.565, .060), (-.455, .505), (.455, .505), (.565, .060)], [.055, .075, .075, .055]), UB, .003)
WR = F2(rpoly([(-.485, .070), (-.405, .560), (.405, .560), (.485, .070)], [.07, .09, .09, .07]), UB, .003)
HOOD = F2(spline([(1.585, 0), (1.565, .16), (1.45, .29), (1.15, .40), (.80, .505), (.70, .50), (.735, .25), (.745, 0), (.735, -.25), (.70, -.50), (.80, -.505), (1.15, -.40), (1.45, -.29), (1.565, -.16)]), PB, .003)
LID = F2(rpoly([(-1.365, -.40), (-1.365, .40), (-1.80, .335), (-1.80, -.335)], [.05, .05, .02, .02]), PB, .003)
GR = F2(rpoly([(-.315, .435), (-.255, .615), (.255, .615), (.315, .435)], [.055, .07, .07, .055]), FB, .003)
FUEL = np.array([-1.235, .705])
DRIP = F2(spline([(.245, 1.262), (.10, 1.303), (-.30, 1.318), (-.70, 1.272), (-.93, 1.150), (-1.08, 1.020)], closed=False), SB, .003, closed=False)
AX = [(1.075, .292, .348), (-1.125, .292, .342)]; LX, LY, LZ = 1.655, .553, .672 # wheels and lamps
def base(p):
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]
    b = smax(smax(S1(x, z), P1(x, y), .16), F1(y, z), .16)
    f = smax(S3(x, z), np.abs(y-.548)-.192, .17); r = smax(S4(x, z), np.abs(y-.545)-.198, .18)
    g = smax(smax(S2(x, z), P2(x, y), .12), F2_(y, z), .12)
    return smin(smin(smin(b, f, .075), r, .085), g, .035)
def feats(p):
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]; far = 9.
    ua = (x-A0[0])*TA[0]+(z-A0[1])*TA[1]; ub = (x-B0[0])*TB[0]+(z-B0[1])*TB[1]; na = (x-A0[0])*TA[1]-(z-A0[1])*TA[0]; nb = -(x-B0[0])*TB[1]+(z-B0[1])*TB[0]
    side = y > .46
    w = np.where(side & (np.abs(na) > .0), np.minimum(W1(x, z), W2(x, z)), far)
    wf = np.where((x > .05) & (np.abs(na) < .13), WF(p[:, 1], ua), far); wr = np.where((x < -.55) & (np.abs(nb) < .16), WR(p[:, 1], ub), far)
    win = np.minimum(np.where((x > .05) & (wf < .04), far, w), far); win = np.where((x < -.6) & (wr < .04), far, win); win = np.minimum(np.minimum(win, wf), wr)
    door = np.where(side, np.abs(DOOR(x, z)), far); hood = np.where((z > .60) & (x > .6), np.abs(HOOD(x, p[:, 1])), far); lid = np.where((z > .56) & (x < -1.2), np.abs(LID(x, p[:, 1])), far)
    fuel = np.where(side & (p[:, 1] < 0), np.abs(np.hypot(x-FUEL[0], z-FUEL[1])-.052), far)
    shut = np.minimum(np.minimum(door, hood), np.minimum(lid, fuel))
    gr = np.where(x > 1.4, GR(p[:, 1], z), far)
    arch = np.minimum(*[np.hypot(x-a, z-b)-r for a, b, r in AX]); arch = np.where(y > .40, arch, far)
    drip = np.where((y > .43), DRIP(x, z), far)
    # chrome line on the side, and one on the bonnet
    zs = .655+.012*np.cos(x*1.1); st = np.where(side, np.maximum(np.abs(z-zs), np.maximum(x-.62, -x-.70)), far); st = np.minimum(st, np.where((z > .7) & (y < .1), np.maximum(y, np.maximum(x-1.50, .775-x)), far))
    return win, shut, gr, arch, drip, st
def G(p, parts=False):
    f = base(p); win, shut, gr, arch, drip, st = feats(p); y = np.abs(p[:, 1]); x, z = p[:, 0], p[:, 2]
    h = -.0070*np.exp(-(shut/.0030)**4)*(win > .012)
    h = h-.0045*(1-sst(-.004, .001, win))+.0075*np.sqrt(np.clip(1-((win-.0085)/.0095)**2, 0, 1))
    h = h+.0055*np.sqrt(np.clip(1-(st/.0085)**2, 0, 1))+.0075*np.sqrt(np.clip(1-(drip/.0085)**2, 0, 1))*(win > .016)
    h = h+.010*np.exp(-((arch-.012)/.012)**2)+.013*np.sqrt(np.clip(1-((gr-.013)/.014)**2, 0, 1))
    g = f-h
    well = np.maximum(arch, .415-y); g = smax(g, -well, .006)
    lamp = np.maximum(np.hypot(y-LY, z-LZ-.0)-.098, 1.50-x); g = np.maximum(g, -lamp)
    cav = np.maximum(gr, 1.60-x); g = smax(g, -cav, .004)
    return g
def grad(p, e=.0004):
    o = np.zeros_like(p)
    for k in range(3): d = np.zeros(3); d[k] = e; o[:, k] = (G(p+d)-G(p-d))/(2*e)
    return o
def chunks(fn, p, n=400000): return np.concatenate([fn(p[i:i+n]) for i in range(0, len(p), n)]) if len(p) else np.zeros((0,)+fn(np.zeros((1, 3))).shape[1:])
def project(p, it=3):
    for _ in range(it):
        g = chunks(G, p); d = chunks(grad, p); n2 = (d**2).sum(1); s = np.clip(g/np.maximum(n2, .15), -.006, .006); p = p-d*s[:, None]
    return p
def build(h=.010, levels=3, tight=1.0, fine=.0016):
    t0 = time.time(); X, Y, Z = np.arange(-1.86, 1.80, h), np.arange(-.80, .80+h, h), np.arange(.12, 1.46, h)
    V = np.empty((len(X), len(Y), len(Z)), np.float32)
    for i in range(0, len(X), 16): q = np.stack(np.meshgrid(X[i:i+16], Y, Z, indexing='ij'), -1); V[i:i+16] = base(q.reshape(-1, 3)).reshape(q.shape[:3])
    # wells, lamps and grille are cut on the grid too
    for i in range(0, len(X), 16): q = np.stack(np.meshgrid(X[i:i+16], Y, Z, indexing='ij'), -1).reshape(-1, 3); m = np.abs(V[i:i+16].reshape(-1)) < .5; r = V[i:i+16].reshape(-1).copy(); r[m] = G(q[m]); V[i:i+16] = r.reshape(V[i:i+16].shape)
    v, t, _, _ = marching_cubes(V, 0, spacing=(h,)*3); v = v+[X[0], Y[0], Z[0]]; t = t[:, ::-1] if np.einsum("ij,ij->i", v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() < 0 else t; print('mc', len(v), len(t), time.time()-t0, flush=True); v = project(v, 3)
    for L in range(levels):
        E = np.sort(np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.reshape(3, -1).T
        a, b = v[u[:, 0]], v[u[:, 1]]; ln = np.linalg.norm(a-b, axis=1); m = (a+b)/2; fe = feats(m); f = np.minimum.reduce([np.abs(fe[0]-.006)-.012, fe[1]-.004, np.abs(fe[2]-.013)-.021, np.abs(fe[3]-.010)-.016, fe[4]-.008, fe[5]-.008]); lamp = np.abs(np.hypot(np.abs(m[:, 1])-LY, m[:, 2]-LZ)-.098)+np.where(m[:, 0] > 1.4, 0, 9)
        near = np.minimum(f, lamp-.004) < ln*.6; sp = near & (ln > fine*1.35); idx = np.full(len(u), -1); idx[sp] = len(v)+np.arange(sp.sum()); nv = project(m[sp], 2); v = np.vstack([v, nv]); e = idx[inv]; c = (e >= 0).sum(1); o = [t[c == 0]]
        T, Q = t[c == 3], e[c == 3]; o += [np.stack([T[:, 0], Q[:, 0], Q[:, 2]], 1), np.stack([Q[:, 0], T[:, 1], Q[:, 1]], 1), np.stack([Q[:, 2], Q[:, 1], T[:, 2]], 1), Q]
        for k in range(3):
            m1 = (c == 1) & (e[:, k] >= 0); T, q = t[m1], e[m1, k]; A, B, C = T[:, k], T[:, (k+1) % 3], T[:, (k+2) % 3]; o += [np.stack([A, q, C], 1), np.stack([q, B, C], 1)]
            m2 = (c == 2) & (e[:, k] < 0); T = t[m2]; A, B, C = T[:, k], T[:, (k+1) % 3], T[:, (k+2) % 3]; q1, q2 = e[m2, (k+1) % 3], e[m2, (k+2) % 3]; o += [np.stack([q1, C, q2], 1), np.stack([A, B, q1], 1), np.stack([A, q1, q2], 1)]
        t = np.vstack(o); print('level', L, len(v), len(t), time.time()-t0, flush=True)
    n = chunks(grad, v); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9; fe = chunks(lambda q: np.stack(feats(q), 1), v); return v.astype(np.float32), t.astype(np.int32), n.astype(np.float32), fe.astype(np.float32)
if __name__ == '__main__':
    v, t, n, fe = build(float(sys.argv[2]) if len(sys.argv) > 2 else .010, int(sys.argv[3]) if len(sys.argv) > 3 else 3); np.savez(sys.argv[1], v=v, t=t, n=n, fe=fe)
