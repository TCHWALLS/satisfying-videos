"""What Robux buys. Rules: every price is under 200 Robux, everything says exactly what you get, nothing is random,
nothing changes the odds of the catch, no countdown timers, and every zone and creature can be reached without paying."""
# passes: bought once, kept for good. effect is read by Shop.luau and viewer/cast.js
PASSES = [
    dict(key='Starter', name='Starter Pack', icon='Starter', robux=49, text='A Big Golden Clownfish and $5K to begin with', fish=['Clownfish', 2, 2], cash=5000),
    dict(key='AutoTrain', name='Auto Train', icon='AutoTrain', robux=79, text='Gain Power anywhere, not only in your training zone'),
    dict(key='TankSpace', name='Bigger Tank', icon='TankSpace', robux=99, text='Room for 3 more fish at every tank level', space=3),
    dict(key='DoublePower', name='Double Power', icon='DoublePower', robux=149, text='Training gives twice the Power, forever', power=2),
    dict(key='DoubleCash', name='Double Cash', icon='DoubleCash', robux=149, text='Your fish earn twice the cash, forever', income=2),
    dict(key='VIP', name='VIP', icon='VIP', robux=199, text='25% more cash, a gold name tag and a gold bobber', income=1.25),
    dict(key='RainbowShrimp', name='Rainbow Shrimp', pet=['Shrimp', 6], robux=99, text='Always earns as much as your best fish. Takes no tank space'),
    dict(key='GoldenDragon', name='Golden Kelp Dragon', pet=['KelpDragon', 2], robux=199, text='Always earns as much as your best fish. Takes no tank space')]
# products: can be bought again. hours are hours of what you earn right now, never less than least
PRODUCTS = [
    dict(key='Cash1', name='Stack of Cash', icon='Cash1', robux=25, text='1 hour of what your tank earns', cash=1, least=1000),
    dict(key='Cash2', name='Pile of Cash', icon='Cash2', robux=75, text='4 hours of what your tank earns', cash=4, least=5000),
    dict(key='Cash3', name='Mountain of Cash', icon='Cash3', robux=149, text='10 hours of what your tank earns', cash=10, least=15000),
    dict(key='Power1', name='Power Snack', icon='Power', robux=25, text='1 hour of training, right away', power=1, least=1000),
    dict(key='Power2', name='Power Feast', icon='Train', robux=75, text='4 hours of training, right away', power=4, least=5000),
    dict(key='Party', name='Beach Party', icon='Party', robux=49, text='Double Power for everyone on the server for 15 minutes', party=15)]
assert all(q['robux'] < 200 for q in PASSES+PRODUCTS)
