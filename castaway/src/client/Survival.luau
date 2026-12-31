--!strict
-- Thirst, hunger, warmth. No meters: you feel it in your legs, your eyes and your breathing first.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = require(ReplicatedStorage:WaitForChild("Castaway").Config)
local Fire = require(script.Parent.Fire)
local Player = require(script.Parent.Player)

local Survival = { water = 78, food = 82, warmth = 100, day = 1 }

function Survival.reset()
	Survival.water, Survival.food, Survival.warmth = 78, 82, 100
end

function Survival.update(dt: number, daylight: number)
	local effort = 1 + math.min(1.4, Player.velocity.Magnitude * 0.05 + Player.burden * 0.06)
	local heat = 0.7 + 0.6 * daylight
	Survival.water = math.max(0, Survival.water - Config.ThirstRate * effort * heat * dt)
	Survival.food = math.max(0, Survival.food - Config.HungerRate * effort * dt)
	local ambient = 74 + 30 * daylight
	local pos = Player.position()
	if Player.swimming then
		ambient -= 42
	elseif Player.depth > 0.6 then
		ambient -= 15
	end
	ambient += Fire.warmth(pos) * 38
	Survival.warmth += (math.min(100, ambient) - Survival.warmth) * dt * 0.018
	local low = math.min(Survival.water, Survival.food, Survival.warmth)
	Player.strength = math.clamp(0.25 + low / 40, 0.25, 1)
	local h = Player.humanoid()
	if h and h.Health > 0 then
		if low <= 0.5 then
			h:TakeDamage(dt * 1.1)
		elseif low > 30 and h.Health < h.MaxHealth then
			h.Health = math.min(h.MaxHealth, h.Health + dt * 0.8)
		end
	end
end

function Survival.drink(amount: number)
	Survival.water = math.min(100, Survival.water + amount)
end
function Survival.eat(amount: number)
	Survival.food = math.min(100, Survival.food + amount)
end

return Survival
