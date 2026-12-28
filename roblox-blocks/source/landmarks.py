"""Landmark blueprints made of the block and object sets. Grid cells of 4 studs; x right, y up, z back (front = -z, as in Roblox)."""
import math,random
LM={}
class L:
    def __init__(s,n): s.b={}; s.o=[]; s.r=random.Random(n)
    def set(s,x,y,z,m):
        m=s.r.choice(m) if isinstance(m,(list,tuple)) else m
        if m is None: s.b.pop((x,y,z),None)
        else: s.b[x,y,z]=m
    def fill(s,x0,x1,y0,y1,z0,z1,m,hollow=False,skip=0):
        for x in range(x0,x1+1):
            for y in range(y0,y1+1):
                for z in range(z0,z1+1):
                    if hollow and x0<x<x1 and y0<y<y1 and z0<z<z1: s.set(x,y,z,None)
                    elif s.r.random()>=skip: s.set(x,y,z,m)
    def walls(s,x0,x1,y0,y1,z0,z1,m,skip=0):
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                for z in range(z0,z1+1):
                    if(x in(x0,x1) or z in(z0,z1)) and s.r.random()>=skip: s.set(x,y,z,m)
    def ob(s,n,x,y,z,rot=0): s.o.append((n,x,y,z,rot)); return s      # x,y,z in cells: y = floor level (or ceiling level), z may be a half for walls
    def disc(s,y,r,m,cx=0,cz=0,j=0,squash=1):
        R=int(r)+2
        for x in range(-R,R+1):
            for z in range(-R,R+1):
                if math.hypot(x,z*squash)<=r+(s.r.random()-.5)*j: s.set(cx+x,y,cz+z,m)
def D(n,disp,area):
    def d(fn): LM[n]=(disp,area,fn); return fn
    return d
@D('SkyIsland','Sky Island','Sky')
def _(o):
    for y,r in((0,1.5),(1,3),(2,4.6),(3,6.2),(4,7.4)): o.disc(y,r,['Stone','Stone','Stone','StoneMossy','GoldOre','SapphireOre'] if y<3 else ['Dirt','Dirt','Stone'],j=1.4)
    o.disc(5,8,'MeadowGrass',j=.8)
    for x,z,r,y in((-9,3,2.6,3),(8,-5,2.9,2),(5,8,2.4,3),(-6,-7,2,2)): o.disc(y,r,'Cloud',x,z,.6)
    o.walls(-2,3,6,9,0,5,'MarbleBrick'); o.fill(-2,3,5,5,0,5,'MarbleTile'); o.fill(-3,4,10,10,-1,6,'CyanPaintedBrick'); o.fill(-2,3,11,11,0,5,'CyanPaintedBrick'); o.fill(-1,2,12,12,1,4,'GoldPlating')
    for x,z in((-2,0),(3,0),(-2,5),(3,5)): o.fill(x,x,6,9,z,z,'MarblePolished')
    for y in(6,7): o.set(0,y,0,None); o.set(1,y,0,None)
    for x,z in((-2,3),(3,3)): o.set(x,7,z,'CyanStainedGlass'); o.set(x,8,z,'CyanStainedGlass')
    [o.set(x,8,5,'CyanStainedGlass') for x in(0,1)]
    o.ob('SkyChest',.5,6,4,0).ob('Fountain',.5,6,-4).ob('RadiantwoodTree',-5.5,6,-1).ob('Waystone',5.5,6,-2).ob('Candelabra',-1,6,4).ob('Candelabra',2,6,4).ob('Statue',-1.2,6,-1.2).ob('Statue',2.2,6,-1.2).ob('Chandelier',.5,10,2.5)
    [o.ob(n,x,6,z) for n,x,z in(('Wildflower',-3,-4),('Wildflower',4,-5),('TallGrass',-4,-4),('ShortGrass',3,-6),('Sunbloom',6,1),('TallGrass',-6,3),('Dayleaf',5,4))]
