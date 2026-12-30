-- Casting (ModuleScript, ReplicatedStorage). The maths shared by server and client. Numbers live in CastData.
local CastData = require(script.Parent:WaitForChild("CastData"))
local Casting = {}

-- Power gained per second in the training circle, before tapping.
function Casting.gain(gym, rebirths)
	return CastData.gyms[gym].gain * (1 + rebirths * CastData.rebirth.bonus)
end

function Casting.strength(power, rod)
	return power * CastData.rods[rod].mult
end

-- Studs down the lane. Each zone needs many times more strength than the one before.
function Casting.distance(strength)
	local reach, length = CastData.reach, CastData.length
	if strength <= 1 then
		return CastData.shore
	end
	for zone = 1, #reach - 1 do
		if strength < reach[zone + 1] then
			local part = math.log(strength / reach[zone]) / math.log(reach[zone + 1] / reach[zone])
			local from = zone > 1 and length * (zone - 1) or CastData.shore
			return from + (length * zone - from) * part
		end
	end
	return length * (#reach - 1)
end

function Casting.zoneAt(distance)
	return math.clamp(math.floor(distance / CastData.length) + 1, 1, #CastData.reach - 1)
end

-- offset: how far from the middle the timing bar stopped, 0 (dead centre) to 1 (either end).
function Casting.timing(offset)
	for _, step in CastData.timing do
		if offset <= step.within then
			return step
		end
	end
	return CastData.timing[#CastData.timing]
end

-- A well timed cast can carry past your normal reach.
function Casting.land(power, rod, offset)
	local step = Casting.timing(offset)
	local longest = CastData.length * (#CastData.reach - 1)
	return math.clamp(Casting.distance(Casting.strength(power, rod)) * step.mult, CastData.shore, longest), step
end

-- The zone the next rebirth asks for, or nil when there are none left.
function Casting.rebirthZone(rebirths)
	if rebirths >= CastData.rebirth.max then
		return nil
	end
	return CastData.rebirth.first + rebirths
end

local UNITS = { "", "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc" }
function Casting.short(n)
	local i = 1
	while n >= 999.95 and i < #UNITS do
		n = n / 1000
		i = i + 1
	end
	if n >= 100 or (i == 1 and n >= 10) then
		return string.format("%.0f", math.floor(n + 1e-6)) .. UNITS[i]
	elseif i > 1 then
		return (string.format("%.1f", n):gsub("%.0$", "")) .. UNITS[i]
	end
	return (string.format("%.2f", math.floor(n * 100 + 1e-6) / 100):gsub("%.?0+$", ""))
end

return Casting
