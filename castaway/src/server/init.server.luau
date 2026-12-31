--!strict
-- The island lives on the client (editable meshes don't replicate and this is a one-player world).
-- The server only spawns the body and sets up collision groups. Set Max Players to 1 in the place settings.
local PhysicsService = game:GetService("PhysicsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

PhysicsService:RegisterCollisionGroup("Body")
PhysicsService:RegisterCollisionGroup("Held")
PhysicsService:CollisionGroupSetCollidable("Body", "Held", false)

local ready = Instance.new("RemoteEvent")
ready.Name = "CastawayReady"
ready.Parent = ReplicatedStorage

local last: { [Player]: number } = {}
ready.OnServerEvent:Connect(function(player)
	-- also used for respawn; one every few seconds is plenty
	local now = os.clock()
	if now - (last[player] or -10) < 3 then
		return
	end
	last[player] = now
	player:LoadCharacterAsync()
end)
Players.PlayerRemoving:Connect(function(player)
	last[player] = nil
end)