@D('CryptEntrance','Crypt Entrance','Surface')
def _(o):
    CB=['CryptBrick','CryptBrick','CryptBrick','StoneCracked']; o.disc(4,9,['MeadowGrass','MeadowGrass','MeadowGrass','StoneMossy'],0,1,.6)
    o.fill(-4,4,0,3,-3,8,CB); o.fill(-1,1,0,3,-4,8,None); [o.fill(x,x,0,3,-4,-3,CB) for x in(-2,2)]
    for i in range(4): o.fill(-1,1,0,3-i,-3+i,-3+i,'StoneBrick'); o.fill(-1,1,4-i,4,-3+i,-3+i,None)
    o.fill(-1,1,-1,-1,-3,8,'StoneTile'); o.fill(-1,1,0,3,1,8,None); o.fill(-1,1,4,4,1,8,'CryptBrick')
    o.fill(-4,4,5,5,-1,7,'StoneTile'); o.walls(-4,4,6,10,2,7,CB,.04); o.fill(-1,1,6,8,2,2,None); o.fill(-1,1,5,5,-3,0,None); o.fill(-1,1,5,5,-2,1,None); o.fill(-1,1,4,4,1,1,'StoneBrick'); o.fill(-5,5,11,11,1,8,['StoneTile','StoneCracked','StoneMossy']); o.fill(-3,3,12,12,1,8,'StoneTile'); o.fill(-1,1,13,13,1,8,'StoneTile')
    for x in(-4,-2,2,4): o.fill(x,x,6,10,-1,-1,'StonePolished')
    o.fill(-5,5,11,11,-1,0,'StoneBrick'); o.fill(-3,3,12,12,-1,0,'StoneBrick'); o.fill(-1,1,13,13,-1,0,'StoneBrick'); o.set(0,12,-1,'PurpleNeon')
    o.ob('CryptGate',0,0,5.5).ob('Brazier',-3,6,0).ob('Brazier',3,6,0).ob('CryptUrn',-3,6,5).ob('CryptUrn',3,6,6).ob('BonePile',2.6,6,3.6).ob('WebStrand',-1.5,8,6.4).ob('Statue',-6.5,5,-1).ob('Statue',6.5,5,-1).ob('Torch',-1,0,2).ob('Torch',1,0,2).ob('BonePile',.8,0,4).ob('LockedCryptChest',0,0,7.5)
    [o.ob('AncientTablet' if i==2 else 'SmallRocks',x,5,z) for i,(x,z) in enumerate(((-6,4),(6,5),(5.5,-4)))]
@D('SunkenTemple','Sunken Temple','Jungle, underground')
def _(o):
    T='SunkenTempleBrick'; TT=[T,T,T,T,'StoneMossy']
    for i,r in enumerate((10,9,8,7,6)): o.fill(-r,r,i*2,i*2+1,-r,r,TT)
    o.fill(-5,5,1,5,-5,5,None); o.fill(-5,5,0,0,-5,5,'TealPaintedBrick'); o.fill(-1,1,1,3,-10,-5,None); o.fill(-1,1,0,0,-10,-5,'SunkenTempleBrick'); o.fill(-4,4,10,13,-4,4,T); o.fill(-3,3,10,12,-3,3,None); o.fill(-1,1,10,12,-4,-4,None); o.fill(-4,4,14,14,-4,4,'GoldPlating'); o.fill(-2,2,15,15,-2,2,T); o.set(0,16,0,'TealNeon')
    for x in(-4,4):
        for z in(-4,0,4): o.fill(x,x,1,5,z,z,'GoldBrick'); o.set(x,3,z,'TealNeon')
    for r,y in((10,2),(8,6)):
        for sx in(-1,1):
            for sz in(-1,1): o.set(sx*r,y,sz*r,'GoldPlating')
    for i in range(5):
        for s in(-1,1): o.fill(min(3*s,4*s),max(3*s,4*s),2*i,2*i,i-11,i-11,'TealPaintedBrick')
    for z in(-8,-7): o.set(-1,0,z,'Trap'); o.set(1,0,z,'Trap')
    o.ob('TempleDoor',0,1,-5.4).ob('BossAltar',0,1,2).ob('SunkenChest',-3,1,4.3).ob('SunkenChest',3,1,4.3).ob('Brazier',-2.3,1,-3).ob('Brazier',2.3,1,-3).ob('BonePile',3,1,-2).ob('DartTrap',-5,2,-2,-90).ob('DartTrap',5,2,2,90).ob('GoldChest',0,10,2).ob('Vase',-2,10,2).ob('Vase',2,10,2)
    [o.ob('Coral',x,y,z) for x,y,z in((-9,2,-10),(6.6,6,-8),(-6,8,-7),(9,4,3))]; [o.ob('Seaweed',x,y,z) for x,y,z in((8,2,-10),(-7,6,-8),(5,8,-7),(-6,4,-9),(6.6,4,-9))]
