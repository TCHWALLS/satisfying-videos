--!strict
-- Tiny sound helper. Blank ids in Config.Sounds are silently skipped.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")
local Workspace = game:GetService("Workspace")
local Config = require(ReplicatedStorage:WaitForChild("Castaway").Config)

local Sound = {}
local ids: { [string]: string } = Config.Sounds

function Sound.at(name: string, pos: Vector3, volume: number, pitch: number?)
	local id = ids[name]
	if not id or id == "" or volume < 0.02 then
		return
	end
	local a = Instance.new("Attachment")
	a.Position = pos
	a.Parent = Workspace.Terrain
	local s = Instance.new("Sound")
	s.SoundId = id
	s.Volume = math.min(volume, 2)
	s.PlaybackSpeed = (pitch or 1) * (0.93 + math.random() * 0.14)
	s.RollOffMaxDistance = 220
	s.Parent = a
	s:Play()
	Debris:AddItem(a, 6)
end

function Sound.loop(name: string, parent: Instance?): Sound?
	local id = ids[name]
	if not id or id == "" then
		return nil
	end
	local s = Instance.new("Sound")
	s.SoundId = id
	s.Looped = true
	s.Volume = 0
	s.Parent = parent or SoundService
	s:Play()
	return s
end

return Sound
