# sound of the bread story: python3 mixst9.py mst.wav mixst.wav
import sys; out=sys.argv[2]; src=open('mix9.py').read(); sys.argv=['x',sys.argv[1],out,'8']; exec(src[:src.index('# the dough breathes')])
for c,l,h in ((.75,.62,1),(2.25,.62,.8),(3.75,.62,.6),(5.,.5,.4)):
    for k in range(5): b.add(saw(l/5*1.08,k%2),max(0,c-l+k*l/5),.56+.05*k,.25*(-1)**k)
    b.add(board(),c,.42,.1); b.add(thunk(78/h**.5,.26),c+.36,.62*h); b.add(crackle(.35,30,.5),c+.34,.34,-.15); b.add(whoosh(.30),max(0,c-l-.2),.10)
b.add(pop(),5.37,.25)
exec(src[src.index('m=rd(sys.argv[1])'):])
