# sounds of the fruit under the music: python3 mixsnd.py italo.wav mix.wav phase
import numpy as np,wave,sys
from scipy.signal import butter,sosfilt
SR=48000; w=wave.open(sys.argv[1]); m=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(float)/32768; PH=float(sys.argv[3]); L=12; N=L*SR; m=np.roll(m[:N],-int(PH*SR),0); o=np.zeros((N,2)); rng=np.random.default_rng(4)
bp=lambda x,a,b,k=2: sosfilt(butter(k,[a,b],'band',fs=SR,output='sos'),x); T=lambda d: np.arange(int(d*SR))/SR
def add(x,t,g,pan=0):
    i=(np.arange(len(x))+int(((t-PH)%L)*SR))%N; o[i,0]+=x*g*(1-max(0,pan)); o[i,1]+=x*g*(1+min(0,pan))
def squelch(d=.34,f=520): # wet pulp under pressure: many small bubbles that burst
    t=T(d); x=bp(rng.normal(0,1,len(t)),300,2600)*np.exp(-t/.10)*.5
    for k in range(26):
        s=rng.uniform(0,.22)**1.1; q=T(.035); fr=f*rng.uniform(.6,2.6); y=np.sin(2*np.pi*np.cumsum(fr*(1+2.2*q/.035))/SR)*np.exp(-q/.008); i=int(s*SR); x[i:i+len(y)]+=y[:len(x)-i]*rng.uniform(.25,.8)
    return x*np.minimum(1,t/.006)
def pour(d=.62): # juice that falls into juice
    t=T(d); e=np.interp(t,[0,.06,.32,d],[0,1,.75,0]); x=bp(rng.normal(0,1,len(t)),500,5200)*.35
    for k in range(int(d*95)):
        i=int(rng.uniform(.02,d-.06)*SR); q=T(rng.uniform(.018,.05)); f0=rng.uniform(420,1500); y=np.sin(2*np.pi*np.cumsum(f0*(1+rng.uniform(.4,1.4)*q/q[-1]))/SR)*np.exp(-q/(.3*q[-1])); x[i:i+len(y)]+=y[:len(x)-i]*rng.uniform(.2,.65)
    return x*e
def cut(): t=T(.16); return bp(rng.normal(0,1,len(t)),2200,9000)*np.interp(t,[0,.05,.06,.16],[0,.5,1,0])**1.4
def drop(f=300): t=T(.2); return np.sin(2*np.pi*np.cumsum(f*(1+1.4*np.exp(-t/.018)+.6*t/.2))/SR)*np.exp(-t/.05)
def click(): t=T(.03); return bp(rng.normal(0,1,len(t)),1800,6000)*np.exp(-t/.004)
def whoosh(d=.4): t=T(d); return bp(rng.normal(0,1,len(t)),250,2200)*np.sin(np.pi*t/d)**2
def slurp(d=1.3): # the last of the juice through a straw
    t=T(d); f=np.interp(t,[0,.7,1.1,d],[420,700,1300,2100]); x=np.zeros(len(t)); i=0
    while i<len(t)-900:
        p=int(SR/np.interp(i/SR,[0,.8,d],[62,48,30])*rng.uniform(.8,1.25)); q=T(.022); y=np.sin(2*np.pi*f[i]*q*(1+.5*q/.022))*np.exp(-q/.006); x[i:i+len(y)]+=y[:len(x)-i]*rng.uniform(.5,1); i+=p
    n=bp(rng.normal(0,1,len(t)),700,3800)*.5; return (x*.8+n)*np.interp(t,[0,.12,.9,1.2,d],[0,.7,1,.8,0])
SW=[(0,1),(1,1),(2,1),(3,1),(5,.92),(6,.92),(7,.92),(9,1.25)]
for a,f in SW: add(squelch(f=520*f),a+.05,.34); add(pour(),a+.17,.30,.15); add(cut(),a+.60 if a not in(3,7,9) else a+.55,.10,-.2)
for a in (4,8): add(click(),a,.55); add(whoosh(),a+.02,.42); add(cut(),a+.30,.16); add(drop(240),a+.12,.30)
add(slurp(),10.0,.42); add(drop(330),11.38,.35); add(drop(420),11.6,.22)
print('peak music',abs(m).max(),'peak sounds',abs(o).max())
y=np.tanh((m*.92+o)*1.04)/1.03; v=wave.open(sys.argv[2],'w'); v.setnchannels(2); v.setsampwidth(2); v.setframerate(SR); v.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); v.close()
