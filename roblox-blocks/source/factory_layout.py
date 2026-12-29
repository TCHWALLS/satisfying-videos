"""The demo factory. (machine, right, back, up, quarter turns): cells seen from the front; turn 1 sends a belt to the right, 0 towards you."""
R_=lambda x0,x1,y,z=0,t=1:[('Conveyor',x,y,z,t) for x in range(x0,x1+1)]
F_=lambda x,y0,y1,z=0:[('Conveyor',x,y,z,0) for y in range(y0,y1+1)]
LAYOUT=[('OreDrill',0,0,0,0),*R_(2,2,0),('Crusher',3,0,0,0),*R_(5,5,0),('AutoFurnace',6,0,0,0),*R_(8,8,0),('AutoPress',9,0,0,0),*R_(11,11,0),('StorageHub',12,0,0,0),
 ('TreeFarm',0,5,0,0),*R_(2,2,5),('AutoSawmill',3,5,0,0),*R_(5,7,5),('Merger',8,5,0,1),('Splitter',9,5,0,1),*R_(10,11,5),('ConveyorRight',12,5,0,1),*F_(12,2,4),*F_(9,4,4),('Merger',9,3,0,1),('AutoSeller',10,3,0,0),
 ('FishTrap',-6,3,-1,0),('ConveyorRamp',-4,3,-1,1),*R_(-2,8,3),
 ('StoneMaker',0,9,0,0),('ConveyorLeft',1,8,0,0),*R_(2,2,8),('LiftBottom',3,8,0,1),('LiftMiddle',3,8,1,1),('LiftTop',3,8,2,1),*R_(4,7,8,2),('Hopper',8,8,0,0),*F_(8,6,7),
 ('CropHarvester',-5,9,0,0),*F_(-5,7,8),('ItemSender',-5,6,0,0),('ItemReceiver',14,4,0,1),*R_(15,15,4),('Brewery',16,4,0,0),('ConveyorRight',18,4,0,1),*F_(18,1,3),('ConveyorRight',18,0,0,0),*R_(14,17,0,0,3),
 ('PumpStation',10,9,0,1),('LiquidTank',11,9,0,1),('Pipe',12,9,0,1),('LavaEngine',13,9,0,0),('LiquidTank',17,6,0,0),('LiquidTank',-4,11,0,0),('Windmill',5,10,0,0),('Waterwheel',-7,3,-1,0),('BeeBox',-7,8,0,0),('Sprinkler',-4,10,0,0),('MinionDock',2,11,0,0),('Battery',15,8,0,0),('TempestCoil',17,8,0,0)]
POLES=[(5,2),(11,2),(2,7),(9,7),(14,7),(-3,5),(15,2)]
LAYOUT+=[('PowerPole',x,y,0,0) for x,y in POLES]
