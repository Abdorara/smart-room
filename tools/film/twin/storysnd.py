import numpy as np,wave
from scipy.signal import butter,sosfilt
SR=48000; w=wave.open('trap8.wav'); m=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(float)/32768; N=8*SR; m=m[:N]*.8; o=np.zeros_like(m); rng=np.random.default_rng(4); Q=.4
def add(x,t,g,pan=0):
    i=int(t*SR); x=x[:N-i]; o[i:i+len(x),0]+=x*g*(1-max(0,pan)); o[i:i+len(x),1]+=x*g*(1+min(0,pan))
def plop(f):
    t=np.arange(int(.30*SR))/SR; fr=f*(1+1.2*np.exp(-t/.014)); x=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/.075); n=sosfilt(butter(2,[300,2400],'band',fs=SR,output='sos'),rng.normal(0,1,len(t)))*np.exp(-t/.02); return x+n*.45
def whoosh(d,lo,hi):
    t=np.arange(int(d*SR))/SR; n=rng.normal(0,1,len(t)); return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),n)*np.sin(np.pi*t/d)**2
sc=[261.6,293.7,329.6,392,440,523.3,587.3,659.3]
for i,f in enumerate(sc): add(plop(f),Q*(i+1),.42); add(whoosh(.3,900,5000),Q*(i+1)-.3,.10)
for i in range(8): add(plop(sc[7-i]*.5),Q*11.4+.18+i*.085,.22,.5)
add(whoosh(.9,150,1200),Q*11.4-.1,.5); add(plop(261.6),Q*16,.5)
y=np.tanh((m+o)*1.05); v=wave.open('smix.wav','w'); v.setnchannels(2); v.setsampwidth(2); v.setframerate(SR); v.writeframes((np.clip(y,-1,1)*32000).astype(np.int16).tobytes()); v.close()
