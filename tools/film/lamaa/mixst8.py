# sound of the story: python3 mixst8.py lofi.wav mix.wav
import sys, numpy as np, snd
LEN = 7.6; snd.N = int(LEN*snd.SR); from snd import *; import beats as B
N = snd.N; b = Bed(); TAU = 2*np.pi
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def wind(d, k=1., seed=1): # air over sand: three bands that breathe
    t = T(d); r = np.random.default_rng(seed); o = 0
    for f, g, w in ((220, 1., .23), (520, .55, .31), (1250, .22, .47)): o = o+bp(nz(d), f*.72, f*1.35)*g*(.55+.45*np.sin(TAU*w*t+r.uniform(0, 6))*np.sin(TAU*w*.37*t+1))
    return o*k*np.minimum(1, t/.4)*np.clip((d-t)/.4, 0, 1)
def sand(d): t = T(d); return hp(nz(d), 3800)*np.sin(np.pi*t/d)**1.5*(.7+.3*np.sin(TAU*7*t))
def drone(d): t = T(d); return (np.sin(TAU*43.65*t)+.65*np.sin(TAU*46.25*t+1)+.30*np.sin(TAU*87.3*t)+.12*np.sin(TAU*130.8*t+2))*(.7+.3*np.sin(TAU*.21*t))
def boom(d=2.2): t = T(d); f = 38+64*np.exp(-t/.06); return np.sin(TAU*np.cumsum(f)/SR)*np.exp(-t/.6)+lp(nz(d), 200)*np.exp(-t/.2)*.7
def creak(d, f=320, seed=1): # an old hinge: small slips that get faster and slower
    r = np.random.default_rng(seed); t = T(d); o = np.zeros(len(t)); p = 0.
    while p < d-.01: k = int(p*SR); q = t[:int(.03*SR)]; v = f*(1+.35*np.sin(np.pi*p/d))*r.uniform(.97, 1.03); y = (np.sin(TAU*v*2.1*q)+.6*np.sin(TAU*v*3.7*q)+.4*np.sin(TAU*v*6.3*q))*np.exp(-q/.006); y = y[:len(o)-k]; o[k:k+len(y)] += y*r.uniform(.5, 1); p += (.030-.018*np.sin(np.pi*p/d))*r.uniform(.85, 1.15)
    return o*np.sin(np.pi*t/d)**.5
def buzz(d): t = T(d); return np.tanh(3*np.sin(TAU*100*t))*bp(nz(d), 900, 5200)*.5+np.sign(np.sin(TAU*100*t))*.12
def starter(d): # an engine that does not want to: the motor turns, the pistons push back
    t = T(d); w = 5.2+1.2*t/d; ph = np.cumsum(w)/SR; e = .45+.55*np.abs(np.sin(np.pi*ph))**1.4; f = 105+26*np.sin(TAU*ph); s = np.tanh(2.2*np.sin(TAU*np.cumsum(f)/SR))+.5*np.sin(TAU*np.cumsum(f*7.1)/SR)+.35*np.sin(TAU*np.cumsum(f*11.3)/SR); return (s*.5+bp(nz(d), 400, 2400)*.5)*e*np.minimum(1, t/.02)*np.clip((d-t)/.05, 0, 1)
def squeak(d, a=900, c=1700, seed=2): # wet cloth on lacquer
    t = T(d); k = t/d; f = a+(c-a)*np.sin(np.pi*k*.9)+40*np.sin(TAU*31*t); return (np.sin(TAU*np.cumsum(f)/SR+.8*np.sin(TAU*np.cumsum(f*.5)/SR))*(.55+.45*np.sin(TAU*47*t))*.5+bp(nz(d), 700, 4200)*.9)*np.sin(np.pi*np.clip(k, 0, 1))**.7
def horn(d): # two small trumpets behind the grille
    t = T(d); o = 0
    for f in (415.3, 523.3): x = sum(np.sin(TAU*f*k*t)/k**.8*(1.3 if k in (3, 4, 5) else 1) for k in range(1, 12)); o = o+x
    return np.tanh(o*.45)*np.minimum(1, t/.012)*np.clip((d-t)/.03, 0, 1)
def ding(f, k=.30): t = T(1.4); return (np.sin(TAU*f*t)+.45*np.sin(TAU*f*2.01*t)*np.exp(-t/.1)+.2*np.sin(TAU*f*3.98*t)*np.exp(-t/.04))*np.exp(-t/k)*np.minimum(1, t/.0015)
def relay(): t = T(.06); return bp(nz(.06), 1500, 7000)*np.exp(-t/.0025)*1.4+np.sin(TAU*260*t)*np.exp(-t/.012)*.8
def spray(d): t = T(d); return (hp(nz(d), 2200)*.8+bp(nz(d), 500, 1800)*.6)*np.minimum(1, t/.05)*np.clip((d-t)/.35, 0, 1)*(.85+.15*np.sin(TAU*17*t))
def bubbles(d, seed=4):
    r = np.random.default_rng(seed); o = np.zeros(int(d*SR))
    for _ in range(int(60*d)): k = r.uniform(.02, .06); q = T(k); f = r.uniform(700, 2600); y = np.sin(TAU*(f*q+f*4*q*q))*np.exp(-q/.012)*r.uniform(.2, 1); i = int(r.uniform(0, d-.07)*SR); o[i:i+len(y)] += y
    return o
def finger(d, seed=1): t = T(d); r = np.random.default_rng(seed); return bp(nz(d), 1200, 4600)*(.6+.4*np.sin(TAU*r.uniform(17, 27)*t))*np.sin(np.pi*np.clip(t/d, 0, 1))**.5
r = np.random.default_rng(4); s = 0.
while s < 2.8:
    d = r.uniform(.12, .24)
    if not 1.75 < s < 1.93: b.add(finger(d, int(s*50)), s, .34, r.uniform(-.3, .3)); (r.random() < .35) and b.add(squeak(d*.8, 1100, 2100, int(s*9)), s, .05, .1)
    s += d+r.uniform(.02, .07)
b.add(spray(1.5), 3.4, .30); b.add(bubbles(1.7), 3.5, .14); b.add(boom(1.2), 3.4, .3); b.add(ding(1568, .4), 4.72, .10, -.2); b.add(ding(2093, .5), 4.86, .08, .2); b.add(whoosh(.5), 4.35, .22); b.add(click(), 5.5, .3)
m = rd(sys.argv[1]); y = np.zeros((N, 2)); k = min(len(m), N); y[:k] = m[:k]; g = np.interp(np.arange(N)/SR, [0, 3.2, 4.7, 7.35, 7.6], [.50, .50, .95, .95, .0]); print(B.master(np.tanh((y*g[:, None]*.95+b.o*.60)*1.15)/1.15, sys.argv[2]))