def cabin(o,w,h,W,LOG,fl,roof,skip,deep=4):
    o.fill(-w,w,0,0,0,deep*2,fl,skip=skip*.4); o.walls(-w,w,1,h,0,deep*2,W,skip)
    for x in(-w,w):
        for z in(0,deep*2): o.fill(x,x,0,h,z,z,LOG)
    if roof:
        for i in range(deep+2): o.fill(-w-1,w+1,h+1+i,h+1+i,-1+i,-1+i,roof,skip=skip); o.fill(-w-1,w+1,h+1+i,h+1+i,deep*2+1-i,deep*2+1-i,roof,skip=skip); [o.fill(x,x,h+1+i,h+1+i,i,deep*2-i,W,skip=skip) for x in(-w,w)] if i<=deep else None
    for y in(1,2): o.set(0,y,0,None)
@D('AbandonedCabin','Abandoned Cabin','Surface')
def _(o):
    o.disc(-1,9.5,['MeadowGrass','MeadowGrass','MeadowGrass','Dirt','MeadowGrass'],0,4,.8); cabin(o,4,3,['OakPlanks','OakPlanks','AshwoodPlanks'],'OakLog','OakPlanks','Thatch',.13)
    [o.set(x,2,z,None) for x,z in((-2,0),(2,0),(-4,4),(4,4))]; [o.set(*p,'Cobweb') for p in((-3,3,7),(3,3,1),(-2,4,6))]; o.fill(3,3,1,8,8,8,'StoneBrick'); o.set(3,8,8,'StoneCracked'); o.fill(-4,4,4,4,3,3,'OakLog')
    o.ob('OakTable',-1.8,1,4).ob('OakChair',-1.8,1,2.8,180).ob('OakBed',3,1,3.4).ob('AbandonedBackpack',1.4,1,5.6).ob('OakChest',-2.8,1,7,0).ob('OakBookcase',-.6,1,7.1).ob('Barrel',2,1,1.1).ob('CookingPot',1.6,1,7).ob('Lantern',0,4,3).ob('Painting',-3.5,2,2,-90).ob('OakDoor',0,1,0)
    [o.ob(n,x,0,z) for n,x,z in(('Fence',-6,-1),('Fence',-7,-1),('Fence',6,-1),('Sign',2.4,-2),('Bush',-5.6,2),('TallGrass',5.6,1),('TallGrass',-3,-2.4),('ShortGrass',4,-3),('Pumpkin',5.8,3.4),('Pumpkin',6.4,4.6),('OakTree',-7,9))]
