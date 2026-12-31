--!strict
-- Every tunable in one place. 1 stud is treated as roughly 0.28 m.
local Config = {
	Seed = 7341,

	-- World -----------------------------------------------------------------
	WorldSize = 640, -- studs covered by the sand heightfield (square, centred on 0,0)
	SandCell = 0.5, -- resolution of diggable sand
	ChunkSize = 32, -- terrain chunk edge; must be a multiple of TileSize
	TileSize = 16, -- studs per repeat of the sand / water textures
	FarCell = 2, -- vertex spacing of distant terrain chunks
	DetailRadius = 1, -- 1 = 3x3 full-detail chunks around the player, 0 = only the one underfoot
	SeaLevel = 0,

	-- Collision: exact triangle ground that follows the player, in two rings ------
	FineCells = 28, -- 1-stud cells around the player
	CoarseCells = 26, -- 4-stud cells further out, so felled trees land on something

	-- Water -------------------------------------------------------------------
	WaterCells = 96, -- shallow-water sim grid (1 stud cells). Keep a multiple of 16. 64 for weak PCs
	WaterGravity = 35, -- real gravity at this scale
	WaterStep = 1 / 60,
	WaterRenderHz = 30,
	OceanRadius = 1000, -- Roblox parts max out at 2048 studs; flat slabs carry the sea on to the horizon
	SwellHeight = 0.75,
	SurfHeight = 0.9,
	SurfPeriod = 6.5,
	RippleFrames = 32,
	RippleSize = 128,

	-- Physics ----------------------------------------------------------------
	Gravity = 50,
	WakeRadius = 44, -- loose objects farther than this are frozen
	OneHandMass = 1.6,
	MaxLiftMass = 11,
	ArmForce = 1500,
	ReachDistance = 7.5,

	-- Look -------------------------------------------------------------------
	TextureSize = 512, -- rocks, bark, leaves
	SandTextureSize = 1024,
	HandVoxel = 0.019, -- smaller = smoother hands, slower loading (0.0145 is the practical floor)
	FlipNormalGreen = false, -- set true if bumps look inverted
	DayLengthMinutes = 24,
	StartHour = 7.4,

	-- Survival (points lost per real second, out of 100) ------------------------
	ThirstRate = 0.11,
	HungerRate = 0.055,

	Counts = { Palms = 62, Bushes = 110, Grass = 420, Rocks = 90, Boulders = 34, Sticks = 46, Pebbles = 160, Fronds = 34 },

	-- Sound asset ids. The rbxasset ones ship with Roblox. Fill the blank ones with
	-- audio you have rights to (blank = silent). Surf loudness is driven by the real sim.
	Sounds = {
		Surf = "",
		Wind = "",
		Fire = "",
		StepSand = "",
		RockHit = "",
		RockBreak = "",
		Chop = "",
		TreeFall = "",
		Dig = "",
		Splash = "rbxasset://sounds/impact_water.mp3",
		Swim = "rbxasset://sounds/action_swim.mp3",
	},
}
return Config
