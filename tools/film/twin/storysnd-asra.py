import numpy as np,wave
from scipy.signal import butter,sosfilt
SR=48000; w=wave.open('it8.wav'); m=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(float)/32768; N=8*SR; m=m[:N]; o=np.zeros((N,2)); rng=np.random.default_rng(8)
bp=lambda x,a,b,k=2: sosfilt(butter(k,[a,b],'band',fs=SR,output='sos'),x); T=lambda d: np.arange(int(d*SR))/SR
def add(x,t,g,pan=0):
    i=int(t*SR); x=x[:max(0,N-i)]; o[i:i+len(x),0]+=x*g*(1-max(0,pan)); o[i:i+len(x),1]+=x*g*(1+min(0,pan))
def splash(f): # a heavy half fruit falls into juice
    t=T(.75); body=np.sin(2*np.pi*np.cumsum(f*(.55+1.2*np.clip((t-.05)/.16,0,1)))/SR)*np.exp(-((t-.13)/.07)**2)*.9; hit=bp(rng.normal(0,1,len(t)),350,3800)*np.exp(-t/.05)*.8; sp=bp(rng.normal(0,1,len(t)),1800,9000)*np.interp(t,[0,.04,.12,.75],[0,.3,.45,0]); x=body+hit+sp
    for k in range(34): i=int(rng.uniform(.10,.66)*SR); q=T(.03); f0=rng.uniform(500,1900); y=np.sin(2*np.pi*np.cumsum(f0*(1+.9*q/q[-1]))/SR)*np.exp(-q/.007); x[i:i+len(y)]+=y[:len(x)-i]*rng.uniform(.1,.4)
    return x
def whoosh(d=.36): t=T(d); return bp(rng.normal(0,1,len(t)),300,2600)*np.sin(np.pi*t/d)**2*np.linspace(.3,1,len(t))
for (t,f,p) in ((.5,210,-.3),(1.5,200,.3),(2.5,240,0),(3.5,290,-.35),(4.5,190,.35)): add(whoosh(),t-.36,.28,p); add(splash(f),t-.004,.52,p)
for i,k in enumerate((0,.25,.5,.75)): t=T(.18); add(np.sin(2*np.pi*(330*2**(i*2/12))*t*(1+.5*np.exp(-t/.01)))*np.exp(-t/.04),5.5+k,.24)
y=np.tanh((m*.88+o)*1.05)/1.03; y[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]; v=wave.open('mix8.wav','w'); v.setnchannels(2); v.setsampwidth(2); v.setframerate(SR); v.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); v.close()
