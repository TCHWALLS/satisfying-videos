--!strict
-- The rules of the economy. No Roblox services in here, so it can be tested outside Studio.
local Config = require("./Config")
local Logic = {}

export type Profile = {
	coins: number, bite: number, belly: number, feet: number, open: number, rebirths: number,
	pets: { [string]: number }, full: number, worth: number, eaten: number,
	boostUntil: number, day: number, streak: number, codes: { [string]: boolean }, receipts: { string },
}
export type Passes = { [string]: boolean }

function Logic.fresh(): Profile
	return { coins = 0, bite = 0, belly = 0, feet = 0, open = 1, rebirths = 0, pets = {}, full = 0, worth = 0, eaten = 0, boostUntil = 0, day = 0, streak = 0, codes = {}, receipts = {} }
end
-- fills in fields added by later updates, so old saves keep working
function Logic.repair(saved: any): Profile
	local p: any = Logic.fresh()
	if type(saved) == "table" then for k, v in saved do if p[k] == nil or type(p[k]) == type(v) then p[k] = v end end end
	return p
end
function Logic.team(p: Profile, passes: Passes): { number }
	local list = {}
	for id, n in p.pets do for _ = 1, math.min(n, 5) do table.insert(list, tonumber(id) :: number) end end
	table.sort(list, function(a, b)
		local x, y = Config.PETS[a].bonus, Config.PETS[b].bonus
		return if x == y then a > b else x > y
	end)
	local out = {}
	for i = 1, math.min(#list, if passes.ExtraPets then 5 else 3) do out[i] = list[i] end
	return out
end
function Logic.mult(p: Profile, passes: Passes, now: number, storm: boolean): number
	local m = 1
	for _, id in Logic.team(p, passes) do m += Config.PETS[id].bonus end
	return m * (1 + p.rebirths) * (if passes.DoubleCoins then 2 else 1) * (if p.boostUntil > now then 2 else 1) * (if storm then 2 else 1)
end
function Logic.capacity(p: Profile, passes: Passes): number return (20 + 14 * p.belly) * (if passes.BigBelly then 3 else 1) end
function Logic.power(p: Profile): number return 1.29 ^ p.bite end
function Logic.speed(p: Profile): number return 26 + 2 * p.feet end
function Logic.rebirthCost(p: Profile): number return 25000 * 6 ^ p.rebirths end
function Logic.upgradeCost(p: Profile, i: number): number
	local u = Config.UPGRADES[i]
	return math.floor(u.base * u.growth ^ (p :: any)[u.key])
end
-- how many blocks this bite removes; `carry` is leftover bite strength
function Logic.bite(p: Profile, passes: Passes, zone: number, reachable: number, carry: number): (number, number)
	local acc = carry + Logic.power(p) / Config.ZONES[zone].hp
	local n = math.max(0, math.min(math.floor(acc), reachable, 9, Logic.capacity(p, passes) - p.full))
	p.full += n; p.worth += n * Config.ZONES[zone].value; p.eaten += n
	return n, math.min(acc - n, 1)
end
function Logic.sell(p: Profile, mult: number): number
	local got = math.floor(p.worth * mult)
	p.coins += got; p.full = 0; p.worth = 0
	return got
end
-- a burp victim loses a fifth of an unsold belly; returns what it was worth
function Logic.spill(p: Profile): number
	if p.full <= 0 then return 0 end
	local n = math.ceil(p.full * 0.2)
	local value = p.worth * n / p.full
	p.full -= n; p.worth = if p.full == 0 then 0 else p.worth - value
	return value
end
function Logic.upgrade(p: Profile, i: number): boolean
	local u = Config.UPGRADES[i]
	if not u or (p :: any)[u.key] >= u.max then return false end
	local cost = Logic.upgradeCost(p, i)
	if p.coins < cost then return false end
	p.coins -= cost; (p :: any)[u.key] += 1
	return true
end
function Logic.unlock(p: Profile): boolean
	local z = Config.ZONES[p.open + 1]
	if not z or p.coins < z.cost then return false end
	p.coins -= z.cost; p.open += 1
	return true
end
-- roll is 0 to 100
function Logic.hatch(p: Profile, zone: number, roll: number): number?
	local z = Config.ZONES[zone]
	if not z or zone > p.open or p.coins < z.jar then return nil end
	p.coins -= z.jar
	local k = if roll < Config.ODDS[1] then 1 elseif roll < Config.ODDS[1] + Config.ODDS[2] then 2 else 3
	local id = (zone - 1) * 3 + k
	p.pets[tostring(id)] = (p.pets[tostring(id)] or 0) + 1
	return id
end
function Logic.rebirth(p: Profile): boolean
	if p.coins < Logic.rebirthCost(p) then return false end
	p.coins = 0; p.bite = 0; p.belly = 0; p.feet = 0; p.open = 1; p.full = 0; p.worth = 0; p.rebirths += 1
	return true
end
function Logic.dailyReward(p: Profile, now: number): (number, number)
	local streak = if p.day == now // 86400 - 1 then p.streak % 7 + 1 else 1
	return math.floor(Config.ZONES[p.open].jar * 0.5 * streak * (1 + p.rebirths)), streak
end
function Logic.daily(p: Profile, now: number): number?
	if p.day >= now // 86400 then return nil end
	local coins, streak = Logic.dailyReward(p, now)
	p.coins += coins; p.streak = streak; p.day = now // 86400
	return coins
end
function Logic.boost(p: Profile, now: number, seconds: number) p.boostUntil = math.max(p.boostUntil, now) + seconds end
function Logic.redeem(p: Profile, code: string, now: number): string
	local c = Config.CODES[string.upper(code)]
	if not c then return "That code does not work" end
	if p.codes[string.upper(code)] then return "You already used that code" end
	p.codes[string.upper(code)] = true
	p.coins += c.coins
	if c.boost > 0 then Logic.boost(p, now, c.boost) end
	return "Code accepted"
end
-- true only the first time a purchase is seen, so nobody is ever granted twice
function Logic.receipt(p: Profile, id: string): boolean
	if table.find(p.receipts, id) then return false end
	table.insert(p.receipts, id)
	if #p.receipts > 100 then table.remove(p.receipts, 1) end
	return true
end
return Logic
