# sound of the watch story: python3 mixst11.py trap.wav out.wav   (8 s; it stands still from 3.2 to 5.6)
import sys, os, subprocess, json, numpy as np; sys.path.insert(0, os.getcwd()); import snd
LEN=8.; snd.N=int(LEN*snd.SR); from snd import *; N=snd.N; b=Bed(); src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mix11.py')).read(); rs=np.random.default_rng(12)
exec(src[src.index('def lp('):src.index('# inside:')])
for i in range(17): b.add(knock((1.,1.10)[i%2],.45),i*.2,.52 if i<16 else .9,(-.22,.22)[i%2])
b.add(boom(1.1,50),3.2,.55); b.add(whoosh(1.5,False),3.2,.16); t=T(2.4); b.add((lp(nz(2.4),170)*.9+np.sin(2*np.pi*58*t)*.10)*np.sin(np.pi*t/2.4)**.5,3.2,.20); b.add(whoosh(.5),5.12,.34)
for s in (3.9,4.9): t=T(.5); b.add((np.sin(2*np.pi*47*t)*np.exp(-t/.10)+.7*np.sin(2*np.pi*43*np.maximum(0,t-.16))*np.exp(-np.maximum(0,t-.16)/.10)*(t>.16)),s,.42) # a heart, because nothing else moves
b.add(boom(1.2,50),5.6,.6)
for i in range(12): b.add(knock((1.,1.10)[i%2],.45),5.6+i*.2,.44,(-.22,.22)[i%2])
m=rd(sys.argv[1])[:N]; f0=np.arange(N)/SR; g=np.ones(N); a0,a1=int(3.2*SR),int(5.6*SR); g[a0:a0+1400]=np.linspace(1,0,1400); g[a0+1400:a1]=0; far=lp(m.T,300,2).T*.35; y=m*g[:,None]*.85; w=np.zeros(N); w[a0:a1]=np.sin(np.pi*np.arange(a1-a0)/(a1-a0))**.6; y+=far*w[:,None]
y=y+b.o*.62; y/=np.abs(y).max()/.85; wr('_s.wav',y); g=0.
for _ in range(4):
    subprocess.run(['ffmpeg','-v','error','-y','-i','_s.wav','-af',f'highpass=f=28,volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,aresample=48000','-ar','48000',sys.argv[2]],check=True); e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',sys.argv[2],'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(e[e.rindex('{'):e.rindex('}')+1]); g+=-14-float(j['input_i'])
print(j['input_i'],j['input_tp']); a=rd(sys.argv[2]); print(' '.join(f'{20*np.log10(np.sqrt((a[int(i*SR/5):int((i+1)*SR/5)]**2).mean())+1e-9):.0f}' for i in range(40)))
