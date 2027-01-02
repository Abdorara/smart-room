# sound of the bicycle Reel: python3 mix10.py mus.wav mix.wav clicks.json   (14 s; inside the hub until 6, then the website)
import sys, subprocess, json, numpy as np, snd
LEN=14.; snd.N=int(LEN*snd.SR); from snd import *; N=snd.N; b=Bed(); rs=np.random.default_rng(10)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def res(f,d,t,a=1): return a*np.sin(2*np.pi*f*t+rs.uniform(0,6))*np.exp(-t/d)
def tickle(k=1.): # a pawl that falls behind a tooth
    t=T(.06); q=rs.uniform(.97,1.03)*k; return bp(nz(.06),2400,11000)*np.exp(-t/.0011)*1.5+res(3350*q,.006,t,.8)+res(5870*q,.004,t,.6)+res(1480*q,.008,t,.5)+res(820,.012,t,.35)
def clack(g=1.): # the same from close: steel on steel, the spring sings after it
    t=T(.5); x=bp(nz(.5),1200,12000)*np.exp(-t/.0022)*1.8+res(2140,.030,t,.9)+res(3390,.022,t,.8)+res(5210,.014,t,.6)+res(7480,.010,t,.4)+res(690,.018,t,.9)+.10*np.sin(2*np.pi*(1180+14*np.sin(2*np.pi*31*t))*t)*np.exp(-t/.11); return x*g
def boom(d=1.3,f0=46): t=T(d); f=f0+74*np.exp(-t/.05); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.34)+lp(nz(d),320)*np.exp(-t/.10)*.7
def bell(d=1.5): # a bicycle bell: two strokes of the small hammer
    t=T(d); x=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/q) for f,a,q in ((2093,1,.42),(2110,.6,.40),(4480,.55,.26),(5160,.4,.20),(7350,.3,.12),(1046,.25,.2))); return x*(.62+.38*np.cos(2*np.pi*21*t)*np.exp(-t/.5))*np.minimum(1,t/.0012)
def heavy(): t=T(.5); return boom(.5,60)*.9+clack()[:len(t)]*.9+bp(nz(.5),300,2400)*np.exp(-t/.02)*.9
# the wheel runs free and gets slower (same numbers as hub.py)
W1=(2*np.pi/24)/.5; A0=58; PIT=2*np.pi/24; ph=lambda t: W1*t+A0*2/5*(1-np.maximum(0,1-t/2)**5)
tt=np.linspace(0,2,200001); k=np.floor((ph(tt)-ph(2.))/PIT+1e-6); cr=tt[1:][np.diff(k)>0]; rate=np.gradient(cr)
for i,s in enumerate(cr): b.add(tickle(.94+.06*min(1,rate[i]/.05)),s,.20+.34*min(1,rate[i]/.09),rs.uniform(-.25,.25))
for i,s in enumerate((2.,2.5,3.,3.5)): b.add(clack(),s,.78,(-.15,.15)[i%2]); b.add(boom(.5,54),s,.30)
t=T(2.0); b.add(bp(nz(2.),300,1500)*(1-t/2)**2*.5,0,.30); b.add(lp(nz(4.2),120)*np.sin(np.pi*T(4.2)/4.2)**.5,0,.5)
# the foot pushes: the spring gives, three teeth bite, the wheel goes with it
t=T(.26); b.add(np.sin(2*np.pi*np.cumsum(180+500*(t/.26)**2)/SR)*.25*(t/.26)+bp(nz(.26),700,3200)*(t/.26)**2*.5,4.0,.30)
b.add(heavy(),4.25,.95); d=1.6; t=T(d); b.add(bp(nz(d),220,900)*(t/d)**1.2*(1+.5*np.sin(2*np.pi*np.cumsum(6+22*t/d)/SR))+.12*np.sin(2*np.pi*np.cumsum(70+150*(t/d)**2)/SR)*(t/d),4.27,.50); b.add(whoosh(.55),5.22,.55); b.add(heavy(),5.70,.9,.1)
gate=np.ones(N); i0,i1=int(5.84*SR),int(5.985*SR); gate[i0-500:i0]=np.linspace(1,0,500); gate[i0:i1]=0; b.o*=gate[:,None]
# light: the bell of the bike
b.add(boom(1.5),6.0,.75); b.add(bell(),6.0,.36,.15); b.add(bell(1.1),6.16,.28,.15); b.add(whoosh(1.4,False),6.0,.36)
# the website: every click of the wheel, and the sound of each road under the tyres
C=json.load(open(sys.argv[3])) if len(sys.argv)>3 else []
last=-1
for s in C:
    if s<6.0 or s-last<.0085: continue
    g=s-last; last=s; b.add(tickle(),s,.13+.22*min(1,g/.06),rs.uniform(-.2,.3))
