-- Mutations (ModuleScript, ReplicatedStorage). Recolours a full-size creature. What mutations are worth is in CatchData.
-- The recoloured textures are listed in TextureIds. Without them only the glowing parts change colour.
local RigData = require(script.Parent:WaitForChild("RigData"))
local Mutations = {}

Mutations.Textures = require(script.Parent:WaitForChild("TextureIds")).big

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
