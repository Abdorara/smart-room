import numpy as np,wave,subprocess
from scipy.signal import butter,sosfilt
SR=48000; w=wave.open('house.wav'); m=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(float)/32768; assert w.getframerate()==SR; N=12*SR; m=m[:N]; PH=2.42
m=np.roll(m,-int(PH*SR),0); o=np.zeros_like(m); rng=np.random.default_rng(2)
def add(x,t,g,pan=0):
    i=(np.arange(len(x))+int(t*SR))%N; o[i,0]+=x*g*(1-max(0,pan)); o[i,1]+=x*g*(1+min(0,pan))
def plop(f):
    t=np.arange(int(.22*SR))/SR; fr=f*(1+1.5*np.exp(-t/.018))*(1+.5*t/.2); x=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/.05); n=sosfilt(butter(2,[300,2200],'band',fs=SR,output='sos'),rng.normal(0,1,len(t)))*np.exp(-t/.03); return x*.9+n*.5
def click():
    t=np.arange(int(.03*SR))/SR; return sosfilt(butter(2,[1800,6000],'band',fs=SR,output='sos'),rng.normal(0,1,len(t)))*np.exp(-t/.004)
def ooze(): # thick cream running down
    d=1.3; t=np.arange(int(d*SR))/SR; n=rng.normal(0,1,len(t)); x=sosfilt(butter(2,[160,900],'band',fs=SR,output='sos'),n); g=np.interp(t,[0,.15,.7,d],[0,1,.6,0]); lump=.6+.4*np.sin(2*np.pi*np.cumsum(9+4*np.sin(t*7))/SR); return x*g*lump
for k,T in enumerate((0,2,4,6,8)): add(plop(150+22*k),(T-PH)%12,.42); add(click(),(T-.56-PH)%12,.5,.3); add(ooze(),(T-PH)%12,.30)
for T in (9.5,9.75): add(plop(330),(T-PH)%12,.3); add(click(),(T-PH)%12,.4)
y=m+o; y=np.tanh(y*1.05)/1.02; v=wave.open('mix.wav','w'); v.setnchannels(2); v.setsampwidth(2); v.setframerate(SR); v.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); v.close()