def roll(kind,d):
    t=T(d); e=np.minimum(1,t/.05)*np.exp(-t/(d*.42))
    if kind=='stones': f=34*np.exp(-t/.5)+6; k=np.maximum(0,np.sin(2*np.pi*np.cumsum(f)/SR))**4; return (lp(nz(d),420)*1.6+bp(nz(d),500,1800)*.5)*(.15+k)*e
    if kind=='asphalt': return bp(nz(d),700,3800)*e*.7
    if kind=='leaves': x=np.zeros(len(t)); [x.__setitem__(slice(i,i+1400),x[i:i+1400]+(bp(nz(.0292),1800,9000)*np.exp(-T(.0292)/.006))[:len(x[i:i+1400])]*rs.uniform(.3,1)) for i in (rs.random(90)**1.5*(d-.04)*SR).astype(int)]; return x*1.3
    if kind=='gravel': x=np.zeros(len(t)); [x.__setitem__(slice(i,i+900),x[i:i+900]+(bp(nz(.01875),900,5200)*np.exp(-T(.01875)/.003))[:len(x[i:i+900])]*rs.uniform(.3,1)) for i in (rs.random(150)**1.5*(d-.03)*SR).astype(int)]; return x*1.2
    f=20*np.exp(-t/.5)+5; k=np.maximum(0,np.sin(2*np.pi*np.cumsum(f)/SR))**7; return (np.sin(2*np.pi*240*t)+.6*np.sin(2*np.pi*395*t)+bp(nz(d),300,1600))*k*e
for (l,d),a,c in zip(((8.5,.74),(9.5,.74),(10.5,.74),(11.5,.74),(12.5,.8)),('stones','asphalt','leaves','gravel','wood'),('asphalt','leaves','gravel','wood','stones')):
    b.add(whoosh(.30),l-d-.10,.20); b.add(roll(a,d*.5),l-d,.30,-.2); b.add(roll(c,d*.95),l-d+.14,.36,.2); b.add(thunk(82,.22),l-.06,.34); b.add(click(),l-d-.02,.4)
# back into the hub
b.add(whoosh(1.35),12.62,.50); d=1.3; t=T(d); b.add(bp(nz(d),300,1500)*(t/d)**2,12.70,.34)
m=rd(sys.argv[1])[:N]; f0=np.arange(N)/SR; dark=lp(m.T,240,2).T*1.5; mid=lp(m.T,900,2).T*1.15
w=lambda a,c: np.clip((f0-a)/(c-a),0,1)[:,None]
y=dark*(1-w(3.9,4.4))*.50+mid*w(3.9,4.4)*(1-w(5.2,5.8))*.58+m*w(5.2,5.8)*.66; y=np.where((f0>=5.985)[:,None],m,y*gate[:,None]); tail=w(13.3,14.)**1.5; y=y*(1-tail)+dark*.5*tail
y=y*1.0+b.o*.56; y/=np.abs(y).max()/.85; wr('_m.wav',y)
g=0.
for _ in range(4):
    subprocess.run(['ffmpeg','-v','error','-y','-i','_m.wav','-af',f'highpass=f=28,volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,aresample=48000','-ar','48000',sys.argv[2]],check=True); e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',sys.argv[2],'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(e[e.rindex('{'):e.rindex('}')+1]); g+=-14-float(j['input_i'])
print(j['input_i'],j['input_tp']); a=rd(sys.argv[2]); print(' '.join(f'{20*np.log10(np.sqrt((a[int(i*SR/4):int((i+1)*SR/4)]**2).mean())+1e-9):.0f}' for i in range(int(LEN*4))))
