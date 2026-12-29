--!strict
-- Everything you are likely to tune lives here.
local Config = {}

export type Zone = {
	name: string, cake: string, hp: number, value: number, cost: number, jar: number,
	ground: { string }, side: string, sky: string, colors: { string }, tree: string,
}
export type Pass = { key: string, name: string, info: string, id: number }

-- STEP 1 OF MAKING MONEY: create these in Creator Hub (Monetization) and paste each id over the 0.
-- Anything left at 0 stays out of the live shop. You set the Robux price in Creator Hub.
Config.PASSES = {
	{ key = "DoubleCoins", name = "Double Coins", info = "Earn twice the coins forever", id = 0 },
	{ key = "BigBelly", name = "Bottomless Belly", info = "Hold 3 times as much cake", id = 0 },
	{ key = "AutoBurp", name = "Burp Anywhere", info = "Cash in automatically when full", id = 0 },
	{ key = "ExtraPets", name = "Pet Pack Leader", info = "5 pets follow you instead of 3", id = 0 },
} :: { Pass }
Config.PRODUCTS = {
	{ key = "Boost", name = "Sugar Rush", info = "Double coins for 15 minutes", id = 0 },
	{ key = "Storm", name = "Cake Storm", info = "Double coins for the whole server, 3 minutes", id = 0 },
	{ key = "MegaBurp", name = "Mega Burp", info = "Launch everyone else on the server", id = 0 },
} :: { Pass }

-- Reward codes to post on your socials. Add or remove freely.
Config.CODES = {
	CRUMBS = { coins = 100, boost = 0 },
	BIGBURP = { coins = 0, boost = 600 },
} :: { [string]: { coins: number, boost: number } }

-- hp: bite power needed per block. value: coins per block.
Config.ZONES = {
	{ name = "Crumb Meadow", cake = "Plain sponge", hp = 1, value = 1, cost = 0, jar = 60, ground = { "8fd14f", "7fc443" }, side = "a9713f", sky = "9fe3e8", colors = { "f4c879", "fff3d6", "e8b45f", "ff8fab" }, tree = "4fa03a" },
	{ name = "Berry Bog", cake = "Blueberry crumble", hp = 3, value = 5, cost = 300, jar = 900, ground = { "c78be0", "b87ad4" }, side = "6d4a86", sky = "f3c6e6", colors = { "5b6ee1", "e9ddff", "4354c4", "ff5d8f" }, tree = "e0457b" },
	{ name = "Fudge Quarry", cake = "Triple fudge", hp = 9, value = 25, cost = 4000, jar = 9000, ground = { "b98a5a", "a97b4c" }, side = "5a3825", sky = "ffd9a0", colors = { "5b2f1d", "8a4b2c", "472213", "ffcf5c" }, tree = "7b4a2b" },
	{ name = "Frostbite Shelf", cake = "Mint ice cream", hp = 27, value = 125, cost = 40000, jar = 90000, ground = { "dcebf2", "cbe0ea" }, side = "7fb8d8", sky = "b5dcf5", colors = { "9fe8cf", "ffffff", "7ad7b8", "5a3a2e" }, tree = "4da3b8" },
	{ name = "Magma Bakery", cake = "Chilli red velvet", hp = 80, value = 700, cost = 450000, jar = 1e6, ground = { "5a4a52", "4c3e46" }, side = "e2542b", sky = "ff9f7a", colors = { "b3122e", "fff0e0", "8d0b22", "ff8a1f" }, tree = "ff7a2f" },
	{ name = "Moon Pantry", cake = "Stardust cheesecake", hp = 240, value = 4000, cost = 6e6, jar = 1.2e7, ground = { "d9dbe6", "c8cbda" }, side = "8c90a8", sky = "3d4a86", colors = { "ffe58a", "fffbe6", "f7cf52", "7de3ff" }, tree = "7de3ff" },
} :: { Zone }