@D('MinersHideout',"Miner's Hideout",'Caves')
def _(o):
    o.fill(-8,8,-1,6,-2,9,['Stone','Stone','Stone','Granite','IronOre','CopperOre','Gravel']); o.fill(-7,7,0,5,-2,7,None)
    for x,y,z in((-7,5,7),(7,5,7),(-7,5,-2),(7,5,-2),(-6,5,7),(6,5,-2),(-7,0,7),(7,0,7),(-7,1,7),(-7,4,-1)): o.set(x,y,z,'Stone')
    o.fill(-3,3,0,0,0,6,'PinePlanks'); o.walls(-3,3,1,3,0,6,'PinePlanks',.07); o.fill(-3,3,4,4,0,6,'PinePolished',skip=.1); [o.fill(x,x,0,4,z,z,'PineLog') for x in(-3,3) for z in(0,6)]; [o.set(0,y,0,None) for y in(1,2)]; [o.set(x,2,z,'YellowStainedGlass') for x,z in((-3,3),(3,3))]; [o.set(x,2,0,None) for x in(-2,2)]
    o.ob('GoldChest',2,1,5).ob('PineBookcase',-2,1,5.1).ob('PineTable',-1.4,1,3).ob('PineChair',-1.4,1,1.9,180).ob('Workbench',1.8,1,2.6,90).ob('Lantern',0,4,3).ob('PineDoor',0,1,0).ob('CrystalCluster',-6,0,4).ob('CrystalCluster',6,0,5.6).ob('MiningCart',5,.14,-1,90).ob('Torch',-1.5,0,-1).ob('Torch',1.5,0,-1).ob('SmallRocks',-5,0,1).ob('Stalactite',-5,6,3).ob('Stalactite',5,6,2).ob('Stalactite',6,6,5).ob('Barrel',-4.4,0,-.6).ob('Crate',-5.6,0,-1)
    [o.ob('MinecartTrack',x,0,-1,90) for x in(3,4,5,6,7)]
@D('UnderworldRuins','Underworld Ruins','Underworld')
def _(o):
    B=['BasaltBrick','BasaltBrick','BasaltBrick','BasaltCracked','CinderiteBrick']; o.disc(-1,12,['Ash','Ash','Basalt','PackedAsh'],0,2,1); o.disc(-2,11,'Basalt',0,2,1)
    for cx,cz,h in((-6,4,10),(6,6,7),(5,-3,4)):
        o.walls(cx-2,cx+2,0,h,cz-2,cz+2,B,.05)
        for y in range(3,h+1,4): o.fill(cx-1,cx+1,y,y,cz-1,cz+1,'BasaltTile',skip=.12)
        for x in range(cx-2,cx+3):
            for z in range(cz-2,cz+3):
                if x in(cx-2,cx+2) or z in(cz-2,cz+2):
                    for y in range(h-o.r.randint(0,3),h+1): o.set(x,y,z,None)
        for y in(0,1): o.set(cx,y,cz-2,None)
        [o.set(cx+s*2,2 if h<6 else 5,cz,'OrangeStainedGlass') for s in(-1,1)]
    o.fill(-3,3,4,4,5,5,'BasaltTile',skip=.1); [o.fill(x,x,5,5,5,5,'BasaltBrick') for x in(-3,-1,1,3)]
    for x,z in((-1,-3),(0,-3),(1,-3),(-1,-4),(0,-4),(0,-2),(1,-2),(-2,-3)): o.set(x,-1,z,None); o.ob('Lava',x,-1,z)
    o.ob('CinderChest',-6,0,5).ob('CinderForge',6,0,6.7).ob('Brazier',-3,0,-4).ob('Brazier',2.8,0,-6).ob('LavaVent',-8,0,-2).ob('LavaVent',9,0,1).ob('Emberroot',-3,0,0).ob('Emberroot',1.6,0,1).ob('Throne',0,0,8,0).ob('BonePile',2,0,3).ob('Chain',-6,4,4).ob('GoldChest',5,0,-3).ob('Statue',-2.5,0,8).ob('Statue',2.5,0,8)
