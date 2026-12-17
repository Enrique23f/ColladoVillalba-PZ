-- El último tren: every new character starts inside Collado Villalba station,
-- whatever spawn point the base map offered. The base map's files stay untouched.
require "CVHistoria/CVH_Config"

local function onNewGame(player, square)
    if not player then return end
    local s = CVH.SPAWN
    player:setX(s.x + 0.5); player:setY(s.y + 0.5); player:setZ(s.z)
    player:setLastX(s.x + 0.5); player:setLastY(s.y + 0.5); player:setLastZ(s.z)
    player:getModData().cvhSpawned = true
end
Events.OnNewGame.Add(onNewGame)
