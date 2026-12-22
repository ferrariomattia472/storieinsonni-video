"""Apertura rapida 'batteria': 4 inquadrature in 3 secondi. Uso: hook.py still f1,f2 | anim a b"""
import sys,os; sys.path.insert(0,'/home/claude/batt')
from shots import *
N=74
reset(); sun(); living_room(); couch((0,0.9,0))
g=P((0,0.55,0),expr="shock"); sit(g,0.55)
hold_phone_front(g,0,screen="#ff3b3b"); pose_arm(g,1,1,rx=0.2,rz=-0.1)
# goccioloni di sudore
for k,(x,z) in enumerate([(-0.3,0.25),(0.3,0.2),(-0.25,0.05),(0.33,0.0)]):
    o=ico((x,-0.3,z),0.045,"#7fe8ff",g.head,sub=1,scale=(1,1,1.5),emit=0.6)
    for r in range(0,52,13): keys(o,"location",[(1+r+k*2,(x,-0.3,z)),(12+r+k*2,(x*1.35,-0.32,z-0.35))],'LINEAR')
    vis(o,53,False)
wobble(g.head,"rotation_euler",1,1,52,0.07,4,base=0)
# telefono gigante per il secondo taglio
big=empty((0,-6,1.6),name="big")
box((0,0,0),(1.5,0.12,2.7),"#16161a",big,bevel=0.08); box((0,-0.07,0),(1.34,0.02,2.45),"#3a0d12",big,emit=0.6)
battery((0,-0.12,0.3),1,s=0.72,parent=big,blink=(1,N,4))
wobble(big,"rotation_euler",1,18,36,0.05,4,base=0)
# urlo: salta in piedi sul divano
k0=53
set_expr(g,"scream",k0)
keys(g.body,"location",[(k0-1,tuple(g.body.location)),(k0+4,(0,0,0.55)),(k0+8,(0,0,0.42))])
for l in g.legs: keys(l,"rotation_euler",[(k0-1,tuple(l.rotation_euler)),(k0+4,(0,0,0))])
for s,sp in ((0,2.5),(1,-2.5)):
    r=tuple(g.arms[s].rotation_euler); key(g.arms[s],"rotation_euler",k0-1,r); key(g.arms[s],"rotation_euler",k0+4,(-0.2,sp,0))
wobble(g.head,"rotation_euler",1,k0+4,N,0.12,4,base=0)
c,t=camera(35)
cam_move(c,t,[(1,18,(0.25,-1.6,1.75),(0.15,-1.25,1.75),(0,0.5,1.62),(0,0.5,1.66)),
 (18,36,(0.3,-9.6,1.5),(0.1,-8.9,1.6),(0,-6,1.6),(0,-6,1.6)),
 (36,53,(-0.9,-1.2,1.15),(-0.6,-0.9,1.2),(0,0.5,1.6),(0,0.5,1.66)),
 (53,N,(0.2,-2.6,1.5),(0.1,-1.7,1.7),(0,0.5,2.35),(0,0.5,2.45))])
shake(c,53,N,0.12)
exec(open('/home/claude/hookrun.py').read())
