"""Creatures sculpted cube by cube. They replace the converted version of the same name; size is matched to the original."""
import math
from sculpt import *
SC={}
def S(n):
    def d(f): SC[n]=f; return f
    return d
sd=(('L',1),('R',-1))
def mir(s,a,b): return (a,b) if s>0 else (-b,-a)
def wing(o,name,rows,pal,x,z,y,piv,par='Body',th=1,glow=None):
    """pixel-art wing standing in the x-z plane; columns run outwards, rows run down"""
    for n,s in sd:
        o.j(name+n,(s*piv[0],piv[1],piv[2]),par); G=set()
        for r,row in enumerate(rows):
            for i,ch in enumerate(row):
                a=x+i if s>0 else -1-x-i
                if ch in pal: o.put(pal[ch],[(a,y+t,z-r) for t in range(th)])
                elif glow and ch==glow[0]: G|={(a,y+t,z-r) for t in range(th)}
        if G: o.glow(glow[1],G)
def eye(o,x,y,z,w=2,t=3,m='ink'):
    """dark eyes with a white spark at the outer top corner"""
    o.s(m,(x,x+w),(y,y+1),(z,z+t)); o.s('petW',(x+w-1,x+w),(y,y+1),(z+t-1,z+t))
def geye(o,m,x,y,z,w=2,t=2,brow=True):
    C={(a,y,b) for i in range(w) for b in range(z,z+t) for a in(x+i,-1-x-i)}
    if brow: C-={(x,y,z+t-1),(-1-x,y,z+t-1)}; o.s('ink',(x,x+1),(y,y+1),(z+t-1,z+t))
    o.glow(m,C)
@S('Deer')
def _(o):
    z=quadruped(o,'fTan',9,4,(-7,8),7,3,'leather','fWhite'); [o.put('petW',[(x,y,k)]) for y,k in((-3,14),(0,13),(3,14),(5,12),(-1,11)) for x in(3,-4)]
    o.j('Head',(0,-6,14),'Body').b('fTan',2,(-9,-5),(12,20)); o.b('fWhite',1,(-10,-9),(12,17)); o.b('fTan',4,(-13,-5),(18,25),1); o.b('fWhite',2,(-16,-12),(18,21)); o.b('ink',1,(-17,-15),(20,21)); eye(o,2,-14,21)
    o.s('fTan',(4,7),(-8,-6),(22,24)); o.s('fPink',(4,6),(-9,-8),(22,23)); o.line('bone',[(2,-8,25),(4,-8,29),(4,-9,34)],1,True); o.line('bone',[(4,-8,29),(7,-8,32)],1,True); o.line('bone',[(4,-9,31),(3,-11,33)],1,True); [o.put('grass',[(x,y,k),(-1-x,y,k)]) for x,y,k in((4,-9,35),(3,-9,34),(5,-9,35),(7,-8,33),(8,-8,32),(3,-11,34))]
    o.j('Tail',(0,8,15),'Body').b('fTan',1,(8,10),(13,16)); o.b('petW',1,(8,10),(12,13))