-- three pets per zone: common, rare, mythic
Config.RARITY = { "Common", "Rare", "Mythic" }
Config.ODDS = { 65, 28, 7 }
Config.PETS = {}
for i, p in {
	{ "Crumb Mouse", "d9b38c" }, { "Butter Chick", "ffe066" }, { "Sprinkle Moth", "ff8fab" },
	{ "Jam Slug", "d3305f" }, { "Bog Newt", "5bbf8a" }, { "Berry Bat", "5b6ee1" },
	{ "Fudge Mole", "6b3d26" }, { "Nut Beetle", "c98a3a" }, { "Gold Toad", "f2b705" },
	{ "Sorbet Seal", "8fd3f4" }, { "Wafer Yak", "d8a15c" }, { "Mint Owl", "6fdcb8" },
	{ "Ember Newt", "ff6b35" }, { "Toast Crab", "c4572e" }, { "Lava Moth", "ffb02e" },
	{ "Moon Snail", "b9bfe0" }, { "Comet Hare", "7de3ff" }, { "Void Goose", "5a4fa3" },
} do
	local rarity = (i - 1) % 3 + 1
	Config.PETS[i] = { name = p[1], color = p[2], rarity = rarity, bonus = ({ 0.1, 0.3, 1 })[rarity] * 2.1 ^ ((i - rarity) / 3) }
end

Config.UPGRADES = {
	{ key = "bite", name = "Bite power", base = 18, growth = 1.58, max = 60 },
	{ key = "belly", name = "Belly size", base = 14, growth = 1.55, max = 40 },
	{ key = "feet", name = "Fast feet", base = 40, growth = 2.1, max = 12 },
}

-- world measurements, in studs
Config.BLOCK = 4
Config.GAP = 216
Config.HALF = 88
Config.PAD = Vector3.new(-50, 0, 56)
Config.JAR = Vector3.new(56, 0, 56)
Config.BITE_TIME = 0.25
Config.BURP_COOLDOWN = 8
Config.BURP_RANGE = 26
Config.STORM_TIME = 180
-- swap these for your own uploaded audio ("rbxassetid://123")
Config.SOUNDS = { bite = "rbxasset://sounds/splat.wav", cash = "rbxasset://sounds/electronicpingshort.wav", burp = "rbxasset://sounds/bass.wav", win = "rbxasset://sounds/victory.wav" }

function Config.zoneZ(i: number): number return -(i - 1) * Config.GAP end
function Config.zoneAt(z: number): number return math.clamp(math.round(-z / Config.GAP) + 1, 1, #Config.ZONES) end

function Config.format(n: number): string
	n = math.floor(n)
	if n < 1000 then return tostring(n) end
	local units, i = { "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp" }, 0
	while n >= 1000 and i < #units do n /= 1000; i += 1 end
	return (if n < 100 then tostring(math.floor(n * 10) / 10) else tostring(math.floor(n))) .. units[i]
end

-- cake shapes: how many blocks tall the column at x, z is
local function tall(x: number, z: number, k: number): number
	local a, c = math.abs(x), math.abs(z)
	local m, d = math.max(a, c), math.sqrt(x * x + z * z)
	if k == 1 then return if m < 4 then 9 elseif m < 7 then 6 else 0 end
	if k == 2 then return if d < 3 then 11 elseif d < 5.4 then 8 elseif d < 7.8 then 5 else 0 end
	if k == 3 then return if m < 8 then 11 - m else 0 end
	if k == 4 then
		local u, v = x / 6.4, -z / 6.4 + 0.1
		local q = u * u + v * v - 0.9
		return if q * q * q - u * u * v * v * v < 0 then 8 else 0
	end
	if k == 5 then return if d < 8.4 and d > 3 then (if d > 4.6 and d < 7 then 9 else 6) else 0 end
	return if a > 4.5 and c > 4.5 and m < 8 then 12 elseif m < 6.5 then 7 else 0
end
export type Column = { x: number, z: number, h: number }
Config.CAKES = {} :: { { Column } }
for k = 1, #Config.ZONES do
	local cols = {}
	for x = -8, 8 do for z = -8, 8 do
		local h = tall(x, z, k)
		if h > 0 then table.insert(cols, { x = x * Config.BLOCK, z = z * Config.BLOCK, h = h }) end
	end end
	Config.CAKES[k] = cols
end
return Config
