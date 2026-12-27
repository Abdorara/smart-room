from anim import *
setup(1080,1); r=[]
for f in range(360): apply(f/30); r.append(anchors(f/30))
json.dump(r,open('anc.json','w'))
