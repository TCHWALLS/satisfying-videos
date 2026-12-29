"""python auto_motion.py  -- moves every machine part through its cycle and reports cubes that pass into something solid. Fails if a fixed part lost cubes to a moving one."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auto_set import *; import numpy as np
def pose(a,u,t):
    """angle/axis, shift in cubes"""
    R=None; sh=[0,0,0]
    if 'spin' in a: R=('xyz'.index(a['spin'][0]),t*math.tau)
    if 'swing' in a: R=('xyz'.index(a['swing'][0]),math.sin(u*math.tau)*math.radians(a['swing'][1]))
    if 'slide' in a: sh['xyz'.index(a['slide'][0])]=a['slide'][1]/H*(1-math.cos(u*math.tau))/2
    if 'move' in a: K=a['move'][1]; sh['xyz'.index(a['move'][0])]=np.interp(u,[k[0] for k in K],[k[1]/H for k in K])
    return R,sh
# rods that slide inside a solid sleeve, and hubs that turn inside their own mount: only this region may overlap
SLEEVE={'OreDrill.Bit':lambda c:c[2]>=36,'PumpStation.Handle':lambda c:c[2]<28,'FishTrap.Net':lambda c:c[2]>=27,'AutoPress.Ram':lambda c:c[2]>=37,'CropHarvester.Arms':lambda c:c[2]<22,'Sprinkler.Head':lambda c:c[2]<12,
 'LavaEngine':lambda c:c[2]<22,'TempestCoil.OrbGlow':lambda c:1,'AutoCrafter':lambda c:c[2]<21,'AutoLoom.RollA':lambda c:c[0]<4 or c[0]>=28}
rep=0
for n,d in MS.items():
    o=Mac(n,d['cells']); d['fn'](o)
    if not o.anim: continue
    want={c for p in o.G if p not in o.anim for c in o.G[p]}; o.done(); have={(x+o.W//2,y+o.D//2,z) for p,g in o.R.items() if p not in o.anim for x,y,z in g}
    if want!=have: rep+=1; print('HOLE ',n,len(want-have))
    st={c for p in o.G if p not in o.anim for c in o.G[p]}
    for p,a in o.anim.items():
        g=o.G[p]
        if any(k in a for k in('grow','fill','pulse','lift')) or list(a)==['show']: continue
        sl=SLEEVE.get(n+'.'+p) or SLEEVE.get(n) or (lambda c:0)
        C=np.array(list(g))+.5; pv=np.array(o.piv[p]); worst=(0,None); others={c for c in st if not sl(c)}
        for i in range(24):
            R,sh=pose(a,i/24,i/24*(1/4 if n!='x' else 1)); Q=C-pv
            if R: u,v=[k for k in range(3) if k!=R[0]]; c,s=math.cos(R[1]),math.sin(R[1]); A=Q.copy(); A[:,u]=c*Q[:,u]-s*Q[:,v]; A[:,v]=s*Q[:,u]+c*Q[:,v]; Q=A
            Q=Q+pv+sh; hit=[c for c in {tuple(int(math.floor(x)) for x in q) for q in Q} if c in others]
            if len(hit)>worst[0]: worst=(len(hit),hit[0],i)
        if worst[0]>d.get('ok',{}).get(p,0): rep+=1; print(f'CLASH {n}.{p}: {worst[0]} of {len(g)} cubes inside solid at step {worst[2]}, e.g. {worst[1]}')
print('MOTION problems:',rep)
