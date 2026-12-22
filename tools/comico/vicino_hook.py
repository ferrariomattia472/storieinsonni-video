"""Apertura rapida 'vicino': il trapano sfonda il muro al primo fotogramma."""
import sys,os; sys.path.insert(0,'/home/claude/vicino')
from shots import *
N=67
reset(sky="#ffd8a8"); sun(color="#ffe2b8"); bedroom()
g=P((0,0.6,0.9),expr="happy"); lie(g)
k0=24
keys(g.root,"rotation_euler",[(k0-6,(-math.pi/2,0,0)),(k0,(0,0,0))])
keys(g.root,"location",[(k0-6,(0,0.6,0.9)),(k0,(0,1.9,0.0))])
for l in g.legs: keys(l,"rotation_euler",[(k0-6,(0,0,0)),(k0,(-math.pi/2*0.95,0,0))])
set_expr(g,"shock",k0-3)
wall_bit(0.55,1.75,-3,N,seed=1); wall_bit(-0.7,2.0,k0+4,N,seed=2); wall_bit(0.95,2.35,k0+10,N,seed=3); wall_bit(-0.45,2.6,42,N,seed=5)
wobble(g.head,"rotation_euler",1,k0,N,0.1,4,base=0)
set_expr(g,"scream",42)
for s,sp in ((0,2.5),(1,-2.5)):
    key(g.arms[s],"rotation_euler",41,tuple(g.arms[s].rotation_euler)); key(g.arms[s],"rotation_euler",45,(-0.2,sp,0))
c,t=camera(30)
cam_move(c,t,[(1,14,(0.9,0.9,2.3),(0.75,1.1,2.2),(0.2,2.7,1.35),(0.2,2.7,1.4)),
 (14,26,(0.4,-1.6,2.6),(0.4,-1.2,2.4),(0.2,2.2,1.4),(0.2,2.2,1.5)),
 (26,42,(0.5,0.5,1.7),(0.3,0.75,1.75),(0.05,2,1.9),(0.05,2,1.9)),
 (42,N,(0.1,-1.2,1.3),(0.05,-0.3,1.5),(0,2,1.9),(0,2,1.95))])
shake(c,1,14,0.06); shake(c,42,N,0.12)
exec(open('/home/claude/hookrun.py').read())
