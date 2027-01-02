# sound of the watch Reel: python3 mix11.py mus.wav mix.wav   (12.8 s: inside until 6.4, then the website; time stands still from 10.42 to 11.2)
import sys, os, subprocess, json, numpy as np; sys.path.insert(0, os.getcwd()); import snd
LEN=12.8; snd.N=int(LEN*snd.SR); from snd import *; N=snd.N; b=Bed(); rs=np.random.default_rng(11)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def res(f,d,t,a=1): return a*np.sin(2*np.pi*f*t+rs.uniform(0,6))*np.exp(-t/d)
def knock(k,close=0.): # one beat of an anchor: unlock, push, drop, within a hundredth of a second
    t=T(.25 if close else .09); x=np.zeros(len(t))
    for at,g,f in ((0,.32,5200),(.0045,.45,6900),(.0095,1.,4300)):
        i=int(at*SR); u=t[:len(t)-i]; y=(bp(nz(len(t)/SR+1e-6)[:len(t)],2200,12000)[:len(u)]*np.exp(-u/.0013)*1.5+res(f*k,.0035,u,.7)+res(2150*k,.010,u,.35)); x[i:]+=g*y
    if close: x+=close*(res(1180*k,.045,t,.5)+res(3320*k,.030,t,.35)+res(6420*k,.018,t,.2)+res(310*k,.022,t,.8)+bp(nz(.25),300,1500)*np.exp(-t/.012)*.6)
    return x
def boom(d=1.3,f0=46): t=T(d); f=f0+74*np.exp(-t/.05); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.34)+lp(nz(d),320)*np.exp(-t/.10)*.7
def chime(f,d=1.5): # the strike of a small wall clock
    t=T(d); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/q) for r,a,q in ((1,1,.55),(1.003,.5,.5),(2.0,.45,.34),(2.76,.5,.22),(5.4,.28,.10),(8.9,.14,.05)))*np.minimum(1,t/.0015)
def zip_(d,n,a=1.): # wheels that run free
    x=np.zeros(int((d+.1)*SR))
    for i in range(n): u=(i/n)**a*d; y=knock(rs.uniform(.95,1.06))*rs.uniform(.5,1); j=int(u*SR); x[j:j+len(y)]+=y[:len(x)-j]
    return x
# inside: five beats a second, and the hum of a tight spring
for i in range(16): b.add(knock((1.,1.10)[i%2],.35),i*.2,(.56 if i%4 else .74),(-.22,.22)[i%2])
t=T(6.1); b.add((lp(nz(6.1),140)*1.3+np.sin(2*np.pi*55*t)*.16+np.sin(2*np.pi*(82.4+.15*np.sin(t*2))*t)*.10)*np.minimum(1,t/.05)*(1-.5*np.exp(-((t-3)/2)**2)),0,.34)
t=T(1.5); b.add(bp(nz(1.5),500,2200)*(.4+.6*np.abs(np.sin(2*np.pi*2.5*t)))*np.sin(np.pi*t/1.5)*.3,1.7,.22)
# close: one tooth, stop
for i,s in enumerate((3.6,4.0,4.4,4.8,5.2,5.6)): b.add(knock((.86,.95)[i%2],1.),s,.62+.05*i,(-.15,.15)[i%2]); b.add(boom(.5,52),s,.20+.045*i)
b.add(whoosh(.62),5.62,.50); b.add(knock(.8,1.),6.0,.8)
gate=np.ones(N); i0,i1=int(6.23*SR),int(6.385*SR); gate[i0-400:i0]=np.linspace(1,0,400); gate[i0:i1]=0; b.o*=gate[:,None]
# the dial comes, the hands look for the time
b.add(boom(1.5),6.4,.85); b.add(chime(1318.5),6.4,.20,.1); b.add(whoosh(1.1,False),6.4,.40); b.add(zip_(.74,46,.62),6.42,.24,.1); b.add(knock(.9,1.),7.2,.55); b.add(thunk(120,.2),7.2,.4)
b.add(whoosh(.8),7.15,.34); b.add(thunk(84,.3),7.98,.42)
# the big hand goes round, and the clock strikes: three watches, three notes
for s,f in ((8.,1046.5),(8.8,1174.7),(9.6,1396.9)): b.add(whoosh(.66),s,.30); b.add(chime(f),s,.17,.12); b.add(chime(f/2,1.1),s,.10,-.1); b.add(knock(.9,1.),s+.70,.34); b.add(click(),s-.02,.4)
for i in range(36,53): # the beat goes on
    if i*.2<10.41 and i*.2>7.25: b.add(knock((1.,1.10)[i%2]),i*.2,.17,(-.22,.22)[i%2])
# a finger: nothing moves. Only the room is left
b.add(thunk(150,.22),10.42,.5); t=T(.78); hold=lp(nz(.78),200)*.10*np.sin(np.pi*t/.78)
b.add(zip_(.46,24,1.),11.2,.26); b.add(boom(.9,50),11.2,.5); b.add(whoosh(1.0),11.5,.48); b.add(boom(.6,48),12.0,.35)
for i in range(60,64): b.add(knock((1.,1.10)[i%2],.3),i*.2,.28+.03*(i-60),(-.22,.22)[i%2])
m=rd(sys.argv[1])[:N]; f0=np.arange(N)/SR; dark=lp(m.T,420,2).T*1.35; mid=lp(m.T,1500,2).T*1.1; w=lambda a,c: np.clip((f0-a)/(c-a),0,1)[:,None]
y=(dark*(1-w(3.0,4.6))+mid*w(3.0,4.6))*.95; y=np.where((f0>=6.385)[:,None],m,y*gate[:,None]); st=np.ones(N); a0,a1=int(10.42*SR),int(11.2*SR); st[a0-60:a0+900]=np.linspace(1,0,960); st[a0+900:a1]=0; y*=st[:,None]; tail=w(11.9,12.7); y=y*(1-tail)+dark*.95*tail
far=np.zeros((N,2)); e=int(.78*SR); src=dark[a0-e:a0][::-1]; far[a0:a0+e]=src*np.linspace(.05,.20,e)[:,None]; far[a0:a0+e]+=hold[:,None][:e]
y=y+b.o*.60+far; y/=np.abs(y).max()/.85; wr('_m.wav',y); g=0.
for _ in range(4):
    subprocess.run(['ffmpeg','-v','error','-y','-i','_m.wav','-af',f'highpass=f=28,volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,aresample=48000','-ar','48000',sys.argv[2]],check=True); e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',sys.argv[2],'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(e[e.rindex('{'):e.rindex('}')+1]); g+=-14-float(j['input_i'])
print(j['input_i'],j['input_tp']); a=rd(sys.argv[2]); print(' '.join(f'{20*np.log10(np.sqrt((a[int(i*SR/5):int((i+1)*SR/5)]**2).mean())+1e-9):.0f}' for i in range(int(LEN*5))))
