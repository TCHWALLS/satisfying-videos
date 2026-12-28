"""The 200 blocks: (name, family, material, variant, base colour, accent, props)."""
WOODS={'Oak':'a9743f','Pine':'c79a5b','Palm':'d9b06a','Jungle':'9a5140','Ashwood':'7d7672','Blightwood':'5d5a3c','Radiantwood':'e3b7a0','Glowcap':'6d86b8'}
STONES={'Stone':'7f8490','Sandstone':'d1a25e','Marble':'dcdde6','Granite':'5a5478','Basalt':'45414a','Blightstone':'6c7442','RadiantStone':'e8c27e','Ice':'8fd0ea'}
METALS={'Copper':('c8693a',1,0),'Iron':('b0a094',2,0),'Silver':('cfd8e2',3,0),'Gold':('f0bd35',4,0),'Starfall':('ef6f8e',5,50),'Gloomsteel':('5b6f8f',5,55),'Cinderite':('ff7a2a',6,65),'Stormite':('4fc3e8',7,100),'Verdanium':('4fcf6a',8,150),'Voidglass':('9a62f0',9,200)}
GEMS={'Ruby':'e2344c','Sapphire':'3568e6','Emerald':'25b866','Topaz':'f5a623','Amethyst':'a24fe0','Diamond':'bfeef5'}
COLORS={'Red':'cf3b3b','Orange':'e8812f','Yellow':'efcb3a','Lime':'93cf3c','Green':'3a9a4c','Teal':'2fa89c','Cyan':'45c3ea','Blue':'3c62d6','Purple':'7f48cc','Pink':'ec7fb4','White':'e9e9ee','Black':'35353f'}
SOILS={'Dirt':'85593d','Mud':'5b4540','Clay':'b8694f','Ash':'57525c','Snow':'e6eff7','Sand':'e6cd8a','BlightSand':'9b9560','RadiantSand':'f4dcc4'}
GRASS={'Meadow':('6cb544','85593d'),'JungleGrass':('a0c92f','5b4540'),'Blight':('8d9a3a','6a5a48'),'Radiant':('f0c65a','a5765c'),'Glowmoss':('4a9be8','5b4540')}
SPECIAL={'Cloud':('eef4fb','ffffff'),'RainCloud':('8d99ad','5f86c4'),'Hive':('dd9a2c','8a5216'),'Cobweb':('d8d8de','a8a8b4'),'Thatch':('cfae58','94742f'),'ClearGlass':('cfeaf2','ffffff'),'Gravel':('8b8580','5f5a58'),'CryptBrick':('4d6a7a','89d0c0'),'SunkenTempleBrick':('3f8a78','e0b050'),'Trap':('6b6b76','c84545'),'Conveyor':('4c4f5a','f0b83c'),'Bouncy':('e86fa8','ffd0e6'),'Crumbling':('a08e78','6a5b4b'),'Spike':('6a6e78','d5dae2'),'Bedrock':('2c2a33','4a4658')}
def blocks():
    o=[]
    def a(n,f,m,v,c,ac=None,**k): o.append(dict(name=n,family=f,material=m,variant=v,color=c,accent=ac or c,**k))
    for m,c in WOODS.items():
        for v in('Log','Planks','Polished','Carved'): a(m+v,'Wood',m,v,c,hardness=1)
    for m,c in STONES.items():
        pw=dict(Basalt=50,Blightstone=65,RadiantStone=65).get(m,0)
        for v in('Raw','Brick','Polished','Tile','Cracked','Mossy'):
            a(m+('' if v=='Raw' else v),'Stone',m,v,c,hardness=2,power=pw if v=='Raw' else 0,slippery=m=='Ice')
    for m,(c,t,p) in METALS.items():
        for v in('Ore','Brick','Plating'): a(m+v,'Metal',m,v,c,hardness=2+t*.4,power=p if v=='Ore' else 0,tier=t,light=v=='Ore' and t>=5)
    for m,c in GEMS.items():
        for v in('Ore','Block','GlowGlass'): a(m+v,'Gem',m,'Gem'+v if v!='GlowGlass' else v,c,hardness=2.5,light=v=='GlowGlass',transparent=v=='GlowGlass')
    for m,c in COLORS.items():
        for v in('PaintedBrick','StainedGlass','Neon'): a(m+v,'Color',m,v,c,hardness=1.5,light=v=='Neon',transparent=v=='StainedGlass')
    for m,c in SOILS.items():
        for v in('Loose','Packed'): a(('' if v=='Loose' else 'Packed')+m,'Soil',m,v,c,hardness=.7 if v=='Loose' else 1,falls='Sand' in m and v=='Loose')
    for m,(g,s) in GRASS.items(): a(m if m.endswith('Grass') else m+'Grass','LivingSurface',m,'Grass',s,g,hardness=.7,light=m=='Glowmoss')
    for m,(c,ac) in SPECIAL.items():
        a(m,'Special',m,m,c,ac,hardness=1.5,power={'CryptBrick':100,'SunkenTempleBrick':210}.get(m,0),falls=m in('Gravel',),transparent=m=='ClearGlass',unbreakable=m=='Bedrock')
    assert len(o)==200 and len({b['name'] for b in o})==200
    for i,b in enumerate(o,1): b['id']=i
    return o
