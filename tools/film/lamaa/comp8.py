# python3 comp8.py t0 t1 [sheet times]: the filmed site on the laptop in the dark room, and the way out of the headlight
import cv2, sys, json, numpy as np, math, os; sys.path.insert(0, 'laptop'); from exr import rd; cv2.setNumThreads(1)
q = json.load(open('laptop/full_cam.json')); W, H = q['W'], q['H']; Qd = np.float32([[a*W, b*H] for a, b in q['quad']]); room = rd('laptop/full_room.exr'); LS = [rd(f'laptop/full_s{i}.exr') for i in range(6)]
lut = (np.where(np.arange(256)/255 <= .04045, np.arange(256)/255/12.92, ((np.arange(256)/255+.055)/1.055)**2.4)).astype(np.float32); PW, PH = 2880, 1800
M = cv2.getPerspectiveTransform(np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]]), Qd); m = np.zeros((PH, PW), np.uint8); r = 44; cv2.rectangle(m, (r, 0), (PW-r, PH), 255, -1); cv2.rectangle(m, (0, r), (PW, PH-r), 255, -1); [cv2.circle(m, c, r, 255, -1, cv2.LINE_AA) for c in ((r, r), (PW-r, r), (r, PH-r), (PW-r, PH-r))]; m = m.astype(np.float32)/255
B = np.float32([[1080/W, 0, 0], [0, 1920/H, 0], [0, 0, 1]]); yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32); vig = (1-.30*np.clip((((xx-540)/760)**2+((yy-900)/1250)**2), 0, 1.4))[..., None]
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(min(1, max(0, (x-a)/(b-a)))); lay = json.load(open('lay8.json')); LP = np.array([*lay['lamp'], 1.]); RP = lay['ring']; E0 = (540, 1920*.53); Z0 = 1.0
def tone(x): x = np.maximum(x, 0); a = .72; hi = a+(1-a)*(1-np.exp(-(x-a)/(1-a))); y = np.where(x < a, x, hi); return np.where(y <= .0031308, y*12.92, 1.055*np.power(np.maximum(y, 1e-6), 1/2.4)-.055)
def hand(t): u = t*2*math.pi/8; return 6*math.sin(u*2+.6)+3*math.sin(u*5+2), 5*math.sin(u*3+1.2)+2.6*math.sin(u*4), .20*math.sin(u*2+2.2)+.09*math.sin(u*5+.4), 1.04+.03*math.sin(u-1.2)
def base(t):
    dx, dy, ro, z = hand(t); R = np.eye(3); R[:2] = cv2.getRotationMatrix2D((540, 960), ro, z); R[0, 2] += dx; R[1, 2] += dy+62; return R@B
def frame(f):
    t = f/30; A = lut[cv2.imread(f'cap/{f+1000:05d}.jpg') if not SH else cv2.imread(SH[f])]; e = room[..., ::-1]*1.35; C = cv2.resize(A, (3, 2), interpolation=cv2.INTER_AREA)
    for k in range(6): j, l = divmod(k, 3); e = e+LS[k][..., ::-1]*(C[j, l]*3.4)
    n = 11 if 9.08 < t < 9.8 else 6 if 8.95 < t < 9.95 else 1; acc = 0; Ab = cv2.GaussianBlur(A, (0, 0), 1.1)
    for i in range(n):
        tt = t+(i/n*.55)/30; G = base(tt); p = G@M@LP; p = p[:2]/p[2]; ro = G@M@np.array([LP[0], LP[1]+RP, 1.]); rr = np.linalg.norm(ro[:2]/ro[2]-p); k = 1-ss(8.95, 9.95, tt); Z = (lay['eye']/rr)**k; w = (Z-1)/(lay['eye']/rr-1+1e-9) if Z > 1.0001 else 0; q_ = p*(1-w)+np.array(E0)*w; Zm = np.float32([[Z, 0, q_[0]-Z*p[0]], [0, Z, q_[1]-Z*p[1]], [0, 0, 1]]); T = Zm@G@M; TR = Zm@G
        s = cv2.warpPerspective(Ab if Z < 1.2 else A, T, (1080, 1920), flags=cv2.INTER_AREA if Z < 1.2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); ms = cv2.warpPerspective(m, T, (1080, 1920), flags=cv2.INTER_LINEAR)[..., None]; ev = cv2.warpPerspective(e, TR, (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); o = ev*(1-ms)+s*ms*.98
        g = cv2.resize(s*ms, (270, 480), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(g, (0, 0), 5)*.030+cv2.GaussianBlur(g, (0, 0), 24)*.045; acc = acc+o+cv2.resize(g, (1080, 1920), interpolation=cv2.INTER_LINEAR)
    o = tone(acc/n*vig*1.04); rng = np.random.default_rng(f); no = cv2.resize(rng.normal(0, 1, (960, 540)).astype(np.float32), (1080, 1920), interpolation=cv2.INTER_LINEAR)*.55+rng.normal(0, 1, (1920, 1080)).astype(np.float32)*.6; o = o+no[..., None]*(.0085*(1-.55*np.clip(o, 0, 1))); return (np.clip(o, 0, 1)*255+.5).astype(np.uint8)
SH = None
if __name__ == '__main__':
    os.makedirs('B', exist_ok=True)
    if len(sys.argv) > 3: T_ = [float(x) for x in sys.argv[3].split(',')]; SH = {round(t*30): f'cap/s{i:02d}.jpg' for i, t in enumerate(T_)}; cv2.imwrite('o/comp.jpg', np.hstack([cv2.resize(frame(round(t*30)), (432, 768), interpolation=cv2.INTER_AREA) for t in T_]))
    else:
        for f in range(round(float(sys.argv[1])*30), round(float(sys.argv[2])*30)): cv2.imwrite(f'B/{f+1000:05d}.jpg', frame(f), [1, 95])
