import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); import tempfile; S=tempfile.gettempdir()+'/'
import rig,kit,vox,bpy,math; from mathutils import Vector as V,Matrix
from rig import *; import it,items_a,items_b; from sculpt import *
class VI(vox.Rec,it.It): pass
M={}
def mk(n,h=.2):
    def d(f): o=Sc(n,h); f(o); M[n]=o
    return d
@mk('Fox')
def _(o):
    z=quadruped(o,'fOrange',5,4,(-6,7),6,3,'fDark','fWhite','fWhite')
    o.j('Head',(0,-6,11),'Body').b('fOrange',5,(-13,-5),(9,17),1); o.s('fWhite',(2,5),(-14,-9),(9,12)); o.b('fWhite',2,(-16,-13),(9,12)); o.b('ink',1,(-17,-15),(11,13)); o.b('fWhite',1,(-14,-13),(12,15))
    o.s('ink',(3,4),(-14,-13),(13,15)); o.s('petW',(3,4),(-14,-13),(14,15)); o.s('ink',(3,4),(-14,-13),(12,14))
    for k,(a,b) in enumerate(((2,5),(2,5),(3,5),(3,4))): o.s('fOrange' if k<2 else 'fDark',(a,b),(-9,-7),(17+k,18+k))
    o.s('fDark',(3,4),(-10,-9),(17,19))
    o.j('Tail',(0,7,9),'Body').b('fOrange',2,(6,9),(8,12)); o.b('fOrange',3,(8,15),(8,15),1); o.b('fWhite',3,(14,17),(10,16),1); o.b('fWhite',1,(17,18),(13,16))
@mk('MoonHowler',.25)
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
@mk('FrostMatriarch',.3)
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
@mk('Puddlekin')
def _(o):
    o.j('Body',(0,0,0)); o.b('water',7,(-7,7),(0,11),2); o.b('water',8,(-8,8),(0,2),2); o.b('water',5,(-5,5),(11,12)); [o.b('cap',(x,x+a),(-8,-7) if 0 else (-7,-6),(z,z+b)) for x,z,a,b in((-5,8,2,1),(-6,6,1,2))]
    o.art(['.II','.IW','.II'],{'I':'ink','W':'petW'},1,7,-7); o.put('petW',[(2,-7,7),(-3,-7,7)]); o.b('ink',2,(-7,-6),(3,4)); o.s('petR',(5,6),(-7,-6),(4,5)); o.put('ink',[(2,-7,4),(-3,-7,4)])
    o.j('Hat',(0,0,12),'Body').b('lfOak',6,(-5,6),(12,14),2); o.b('grass',4,(-3,4),(14,15),1); o.s('lfPine',(3,8),(-1,2),(12,13)); o.b('petP',1,(-2,0),(15,17)); o.b('petY',1,(-1,0),(17,18)); o.put('petP',[(1,-1,15),(-2,-1,15),(1,-1,16),(-2,-1,16)])
    for n,s in(('L',1),('R',-1)): o.j('Arm'+n,(s*7,0,5),'Body').b('water',(7,10) if s>0 else (-10,-7),(-2,1),(3,6),1)
@mk('Gloombat')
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
@mk('BoneMiner')
def _(o):
    o.j('Torso',(0,0,8)); o.b('ink',3,(-1,2),(8,16)); o.b('bone',1,(1,3),(7,17)); [o.b('bone',4,(-2,2),(z,z+1)) for z in(10,12,14)]; o.b('bone',5,(-2,2),(16,17)); [o.b('ink',1,(-2,-1),(z,z+1)) for z in(10,12)]; o.b('leather',4,(-2,3),(7,9)); o.b('brass',1,(-3,-2),(7,9)); o.s('leather',(2,3),(-3,-2),(9,17)); 
    o.j('Head',(0,0,17),'Torso').b('bone',5,(-5,4),(17,26),1); o.s('ink',(1,4),(-6,-4),(20,23)); o.b('ink',1,(-5,-4),(19,20)); o.b('bone',4,(-5,-3),(16,18)); [o.b('ink',(x,x+1),(-6,-4),(16,18)) for x in(-3,-1,1)]; o.glow('eyeR',{(x,-5,z) for x in(2,-3) for z in(21,)}|{(x,-5,21) for x in(1,-2)})
    o.at('Head').b('cYellow',6,(-6,5),(25,29),2); o.b('cYellow',7,(-8,6),(25,26),1); o.b('cOrange',1,(-6,5),(29,30)); o.b('steel',2,(-8,-6),(26,29)); o.glow('flame',{(x,-9,z) for x in(-1,0) for z in(27,28)}|{(x,-9,z) for x in(-1,0) for z in(26,)})
    for n,s in(('L',1),('R',-1)):
        m=lambda a,b:(a,b) if s>0 else (-b,-a); o.j('Leg'+n,(s*2,0,8),'Torso').b('bone',m(1,3),(-1,1),(2,8)); o.b('bone',m(1,4),(-2,1),(4,6)); o.b('leather',m(1,4),(-3,2),(0,3)); o.b('ink',m(1,4),(-3,2),(0,1)); o.j('Arm'+n,(s*6,0,16),'Torso').b('bone',m(5,7),(-1,1),(9,17)); o.b('bone',m(4,7),(-2,2),(15,17)); o.b('bone',m(5,8),(-2,1),(7,10))
    o.at('ArmR'); o.b('Oak',(-7,-6),(-12,4),(8,9)); o.line('Iron',[(-7,-11,2),(-7,-13,5),(-7,-13,11),(-7,-11,14)],1); o.line('steel',[(-7,-10,3),(-7,-12,6),(-7,-12,10),(-7,-10,13)],1); o.b('dark',(-8,-5),(-13,-10),(7,10))
