import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=48000; B=60/104; rng=np.random.default_rng(7)
f=lambda m:440*2**((m-69)/12)
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,c,o=2): return sosfilt(butter(o,c,'low',fs=SR,output='sos'),x)
def hp(x,c,o=2): return sosfilt(butter(o,c,'high',fs=SR,output='sos'),x)
class Mix:
    def __init__(s,d): s.n=int(d*SR); s.d=np.zeros((s.n+SR*4,2)); s.w=np.zeros((s.n+SR*4,2))
    def add(s,x,t,g=1,pan=0,wet=.25):
        i=int(t*SR); 
        if i<0: x=x[-i:]; i=0
        e=min(len(s.d),i+len(x)); x=x[:e-i]; st=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g*1.2
        s.d[i:e]+=st; s.w[i:e]+=st*wet
def kal(m,d=1.6,b=1): # soft struck bar
    t=np.arange(int(d*SR))/SR; fr=f(m); x=np.sin(2*np.pi*fr*t)*np.exp(-t*3.2)+.32*b*np.sin(2*np.pi*fr*3.98*t)*np.exp(-t*11)+.12*b*np.sin(2*np.pi*fr*9.1*t)*np.exp(-t*26)+.18*np.sin(2*np.pi*fr*2*t)*np.exp(-t*5)
    n=lp(rng.standard_normal(len(t)),2600)*np.exp(-t*220)*.35; return (x+n)*np.minimum(1,t/.0015)
def pad(ms,d,cut=1500):
    t=np.arange(int(d*SR))/SR; x=np.zeros(len(t))
    for m in ms:
        for det in (-.07,.0,.06):
            ph=rng.random()*6.28; fr=f(m+det)
            for h in range(1,7): x+=np.sin(2*np.pi*fr*h*t+ph*h+.3*np.sin(2*np.pi*.23*t+h))/h**1.7
    x=lp(x,cut); a=np.minimum(1,t/.35)*np.minimum(1,(d-t)/.45); return x*a/len(ms)/2
def bass(m,d):
    t=np.arange(int(d*SR))/SR; x=np.sin(2*np.pi*f(m)*t)+.28*np.sin(4*np.pi*f(m)*t)+.08*np.sin(6*np.pi*f(m)*t); return np.tanh(x*1.2)*np.minimum(1,t/.008)*np.exp(-t*1.1)*np.minimum(1,(d-t)/.05)
def kick():
    t=np.arange(int(.32*SR))/SR; return np.sin(2*np.pi*(48*t+34*(1-np.exp(-t*32))/32*2.2))*np.exp(-t*13)*np.minimum(1,t/.001)
def snap():
    t=np.arange(int(.2*SR))/SR; n=bp(rng.standard_normal(len(t)),1300,5200); return n*(np.exp(-t*46)+.6*np.exp(-np.maximum(0,t-.011)*60)*(t>.011))
def shk():
    t=np.arange(int(.09*SR))/SR; return hp(rng.standard_normal(len(t)),6500)*np.exp(-t*55)*np.minimum(1,t/.006)
def whoosh(d=.5):
    t=np.arange(int(d*SR))/SR; n=rng.standard_normal(len(t)); k=t/d; lo=bp(n,300,1200); hi=bp(n,1200,5200); return (lo*(1-k)+hi*k)*np.sin(np.pi*k)**2*(.4+k)
def tok(p=1):
    t=np.arange(int(.09*SR))/SR; return (np.sin(2*np.pi*900*p*t)*np.exp(-t*90)+.5*bp(rng.standard_normal(len(t)),1800,5200)*np.exp(-t*160))
