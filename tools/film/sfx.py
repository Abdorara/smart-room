"""python sfx.py MUSIC.wav OUT.wav SECONDS '[["pop",1.07],["tick",4.8],["swish",3.4,.8]]'   small sounds under the music: pop (string snaps), tick (click), swish (scroll, length), stretch (length)"""
import sys,json,wave,numpy as np,subprocess
from scipy.signal import butter,lfilter
sr=48000; mus,out,T,ev=sys.argv[1],sys.argv[2],float(sys.argv[3]),json.loads(sys.argv[4]); w=wave.open(mus); a=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,w.getnchannels()).astype(np.float32)/32768
if a.shape[1]==1: a=np.repeat(a,2,1)
n=int(round(T*sr)); a=np.resize(a,(n,2)); f=np.zeros((n,2),np.float32); rng=np.random.default_rng(1)
def add(x,t,pan=0,g=1):
    i=int(t*sr); idx=(np.arange(len(x))+i)%n; f[idx,0]+=x*g*(1-pan*.5); f[idx,1]+=x*g*(1+pan*.5)
def bp(x,lo,hi): b,c=butter(2,[lo/(sr/2),hi/(sr/2)],'band'); return lfilter(b,c,x)
for e in ev:
    k,t=e[0],e[1]
    if k=='pop': m=int(.16*sr); s=np.arange(m)/sr; ph=2*np.pi*np.cumsum(190+620*np.exp(-s*38))/sr; add(np.sin(ph)*np.exp(-s*30)*.55+bp(rng.normal(0,1,m),1800,6000)*np.exp(-s*90)*.35,t)
    if k=='tick': m=int(.05*sr); s=np.arange(m)/sr; add((np.sin(2*np.pi*2300*s)*np.exp(-s*190)*.22+bp(rng.normal(0,1,m),3000,9000)*np.exp(-s*240)*.5),t); add(np.sin(2*np.pi*1500*s)*np.exp(-s*220)*.12,t+.075)
    if k=='swish': L=e[2]; m=int(L*sr); s=np.arange(m)/m; x=bp(rng.normal(0,1,m),400,2600)*np.sin(np.pi*s)**2*.16; add(x,t)
    if k=='stretch':
        L=e[2]; m=int(L*sr); s=np.arange(m)/m; fr=170+330*s**2; ph=2*np.pi*np.cumsum(fr*(1+.03*np.sin(2*np.pi*31*s*L)))/sr; x=bp(np.sign(np.sin(ph))*(rng.random(m)<.5+.5*s),300,1800)*s**1.5*(1-s)**.2*.10; add(x,t)
o=a*.92+f*.62; tmp=out+'.t.wav'
def wr(p,x): v=wave.open(p,'w'); v.setnchannels(2); v.setsampwidth(2); v.setframerate(sr); v.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); v.close()
wr(tmp,o*.8)
g=1.0
for _ in range(3):
    subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-af',f'volume={g:.3f}dB,lowpass=f=17000,aresample=192000,alimiter=limit=0.74:attack=1.5:release=60:level=false,aresample=48000','-ar','48000',out],check=True); r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',out,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr; d=json.loads(r[r.rindex('{'):r.rindex('}')+1]); g+=-14-float(d['input_i'])
print(d['input_i'],d['input_tp'])
