"""The automation set: machines, belts, pipes and power. Sizes are whole blocks (wide, deep, high)."""
from auto_kit import *
S_,C_=math.sin,math.cos
def rails(s,sides,m='steel'):
    """belt cell: closed sides get a rail, open sides stay clear; the belt top is at BELT"""
    s.b('dark',(0,16),(0,16),(0,1)); s.b('steel',(1,15),(1,15),(1,3)); s.b('cBlack',(0,16),(0,16),(3,6))
    R={'L':((0,2),(0,16)),'R':((14,16),(0,16)),'F':((0,16),(0,2)),'B':((0,16),(14,16))}
    for q in sides: s.b(m,*R[q],(1,7)); s.b('TRIM',*R[q],(7,8))
    for x in((0,2),(14,16)):
        for y in((0,2),(14,16)): s.b(m,x,y,(0,7)); s.b('TRIM',x,y,(7,8))
def turn(s,sx,z=5):
    """corner arrow: comes from the back, leaves to the side"""
    f=lambda x:x if sx>0 else 15-x; s._c=s.cur; s.put('petY',[(f(x),y,z) for x in(7,8) for y in range(7,14)]+[(f(x),y,z) for x in range(7,12) for y in(7,8)]+[(f(x),y,z) for x,q in((10,4),(11,3),(12,2),(13,1)) for y in range(8-q,8+q)])
def arrow(s,x,y,d,z=5,n=4):
    """chevron flush with the belt; d = direction of travel"""
    for i in range(n):
        for k in(-1,1):
            a=i*k-(k<0); p={'F':(x+a,y+i),'B':(x+a,y-1-i),'R':(x-1-i,y+a),'L':(x+i,y+a)}[d]; q={'F':(p[0],p[1]+1),'B':(p[0],p[1]-1),'R':(p[0]-1,p[1]),'L':(p[0]+1,p[1])}[d]
            s._c=s.cur; s.put('petY',[(int(u),int(v),z) for u,v in(p,q)])
def gantry(s,m='petY'):
    """arch over a belt cell; leaves the full 8 cubes of headroom"""
    for x in((0,2),(14,16)):
        for y in((0,2),(14,16)): s.b(m,x,y,(8,14))
    s.b('dark',(0,16),(0,16),(14,15)); s.b(m,(0,16),(0,16),(15,16),2)