CH={'D':([62,66,69,73,76],38),'Bm':([62,66,69,71,73],35),'G':([62,67,71,74,78],31),'A':([61,64,69,71,76],33),'Em':([62,64,67,71,74],40)}
def band(mx,plan,end,quiet=()):
    pat=[0,2,4,1,3,2,4,3]; b=0
    for name,n in plan:
        ch,bs=CH[name]; mx.add(pad([c-12 for c in ch[:4]]+[ch[1]],n*B+.5),b*B,.34,0,.5)
        last=b+n>=end
        for i in range(n):
            t=(b+i)*B; q=b+i in quiet
            if not q:
                mx.add(kick(),t,.5,0,.02)
                if (b+i)%2==1: mx.add(snap(),t,.36,.1,.35)
                for k in (0,.5): mx.add(shk(),t+k*B,.13 if k else .08,-.35,.1)
                mx.add(shk(),t+.75*B,.035,.35,.1)
            if i%2==0: mx.add(bass(bs,B*1.85),t,.33,0,.02)
            elif i%4==3: mx.add(bass(bs+12,B*.8),t+.5*B,.2,0,.02)
            for k in range(2): j=pat[(i*2+k)%8]; mx.add(kal(ch[j]+12),t+k*B/2,(.27 if k==0 else .19)*(.6 if q else 1),(-.4,.4)[(i+k)%2]*.8,.45)
        b+=n
def finish(mx,d,name,fade=.7):
    ir=rng.standard_normal((int(1.7*SR),2))*np.exp(-np.arange(int(1.7*SR))/SR*3.6)[:,None]; ir[:int(.012*SR)]=0; ir=np.stack([lp(hp(ir[:,c],350),5200) for c in (0,1)],1); ir/=np.sqrt((ir**2).sum(0))
    w=np.stack([fftconvolve(mx.w[:,c],ir[:,c])[:len(mx.d)] for c in (0,1)],1); x=(mx.d+w*.8)[:int(round(d*SR))]; x=hp(x.T,32).T
    n=len(x); k=int(fade*SR); x[-k:]*=(np.cos(np.linspace(0,np.pi,k))*.5+.5)[:,None]; x*=np.minimum(1,np.arange(n)/SR/.004)[:,None]
    x=np.tanh(x/np.abs(x).max()*.8); wavfile.write(name,SR,(x*.7).astype(np.float32))
# ---- Reel
D=27*B; m=Mix(D); band(m,[('D',4),('Bm',4),('G',4),('A',4),('D',4),('G',2),('A',1),('D',4)],27,quiet=(12,25,26))
for i,c in enumerate([50,57,62,66,69,74]): m.add(kal(c+12,2.2),i*.034,.21,(i-2.5)/4,.5)
C=[n*B for n in (0,4,8,12,16,20,23)]
for c in C[1:]: m.add(whoosh(.46),c-.36,.26,0,.2)
for i,t in enumerate([C[1]+.36+k*B for k in range(3)]): m.add(tok(1.1),t,.4,.1,.1); m.add(kal([78,81,86][i],1.4,.7),t+.06,.42,.2,.5); 
for i,t in enumerate([C[2]+.3,C[2]+.3+2*B]): m.add(tok(.95),t,.4,-.1,.1); m.add(kal([79,83][i],1.4,.7),t+.05,.36,-.2,.5)
for i in range(1,14): m.add(tok(1.5+.2*rng.random()),C[3]+.22+i*.085,.15,.2,.05)
t=C[4]+.42; m.add(tok(.9),t,.45,.1,.1); 
for i,c in enumerate([74,78,81,86]): m.add(kal(c,1.6,.7),t+.12+i*.07,.34,(i-1.5)/3,.5)
for i,c in enumerate([62,69,74,78,81,86]): m.add(kal(c,2.6),C[6]+i*.045,.32,(i-2.5)/4,.6)
finish(m,D,'reel.wav',1.0)
# ---- Story
D=16*B; m=Mix(D); band(m,[('G',4),('A',2),('D',2),('Bm',2),('G',3),('D',3)],16,quiet=(0,1,14,15))
def creak():
    t=np.arange(int(.9*SR))/SR; fr=150+70*np.sin(t*5)+30*t; ph=np.cumsum(fr)/SR; x=(ph%1<.12)*1.0; return bp(x-x.mean(),500,2400)*np.sin(np.pi*t/.9)**2
m.add(tok(.55),1.0,.55,0,.2); m.add(whoosh(1.1),1.1,.22,0,.3)
for i,c in enumerate([62,66,69,71,74,78,81,83,86,90,93]): m.add(kal(c,1.6,.6),1.22+i*.085,.26,(i-5)/7,.6)
for c in (6,8,10): m.add(whoosh(.46),c*B-.36,.24,0,.2)
for i,c in enumerate([62,69,74,78,81,86]): m.add(kal(c,2.4),13*B+i*.045,.32,(i-2.5)/4,.6)
finish(m,D,'story.wav',1.0)