@D('Shipwreck','Shipwreck','Ocean')
def _(o):
    o.disc(-2,14,['Sand','Sand','Sand','PackedSand','Gravel'],0,0,1.2,1.4); W=['PalmPlanks','PalmPlanks','PalmPlanks','JunglePlanks']
    for x in range(-10,11):
        t=abs(x+1)/11; w=max(0,round(3.4*(1-t**2.6))); 
        for y in range(-1,3+(x<-6)*2+(x>7)):
            ww=min(w,max(0,w-1+min(1,y+1))) 
            for z in range(-ww,ww+1):
                if abs(z)==ww or y==-1:
                    if o.r.random()>.07 and not(3<=x<=5 and z<0 and y in(0,1)): o.set(x,y,z,W)
                elif y==2 and o.r.random()>.14 and x not in(-1,0): o.set(x,y,z,'PalmPolished')
    o.walls(-9,-6,3,5,-2,2,W,.05); o.fill(-9,-6,6,6,-2,2,'JunglePlanks',skip=.1); [o.set(-6,y,0,None) for y in(3,4)]; [o.set(-9,4,z,'YellowStainedGlass') for z in(-1,1)]; o.fill(2,2,0,12,0,0,'PalmLog'); o.fill(2,2,11,11,-3,3,'PalmLog'); o.fill(-4,-4,0,6,0,0,'PalmLog')
    for y in range(6,11): [o.set(3,y,z,'WhitePaintedBrick') for z in range(-3,4) if o.r.random()>.28 and not(y<8 and z<-1)]
    for i,x in enumerate((-2,-1,0,1)): o.set(x+9,-1,-6-i%2,'PalmLog')
    [o.set(*p,'PalmPlanks') for p in((1,-1,1),(0,-1,1),(0,-1,-1))]; [o.set(-8,2,z,'PalmPolished') for z in(0,1)]
    o.ob('SunkenChest',-7.6,0,0,-90).ob('Cannon',4,0,1.2,180).ob('Cannon',-2,3,-1.6).ob('Cannon',5.4,3,-1.2).ob('Barrel',1,0,1.4).ob('Barrel',.2,0,.9).ob('Crate',7,-1,-5).ob('GoldChest',-8,3,1,-90).ob('CoinPile',-5.5,0,.4).ob('BonePile',0,0,-1).ob('Coral',9.6,-1,3).ob('Coral',-9,-1,-5).ob('Coral',3,-1,-6).ob('Lantern',-7.5,6,0)
    [o.ob('Seaweed',x,-1,z) for x,z in((-11,3),(-4,-6),(11,-3),(6,6),(-3,6),(0,-7.4))]
@D('DesertTomb','Desert Tomb','Desert')
def _(o):
    S=['SandstoneBrick','SandstoneBrick','SandstoneBrick','Sandstone','SandstoneCracked']; o.disc(-1,14.5,'Sand',0,0,1)
    for i in range(11): r=10-i; o.fill(-r,r,i,i,-r,r,S)
    o.set(0,11,0,'GoldPlating'); o.set(0,10,0,'GoldPlating'); o.fill(-4,4,0,3,-3,5,None); o.fill(-1,1,0,2,-11,-4,None); o.fill(-4,4,-1,-1,-3,5,'SandstoneTile'); o.fill(-1,1,-1,-1,-12,-4,'SandstoneTile')
    for x in(-2,2): o.fill(x,x,0,3,-10,-9,'SandstonePolished')
    o.fill(-2,2,3,3,-10,-9,'GoldBrick'); o.fill(-1,1,4,4,-10,-9,'SandstonePolished')
    for x in(-3,3):
        for z in(-1,3): o.fill(x,x,0,3,z,z,'SandstonePolished'); o.set(x,3,z,'GoldPlating')
    o.fill(-1,1,-3,-2,3,5,'SandstoneBrick'); [o.set(x,-1,-7,'Crumbling') for x in(-1,0,1)]; [o.set(0,-1,z,'Trap') for z in(-5,-9)]
    o.ob('GoldChest',0,0,4.6).ob('CoinPile',-1.4,0,4.4).ob('CoinPile',1.5,0,4).ob('LockedCryptChest',-3.6,0,1,-90).ob('CryptUrn',3.8,0,1).ob('CryptUrn',3.8,0,4.6).ob('ClayPot',-3.8,0,4.6).ob('AncientTablet',0,0,1).ob('Torch',-1.6,0,-2).ob('Torch',1.6,0,-2).ob('Brazier',-3.4,0,-12).ob('Brazier',3.4,0,-12).ob('Statue',-5,0,-12).ob('Statue',5,0,-12).ob('Cactus',-8,0,-11.4).ob('Cactus',11,0,-7).ob('BonePile',.6,0,-6).ob('PalmTree',-12.4,0,-4)
def make(n): o=L(n); LM[n][2](o); return o
