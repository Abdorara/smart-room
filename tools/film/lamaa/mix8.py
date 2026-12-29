# sound of the Reel: python3 mix8.py funk.wav mix.wav  (16 s; the desert until 8.0, funk at 120 bpm after that)
import sys, numpy as np, snd
LEN = 16; snd.N = int(LEN*snd.SR); from snd import *; import beats as B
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
b.add(wind(8.6, 1., 3), -.6, .50, -.15); b.add(wind(8.4, .8, 8), -.4, .34, .3); b.add(drone(8.5)*np.minimum(1, T(8.5)/.4), -.6, .22)
fr = bp(nz(1.9), 1100, 4300)*(.55+.45*np.sin(TAU*23*T(1.9))*np.sin(TAU*3.1*T(1.9)))*np.minimum(1, T(1.9)/.1)*np.clip((1.35-T(1.9)+.35)/.2, 0, 1); b.add(fr, -.85, .22, .1)  # a finger on dusty lacquer
for s, g in ((2.2, 1.), (3.9, 1.), (5.5, 1.)): b.add(boom(), s, .66*g)
b.add(sand(1.6), 2.3, .16, .4); b.add(sand(1.2), .3, .07, -.4); b.add(creak(1.1, 210, 5), 4.15, .20, -.3); b.add(creak(.7, 330, 9), 5.75, .13, .3); b.add(whoosh(1.0), 1.35, .22); b.add(whoosh(.9), 3.1, .24, -.3); b.add(whoosh(.8), 4.75, .22, .3)
for s, d in ((6.92, .10), (7.10, .06), (7.24, .12)): b.add(buzz(d), s, .15, .2)
b.add(starter(.66), 7.03, .42); b.add(relay(), 7.02, .5)
b.add(squeak(.17, 700, 1500), 7.85, .55, -.2); b.add(boom(1.4), 8.0, .7); b.add(relay(), 8.0, .7); b.add(horn(.085), 8.42, .20); b.add(horn(.20), 8.55, .22); b.add(relay(), 8.50, .5)
b.add(squeak(.20, 900, 1900, 3), 8.42, .26, .3); b.add(squeak(.16, 1000, 1700, 3), 8.60, .22, -.3); b.add(squeak(.16, 800, 1500, 3), 8.76, .22, .3); b.add(whoosh(1.1, False), 8.95, .42)
for i, (s, p) in enumerate(((10.0, .2), (10.16, -.2), (10.32, .2), (10.48, .3), (10.65, -.3), (10.82, .3), (10.98, -.2), (11.14, .1))): b.add(squeak(.17, 800+90*i, 1500+120*i, i), s, .20, p)
b.add(ding(1318.5), 10.5, .10, .2); b.add(ding(1568), 11.0, .10, -.2); b.add(ding(1975.5), 11.3, .09, .2)
b.add(click(), 11.5, .7); b.add(spray(1.5), 11.52, .22); b.add(bubbles(1.7), 11.6, .11); b.add(ding(2093, .5), 12.95, .06)
for s in (13., 13.5, 14.): b.add(click(), s, .6); b.add(whoosh(.35), s-.02, .20)
b.add(wind(1.6, 1., 11), 14.95, .75); b.add(sand(1.3), 15.0, .26); b.add(thunk(110, .3), 15.25, .7)
m = rd(sys.argv[1]); y = np.zeros((N, 2)); i0 = 8*SR; k = min(len(m), N-i0); y[i0:i0+k] = m[:k]; off = int(15.25*SR); y[off:off+1400] *= np.linspace(1, 0, 1400)[:, None]; y[off+1400:] = 0
g = np.ones(N); t = np.arange(int(.3*SR)); g[int(11.5*SR)+t] *= 1-.25*np.exp(-t/SR/.1); dk = np.ones(N); dk[:int(7.86*SR)] = .62; a = int(15.3*SR); dk[a:] = np.linspace(1, .62, N-a); y = y*g[:, None]*.90+b.o*dk[:, None]*.60
e = np.ones(N); a0, a1 = int(7.71*SR), int(7.845*SR); e[a0:a1] = .01; e[a0-700:a0] = np.linspace(1, .01, 700); y *= e[:, None]; print(B.master(np.tanh(y*1.15)/1.15, sys.argv[2]))
