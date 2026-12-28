# the same opening as on the website (site/sneaker.js), in Blender coordinates
import re,math
from mathutils import Vector,Euler
src=open('site/sneaker.js').read(); blk=src[src.index('const OPEN'):src.index('const WHEN')]
def nums(s): return [float(eval(v)) for v in s.split(',')]
OPEN={}
for m in re.finditer(r"(\w+):\s*\{ t:\[([^\]]+)\],\s*w:\[([^\]]+)\] \}",blk): OPEN[m[1]]=(nums(m[2]),nums(m[3]))
FROM={'sideL':'saddle','sideR':'saddle','collar':'lining'}
def place(O,x,wide,off={},rest=(0,0,.6)):
    for p,e in O.items():
        k=x.get(p,0) if isinstance(x,dict) else x; a,b=OPEN[p]; v=[(a[i]*(1-wide)+b[i]*wide)*k for i in range(6)]; e.location=Vector(rest)+Vector((v[0],-v[2],v[1]))+Vector(off.get(p,(0,0,0))); e.rotation_euler=Euler((v[3],-v[5],v[4]))
COL={'chalk':'f4f4f1','electric':'1430ff','tomato':'ff4318','bubble':'ff9fcd','volt':'d6fb2c','mint':'8fe3c0','sky':'86c5ff','grape':'6b2bd9','gum':'c4843f','ink':'171a33'}
