-- Mutations (ModuleScript, ReplicatedStorage). Recolours a full-size creature. What mutations are worth is in CatchData.
-- Upload the PNGs in roblox/textures, then paste each asset id below.
local RigData = require(script.Parent:WaitForChild("RigData"))
local Mutations = {}

-- Textures.BuffCrab = { Golden = "rbxassetid://123", ... }
Mutations.Textures = {}

-- mutation: "None", "Golden", "Neon", "Frozen", "Radioactive" or "Prismatic"
function Mutations.paint(model, creature, mutation)
	local textures = Mutations.Textures[creature]
	local id = textures and textures[mutation]
	local glow = RigData[creature].glow
	for _, p in model:GetDescendants() do
		if p:IsA("MeshPart") then
			local hex = string.match(p.Name, "_Glow_(%x%x%x%x%x%x)")
			if hex and glow[hex] and glow[hex][mutation] then
				p.Color = Color3.fromHex(glow[hex][mutation])
			elseif not hex and id then
				p.TextureID = id
			end
		end
	end
end

return Mutations
