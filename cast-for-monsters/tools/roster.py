"""All 110 creatures in one list, by zone then rarity: (zone, rarity, function, shown name)."""
import creatures, fish1, fish2
ORDER = ['Common', 'Uncommon', 'Rare', 'Epic', 'Legendary', 'Secret']
PER_ZONE = [3, 2, 2, 2, 1, 1]
ZONES = ['Shallows', 'Coral Reef', 'Kelp Forest', 'Deep Blue', 'Shipwreck Graveyard', 'Frozen Sea', 'Toxic Tide', 'Lava Ocean', 'Sunken Atlantis', 'Space Tide']
FIRST = ['Shrimp', 'Buff Crab', 'Clownfish', 'Hammerhead', 'Kelp Bass', 'Kelp Dragon', 'Tuna', 'Megalodon', 'Rusty Piranha', 'Ghost Kraken']
ALL = sorted([(z, r, f, n) for (z, r, f), n in zip(creatures.ALL, FIRST)]+[(z, r, f, n) for z, r, n, f in fish1.ALL+fish2.ALL], key=lambda q: (ZONES.index(q[0]), ORDER.index(q[1])))
for z in ZONES: assert [sum(q[0] == z and q[1] == r for q in ALL) for r in ORDER] == PER_ZONE, z
