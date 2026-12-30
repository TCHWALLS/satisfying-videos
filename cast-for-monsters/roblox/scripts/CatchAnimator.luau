-- CatchAnimator (ModuleScript, ReplicatedStorage). Client side. Plays a creature's own bite, break-off and reel-in.
-- Same maths as viewer/bite.js. The moves are in CatchMoves; the joints are moved by CreatureAnimator.
--
--   local show = CatchAnimator.start("Megalodon", hook, hand, scale)  -- hook: on the water, hand: ground in front of the player
--   show.play("bite", function() ... end)                             -- "bite", "restless" (loops), "escape" or "land"
--   show.stop()
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local CatchMoves = require(script.Parent:WaitForChild("CatchMoves"))
local RigData = require(script.Parent:WaitForChild("RigData"))
local Animator = require(script.Parent:WaitForChild("CreatureAnimator"))

local CatchAnimator = {}

-- Where a run of beats is at time t. Returns ten values: side, up, away, pitch, yaw, roll, size, gain, jaw, reeled. Then the beat number.
function CatchAnimator.sample(run, t, reel)
	local i = 1
	while i < #run and t >= run[i][2] do
		t = t - run[i][2]
		i = i + 1
	end
	local beat = CatchMoves.beats[run[i][1]]
	local far = run[i][3]
	local keys = beat.keys
	local u = math.min(1, math.max(0, t / run[i][2]))
	local k = 1
	while k < #keys - 1 and u >= keys[k + 1][1] do
		k = k + 1
	end
	local a, b = keys[k], keys[k + 1]
	local before, after = keys[math.max(1, k - 1)], keys[math.min(#keys, k + 2)]
	local step = b[1] - a[1]
	local w = (u - a[1]) / step
	local out = {}
	for c = 2, 11 do
		local v
		if beat.smooth and c < 9 then
			local ma = k > 1 and (b[c] - before[c]) / (b[1] - before[1]) * step or b[c] - a[c]
			local mb = k < #keys - 1 and (after[c] - a[c]) / (after[1] - a[1]) * step or b[c] - a[c]
			local w2 = w * w
			local w3 = w2 * w
			v = (2 * w3 - 3 * w2 + 1) * a[c] + (w3 - 2 * w2 + w) * ma + (3 * w2 - 2 * w3) * b[c] + (w3 - w2) * mb
		else
			v = a[c] + (b[c] - a[c]) * (beat.smooth and w or w * w * (3 - 2 * w))
		end
		out[c - 1] = c < 5 and v * far or v
	end
	if reel and i > 1 then
		out[10] = 1
	end
	return out, i
end

function CatchAnimator.time(run)
	local total = 0
	for _, beat in run do
		total = total + beat[2]
	end
	return total
end

-- The design-origin CFrame of the creature for sample s.
function CatchAnimator.place(box, s, hook, hand, scale)
	local size = Vector3.new(box[4], box[5], box[6]) * scale
	local unit = math.max(size.X, size.Y, size.Z) * 0.8
	local reeled = s[10]
	local base = hook:Lerp(hand, reeled) + Vector3.new(0, size.Y * (0.3 + 0.2 * reeled), 0)
	local flat = Vector3.new(hand.X - hook.X, 0, hand.Z - hook.Z)
	local frame = CFrame.lookAt(base, base + flat)
	return frame
		* CFrame.new(s[1] * unit, s[2] * unit, s[3] * unit + size.Z / 2)
		* CFrame.fromEulerAnglesYXZ(math.rad(s[4]), math.rad(s[5]), math.rad(s[6]))
		* CFrame.new(Vector3.new(box[1], box[2], box[3]) * -scale * math.max(0.01, s[7]))
end

function CatchAnimator.start(creature, hook, hand, scale)
	local data = RigData[creature]
	local moves = CatchMoves.moves[creature]
	local model = ReplicatedStorage:WaitForChild("Creatures"):WaitForChild(creature):Clone()
	local natural = model:GetScale()
	model:ScaleTo(natural * scale)
	model.Parent = workspace
	local rig = Animator.setup(model)
	local action, started, finished = "restless", os.clock(), nil
	local clock, shownSize, connection = 0, 1, nil
	local show = { model = model, sink = 0 } -- sink: 0 at the surface, 1 fully under
	local mouthAt = nil

	local function run()
		if action == "restless" then
			local beat = moves.escape[1]
			return { { beat[1], beat[2] * 1.6, beat[3] * 0.45 } }
		end
		return moves[action]
	end

	connection = RunService.RenderStepped:Connect(function(dt)
		local beats = run()
		local t = os.clock() - started
		local length = CatchAnimator.time(beats)
		if action == "restless" then
			t = t % length
		end
		local s = CatchAnimator.sample(beats, t, action == "land")
		clock = clock + dt * (0.6 + 0.4 * s[8])
		local size = math.max(0.02, s[7])
		if math.abs(size - shownSize) > 0.02 then -- resizing a big model is slow, so skip changes nobody would see
			shownSize = size
			model:ScaleTo(natural * scale * size)
			rig = Animator.setup(model)
		end
		local placed = table.clone(s)
		placed[7] = shownSize
		local box = data.box
		local under = Vector3.new(0, -show.sink * box[5] * scale * 1.1, 0)
		local at = CatchAnimator.place(box, placed, hook + under, hand + under, scale)
		mouthAt = (at * CFrame.new(Vector3.new(box[1], box[2], box[3] - box[6] / 2) * scale * shownSize)).Position
		Animator.place(rig, at, clock, s[8], s[9])
		if finished and t >= length then
			local done = finished
			finished = nil
			done()
		end
	end)

	function show.play(name, done)
		action, started, finished = name, os.clock(), done
		return CatchAnimator.time(run())
	end
	-- where the line meets the fish
	function show.mouth()
		return mouthAt
	end
	-- seconds into the break-off at which the line snaps
	function show.snap()
		local all = moves.escape
		return CatchAnimator.time(all) - all[#all][2]
	end
	function show.stop()
		connection:Disconnect()
		model:Destroy()
	end
	return show
end

return CatchAnimator
