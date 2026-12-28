import numpy as np,wave
from scipy.signal import butter,sosfilt
SR=48000; rng=np.random.default_rng(3); N=12*SR
def rd(p): w=wave.open(p); assert w.getframerate()==SR; return (np.frombuffer(w.readframes(-1),np.int16).reshape(-1,w.getnchannels()).astype(float)/32768)[:N]
def wr(p,y): v=wave.open(p,'w'); v.setnchannels(2); v.setsampwidth(2); v.setframerate(SR); v.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); v.close()
T=lambda d:np.arange(int(d*SR))/SR
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
nz=lambda d:rng.normal(0,1,int(d*SR))
class Bed:
    def __init__(s): s.o=np.zeros((N,2))
    def add(s,x,t,g,pan=0): i=(np.arange(len(x))+int(round(t*SR)))%N; np.add.at(s.o[:,0],i,x*g*(1-max(0,pan))); np.add.at(s.o[:,1],i,x*g*(1+min(0,pan)))
def click(): t=T(.03); return bp(nz(.03),1800,6000)*np.exp(-t/.004)
def tick(f=3800,d=.05): t=T(d); return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*1.52*t)+.35*np.sin(2*np.pi*f*2.31*t))*np.exp(-t/.007)+bp(nz(d),2500,9000)*np.exp(-t/.003)*.8
def thunk(f=95,d=.3): t=T(d); return np.sin(2*np.pi*np.cumsum(f*(1+1.2*np.exp(-t/.012)))/SR)*np.exp(-t/.06)+bp(nz(d),200,1600)*np.exp(-t/.014)*.9
def whoosh(d,up=True):
    t=T(d); n=nz(d); a=bp(n,250,900); b=bp(n,900,3800); k=t/d; k=k if up else 1-k; e=np.sin(np.pi*np.clip(t/d,0,1))**1.6; return (a*(1-k)+b*k)*e