# ---------------------------------------------------------------- moving items
@M('Conveyor','Move',(1,1,1),'Moves items forward.',belt=True)
def _(s): rails(s,'LR'); arrow(s,8,2,'F'); arrow(s,8,10,'F'); s.port('in','B',open_=1); s.port('out','F',open_=1)
@M('ConveyorLeft','Move',(1,1,1),'Turns the line to the left of its travel.')
def _(s): rails(s,'LF'); turn(s,1); s.b('TRIM',(2,4),(2,4),(6,8)); s.port('in','B',open_=1); s.port('out','R',open_=1)
@M('ConveyorRight','Move',(1,1,1),'Turns the line to the right of its travel.')
def _(s): rails(s,'RF'); turn(s,-1); s.b('TRIM',(12,14),(2,4),(6,8)); s.port('in','B',open_=1); s.port('out','L',open_=1)
@M('ConveyorRamp','Move',(1,2,2),'Carries items one block up, or down when reversed.')
def _(s):
    for y in range(32):
        z=(32-y)//2; s.b('steel',(1,15),(y,y+1),(0 if y%16 in(0,1,2,13,14,15) else max(0,z-1),z+3)); s.b('cBlack',(2,14),(y,y+1),(z+3,z+6))
        for x in((0,2),(14,16)): s.b('steel',x,(y,y+1),(z+1 if 3<y<28 else 0,z+7)); s.b('TRIM',x,(y,y+1),(z+7,z+8))
    s.b('dark',(0,16),(0,32),(0,1))
    for y0 in(3,11,19,27):
        for i in range(4):
            for k in(-1,1): a=i*k-(k<0); y=y0+i-1; y<32 and s.b('petY',(8+a,9+a),(y,y+1),((32-y)//2+5,(32-y)//2+6))
    s.port('in','B',open_=1); s.port('out','F',level=1,open_=1)
@M('Splitter','Move',(1,1,1),'Shares items between three exits in turn.')
def _(s):
    rails(s,''); gantry(s); [arrow(s,*a,n=3) for a in((8,12,'F'),(8,1,'F'),(1,8,'L'),(15,8,'R'))]; s.b(None,(3,13),(3,13),(14,16)); s.b('dark',(3,13),(3,13),(13,14)); s.mv('Arrow',(8,8,15),spin=('z',.25)); s.b('petW',(7,9),(7,13),(14,15)); [s.b('petW',(8-k,8+k),(2+k,3+k),(14,15)) for k in(1,2,3,4)]; s.at()
    s.port('in','B',open_=1); [s.port('out',q,open_=1) for q in'FLR']
@M('Merger','Move',(1,1,1),'Joins up to three lines into one.')
def _(s):
    rails(s,''); gantry(s,'petB'); [arrow(s,*a,n=3) for a in((8,12,'F'),(8,1,'F'),(4,8,'R'),(12,8,'L'))]; s.b('petW',(7,9),(3,12),(15,16)); s.b('petW',(3,13),(8,10),(15,16)); s.b('petW',(5,11),(4,6),(15,16)); s.b('petW',(6,10),(3,4),(15,16)); [s.port('in',q,open_=1) for q in'BLR']; s.port('out','F',open_=1)
@M('Sorter','Move',(1,1,1),'Sends the chosen item straight on and everything else to the sides.')
def _(s):
    rails(s,''); gantry(s,'petP'); [arrow(s,*a,n=3) for a in((8,12,'F'),(8,1,'F'),(1,8,'L'),(15,8,'R'))]; s.b(None,(4,12),(4,12),(15,16)); s.b('petW',(4,12),(4,12),(14,15)); s.at('Glow').b('mint',(6,10),(6,10),(14,16)).at(); s.port('in','B',open_=1); [s.port('out',q,open_=1) for q in'FLR']
def lift(s,k):
    for x in((0,2),(14,16)):
        for y in((0,2),(14,16)): s.b('steel',x,y,(0,16)); s.b('TRIM',x,y,(7,9))
    s.at('Glass'); [s.b('glass',(2,14),y,(0,16)) for y in((0,1),(15,16))]; [s.b('glass',x,(2,14),(0,16)) for x in((0,1),(15,16))]; s.at()
    [s.b('dark',(x,x+1),(7,9),(0,16)) for x in(2,13)]
    if k=='Bottom': s.b('dark',(0,16),(0,16),(0,3)); s.b('cBlack',(2,14),(2,14),(3,4)); s.b('petY',(2,14),(0,1),(3,4)); s.port('in','B',through=1)
    if k=='Top': s.b('dark',(0,16),(0,16),(14,16)); s.b('petY',(2,14),(2,14),(15,16)); s.port('out','F',through=1)
    if k!='Bottom': s.ports.append(('liftBelow',(8,8,0),(0,0,-1)))
    if k!='Top': s.ports.append(('liftAbove',(8,8,16),(0,0,1)))
    if k=='Bottom': s.mv('Platform',(8,8,5),lift='z'); s.b('TRIM' if 0 else 'brass',(3,13),(3,13),(4,5)); s.b('petY',(4,12),(4,12),(5,6)); s.at()
for k in('Bottom','Middle','Top'): M('Lift'+k,'Move',(1,1,1),dict(Bottom='Item lift: items enter here.',Middle='Item lift: stack as many as you need.',Top='Item lift: items leave here.')[k])(lambda s,k=k:lift(s,k))
@M('Hopper','Move',(1,1,2),'Catches whatever falls into it and feeds a belt.')
def _(s):
    rails(s,'LRB'); arrow(s,8,6,'F'); s.port('out','F',open_=1)
    for x in((0,2),(14,16)):
        for y in((0,2),(14,16)): s.b('steel',x,y,(8,21)); s.b('TRIM',x,y,(12,14))
    for z in range(14,30):
        k=3 if z<17 else 2 if z<19 else 1 if z<21 else 0; s.b('petY',(k,16-k),(k,16-k),(z,z+1)); q=k+1 if z<22 else k+2; s.b(None,(q,16-q),(q,16-q),(z,z+1))
    s.b('dark',(3,13),(3,13),(14,15)); s.b(None,(4,12),(4,12),(14,15)); s.b('TRIM',(0,16),(0,16),(30,32)); s.b(None,(2,14),(2,14),(30,32))
    for y in(0,15): s.b('ink',(7,9),(y,y+1),(25,28)); [s.b('ink',(8-k,8+k),(y,y+1),(21+k,22+k)) for k in(1,2,3)]
    s.ports.append(('drop',(8,8,32),(0,0,1)))
def tele(s,out):
    m='magic' if out else 'cap'; s.base(); s.b('cPurple' if out else 'cBlue',(1,15),(1,15),(3,12)); s.b('dark',(1,15),(1,15),(12,14)); s.b('TRIM',(2,14),(2,14),(14,15)); s.at('Glow').cyl(m,'z',(8,8),4.6,(14,16)).at()
    for x,y in((1,1),(13,1),(1,13),(13,13)): s.b('steel',(x,x+2),(y,y+2),(14,26)); s.at('Glow').b(m,(x,x+2),(y,y+2),(26,28)).at()
    s.mv('RingGlow',(8,8,22),spin=('z',.4)); s.cyl(m,'z',(8,8),5.6,(21,22),4.4); s.mv('Ring2Glow',(8,8,26),spin=('z',-.6)); s.cyl(m,'z',(8,8),4.2,(25,26),3); s.at(); s.port('out' if out else 'in','F' if out else 'B'); s.plug('L')
M('ItemSender','Move',(1,1,2),'Teleports items to a linked receiver.',tier='Starfall')(lambda s:tele(s,0)); M('ItemReceiver','Move',(1,1,2),'Receives items from linked senders.',tier='Starfall')(lambda s:tele(s,1))
# ---------------------------------------------------------------- liquids
def tube(s,sides):
    for q in sides:
        ax='x' if q in'LR' else 'y' if q in'FB' else 'z'; f=(0,8) if q in'LFD' else (8,16); s.cyl('steel',ax,(8,8),4.2,f)
    s.ball('steel',(8,8,8),4.6) if len(sides)>2 or not({*sides} in({*'FB'},{*'LR'})) else s.cyl('TRIM','y',(8,8),4.9,(6,10))
    for q in sides:
        ax='x' if q in'LR' else 'y' if q in'FB' else 'z'; f=(0,2) if q in'LFD' else (14,16); s.cyl('TRIM',ax,(8,8),5.6,f); s.cyl('ink',ax,(8,8),3.2,f); D=dict(L=((0,8,8),(-1,0,0)),R=((16,8,8),(1,0,0)),F=((8,0,8),(0,-1,0)),B=((8,16,8),(0,1,0)),U=((8,8,16),(0,0,1)),D=((8,8,0),(0,0,-1))); s.ports.append(('liquid',*D[q]))
for n,q,d in(('Pipe','FB','Carries water, lava or honey.'),('PipeCorner','BR','Turns a pipe.'),('PipeUp','BU','Sends a pipe upwards.'),('PipeCross','FBLR','Joins four pipes.')): M(n,'Liquid',(1,1,1),d)(lambda s,q=q:tube(s,q))
@M('PumpStation','Liquid',(1,1,2),'Sucks up the liquid below it and pushes it into pipes.')
def _(s):
    s.base(); s.b('petB',(2,14),(2,14),(3,14),1); s.cyl('petB','z',(8,8),5.6,(14,24)); s.cyl('TRIM','z',(8,8),6.2,(16,18)); s.cyl('TRIM','z',(8,8),6.2,(22,24)); s.ball('petB',(8,8,24),(5,5,4),lambda i,j,k:k>=24)
    s.mv('Handle',(8,8,29),slide=('z',.5,1)); s.b('steel',(7,9),(7,9),(23,29)); s.b('petR',(3,13),(7,9),(28,30)); s.at(); s.b('petW',(6,10),(1,2),(9,13)); s.b('petR',(8,9),(1,2),(10,13)); s.pipe('F'); s.plug('B'); s.ports.append(('intake',(8,8,0),(0,0,-1)))
@M('LiquidTank','Liquid',(1,1,2),'Stores liquid.')
def _(s):
    s.base(); s.b('dark',(0,16),(0,16),(3,5)); s.b('dark',(0,16),(0,16),(28,30)); s.b('TRIM',(1,15),(1,15),(30,31)); s.b('steel',(5,11),(5,11),(30,32)); [s.b('steel',x,y,(5,28)) for x in((0,2),(14,16)) for y in((0,2),(14,16))]; s.at('Glass'); [s.b('glass',(2,14),y,(5,28)) for y in((0,1),(15,16))]; [s.b('glass',x,(2,14),(5,28)) for x in((0,1),(15,16))]
    s.mv('Liquid',(8,8,5),fill='z'); s.b('water',(1,15),(1,15),(5,21)); s.b('snow',(3,6),(4,7),(20,21)); s.b('snow',(9,12),(9,11),(20,21)); s.at(); s.pipe('B'); s.pipe('F')
# ---------------------------------------------------------------- make
@M('OreDrill','Make',(2,2,3),'Mines the ore block underneath it, over and over.',swept=['Bit'])
def _(s):
    s.base(); s.b('petY',(0,32),(0,32),(3,16)); s.b(None,(8,24),(8,24),(0,16)); s.b(None,(9,23),(0,8),(0,13)); s.b('dark',(8,24),(6,7),(13,16)); s.b('ink',(8,24),(0,1),(13,14))
    [s.b('ink' if (i//2)%2 else 'petY',(i,i+1),(0,1),(13,16)) for i in range(8,24)]
    for x in((1,4),(28,31)):
        for y in((1,4),(28,31)): s.b('steel',x,y,(16,38)); s.b('TRIM',x,y,(16,18))
    [s.b('steel',(4,28),y,(26,28)) for y in((2,3),(29,30))]; [s.b('steel',x,(4,28),(26,28)) for x in((2,3),(29,30))]
    s.b('petY',(1,31),(1,31),(36,42),1); s.b('dark',(4,28),(4,28),(42,44),1); s.b('steel',(6,12),(20,26),(44,48)); s.b('TRIM',(6,12),(20,26),(46,47)); s.b('dark',(18,27),(6,12),(44,47)); [s.b('steel',(19+i*2,20+i*2),(6,12),(47,48)) for i in range(4)]
    s.at('Glow').b('mint',(5,8),(1,2),(38,40)).b('fire',(9,12),(1,2),(38,40)).at(); s.b('petW',(20,27),(1,2),(37,41)); s.b('petR',(23,24),(1,2),(38,41))
    s.mv('Bit',(16,16,20),spin=('z',1.5),slide=('z',.75,1.6)); s.cyl('steel','z',(16,16),3,(22,36)); s.cyl('brass','z',(16,16),5.5,(20,23))
    for z in range(2,20): r=1+(z-2)*.33; s.cyl('steel','z',(16,16),r,(z,z+1)); s.cyl('petW','z',(16,16),r+1.1,(z,z+1),max(0,r-.3),lambda a,b,z=z:(math.atan2(b,a)/math.tau*1+z/7)%1<.3)
    s.at(); s.port('out','R'); s.plug('B')
@M('StoneMaker','Make',(3,1,2),'Water meets lava and makes stone forever.')
def _(s):
    s.base(); s.b('crypt',(0,48),(0,16),(3,5))
    for x0,m in((0,'water'),(32,'lava')):
        s.b('dark',(x0,x0+16),(0,16),(5,7)); s.b('dark',(x0,x0+16),(0,16),(28,30)); s.b('TRIM',(x0+1,x0+15),(1,15),(30,31)); [s.b('steel',(x0+a,x0+a+2),y,(7,28)) for a in(0,14) for y in((0,2),(14,16))]
        if m=='lava': s.at('Glow')
        s.b(m,(x0+1,x0+15),(1,15),(7,24)); m=='lava' and s.b('fire',(x0+3,x0+7),(4,8),(23,24)).b('flame',(x0+9,x0+12),(9,12),(23,24)); m=='water' and s.b('snow',(x0+3,x0+6),(4,8),(23,24)); s.at('Glass'); [s.b('glass',(x0+2,x0+14),y,(7,28)) for y in((0,1),(15,16))]; s.b('glass',(x0,x0+1) if x0==0 else (47,48),(2,14),(7,28)); s.at()
    s.b('Stone',(16,32),(4,16),(5,20)); s.b('dark',(16,32),(3,16),(20,23)); s.b('TRIM',(16,32),(2,16),(23,24)); s.cyl('steel','x',(9,27),2.6,(14,22)); s.cyl('steel','x',(9,27),2.6,(26,34)); s.b('water',(20,22),(2,4),(18,26)); s.at('Glow').b('lava',(26,28),(2,4),(18,26)).at(); s.b('steel',(19,23),(2,12),(25,29)); s.b('steel',(25,29),(2,12),(25,29))
    s.b('Stone',(16,32),(0,4),(5,16)); s.port('out','F',1); s.plug('B',1)
@M('TreeFarm','Make',(2,2,3),'Grows a tree in its planter, then saws it down. The saw only runs when the tree is ready.',secs=5)
def _(s):
    s.base(); s.b('Oak',(0,32),(0,32),(3,16)); [s.b('OakD',(0,32),(y,y+1),(4,16)) for y in(0,31)]; s.b('Oak',(1,31),(0,1),(5,8)); s.b('Oak',(1,31),(0,1),(10,13)); s.b('OakL',(0,32),(0,32),(15,16)); s.b('dirt',(3,29),(3,25),(14,16)); s.b(None,(3,29),(3,25),(15,16)); 
    [s.b('steel',x,(28,31),(16,38)) for x in((1,4),(28,31))]; s.b('petY',(0,32),(27,32),(36,40)); s.b('TRIM',(0,32),(27,32),(40,41)); s.b('dark',(0,32),(26,28),(19,21)); [s.b('petY',x,(26,28),(18,22)) for x in((0,1),(31,32))]
    run=[(0,0),(.74,0),(.96,5.25),(1,5.25)]
    s.mv('Tree',(16,14,15),grow=[(0,.05),(.08,.05),(.68,1),(.87,1),(.94,.6),(1,.05)],tip=('x',[(0,0),(.87,0),(1,65)])); s.b('OakD',(14,18),(12,16),(15,34)); s.b('OakD',(13,19),(11,17),(15,17)); s.ball('lfOak',(16,14,38),(10,10,8.5)); s.ball('lfOak',(13,12,43),(5,5,4.5)); [s.ball('petR',p,1.3) for p in((9,8,36),(22,6,39),(15,4,35),(7,15,39))]
    s.mv('Saw',(5.5,14,20),move=('x',run),alternate=True); s.b('petY',(3,8),(22,26),(17,24)); s.b('petY',(3,8),(26,28),(21,24)); s.b('dark',(3,8),(22,23),(18,19)); s.b('steel',(4,7),(13,22),(22,24)); s.b('dark',(4,7),(13,16),(21,22))
    s.mv('SawBlade',(5.5,14,20),move=('x',run),alternate=True,spin=('z',2),during=(.72,.97)); s.cyl('petW','z',(5.5,14),5,(20,21),0,lambda a,b:math.hypot(a,b)<4.1 or (math.atan2(b,a)/math.tau*10)%1<.55); s.cyl('petR','z',(5.5,14),1.6,(19,21)); s.at(); s.port('out','R'); s.plug('B'); s.b('dirt',(3,29),(3,25),(14,15)); s.b('grass',(5,12),(5,9),(14,15)); s.b('grass',(20,27),(14,20),(14,15))
@M('CropHarvester','Make',(1,1,2),'Reaps every ripe crop in the 3 x 3 around it.',reach=1)
def _(s):
    s.base(); s.b('petY',(1,15),(1,15),(3,16),1); s.b('dark',(4,12),(4,12),(16,18)); s.b('steel',(6,10),(6,10),(18,22)); 
    s.mv('Arms',(8,8,23),spin=('z',.3)); s.b('petY',(5,11),(5,11),(21,26),1); s.b('petR',(6,10),(6,10),(26,28))
    s.b('steel',(-14,30),(7,9),(22,24)); s.b('steel',(7,9),(-14,30),(22,24))
    for i in range(-14,2): s.b('petW',(i,i+1),(4 if i%3 else 3,7),(22,23)); s.b('petW',(15-i,16-i),(9,12 if i%3 else 13),(22,23)); s.b('petW',(9,12 if i%3 else 13),(i,i+1),(22,23)); s.b('petW',(4 if i%3 else 3,7),(15-i,16-i),(22,23))
    s.at(); s.port('out','F'); s.plug('B')
@M('Sprinkler','Make',(1,1,1),'Waters the 3 x 3 around it so crops grow faster.',reach=1)
def _(s):
    s.b('dark',(1,15),(1,15),(0,2)); s.b('TRIM',(2,14),(2,14),(2,3)); s.pipe('B'); s.cyl('steel','y',(8,8),4.2,(8,14)); s.cyl('petB','z',(8,8),5,(3,11)); s.cyl('TRIM','z',(8,8),5.4,(10,11)); s.mv('Head',(8,8,13),spin=('z',.8)); s.b('steel',(7,9),(7,9),(11,14)); s.b('petB',(1,15),(7,9),(14,16)); s.b('brass',(1,3),(6,10),(14,16)); s.b('brass',(13,15),(6,10),(14,16)); s.at()
@M('FishTrap','Make',(2,2,2),'Floats on water and hauls up fish.')
def _(s):
    for x in((0,8),(24,32)): s.b('PineL',x,(0,32),(2,6),1); s.b('Pine',x,(4,28),(3,6))
    [s.b('Oak',(0,32),(y,y+4),(6,8)) for y in(0,28)]; [s.b('Oak',(x,x+4),(0,32),(6,8)) for x in(0,28)]; s.b('Oak',(20,32),(0,16),(3,8)); s.b('dark',(20,32),(0,16),(2,3)); s.b('steel',(20,32),(0,16),(8,16)); s.b('TRIM',(20,32),(0,16),(15,16))
    s.b('steel',(1,4),(27,30),(8,28)); s.b('petY',(1,18),(27,30),(28,31)); s.b('petY',(14,18),(14,28),(28,31)); s.b('TRIM',(13,19),(13,17),(27,31))
    s.mv('Net',(16,15,27),slide=('z',1.25,3)); s.b('rope',(15,16),(14,15),(14,27)); [s.b('rope',(8,20) if a else (x,x+1),(y,y+1) if a else (8,22),(13,14)) for a,x,y in((1,0,8),(1,0,21),(0,8,0),(0,19,0))]
    for z in range(7,13): k=0 if z>8 else 1; [s.b('bone',(x,x+1),(y,y+1),(z,z+1)) for x in range(8+k,20-k) for y in range(8+k,22-k) if (x in(8+k,19-k) or y in(8+k,21-k)) and (x+y+z)%2==0]
    s.b('bone',(9,19),(9,21),(6,7)); s.b('coral',(11,17),(12,14),(7,10)); s.b('coral',(9,11),(11,15),(7,11)); s.b('ink',(15,16),(12,13),(9,10)); s.b('petB',(12,17),(16,18),(7,9)); s.at(); s.port('out','R'); s.plug('B',1)
@M('BeeBox','Make',(1,1,2),'Bees fill it with honeycomb. Works faster near flowers.')
def _(s):
    s.b('OakD',(1,4),(1,4),(0,3)); [s.b('OakD',x,y,(0,3)) for x in((1,4),(12,15)) for y in((1,4),(12,15))]; s.b('PineL',(0,16),(0,16),(3,16)); s.b('PineL',(1,15),(1,15),(16,25)); [s.b('Pine',(0,16),(0,16),(z,z+1)) for z in(3,15)]; s.b('Pine',(1,15),(1,15),(24,25)); s.b('petW',(0,16),(0,16),(25,27)); s.b('TRIM',(2,14),(2,14),(27,28)); s.b('OakD',(5,11),(1,2),(18,22)); s.b('ink',(6,10),(1,2),(18,20)); s.b('honey',(3,5),(1,2),(18,24)); s.b('honey',(5,6),(1,2),(22,24)); s.b('honey',(11,13),(1,2),(20,24))
    s.mv('Bees',(8,8,29),spin=('z',.35)); [(s.b('petY',(x,x+3),(y,y+2),(z,z+2)),s.b('ink',(x+1,x+2),(y,y+2),(z,z+2)),s.b('petW',(x+1,x+2),(y,y+2),(z+2,z+3))) for x,y,z in((2,4,28),(11,9,29),(6,12,28))]; s.at(); s.port('out','F')
@M('MobSpawner','Make',(2,2,2),'Summons enemies for their drops. Needs a soul from the Crypt.',tier='Gold')
def _(s):
    s.base(); s.b('crypt',(0,32),(0,32),(3,16)); s.b('dark',(4,28),(4,28),(14,16)); s.at('Glow').b('mint',(8,24),(8,24),(15,16)).at(); s.b('dark',(12,20),(12,20),(15,16)); [s.b('dark',(x,x+2),y,(16,28)) for x in range(1,31,4) for y in((1,3),(29,31))]; [s.b('dark',x,(y,y+2),(16,28)) for y in range(1,31,4) for x in((1,3),(29,31))]; s.b('crypt',(0,32),(0,32),(28,31)); s.b('TRIM',(1,31),(1,31),(31,32)); s.b('bone',(12,20),(0,1),(5,12)); s.b('ink',(13,15),(0,1),(8,10)); s.b('ink',(17,19),(0,1),(8,10)); s.b('ink',(15,17),(0,1),(6,7)); s.b('ink',(13,14),(0,1),(5,6)); s.b('ink',(18,19),(0,1),(5,6))
    s.mv('SoulGlow',(16,16,22),spin=('z',.5),slide=('z',.4,2)); s.ball('mint',(16,16,22),(4.5,4.5,4)); s.b('mint',(15,17),(15,17),(17,19)); s.mv('Eyes',(16,16,22),spin=('z',.5),slide=('z',.4,2)); s.b('ink',(13,15),(11,13),(22,25)); s.b('ink',(17,19),(11,13),(22,25)); s.at(); s.port('out','R'); s.plug('B')
@M('MinionDock','Make',(1,1,1),'Give a minion a home here and it works the machines next to it.')
def _(s):
    s.base(); s.b('petP',(0,16),(0,16),(3,6)); s.b('OakL',(1,15),(8,15),(6,8)); s.b('petW',(1,5),(8,15),(8,10)); s.b('cRed',(5,15),(8,15),(8,9)); s.b('Oak',(0,1),(7,16),(6,13)); s.b('dark',(2,14),(1,7),(5,6)); s.at('Glow').b('magic',(4,12),(2,6),(5,6)).at(); s.b('OakD',(13,15),(1,3),(6,16)); s.b('PineL',(9,15),(0,1),(10,16)); s.art(['.x.x','xxxx','xxxx','.xx.'],{'x':'petR'},10,14,0); s.plug('B')
# ---------------------------------------------------------------- process: items go in on the left, come out on the right
def io(s): s.port('in','L'); s.port('out','R'); s.plug('B')
@M('AutoFurnace','Process',(2,2,3),'Smelts ore into bars. The fire is only lit while it has something to smelt.',secs=1)
def _(s):
    s.base(); s.b('brick',(0,32),(0,32),(3,26)); s.b('Stone',(0,32),(0,32),(3,5)); s.b('dark',(0,32),(0,32),(24,27)); s.b('TRIM',(0,32),(0,32),(27,28)); s.b('brick',(3,29),(5,31),(28,32)); s.b('brick',(17,28),(18,29),(32,44)); s.b('dark',(16,29),(17,30),(44,47)); s.b('ink',(19,26),(20,27),(44,47)); s.b(None,(19,26),(20,27),(46,47)); s.at('Glow').b('lava',(20,25),(21,26),(45,46)).at()
    s.b('Stone',(8,24),(0,2),(5,20)); s.b(None,(10,22),(0,5),(6,17)); s.b(None,(11,21),(0,5),(17,18)); s.b('ink',(10,22),(5,6),(6,18)); s.mv('FireGlow',(16,4,6),show=(0,1)); s.b('lava',(10,22),(3,5),(6,9)); [s.b('fire' if i%2 else 'flame',(11+i*2,13+i*2),(4,5),(9,12+(i*7)%5)) for i in range(5)]; s.at(); [s.b('dark',(x,x+1),(1,2),(6,18)) for x in(12,15,19)]; [s.b('brass',(x,x+2),(0,1),(21,23)) for x in(3,27)]; s.cyl('brass','y',(7,32),0,(5,6)); s.b('steel',(5,12),(4,5),(28,32)); s.b('petR',(8,9),(4,5),(29,31)); io(s)
@M('AutoSawmill','Process',(2,2,2),'Cuts logs into planks and beams. The blade only turns while a log is going through.',secs=2.2)
def _(s):
    s.base(); s.b('Pine',(0,32),(0,32),(3,16)); s.b('PineD',(0,32),(0,1),(3,5)); s.b('TRIM',(0,32),(0,32),(15,17)); s.b('steel',(1,31),(1,31),(17,18)); s.b(None,(8,24),(14,18),(10,18)); s.b('ink',(8,24),(14,18),(9,10))
    for x,m in((0,'in'),(24,'out')):
        a=(x+1,x+8) if x==0 else (x,x+7); s.b('Pine',(x,x+8),(10,22),(18,27)); s.b('petR',(x,x+8),(10,22),(26,28)); s.b(None,a,(12,20),(18,25)); s.b('ink',(a[0],a[1]) if 0 else ((1,2) if x==0 else (30,31)),(12,20),(18,25)); s.b('dark',(7,8) if x==0 else (24,25),(11,21),(18,26)); s.b(None,(7,8) if x==0 else (24,25),(12,20),(18,25))
    s.b('Pine',(0,32),(27,32),(17,28)); s.b('petR',(0,32),(26,32),(28,30)); s.b('petW',(10,22),(26,27),(21,26)); s.b('steel',(12,20),(26,27),(23,24))
    s.b('PineL',(11,20),(3,8),(18,19)); s.b('PineL',(13,18),(4,7),(19,20))
    s.mv('Blade',(16,16,18),spin=('y',2)); s.cyl('petW','y',(16,18),7,(15,17),0,lambda a,b:math.hypot(a,b)<5.9 or (math.atan2(b,a)/math.tau*14)%1<.55); s.cyl('petR','y',(16,18),2.2,(15,17))
    run=[(0,0),(.05,0),(.95,5.5),(1,5.5)]
    s.mv('Log',(2,16,21),move=('x',run),show=(0,1)); s.cyl('OakD','x',(16,21),3,(2,8)); s.cyl('OakL','x',(16,21),2.1,(2,3)); s.cyl('OakL','x',(16,21),2.1,(7,8)); [s.b('OakL',(2,8),(y,y+1),(19,23)) for y in(14,17)]; [s.G['Log'].pop((x,y,z),None) for x in range(1,8) for y in(15,16) for z in range(17,25)]
    # the uncut middle: gets shorter from the front as it meets the blade, so two halves come out
    s.mv('LogCore',(2,16,21),move=('x',run),stretch=('x',[(0,1),(.111,1),(.357,0),(1,0)]),show=(0,.357)); s.b('OakD',(2,8),(15,17),(18,24)); s.b('OakL',(2,3),(15,17),(19,23)); s.b('OakL',(7,8),(15,17),(19,23)); s.at()
    s.b('PalmL',(10,22),(0,1),(6,12)); s.art(['..xx..','.xxxx.','xx..xx','xx..xx','.xxxx.','..xx..'],{'x':'steel','.':'PalmL'},13,11,0); io(s)
@M('Crusher','Process',(2,2,2),'Grinds ore into dust. Dust smelts into double the bars.',tier='Iron',secs=1.2)
def _(s):
    s.base(); s.b('petR',(0,32),(0,32),(3,20)); s.b('dark',(0,32),(0,1),(3,5)); s.b('TRIM',(0,32),(0,32),(19,20)); s.b('steel',(0,32),(0,32),(20,28)); s.b(None,(3,29),(3,29),(15,28)); s.b('ink',(3,29),(3,29),(14,15)); s.b('dark',(0,32),(0,32),(28,29)); s.b(None,(3,29),(3,29),(28,29)); [s.b('petY' if (i//3)%2 else 'ink',(i,i+1),(0,1),(20,23)) for i in range(32)]
    for n,y,sg in(('RollerA',10,1),('RollerB',22,-1)): s.mv(n,(16,y,21),spin=('x',.6*sg)); s.cyl('steel','x',(y,21),4.2,(4,28)); s.cyl('dark','x',(y,21),5.7,(4,28),4,lambda a,b:(math.atan2(b,a)/math.tau*6)%1<.4); [s.cyl('steel','x',(y,21),5.8,(x,x+2),4.2) or 0 for x in()]
    s.at(); s.mv('Rocks',(16,16,26),move=('z',[(0,.5),(.15,.25),(1,-1.5)]),grow=[(0,1),(.2,1),(1,.15)],show=(0,.97)); s.b('Stone',(10,15),(13,18),(26,30)); s.b('Copper',(12,14),(13,15),(28,30)); s.b('Stone',(17,21),(14,18),(26,30)); s.at(); s.cyl('dark','y',(16,11),5,(0,2)); s.cyl('petW','y',(16,11),4,(0,1)); s.b('petR',(16,17),(0,1),(11,14)); s.b('ink',(15,17),(0,1),(10,12)); io(s)
@M('AutoPress','Process',(2,2,3),'Presses bars into plates, gears and coins.',tier='Iron',secs=1.1)
def _(s):
    s.base(); s.b('petR',(0,32),(0,32),(3,16)); s.b('TRIM',(0,32),(0,32),(15,16)); s.b('steel',(7,25),(5,27),(16,19));  [s.b('steel',x,y,(16,40)) for x in((2,6),(26,30)) for y in((12,20),)]; [s.b('petY' if (z//3)%2 else 'ink',x,(11,12),(z,z+1)) for z in range(17,38) for x in((2,6),(26,30))]; s.b('petR',(0,32),(6,26),(37,45),1); s.b('TRIM',(0,32),(5,27),(39,41)); s.cyl('steel','z',(16,16),5,(44,48)); s.at('Glow').b('fire',(5,8),(5,6),(42,44)).at()
    s.mv('Blank',(16,16,19),show=(0,.47)); s.b('Gold',(12,20),(12,20),(19,22),1); s.mv('Plate',(16,16,19),show=(.47,1)); s.b('Gold',(10,22),(10,22),(19,20))
    s.mv('Ram',(16,16,34),move=('z',[(0,0),(.25,0),(.5,-2),(.6,-2),(.9,0),(1,0)])); s.cyl('steel','z',(16,16),3.5,(32,47)); s.b('dark',(8,24),(7,25),(29,33)); s.b('petW',(10,22),(9,23),(28,29)); s.at(); s.cyl('brass','y',(16,9),4.6,(0,1),0,lambda a,b:math.hypot(a,b)<3.6 or (math.atan2(b,a)/math.tau*8)%1<.5); s.cyl('dark','y',(16,9),1.6,(0,1)); io(s)
@M('AutoLoom','Process',(2,2,2),'Weaves thread into cloth.',secs=2)
def _(s):
    s.base(); s.b('Jungle',(0,32),(0,32),(3,16)); s.b('TRIM',(0,32),(0,32),(15,16)); [s.b('JungleD',x,y,(16,30)) for x in((1,4),(28,31)) for y in((4,8),(24,28))]; s.b('JungleD',(0,32),(3,9),(28,31)); s.b('JungleD',(0,32),(23,29),(28,31)); [s.b(m,(4,28),(y,y+4),(22,23)) for m,y in(('petR',9),('petY',13),('petB',17))]; s.b(None,(4,28),(19,21),(22,23)); [s.b('petW',(x,x+1),(5,6),(16,28)) for x in range(5,28,2)]; [s.b(m,(4,28),(6,7),(z,z+3)) for m,z in(('petP',16),('petY',19),('kelp',22))]
    s.mv('RollA',(16,24,22),spin=('x',.4)); s.cyl('petP','x',(24,22),4.4,(4,28)); s.cyl('petY','x',(24,22),4.4,(12,20)); [s.cyl('OakL','x',(24,22),5,(x,x+2)) for x in(4,26)]; s.b('OakD',(3,29),(23,25),(21,23)); s.mv('Shuttle',(9,4,26),slide=('x',3.5,1)); s.b('brass',(6,12),(3,5),(25,27)); s.at(); s.art(['bbbbbb','.aaaa.','.pppp.','.aaaa.','bbbbbb'],{'a':'petR','b':'PineL','p':'petY'},13,11,0); io(s)
@M('Brewery','Process',(2,2,3),'Turns herbs and water into potions.',secs=1.6)
def _(s):
    s.base(); s.b('kelp',(0,32),(0,32),(3,16)); s.b('TRIM',(0,32),(0,32),(15,16)); s.cyl('brass','z',(12,17),10,(16,30)); s.cyl('Copper','z',(12,17),10.5,(18,20)); s.cyl('Copper','z',(12,17),10.5,(27,29)); s.ball('brass',(12,17,30),(9.5,9.5,8),lambda i,j,k:k>=30); s.b('Copper',(10,14),(15,19),(37,44)); s.b('Copper',(10,28),(15,19),(41,45)); s.b('Copper',(24,28),(15,19),(34,45))
    s.b('dark',(22,31),(12,22),(16,18)); s.b('dark',(22,31),(12,22),(32,34)); s.at('Glow').b('magic',(23,30),(13,21),(18,25)).at(); s.at('Glass'); [s.b('glass',(22,31),y,(18,32)) for y in((12,13),(21,22))]; [s.b('glass',x,(13,21),(18,32)) for x in((22,23),(30,31))]; s.at(); s.cyl('petW','y',(12,24),3.4,(5,8)); s.b('petR',(12,13),(4,5),(24,27)); s.mv('BubblesGlow',(26,17,24),slide=('z',1,1.4),show=(0,1)); [s.b('rad',(x,x+1),(y,y+1),(z,z+1)) for x,y,z in((24,14,25),(28,18,26),(26,19,25))]; s.at(); s.art(['..x..','..x..','.xxx.','xxxxx','xxxxx','.xxx.'],{'x':'petP'},13,12,0); s.port('in','L'); s.port('out','R'); s.plug('B',0); s.pipe('B',1)
@M('AutoCrafter','Process',(2,2,2),'Crafts any recipe you give it.',tier='Gold',secs=2)
def _(s):
    s.base(); s.b('petP',(0,32),(0,32),(3,16)); s.b('TRIM',(0,32),(0,32),(15,16)); s.b('OakL',(1,31),(1,31),(16,18)); [s.b('OakD',(10+i*4,11+i*4),(9,22),(17,18)) for i in range(4)]; [s.b('OakD',(10,23),(9+i*4,10+i*4),(17,18)) for i in range(4)]
    s.mv('ItemGlow',(16.5,15.5,23),spin=('z',.4),slide=('z',.3,1.8),show=(0,1)); s.b('cap',(14,19),(13,18),(20,25),1); s.at()
    for n,x,sg in(('ArmL',3,1),('ArmR',26,-1)): s.b('dark',(x-1,x+4),(23,29),(18,21)); s.mv(n,(x+1.5,26,21),swing=('z',18*sg,1.2)); s.b('petY',(x,x+3),(24,28),(20,30)); s.b('petY',(x,x+3),(15,28),(28,31)); s.b('steel',(x,x+3),(14,17),(25,29)); s.b('petW',(x,x+1),(13,16),(22,25)); s.b('petW',(x+2,x+3),(13,16),(22,25)); s.at()
    s.b('dark',(8,24),(0,1),(4,14)); [s.b(m,(10+i%3*4,13+i%3*4),(0,1),(11-i//3*3,13-i//3*3)) for i,m in enumerate(('petY','steel','petY','steel','petR','steel','petY','steel','petY'))]; io(s)
# ---------------------------------------------------------------- power
@M('Waterwheel','Power',(1,3,3),'Free power from flowing water.',watts=10)
def _(s):
    s.b('Oak',(0,3),(18,30),(0,24)); s.b('Oak',(13,16),(18,30),(0,24)); s.b('dark',(0,3),(16,32),(0,3)); s.b('dark',(13,16),(16,32),(0,3)); s.b('TRIM',(0,3),(18,30),(21,24)); s.b('TRIM',(13,16),(18,30),(21,24)); s.b('dark',(0,3),(21,27),(24,28)); s.b('dark',(13,16),(21,27),(24,28))
    s.mv('Wheel',(8,24,24),spin=('x',.25)); s.cyl('OakD','x',(24,24),2.2,(3,13)); s.cyl('OakL','x',(24,24),19,(4,6),16.5); s.cyl('OakL','x',(24,24),19,(10,12),16.5); s.cyl('Oak','x',(24,24),23,(4,12),12,lambda a,b:min((math.atan2(b,a)/math.tau*8)%1,1-(math.atan2(b,a)/math.tau*8)%1)*math.hypot(a,b)<1.4); s.cyl('OakD','x',(24,24),17,(7,9),2,lambda a,b:min((math.atan2(b,a)/math.tau*8)%1,1-(math.atan2(b,a)/math.tau*8)%1)*math.hypot(a,b)<1.3); s.at(); s.plug('L',1,out=1)
@M('Windmill','Power',(3,2,5),'Free power, more of it the higher you build.',watts=15)
def _(s):
    s.base(); s.b('Stone',(8,40),(3,32),(3,12)); s.b('TRIM',(8,40),(3,32),(12,13))
    for z in range(13,60): k=(z-13)//9; s.b('petW' if (z//12)%2 or 1 else '',(10+k,38-k),(5+k,31-k),(z,z+1))
    for z in(22,34,46): k=(z-13)//9; s.b('OakD',(10+k,38-k),(5+k,31-k),(z,z+2))
    for i in range(12): s.b('petR',(12+i,36-i),(6,32),(60+i,61+i))
    s.b('OakD',(20,28),(3,5),(3,16)); s.b('OakL',(21,27),(3,4),(4,15)); s.b('brass',(25,26),(3,4),(9,10)); s.at('Glow').b('flame',(21,27),(7,8),(26,32)).at(); s.b('OakD',(20,28),(6,8),(25,26)); s.b('OakD',(24,25),(6,7),(26,32)); s.b('dark',(21,27),(3,10),(51,57))
    s.mv('Sails',(24,2,54),spin=('y',.2)); s.b('dark',(22,26),(0,3),(52,56)); s.b('brass',(23,25),(-1,0),(53,55)) if 0 else None
    for d in range(4):
        for r in range(2,23):
            for w in range(-1,6):
                m='OakD' if w in(-1,0) else 'petW' if r>5 and w<5 else 'Oak' if r>5 else None
                if m and (r>5 or w<1): x,z=[(w,r),(r,-1-w),(-1-w,-1-r),(-1-r,w)][d]; s._c=s.cur; s.put('Oak' if r in(6,12,17,22) and w>0 else m,[(24+x,1,54+z)])
    s.at(); s.plug('B',1,out=1)
@M('CoalBurner','Power',(2,2,3),'Burns coal, wood or slime for steady power.',watts=40)
def _(s):
    s.base(); s.b('kelp',(0,32),(0,32),(3,16)); s.b('TRIM',(0,32),(0,32),(15,16)); s.cyl('dark','x',(17,24),9.6,(2,30)); [s.cyl('TRIM','x',(17,24),10.2,(x,x+2)) for x in(3,14,27)]; s.b('dark',(4,10),(14,20),(33,44)); s.b('petR',(4,10),(14,20),(39,41)); s.b('dark',(3,11),(13,21),(44,46)); s.b('ink',(5,9),(15,19),(45,46)); s.b('dark',(9,23),(0,2),(5,15)); s.b(None,(11,21),(0,3),(6,13)); s.at('Glow').b('lava',(11,21),(2,4),(6,9)).b('fire',(12,16),(2,4),(9,11)).b('flame',(17,20),(2,4),(9,12)).at(); [s.b('dark',(x,x+1),(1,2),(6,13)) for x in(13,16,19)]
    s.b('steel',(20,24),(15,19),(33,38)); s.cyl('petW','y',(22,40),3.6,(15,18)); s.b('petR',(22,23),(14,15),(40,43)); s.mv('Flywheel',(30,17,24),spin=('x',.8)); s.cyl('petR','x',(17,24),7,(30,32),5.2); s.cyl('petR','x',(17,24),6,(30,32),0,lambda a,b:abs(a)<1 or abs(b)<1); s.cyl('brass','x',(17,24),1.8,(30,32)); s.at(); s.port('in','L'); s.plug('B',out=1)
@M('LavaEngine','Power',(2,2,2),'Drinks lava for a lot of power.',tier='Cinderite',watts=150)
def _(s):
    s.base(); s.b('Basalt',(0,32),(0,32),(3,16)); s.b('TRIM',(0,32),(0,32),(15,16)); s.at('Glow').b('lava',(4,28),(1,16),(17,24)).b('fire',(7,13),(5,9),(23,24)).b('flame',(18,22),(9,13),(23,24)).b('lava',(9,23),(0,1),(6,8)).b('lava',(12,20),(0,1),(10,12)).at(); s.b('dark',(3,29),(0,17),(16,17)); s.at('Glass'); [s.b('glass',(3,29),y,(17,27)) for y in((0,1),(16,17))]; [s.b('glass',x,(1,16),(17,27)) for x in((3,4),(28,29))]; s.at(); s.b('dark',(3,29),(0,17),(27,29)); s.b('dark',(2,30),(19,31),(16,22))
    for i,x in enumerate((7,16,25)): s.mv('Piston%d'%(i+1),(x,25,24),slide=('z',-.75,.5+i*.12)); s.cyl('steel','z',(x,25),2.2,(18,28)); s.cyl('petR','z',(x,25),3.6,(26,30)); s.at(); s.cyl('brass','z',(x,25),4,(22,23),2.5)
    s.pipe('L'); s.plug('B',out=1)
@M('TempestCoil','Power',(1,1,3),'Catches lightning. Huge power during storms.',tier='Starfall',watts=300)
def _(s):
    s.base(); s.b('kelp',(1,15),(1,15),(3,14)); s.b('TRIM',(1,15),(1,15),(14,16)); s.cyl('dark','z',(8,8),3,(16,36)); [s.cyl('Copper','z',(8,8),6.6-i*.55,(17+i*3,19+i*3)) for i in range(6)]; s.cyl('steel','z',(8,8),6.4,(36,38)); s.ball('steel',(8,8,41),(6.5,6.5,3.4)); s.mv('OrbGlow',(8,8,44),pulse=.25); s.ball('frost',(8,8,44),3.6); s.mv('SparkGlow',(8,8,28),spin=('z',1)); [s._put(p) if 0 else s.b('frost',(p[0],p[0]+1),(p[1],p[1]+1),(p[2],p[2]+2)) for p in((1,8,24),(1,7,26),(2,7,28),(1,8,30),(14,7,25),(14,8,27),(13,8,29),(14,7,31))]; s.at(); s.at('Glow').b('frost',(6,10),(1,2),(5,7)).b('frost',(7,9),(1,2),(8,11)).at(); s.plug('B',out=1)
@M('VoidCore','Power',(2,2,3),'Endless power from a shard of the Rift.',tier='Voidglass',watts=1000)
def _(s):
    s.base(); s.b('Granite',(0,32),(0,32),(3,12)); s.b('TRIM',(0,32),(0,32),(11,12)); s.b('ink',(5,27),(5,27),(12,15)); s.at('Glow').b('magic',(9,23),(9,23),(14,15)).at(); [s.b('magic' if 0 else 'Voidglass',(4+i*7,7+i*7),(0,1),(5,9)) for i in range(4)]
    for x,sx in((1,1),(27,-1)):
        for y,sy in((1,1),(27,-1)):
            for z in range(12,40): k=round(3*math.sin((z-12)/28*math.pi)); s.b('ink',(x+0*k,x+4),(y,y+4),(z,z+1))
            s.b('TRIM',(x,x+4),(y,y+4),(24,26)); s.b('ink',(x+(2 if sx>0 else -2),x+4+(2 if sx>0 else -2)),(y+(2 if sy>0 else -2),y+4+(2 if sy>0 else -2)),(40,44)); s.at('Glow').b('magic',(x+(4 if sx>0 else -2),x+(6 if sx>0 else 0)),(y+(4 if sy>0 else -2),y+(6 if sy>0 else 0)),(42,45)).at()
    s.mv('CrystalGlow',(16,16,27),spin=('z',.3),slide=('z',.5,2.6)); [s.b('magic',(16-r,16+r),(16-r,16+r),(z,z+1),1 if r>2 else 0) for z in range(18,37) for r in[max(1,round(7.4-abs(z-27)*.7))]]; s.mv('RingA',(16,16,27),spin=('z',-.5)); s.cyl('Gold','z',(16,16),10.4,(26,28),9); s.at(); s.plug('B',out=1)
@M('Battery','Power',(1,1,2),'Stores spare power for later.')
def _(s):
    s.base(); s.b('kelp',(1,15),(1,15),(3,28)); s.b('dark',(0,16),(0,16),(3,5)); s.b('dark',(0,16),(0,16),(26,29)); s.b('TRIM',(1,15),(1,15),(29,30)); s.b('brass',(3,6),(6,10),(30,32)); s.b('petR',(10,13),(6,10),(30,32)); s.b('dark',(3,13),(0,2),(8,25)); s.at('Glow'); [s.b(m,(4,12),(0,1),(9+i*4,12+i*4)) for i,m in enumerate(('mint','mint','mint','flame'))]; s.at(); s.plug('B'); s.plug('L',out=1); s.plug('R',out=1)
@M('PowerPole','Power',(1,1,3),'Links machines within 6 blocks. String poles together with cable.',range=6)
def _(s):
    s.b('dark',(4,12),(4,12),(0,3)); s.b('TRIM',(5,11),(5,11),(3,5)); s.b('Oak',(6,10),(6,10),(5,46)); s.b('OakD',(0,16),(6,10),(36,39)); s.b('OakD',(2,14),(6,10),(28,30)); s.b('dark',(5,11),(5,11),(45,48))
    for x in(1,12): s.b('petW',(x,x+3),(6,10),(39,42)); s.b('kelp',(x,x+3),(6,10),(42,44)); s.ports.append(('cable',(x+1.5,8,44),(0,0,1)))
    s.at('Glow').b('flame',(6,10),(5,6),(22,26)).at()
# ---------------------------------------------------------------- finish
@M('StorageHub','Finish',(2,2,2),'One shared chest for the whole island. Belts feed it from three sides.')
def _(s):
    s.base(); s.b('petP',(0,32),(0,32),(3,29)); s.b('dark',(0,32),(0,32),(29,31)); s.b('TRIM',(1,31),(1,31),(31,32)); [s.b('TRIM',x,y,(3,29)) for x in((0,2),(30,32)) for y in((0,2),(30,32))]; s.b(None,(8,24),(0,1),(6,26),2); s.b('dark',(7,25),(1,3),(5,27)); s.b('steel',(8,24),(1,3),(6,26),2); s.mv('Wheel',(16,0,16),swing=('y',90,4)); s.cyl('brass','y',(16,16),5.6,(0,1),4.2); s.cyl('brass','y',(16,16),5,(0,1),0,lambda a,b:abs(a)<1 or abs(b)<1); s.at(); s.at('Glow'); [s.b('mint',(26,29),(0,1),(20+i*3,22+i*3)) for i in range(2)]; s.at(); s.b('petW',(2,6),(0,1),(18,25)); s.port('in','L'); s.port('in','R'); s.port('in','B'); s.plug('B',1)
@M('AutoSeller','Finish',(2,2,3),'Sells whatever a belt brings it and pays you.')
def _(s):
    s.base(); s.b('petY',(0,32),(0,32),(3,16)); s.b('TRIM',(0,32),(0,32),(15,16)); s.b('OakL',(0,32),(0,32),(16,18)); [s.b('Oak',x,y,(18,36)) for x in((1,4),(28,31)) for y in((2,5),(28,31))]; s.b('Oak',(4,28),(28,31),(18,36))
    for i in range(8): m='petR' if i%2==0 else 'petW'; [s.b(m,(i*4,i*4+4),(k*4,k*4+4),(34+k,37+k)) for k in range(8)]; s.b(m,(i*4,i*4+4),(0,1),(32,34)); s.b(m,(i*4+1,i*4+3),(0,1),(31,32))
    s.b('steel',(5,13),(8,18),(18,25)); s.b('petW',(6,12),(7,8),(21,24)); s.b('petR',(7,11),(6,8),(18,20)); [s.cyl('Gold','z',(22,12),3,(18+i*2,19+i*2)) or s.cyl('brass','z',(22,12),3,(19+i*2,20+i*2)) for i in range(3)]; s.cyl('Gold','z',(26,18),2.6,(18,21)); s.mv('Coin',(16,10,29),spin=('z',.5)); s.cyl('Gold','y',(16,28),4,(9,11)); s.cyl('brass','y',(16,28),2.6,(9,11),1.8); s.at(); s.cyl('OakD','y',(16,9),5.6,(0,1)); s.cyl('Gold','y',(16,9),4.6,(0,1)); s.b('OakD',(15,17),(0,1),(6,12)); s.port('in','L'); s.port('in','R'); s.plug('B')
# ---------------------------------------------------------------- goods that ride the belts (same cubes, at most 8 wide so they fit every port)
GOODS={}
def good(n,fn): GOODS[n]=fn
def _log(s): s.cyl('OakD','x',(8,3),2.9,(4,12)); [s.cyl('OakL','x',(8,3),1.9,q) for q in((4,5),(11,12))]
def _planks(s): s.b('OakL',(4,12),(5,11),(0,2)); s.b('Oak',(5,13),(6,10),(2,4)); s.b('OakL',(4,11),(6,11),(4,5))
def _stone(s): s.b('Stone',(5,11),(5,11),(0,6))
def _wheat(s): s.b('petY',(7,9),(6,10),(0,6)); s.b('petY',(5,11),(6,10),(4,7)); s.b('petY',(6,10),(5,11),(5,8)); s.b('petR',(6,10),(6,10),(2,3))
def _crate(s): s.b('OakL',(4,12),(4,12),(0,8)); [s.b('OakD',x,y,(0,8)) for x in((4,5),(11,12)) for y in((4,5),(11,12))]; [s.b('OakD',(4,12),(4,12),z) for z in((0,1),(7,8))]; s.b('OakL',(5,11),(5,11),(7,8)); s.b('petY',(6,10),(4,5),(3,5))
def _fish(s): s.b('petB',(4,10),(6,10),(0,4)); s.b('petB',(5,9),(6,10),(0,5)); s.b('petY',(10,11),(7,9),(1,3)); s.b('petY',(11,13),(7,9),(0,4)); s.b('ink',(5,6),(5,6),(2,3)); s.b('ink',(5,6),(10,11),(2,3))
def _cloth(s): s.cyl('petP','x',(8,3),2.9,(4,12)); s.cyl('petY','x',(8,3),2.9,(7,9)); s.cyl('OakL','x',(8,3),.9,(3,13))
def _potion(s): s.b('petP',(5,11),(5,11),(0,5),2); s.b('petW',(7,9),(7,9),(5,7)); s.b('OakD',(7,9),(7,9),(7,8)); s.b('petW',(6,7),(4,5),(2,4)) if 0 else None
def _gear(m): return lambda s:s.cyl(m,'z',(8,8),4.2,(0,2),1.2,lambda a,b:math.hypot(a,b)<3.2 or (math.atan2(b,a)/math.tau*6)%1<.5)
def _ore(m): return lambda s:(s.b('Stone',(5,11),(5,11),(0,4),1),s.b('Stone',(6,10),(6,9),(4,5)),[s.b(m,(x,x+2),(y,y+2),(z,z+2)) for x,y,z in((5,5,2),(9,7,3),(6,9,1),(9,4,0))])
def _dust(m): return lambda s:[s.cyl(m,'z',(8,8),4.2-k*1.05,(k,k+1)) for k in range(4)]
def _bar(m): return lambda s:(s.b(m,(4,12),(5,11),(0,2)),s.b(m,(5,11),(6,10),(2,4)))
def _plate(m): return lambda s:(s.b(m,(4,12),(4,12),(0,1)),[s.b('dark',(x,x+1),(y,y+1),(0,1)) for x in(5,10) for y in(5,10)])
METALS='Copper Iron Silver Gold Starfall Gloomsteel Cinderite Stormite Verdanium Voidglass'.split()
for n,f in dict(Log=_log,Planks=_planks,StoneChunk=_stone,WheatSheaf=_wheat,GoodsCrate=_crate,CaughtFish=_fish,ClothBolt=_cloth,PotionVial=_potion).items(): good(n,f)
for m in METALS:
    for k,f in dict(Ore=_ore,Dust=_dust,Bar=_bar,Plate=_plate,Gear=_gear).items(): good(m+k,f(m))
def goods(n): o=Mac(n,(1,1,1)); o.at(); GOODS[n](o); return o