vox.CALM.update(fWhite=.25,snow=.35,Ice=.6,fDark=.5,fOrange=.5,water=.5,bone=.35,ink=0,chit=.4,cPurple=.5,petW=0)
IT=[('CopperPickaxe',.125),('GloomsteelBroadsword',.125),('CinderiteAxe',.125),('VerdaniumHammer',.125),('PumpkinFlail',.125),('HeartwoodX',.125)]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; vox.HUE.update(fOrange='f07a26',fDark='3c3650',fGrey='8f93ad',fWhite='f6f3ee',snow='cfe4f7',Ice='74c4f5',water='3d9bff',chit='5d4590',bone='efe4c6'); vox.atlas(S+'va.png')
def mat(n,glow=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(S+'va.png',check_existing=True); t.interpolation='Closest'; nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9
    if glow: nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.6
    return m
MA,MG=mat('v'),mat('g',1); E=[(n,o.G,o.h) for n,o in M.items()]
for n,h in IT:
    if n not in it.ITEMS: n=next(k for k in it.ITEMS if k.startswith(n[:6]) and it.ITEMS[k][0]=='Weapons')
    o=VI(n); it.ITEMS[n][3](o); E.append((n,vox.build(o,h),h))

R=__import__('random').Random(4)
def noisy(m,a,b): return a if R.random()<m else b
def blk(n,f):
    o=Sc(n,.25); o.j('Body',(0,0,0)); g=o.G['Body']
    for x in range(-8,8):
        for y in range(-8,8):
            for z in range(16):
                if x in(-8,7) or y in(-8,7) or z in(0,15): g[(x,y,z)]=f(x,y,z)
    M[n]=o; return o
gh={(x,y):R.choice((2,3,3,4,5)) for x in range(-8,8) for y in range(-8,8)}
o=blk('_Grass',lambda x,y,z:('grass' if (x//2*7+y//2*5)%9 else 'lfOak') if z>=16-gh[(x,y)] else ('dirt' if (x//2*5+y//2*3+z//2*7)%11>1 else 'leather'))
for k in range(9): x,y=R.randrange(-7,6),R.randrange(-7,7); [o.G['Body'].__setitem__((x+d,y,16+z),'grass') for d,z in((0,0),(0,1),(1,0))]
blk('_Dirt',lambda x,y,z:'dirt' if (x//2*5+y//2*3+z//2*7)%11>1 else 'leather')
stone=lambda x,y,z:'Granite' if (x//3*5+y//3*3+z//2*7)%10<1 else 'Stone'
blk('_Stone',stone)
def ore(m,hi):
    P=[(R.randrange(-6,4),R.randrange(-6,4),R.randrange(2,12)) for _ in range(9)]
    def f(x,y,z):
        for a,b,c in P:
            u=(x-a if y in(-8,7) else y-b,z-c) if z not in(0,15) else (x-a,y-b)
            if u in((0,0),(1,0),(0,1),(1,1),(2,1),(1,2)): return hi if u==(0,1) else m
        return stone(x,y,z)
    return f
blk('_Gold',ore('petY','petW')); blk('_Amethyst',ore('petP','fPink')); blk('_Copper',ore('cOrange','flame'))
blk('_Log',lambda x,y,z:('OakL' if max(abs(x+.5),abs(y+.5))%4<2 else 'Oak') if z in(0,15) else 'OakD' if (x if y in(-8,7) else y)%4==0 else 'Oak')
def leaf(x,y,z): return ('lfOak','grass','lfOak','fern','lfOak','grass','lfOak')[(x//2*3+y//2*5+(z+x//2)//2*4)%7]
o=blk('_Leaf',leaf)
for k in range(18):
    x,y,z=R.randrange(-8,7),R.randrange(-8,7),R.randrange(0,15); f=R.randrange(5); c=[(x,-9,z),(x,8,z),(8,y,z),(-9,y,z),(x,y,16)][f]; e=(1,0,0) if f in(0,1,4) else (0,1,0); [o.G['Body'].__setitem__((c[0]+e[0]*i,c[1]+e[1]*i,c[2]+j),'grass' if j else 'lfOak') for i in(0,1) for j in((0,1) if f<4 else(0,))]
o=Sc('_Chest',.2); M['_Chest']=o; o.j('Body',(0,0,0)); o.b('Oak',8,(-5,6),(0,7)); o.b('OakL',8,(-5,6),(7,11)); o.b('OakD',8,(-5,6),(6,7)); [o.s('Gold',(6,9),(-6,7),(z,z+1)) for z in(0,10)]; [o.s('Gold',(7,9),(y,y+1),(0,11)) for y in(-6,6)]; o.b('Gold',2,(-7,-5),(4,9)); o.b('ink',1,(-8,-6),(5,7))
MM={}
for n,o in M.items():
    zs=[c[2] for g in o.G.values() for c in g]; MM[n]=[(p,vox.mesh(n+p,g,o.h,zr=(min(zs)-8,max(zs)+4) if n[0]=='_' else (min(zs),max(zs)))) for p,g in o.G.items() if g]
for n,h in IT: o=VI(n if n in it.ITEMS else 'Heartwood'); it.ITEMS[o.name][3](o); MM[n]=[(p,vox.mesh(n+p,g,h)) for p,g in vox.build(o,h).items()]
for L in MM.values(): [me.materials.append(MG if p.endswith('Glow') else MA) for p,me in L]
def put(n,x,y,z,r=0,s=1,tilt=0):
    e=bpy.data.objects.new(n,None); sc.collection.objects.link(e); e.location=(x,y,z); e.rotation_euler=(0,math.radians(tilt),math.radians(180+r)); e.scale=(s,)*3
    for p,me in MM[n]: q=bpy.data.objects.new(n+p,me); q.parent=e; sc.collection.objects.link(q)
def cell(n,x,y,z): put(n,4*x,4*y,4*z,R.choice((0,90,180,270)) if n not in('_Log',) else 0)
H={}
for x in range(-5,6):
    for y in range(-2,5): H[(x,y)]=(1 if y>=2 else 0)+(1 if y>=3 and x<2 else 0)+(2 if x>=3 and y>=2 else 0)+(1 if x>=4 and y>=3 else 0)
for(x,y),h in H.items():
    rock=x>=3 and y>=2
    for z in range(-2,h+1):
        if z==h or any(H.get((x+a,y+b),-9)<z for a,b in((1,0),(-1,0),(0,-1))): cell(('_Stone','_Stone','_Gold','_Amethyst','_Copper')[R.randrange(5)] if rock and z<h or z<-1 else '_Grass' if z==h else '_Dirt',x,y,z)
for tx,ty in((-4,4),(1,4)):
    b=H[(tx,ty)]+1
    for z in range(3): cell('_Log',tx,ty,b+z)
    for x in range(-2,3):
        for y in range(-2,3):
            for z in(1,2,3,4):
                r=2 if z<3 else 1
                if abs(x)<=r and abs(y)<=r and not(abs(x)==2 and abs(y)==2) and not(x==y==0 and z<3) and not(z==4 and abs(x)+abs(y)>1): cell('_Leaf',tx+x,ty+y,b+z)
put('Fox',-9,-3,4,30,1.1); put('Puddlekin',-1.5,-4.5,4,10,1.1); put('MoonHowler',7,-2,4,-25,1.05); put('BoneMiner',14.5,-3.5,4,-20,1.25); put('Gloombat',9.5,1,11.5,-15,1.3); put('FrostMatriarch',-17,2,4,38,.72); put('_Chest',2.5,2,4,0,1); 
for i,(n,h) in enumerate(IT[:4]): put(n,(-13,-5.6,10.6,18.5)[i],(-8.5,-8.5,-8.5,-7)[i],(6.4,5.9,6.4,6.4)[i],72-90*0,1.0,0)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.location=(1,-78,37); cam.data.lens=50; cam.rotation_euler=(math.radians(74.5),0,0); cam.data.clip_end=900
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; g=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); g.inputs[0].default_value=(.35,.66,1,1); g.inputs[1].default_value=.8
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); sun.data.energy=3.2; sun.data.color=(1,.95,.85); sun.rotation_euler=(.8,.35,.3); sc.collection.objects.link(sun)
sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=1920; sc.render.resolution_y=1080; sc.render.filepath=S+'scene.png'; bpy.ops.render.render(write_still=True)
