# sound of the story: python3 mixst10.py mus.wav mix.wav clicks.json   (8 s, five roads)
import sys, json; src=open('mix10.py').read(); a=src.index('import sys'); b=src.index('# the wheel runs free'); c=src.index('def roll(kind,d):'); d=src.index('for (l,d),a,c in zip')
head=src[a:b].replace('LEN=14.','LEN=8.').replace("rng(10)","rng(110)"); exec(head); exec(src[c:d])
C=json.load(open(sys.argv[3])) if len(sys.argv)>3 else []; last=-1
for s in [c for c in C if c<7]:
    if s-last<.0085: continue
    g=s-last; last=s; b.add(tickle(),s,.12+.22*min(1,g/.06),rs.uniform(-.3,.3))
K=('stones','asphalt','leaves','gravel','wood','stones')
for i,l in enumerate((1.5,3.,4.5,6.)): s=l-.95; b.add(whoosh(.36),s-.06,.20); b.add(roll(K[i],.5),s,.34,-.2); b.add(roll(K[i+1],.95),s+.16,.44,.2); b.add(thunk(78,.25),(l-.03)%8,.40)
b.add(bell(1.2),6.08,.26,.2)
m=rd(sys.argv[1])[:N]; y=m*1.0+b.o*.55; y/=np.abs(y).max()/.85; wr('_ms.wav',y); g=0.
for _ in range(4):
    subprocess.run(['ffmpeg','-v','error','-y','-i','_ms.wav','-af',f'highpass=f=28,volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,aresample=48000','-ar','48000',sys.argv[2]],check=True); e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',sys.argv[2],'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(e[e.rindex('{'):e.rindex('}')+1]); g+=-14-float(j['input_i'])
print(j['input_i'],j['input_tp'])