@S('Owl')
def _(o):
    o.j('Body',(0,0,8)); o.b('fBrown',5,(-4,5),(3,15),2); o.b('fTan',4,(-5,-3),(4,13),1); [o.put('fBrown',[(x,-5,z)]) for z in(6,8,10) for x in range(-3,3) if (x+z//2)%2==0]
    o.j('Head',(0,0,14),'Body').b('fBrown',6,(-6,5),(14,24),2); o.s('petW',(0,5),(-7,-5),(16,22),0); o.s('petY',(1,5),(-7,-6),(17,21)); o.s('fTan',(0,1),(-7,-6),(20,22)); geye(o,'eyeY',1,-7,17,4,4,False); o.s('ink',(2,4),(-8,-7),(18,20)); o.b('cOrange',1,(-9,-6),(15,18)); [o.s('fBrown',(a,b),(-3,0),(z,z+1)) for a,b,z in((3,6,23),(4,7,24),(5,7,25))]
    for n,s in sd: o.j('Wing'+n,(s*5,0,13),'Body').b('leather',mir(s,5,7),(-3,5),(5,14),1); o.b('fBrown',mir(s,5,7),(-2,4),(10,14)); o.j('Leg'+n,(s*2,0,4),'Body').b('cOrange',mir(s,1,3),(-1,1),(1,4)); o.b('cOrange',mir(s,1,4),(-4,1),(0,1))
    o.j('Tail',(0,5,6),'Body').b('leather',3,(4,8),(2,6),1)
@S('Lizard')
def _(o):
    o.j('Body',(0,0,4)); o.b('scG',3,(-6,7),(2,6),1); o.b('cYellow',2,(-6,7),(2,3)); [o.b('cOrange',1,(y,y+2),(6,7)) for y in(-5,-2,1,4)]
    for n,s in sd:
        for f,y in(('F',-4),('B',4)): o.j('Leg'+f+n,(s*3,y,3),'Body').b('scG',mir(s,3,6),(y-1,y+1),(1,3)); o.b('scG',mir(s,5,6),(y-2,y+1),(0,2)); o.b('cYellow',mir(s,4,7),(y-3,y),(0,1))
    o.j('Head',(0,-6,4),'Body').b('scG',4,(-13,-6),(2,8),1); o.b('cYellow',3,(-13,-7),(2,3)); o.b('ink',3,(-14,-12),(4,5)); eye(o,2,-13,6,2,2); o.s('scG',(2,4),(-12,-9),(8,9)); o.b('petR',1,(-17,-13),(3,4))
    o.j('Tail',(0,7,4),'Body').line('scG',[(-.5,7,4),(-.5,12,3),(2,16,2),(5,18,2)],4,w2=1); [o.put('cOrange',[(x,y,z)]) for x,y,z in((-1,9,6),(0,9,6),(0,13,5))]
@S('Firefly')
def _(o):
    o.j('Body',(0,0,6)); o.b('chit',3,(-3,3),(3,9),1); o.b('petR',3,(-3,-1),(4,9),1); o.b('chit',4,(3,5),(3,9),1); o.glow('eyeG',{(x,y,z) for x in range(-4,4) for y in range(5,12) for z in range(2,9) if not (x in(-4,3))+(y==11)+(z in(2,8))>1}); [o.at('Body').b('chit',4,(y,y+1),(7,9)) for y in(7,)]
    o.j('Head',(0,-3,6),'Body').b('ink',4,(-9,-3),(3,10),1); o.s('petW',(1,4),(-10,-9),(5,9)); o.s('ink',(2,3),(-11,-9),(5,8)); o.line('ink',[(2,-8,10),(4,-10,14)],1,True); o.glow('eyeG',{(4,-10,14),(-5,-10,14)})
    wing(o,'Wing',['..WWW','.WWWWW','WWWWWW','WWWWW.','.WW...'],{'W':'glass'},2,14,0,(2,0,9))
@S('CaveMouse')
def _(o):
    z=quadruped(o,'fGrey',2,4,(-4,6),7,2,'fPink'); o.b('fWhite',3,(-5,-3),(2,7),1)
    o.j('Head',(0,-4,7),'Body').b('fGrey',5,(-12,-4),(5,13),1); o.b('fWhite',2,(-14,-11),(5,8)); o.b('fPink',1,(-15,-13),(7,9)); eye(o,2,-13,8); o.s('fGrey',(3,8),(-7,-5),(12,17)); o.put(None,[(x,y,16) for x in(3,7,-4,-8) for y in(-7,-6)]); o.s('fPink',(4,7),(-8,-7),(13,16)); o.b('petW',1,(-14,-13),(4,5))
    o.j('Tail',(0,6,4),'Body').line('fPink',[(-.5,6,4),(-.5,11,3),(2,14,5),(3,16,9)],1)
MOTH=['....AAAA..','..AABBBBA.','.ABBBGGBBA','ABBBBGGBBA','ABBBBBBBA.','.AABBBAA..','..ABBBA...','..ABGBA...','...ABBA...','....AA....']
def moth(o,a,b,body,g,e,fuzz):
    o.j('Body',(0,0,9)); o.b(body,2,(-2,3),(3,12),1); [o.b(a,2,(-2,3),(z,z+1)) for z in(4,6,8)]; o.b(fuzz,3,(-3,3),(9,13),1)
    o.j('Head',(0,-1,12),'Body').b(body,3,(-5,2),(12,18),1); (geye(o,e,1,-6,14,2,3) if e else eye(o,1,-6,14,2,3)); o.at('Head').line(fuzz,[(1,-4,18),(4,-5,22),(7,-5,23)],1,True); o.put(fuzz,[(q,-5,21) for q in(5,-6)]+[(q,-5,22) for q in(6,-7)])
    wing(o,'Wing',MOTH,{'A':a,'B':b},2,16,1,(2,1,11),glow=('G',g))
@S('DuskMoth')
def _(o): moth(o,'ink','cPurple','fDark','eyeR','eyeR','rot')
@S('PrismMoth')
def _(o): moth(o,'lfRadiant','Diamond','fWhite','rad',None,'fWhite')
@S('Rockmimic')
def _(o):
    o.j('Body',(0,0,9)); o.b('Granite',8,(-6,7),(9,17),2); o.b('Stone',7,(-5,6),(15,20),2); o.b('ink',7,(-6,6),(8,9)); o.s('Stone',(6,9),(-3,3),(10,14),1); geye(o,'eyeR',2,-7,11,3,3); o.at('Body').s('Stone',(1,6),(-8,-6),(14,15)); [o.s('petW',(x,x+1),(-7,-6),(7,9)) for x in(1,3,5)]; [o.b('moss',(a,b),(c,d),(e,e+1)) for a,b,c,d,e in((-7,-3,-2,3,20),(2,5,1,4,20))]
    for x,y,k in((-1,-1,7),(-4,2,5),(3,0,5),(1,3,4)): o.b('Amethyst',(x,x+2),(y,y+2),(19,19+k)); o.b('Amethyst',(x,x+1),(y,y+1),(19+k,20+k))
    o.j('Jaw',(0,4,8),'Body').b('Granite',8,(-7,6),(3,7),1); [o.s('petW',(x,x+1),(-7,-6),(7,8)) for x in(0,2,4,6)]; o.glow('magic',{(x,y,7) for x in range(-6,6) for y in range(-5,4)})
    for n,s in sd:
        for f,y in(('F',-4),('B',4)): o.j('Leg'+f+n,(s*5,y,4),'Body').b('Stone',mir(s,4,8),(y-2,y+2),(0,4),1)
@S('DuneSkimmer')
def _(o):
    o.j('Body',(0,0,5)); o.b('sand',4,(-7,8),(3,8),2); o.b('fWhite',3,(-7,7),(3,4)); [o.b('cOrange',1,(y,y+2),(8,8+k)) for y,k in((-4,3),(-2,6),(0,7),(2,5),(4,3))]
    o.j('Head',(0,-7,5),'Body').b('sand',5,(-13,-6),(3,9),1); o.b('fWhite',4,(-13,-7),(3,4)); o.b('ink',3,(-14,-12),(4,5)); geye(o,'eyeY',2,-14,6,2,2); [o.at('Head').s('petW',(x,x+1),(-14,-13),(3,4)) for x in(0,2)]
    for n,s in sd:
        o.j('Wing'+n,(s*4,0,6),'Body')
        for i in range(11): o.b('sand' if i%3 else 'cOrange',mir(s,4+i,5+i),(-6+i,5-i//4+(i>8)),(6+i//4,7+i//4))
        [o.b('cOrange',mir(s,4+i,5+i),(-7+i,-5+i),(6+i//4,7+i//4)) for i in range(11)]
    o.j('Tail',(0,8,5),'Body').line('sand',[(-.5,8,5),(-.5,14,5),(-.5,18,7)],3,w2=1); [o.b('cOrange',1,(17+i//2,19+i//2),(7+i,8+i)) for i in range(4)]
@S('ReefLurker')
def _(o):
    o.j('Head',(0,-8,7)); o.b('sea',5,(-17,-7),(5,13),2); o.b('ink',4,(-17,-8),(4,5)); [o.s('petW',(x,x+1),(-18,-16),(3,6)) for x in(1,3)]; geye(o,'eyeG',2,-18,9,2,2); o.at('Head').line('sea',[(-.5,-14,13),(-.5,-16,17),(-.5,-20,18)],2,w2=1); o.glow('frost',{(x,y,z) for x in(-2,-1,0,1) for y in(-23,-22,-21) for z in(15,16,17)}); [o.s('cOrange',(5+i,6+i),(-10+i,-7+i),(7-i,10)) for i in range(3)]
    o.j('Jaw',(0,-8,4),'Head').b('sea',4,(-17,-8),(1,3),1); [o.s('petW',(x,x+1),(-17,-16),(3,5)) for x in(0,2)]; p='Head'
    for i in range(4):
        w=4-i//2; y=-7+i*7; o.j(f'Body{i+1}',(0,y,8),p).b('sea',w,(y,y+7),(6+i//2,12-i//2),1); o.b('cYellow',w-1,(y,y+7),(5+i//2,6+i//2)); o.b('cOrange',1,(y+2,y+5),(12-i//2,15-i//2)); p=f'Body{i+1}'
    [o.b('cOrange',1,(20+i,22+i),(9-i,10+i)) for i in range(4)]
@S('Threadcrawler')
def _(o):
    o.j('Body',(0,0,7)); o.b('chit',4,(-6,5),(5,10),1); o.j('Spool',(0,2,10),'Body').b('BlightwoodD',6,(-5,8),(9,11),1); o.b('cPurple',5,(-4,7),(11,17),1); [o.b('petP',5,(-4,7),(z,z+1),1) for z in(12,14,16)]; o.b('BlightwoodD',6,(-5,8),(17,19),1); o.b('ink',2,(0,3),(19,20))
    o.j('Head',(0,-6,8),'Body').b('chit',4,(-12,-5),(5,12),1); geye(o,'eyeG',1,-13,8,2,2); o.glow('eyeG',{(3,-12,11),(-4,-12,11),(1,-12,11),(-2,-12,11)}); o.at('Head').s('bone',(1,2),(-13,-11),(3,6))
    for i in range(4):
        for n,s in sd: y=-4+i*3; a=(i-1.5)*3; o.j(f'Leg{n}{i+1}',(s*4,y,7),'Body').line('chit',[(s*4-(s<0),y,8),(s*8-(s<0),y+a*.5,13),(s*13-(s<0),y+a,6),(s*14-(s<0),y+a*1.3,0)],2,w2=1)
@S('Shardwing')
def _(o):
    o.j('Body',(0,0,7)); o.b('Diamond',4,(-5,6),(4,11),2); o.b('petW',3,(-6,-3),(4,9),1); [o.b('lfRadiant',(x,x+1),(y,y+1),(10,10+k)) for x,y,k in((0,0,4),(-2,2,3),(1,3,3),(-1,-2,3))]
    o.j('Head',(0,-4,10),'Body').b('Diamond',4,(-11,-4),(9,16),1); o.b('cYellow',1,(-15,-10),(10,13)); o.b('cOrange',1,(-14,-10),(10,11)); geye(o,'eyeR',2,-12,12,2,2); [o.at('Head').b('lfRadiant',1,(-8+i*2,-6+i*2),(16,20-i)) for i in range(3)]
    for n,s in sd: o.j('Leg'+n,(s*2,0,4),'Body').b('cOrange',mir(s,1,3),(-1,1),(1,4)); o.b('cOrange',mir(s,1,4),(-3,1),(0,1))
    wing(o,'Wing',['.......PP','....PPDDP','..PPDDDDP','PPDDDDDP.','DDDDDDP..','DDDDPDP..','.DPDP.P..','.P.P.....'],{'D':'Diamond','P':'lfRadiant'},4,15,0,(4,0,9),th=2)
    o.j('Tail',(0,6,7),'Body'); [o.b('Diamond' if k<3 else 'lfRadiant',(x,x+1),(6,9+k),(6,8)) for x,k in((-3,2),(-2,4),(-1,5),(0,5),(1,4),(2,2))]
@S('Sporecaster')
def _(o):
    o.j('Torso',(0,0,8)); o.b('rot',5,(-3,4),(8,19),1); [o.b('rot',6,(-4,5),(z,z+1)) for z in(4,5)]; o.b('rot',5,(-4,5),(4,9)); o.b('BlightwoodD',5,(-4,4),(12,14)); o.b('cYellow',1,(-5,-4),(12,14)); [o.put('lfBlight',[(x,-4,z)]) for x,z in((-3,16),(2,17),(3,10),(-4,9))]
    o.j('Head',(0,0,19),'Torso').b('bone',4,(-4,4),(18,26),1); geye(o,'eyeG',1,-5,21,2,3); o.at('Head').b('ink',1,(-5,-4),(19,20)); o.b('lfBlight',9,(-9,9),(26,29),3); o.b('lfBlight',8,(-8,8),(29,31),3); o.b('lfBlight',6,(-6,6),(31,33),2); o.b('lfBlight',3,(-3,3),(33,35),1); o.b('bone',8,(-8,8),(25,26),3); G=set()
    for x,y,z in((-6,-9,27),(3,-9,26),(-1,-8,30),(7,-3,29),(-9,1,27),(3,2,33),(8,3,27),(-5,-4,32)): G|={(x+a,y+(b if z>31 else 0),z+c) for a in(0,1) for b in(0,1) for c in(0,1)}
    o.glow('eyeG',{c for c in G if c in o.G['Head']})
    for n,s in sd: o.j('Leg'+n,(s*2,0,5),'Torso').b('BlightwoodD',mir(s,1,5),(-4,3),(0,4)); o.j('Arm'+n,(s*5,0,18),'Torso').b('rot',mir(s,5,8),(-2,2),(11,19),1); o.b('bone',mir(s,5,8),(-2,2),(9,11))
    o.at('ArmR').b('BlightwoodD',(-8,-6),(-5,-3),(0,24)); o.b('bone',(-8,-5),(-5,-1),(9,11)); o.b('lfBlight',(-10,-4),(-7,-1),(24,26),1); o.glow('eyeG',{(x,y,z) for x in(-8,-7) for y in(-5,-4) for z in(26,27,28)})
@S('GazerStalk')
def _(o):
    o.j('Body',(0,0,0)); o.b('cRed',2,(-2,2),(1,15)); [o.b('petR',2,(-2,2),(z,z+1)) for z in(4,8,12)]; o.b('dirt',4,(-4,4),(0,2),1); [o.line('dirt',[(a*3,b*3,1),(a*7,b*7,0)],2,w2=1) for a,b in((1,.3),(-1,.3),(.4,-1),(-.5,1),(-.6,-1))]; [o.s('fern',(2,6),(-1,1),(z,z+1)) for z in(6,)]
    o.j('Head',(0,0,16),'Body').b('petW',7,(-7,6),(14,27),3); o.b('petR',7,(-6,6),(22,27),3); paint(o,'petR',lambda x,y,z:y>1 or z>24); [o.put('petR',[(x,-7,z)]) for x,z in((-6,18),(-5,19),(5,21),(4,16),(-5,22),(3,15))]; o.b('eyeR',4,(-8,-7),(16,24),0); o.at('Head').put('petW',[(x,-8,z) for x in(-4,3) for z in(16,23)]); C={(x,-8,z) for x in range(-4,4) for z in range(16,24)}-{(x,-8,z) for x in(-4,3) for z in(16,23)}; o.put(None,C); o.put(None,[(x,-8,z) for x in(-4,3) for z in(16,23)]); o.glow('eyeR',C); o.at('Head').b('ink',1,(-9,-8),(17,23)); o.put('petW',[(2,-9,22),(2,-9,21)]); o.b('petR',6,(-8,-5),(24,26),1); [o.line('petR',[(x,y,27),(x*1.5,y*1.4,31)],1) for x,y in((-4,0),(3,1),(0,3),(-2,-3),(4,-2))]
def bee(o,big=0,m='honey'):
    o.j('Body',(0,0,8)); o.b(m,5,(-4,6),(4,13),2); [o.b('ink',5,(y,y+2),(4,13),2) for y in(-1,3)]; o.b('ink',3,(6,8),(6,11),1); o.b('steel',1,(8,11),(7,9)); o.b('fTan',5,(-5,-2),(4,13),2)
    o.j('Head',(0,-4,9),'Body').b(m,5,(-12,-4),(5,14),1); paint(o,'ink',lambda x,y,z:y in(-6,-7)); geye(o,'eyeY',2,-13,8,3,3); o.at('Head').b('ink',2,(-13,-12),(6,7)); o.line('ink',[(2,-9,14),(3,-11,18),(5,-13,18)],1,True)
    wing(o,'Wing',['....GGGG.','..GGGGGGG','.GGGWGGGG','GGGWGGGG.','GGWGGGG..','.GGGG....'],{'G':'glass','W':'petW'},2,18,0,(2,0,13))
@S('HiveDrone')
def _(o): bee(o)
@S('BroodQueen')
def _(o):
    o.j('Body',(0,0,16)); o.b('honey',8,(-6,8),(10,24),3); o.el('honey',(0,13,15),(9,10,9)); paint(o,'ink',lambda x,y,z:y in(5,6,10,11,15,16,20,21)); o.b('fTan',8,(-7,-2),(10,24),3); o.b('steel',1,(22,27),(13,15)); G={(x,y,z) for x in(-4,-3,2,3) for y in range(-7,-6) for z in(13,14)}
    o.j('Head',(0,-7,20),'Body').b('honey',7,(-18,-7),(14,27),2); geye(o,'eyeR',2,-19,18,4,4); o.at('Head').b('ink',3,(-19,-18),(15,17)); o.s('ink',(3,5),(-22,-17),(13,15)); o.s('ink',(2,4),(-23,-21),(13,15)); o.line('ink',[(4,-14,27),(6,-18,33),(10,-20,33)],2,True,1); o.b('Gold',5,(-16,-7),(27,29),1); [o.b('Gold',(x,x+2),(y,y+2),(29,33)) for x,y in((-5,-16),(3,-16),(-1,-16),(-5,-9),(3,-9))]; o.b('Ruby',1,(-17,-16),(27,29))
    wing(o,'Wing',['.........GGGGGG...','......GGGGGGGGGGG.','....GGGGWGGGGGGGGG','..GGGGWWGGGWGGGGGG','.GGGWWGGGWWGGGGGG.','GGGWGGGWWGGGGGGG..','GGWGGWWGGGGGGG....','GGGWWGGGGGGG......','.GGGGGGGG.........','...GGG............'],{'G':'glass','W':'petW'},5,36,2,(4,2,23),th=2)
    for i in range(3):
        for n,s in sd: y=-4+i*5; k=(i-1)*4; o.j(f'Leg{n}{i+1}',(s*7,y,12),'Body').line('chit',[(s*7,y,12),(s*13,y+k*.5,15),(s*16,y+k,6),(s*17,y+k*1.2,0)],3,w2=2)
@S('Axolotl')
def _(o):
    z=quadruped(o,'fPink',2,4,(-4,7),5,2); o.b('fWhite',3,(-3,6),(2,3)); [o.b('scT' if 0 else 'petR',1,(y,y+1),(7,8)) for y in(0,2,4)]
    o.j('Head',(0,-4,5),'Body').b('fPink',6,(-13,-4),(2,11),2); o.b('fWhite',4,(-14,-12),(3,5)); eye(o,3,-14,6,2,2); o.b('ink',2,(-15,-14),(4,5)); o.s('petR',(4,6),(-14,-13),(4,5)); [o.line('petR',[(5,-7,z),(9,-6,z+d),(10,-6,z+d+1)],1,True) for z,d in((9,4),(7,1),(4,-1))]
    o.j('Tail',(0,7,5),'Body').b('fPink',2,(7,14),(3,7),1); o.b('petR',1,(8,16),(6,9)); o.b('petR',1,(9,16),(2,4))
@S('MoonKit')
def _(o):
    z=quadruped(o,'fDark',4,3,(-4,5),6,2,'cPurple'); o.b('cPurple',2,(-5,-3),(4,8),1)
    o.j('Head',(0,-4,9),'Body').b('fDark',5,(-12,-4),(8,17),1); o.b('fGrey',2,(-13,-11),(8,11)); o.b('fPink',1,(-14,-12),(10,11)); [o.s('fDark',(a,5),(-9,-6),(17+k,18+k)) for k,a in enumerate((1,2,3,4))]; o.s('fPink',(3,4),(-10,-9),(17,19)); geye(o,'eyeB',2,-13,11,2,3,False); o.at('Head').s('ink',(2,3),(-14,-13),(11,14)); o.glow('eyeB',{(x,-13,z) for x,z in((-1,17),(-1,16),(0,15),(-1,15),(0,16))}); o.at('Head').put('fDark',[(x,-12,z) for x in(-1,0) for z in(15,16)])
    o.j('Tail',(0,5,9),'Body').line('fDark',[(-.5,5,9),(-.5,9,10),(-.5,10,17)],2); o.glow('frost',{(x,y,z) for x in(-2,-1,0,1) for y in(8,9,10,11) for z in range(17,22)})
@S('Fox')
def _(o):
    z=quadruped(o,'fOrange',5,4,(-6,7),6,3,'fDark','fWhite','fWhite')
    o.j('Head',(0,-6,11),'Body').b('fOrange',5,(-13,-5),(9,17),1); o.s('fWhite',(2,5),(-14,-9),(9,12)); o.b('fWhite',2,(-16,-13),(9,12)); o.b('ink',1,(-17,-15),(11,13)); o.b('fWhite',1,(-14,-13),(12,15))
    o.s('ink',(3,4),(-14,-13),(13,15)); o.s('petW',(3,4),(-14,-13),(14,15)); o.s('ink',(3,4),(-14,-13),(12,14))
    for k,(a,b) in enumerate(((2,5),(2,5),(3,5),(3,4))): o.s('fOrange' if k<2 else 'fDark',(a,b),(-9,-7),(17+k,18+k))
    o.s('fDark',(3,4),(-10,-9),(17,19))
    o.j('Tail',(0,7,9),'Body').b('fOrange',2,(6,9),(8,12)); o.b('fOrange',3,(8,15),(8,15),1); o.b('fWhite',3,(14,17),(10,16),1); o.b('fWhite',1,(17,18),(13,16))
@S('MoonHowler')
def _(o):
    z=quadruped(o,'fDark',7,5,(-8,9),8,3,'ink'); o.b('fDark',6,(-10,-1),(7,18),2); paint(o,'fGrey',lambda x,y,k:y<-8 and k<14); [o.s('fGrey',(0,1),(-7+i*3,-5+i*3),(17-i//2,20-i//2)) for i in range(6)]
    for i in range(6): o.s('ink',(0,1),(-6+i*3,-4+i*3),(18-i//2,21-i//2))
    o.j('Head',(0,-9,16),'Body').b('fDark',5,(-18,-9),(14,23),1); o.b('fGrey',3,(-24,-17),(15,19),1); o.b('fDark',2,(-24,-17),(18,20)); o.b('ink',1,(-25,-23),(18,20))
    o.at('Head').b('ink',3,(-23,-17),(14,15)); o.s('bone',(2,3),(-23,-22),(12,15)); o.s('bone',(2,3),(-20,-19),(13,15)); o.s('fDark',(1,5),(-19,-17),(21,23)); o.glow('eyeR',{(x,-19,z) for x in(2,3,-3,-4) for z in(19,20)}|{(4,-19,20),(-5,-19,20)})
    for k,(a,b) in enumerate(((2,5),(2,5),(3,5),(3,5),(4,5))): o.s('fDark',(a,b),(-13,-10),(23+k,24+k))
    o.s('petR',(3,4),(-14,-13),(23,26)); o.glow('eyeR',{(x,-14,21) for x in(0,-1)}|{(x,-19,23) for x in()})
    o.j('Tail',(0,9,13),'Body').line('fDark',[(-.5,9,12),(-.5,14,14),(-.5,18,18)],4,w2=5); o.line('fGrey',[(-.5,18,19),(-.5,20,22)],3,w2=1)
    for n in('LegFL','LegFR','LegBL','LegBR'):
        s=1 if n[-1]=='L' else -1; o.at(n); y=min(c[1] for c in o.G[n])
        for i in(0,2): o.put('bone',[((2+i if s>0 else -3-i),y-1,0)])
@S('FrostMatriarch')
def _(o):
    z=quadruped(o,'fWhite',12,6,(-9,10),10,4,'chitB'); o.b('snow',7,(-12,0),(12,25),3); [o.b('snow',(x,x+2),(-13+abs(x+1)//3,-10),(9+abs(x+1)//2,16)) for x in range(-7,6,3)]
    for x,y,k in((-1,-6,8),(-1,0,10),(-1,6,7),(3,-3,6),(-5,-3,6),(3,4,6),(-5,4,6)):
        for t in range(k): w=2 if t<k*.6 else 1; o.b('Ice' if t<k-2 else 'Diamond',(x,x+w),(y,y+w),(21+t,22+t))
    o.j('Head',(0,-10,23),'Body').b('fWhite',4,(-14,-8),(19,31),1); o.b('fWhite',5,(-19,-9),(28,37),2); o.b('snow',3,(-24,-18),(28,33),1); o.b('chitB',2,(-25,-23),(30,33)); o.b('ink',2,(-24,-19),(28,29)); o.glow('eyeB',{(x,-20 if x in(3,-4) else -19,z) for x in(3,4,-4,-5) for z in(32,33,34)})
    o.at('Head').s('fWhite',(3,5),(-20,-17),(35,36)); o.s('fWhite',(5,10),(-13,-11),(33,36)); o.s('petB',(6,9),(-14,-13),(34,35)); o.glow('frost',{(x,-20,z) for x in(0,-1) for z in(34,35,36,37)})
    for a in([(3,-13,37),(5,-12,42),(10,-11,46),(13,-12,52),(12,-13,58)],[(6,-12,43),(5,-13,49)],[(10,-11,46),(15,-13,48),(18,-14,53)],[(12,-12,50),(16,-12,55)]): o.at('Head').line('Ice',a,3,True,2)
    for x in(13,-14): pass
    [o.at('Head').put('Diamond',[(x,y,z),(-1-x,y,z)]) for x,y,z in((12,-13,58),(5,-13,49),(18,-14,53),(16,-12,55),(12,-13,59))]
    o.j('Tail',(0,10,20),'Body').b('snow',2,(9,14),(14,21),1); o.b('Ice',1,(12,15),(12,16))
    for n in('LegFL','LegFR','LegBL','LegBR'):
        g=o.G[n]; lo=min(c[0] for c in g if c[2]<4); y=min(c[1] for c in g if c[2]==3); o.at(n).b('snow',(lo-(1 if n[-1]=='R' else 0),lo+5-(0 if n[-1]=='R' else 0)),(y-1,y+5),(2,6),1); o.b('Ice',(lo+1,lo+3),(y-1,y),(6,9))
@S('Puddlekin')
def _(o):
    o.j('Body',(0,0,0)); o.b('water',7,(-7,7),(0,11),2); o.b('water',8,(-8,8),(0,2),2); o.b('water',5,(-5,5),(11,12)); [o.b('cap',(x,x+a),(-8,-7) if 0 else (-7,-6),(z,z+b)) for x,z,a,b in((-5,8,2,1),(-6,6,1,2))]
    o.art(['.II','.IW','.II'],{'I':'ink','W':'petW'},1,7,-7); o.put('petW',[(2,-7,7),(-3,-7,7)]); o.b('ink',2,(-7,-6),(3,4)); o.s('petR',(5,6),(-7,-6),(4,5)); o.put('ink',[(2,-7,4),(-3,-7,4)])
    o.j('Hat',(0,0,12),'Body').b('lfOak',6,(-5,6),(12,14),2); o.b('grass',4,(-3,4),(14,15),1); o.s('lfPine',(3,8),(-1,2),(12,13)); o.b('petP',1,(-2,0),(15,17)); o.b('petY',1,(-1,0),(17,18)); o.put('petP',[(1,-1,15),(-2,-1,15),(1,-1,16),(-2,-1,16)])
    for n,s in(('L',1),('R',-1)): o.j('Arm'+n,(s*7,0,5),'Body').b('water',(7,10) if s>0 else (-10,-7),(-2,1),(3,6),1)
@S('Gloombat')
def _(o):
    o.j('Body',(0,0,10)); o.b('fDark',4,(-3,4),(6,12),1); o.b('chit',2,(-4,-3),(7,11)); o.s('fPink',(1,2),(-2,0),(5,6)); o.j('Head',(0,0,12),'Body').b('fDark',5,(-6,4),(11,19),1); o.b('fTan',2,(-7,-5),(12,14)); o.b('ink',1,(-8,-6),(13,15)); o.s('bone',(1,2),(-7,-6),(10,12)); o.glow('eyeY',{(x,-7,z) for x in(2,3,-3,-4) for z in(15,16)}|{(x,-7,17) for x in(3,-4)})
    for k,(a,b) in enumerate(((2,6),(3,7),(3,7),(4,7),(5,7),(6,7))): o.at('Head').s('fDark',(a,b),(-2,0),(18+k,19+k)); k<4 and o.s('fPink',(a+1,b-1),(-3,-2),(18+k,19+k))
    for n,s in(('L',1),('R',-1)):
        o.j('Wing'+n,(s*4,0,11),'Body'); f=lambda x:x if s>0 else -1-x
        for i in range(17):
            top=12+round(5*math.sin(min(1,i/9)*1.5))-max(0,(i-10)//2); bot=top-(9-i//3)+(2 if i%5==0 else 0)-(1 if i%5==3 else 0)
            for z in range(bot,top+1): o.put('fDark' if z>=top-1 or i%5==0 else 'cPurple' if z>bot+1 else 'chit',[(f(4+i),1,z)])
            o.put('fDark',[(f(4+i),0,top)])
        o.put('bone',[(f(13),0,17),(f(13),0,18)])
@S('BoneMiner')
def _(o):
    o.j('Torso',(0,0,8)); o.b('ink',3,(-1,2),(8,16)); o.b('bone',1,(1,3),(7,17)); [o.b('bone',4,(-2,2),(z,z+1)) for z in(10,12,14)]; o.b('bone',5,(-2,2),(16,17)); [o.b('ink',1,(-2,-1),(z,z+1)) for z in(10,12)]; o.b('leather',4,(-2,3),(7,9)); o.b('brass',1,(-3,-2),(7,9)); o.s('leather',(2,3),(-3,-2),(9,17)); 
    o.j('Head',(0,0,17),'Torso').b('bone',5,(-5,4),(17,26),1); o.s('ink',(1,4),(-6,-4),(20,23)); o.b('ink',1,(-5,-4),(19,20)); o.b('bone',4,(-5,-3),(16,18)); [o.b('ink',(x,x+1),(-6,-4),(16,18)) for x in(-3,-1,1)]; o.glow('eyeR',{(x,-5,z) for x in(2,-3) for z in(21,)}|{(x,-5,21) for x in(1,-2)})
    o.at('Head').b('cYellow',6,(-6,5),(25,29),2); o.b('cYellow',7,(-8,6),(25,26),1); o.b('cOrange',1,(-6,5),(29,30)); o.b('steel',2,(-8,-6),(26,29)); o.glow('flame',{(x,-9,z) for x in(-1,0) for z in(27,28)}|{(x,-9,z) for x in(-1,0) for z in(26,)})
    for n,s in(('L',1),('R',-1)):
        m=lambda a,b:(a,b) if s>0 else (-b,-a); o.j('Leg'+n,(s*2,0,8),'Torso').b('bone',m(1,3),(-1,1),(2,8)); o.b('bone',m(1,4),(-2,1),(4,6)); o.b('leather',m(1,4),(-3,2),(0,3)); o.b('ink',m(1,4),(-3,2),(0,1)); o.j('Arm'+n,(s*6,0,16),'Torso').b('bone',m(5,7),(-1,1),(9,17)); o.b('bone',m(4,7),(-2,2),(15,17)); o.b('bone',m(5,8),(-2,1),(7,10))
    o.at('ArmR'); o.b('Oak',(-7,-6),(-12,4),(8,9)); o.line('Iron',[(-7,-11,2),(-7,-13,5),(-7,-13,11),(-7,-11,14)],1); o.line('steel',[(-7,-10,3),(-7,-12,6),(-7,-12,10),(-7,-10,13)],1); o.b('dark',(-8,-5),(-13,-10),(7,10))
@S('ScarletPuddlekin')
def _(o):
    o.j('Body',(0,0,0)); o.b('petR',7,(-7,7),(0,11),2); o.b('petR',8,(-8,8),(0,2),2); o.b('petR',5,(-5,5),(11,13),1); [o.b('cRed',(x,x+1),(-8,-7) if z<2 else (-7,-6),(z,z+1)) for x,z in((-6,1),(4,1),(5,8),(-6,7))]
    geye(o,'eyeY',1,-7,6,4,3); o.at('Body').b('ink',4,(-8,-6),(2,5)); [o.s('petW',(x,x+1),(-8,-7),z) for x,z in((0,(4,5)),(2,(4,5)),(3,(2,3)),(1,(2,3)))]
    [o.line('cRed',[(x,y,12),(x*1.4,y*1.4,16),(x*1.2,y*1.4,20)],2,True,1) for x,y in((3,-2),(2,3))]; o.line('cRed',[(-.5,0,12),(-.5,0,18)],2)
    for n,s in sd: o.j('Arm'+n,(s*7,0,5),'Body').b('petR',mir(s,7,11),(-2,2),(3,7),1); o.b('ink',mir(s,11,12),(-2,2),(4,5))
