--!strict
-- Test harness: on the first player's character spawn (and every respawn),
-- equips every Accessory currently parented to Workspace. Used to iterate on
-- the UGC accessory pipeline without re-running the Fitting Tool each Play.
--
-- Single-player only: locks onto the first PlayerAdded so Team Test doesn't
-- spam additional clients with equips.

local Players = game:GetService("Players")

local function findWorkspaceAccessories(): { Accessory }
	local list = {}
	for _, child in workspace:GetChildren() do
		if child:IsA("Accessory") then
			table.insert(list, child)
		end
	end
	return list
end

local function equipOnCharacter(character: Model)
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	for _, accessory in findWorkspaceAccessories() do
		humanoid:AddAccessory(accessory:Clone())
	end
end

local firstPlayer: Player? = nil

Players.PlayerAdded:Connect(function(player: Player)
	if firstPlayer then
		return
	end
	firstPlayer = player

	if player.Character then
		equipOnCharacter(player.Character)
	end
	player.CharacterAdded:Connect(equipOnCharacter)
end)
