-- Mutations (ModuleScript, ReplicatedStorage). Sizes, mutations and how to apply them.
-- Upload the PNGs in roblox/textures, then paste each asset id below.
local RigData = require(script.Parent:WaitForChild("RigData"))
local Mutations = {}

Mutations.Sizes = { -- chance %, income multiplier, model scale
	{ name = "Normal", chance = 70, income = 1, scale = 1 },
	{ name = "Big", chance = 20, income = 2, scale = 1.35 },
	{ name = "Huge", chance = 7, income = 5, scale = 1.8 },
	{ name = "Massive", chance = 2.5, income = 15, scale = 2.5 },
	{ name = "Colossal", chance = 0.5, income = 50, scale = 3.6 },
}
Mutations.Mutations = {
	{ name = "None", chance = 85, income = 1 },
	{ name = "Golden", chance = 9, income = 2 },
	{ name = "Neon", chance = 4, income = 4 },
	{ name = "Frozen", chance = 1.5, income = 8 },
	{ name = "Radioactive", chance = 0.45, income = 20 },
	{ name = "Prismatic", chance = 0.05, income = 100 },
}
-- Textures.BuffCrab = { Golden = "rbxassetid://123", ... }
Mutations.Textures = {}

function Mutations.roll(list, rng)
	local r = rng:NextNumber() * 100
	for _, entry in list do
		r = r - entry.chance
		if r < 0 then
			return entry
		end
	end
	return list[1]
end

-- Call on the server before the model is tagged "Creature".
function Mutations.apply(model, creature, size, mutation)
	model:ScaleTo(size.scale)
	local textures = Mutations.Textures[creature]
	local id = textures and textures[mutation.name]
	local glow = RigData[creature].glow
	for _, p in model:GetDescendants() do
		if p:IsA("MeshPart") then
			local hex = string.match(p.Name, "_Glow_(%x%x%x%x%x%x)")
			if hex and glow[hex] and glow[hex][mutation.name] then
				p.Color = Color3.fromHex(glow[hex][mutation.name])
			elseif not hex and id then
				p.TextureID = id
			end
		end
	end
end

return Mutations
