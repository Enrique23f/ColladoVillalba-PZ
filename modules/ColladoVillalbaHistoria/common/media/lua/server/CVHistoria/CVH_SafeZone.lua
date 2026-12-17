-- El último tren: no zombie may exist inside the refuge. Runs wherever zombies are
-- simulated (single player, or the server in multiplayer).
require "CVHistoria/CVH_Config"

local function onZombieUpdate(zombie)
    if isClient() then return end
    if zombie:getZ() > 2 then return end
    if CVH.inSafezone(math.floor(zombie:getX()), math.floor(zombie:getY())) then
        print("CVH zombie removed " .. math.floor(zombie:getX()) .. "," .. math.floor(zombie:getY()))
        zombie:removeFromWorld()
        zombie:removeFromSquare()
    end
end
Events.OnZombieUpdate.Add(onZombieUpdate)

-- Multiplayer: the refuge is a non-PvP zone. Safehouse/anti-griefing rules are a later issue.
local function onServerStarted()
    if not isServer() or not NonPvpZone then return end
    local s = CVH.SAFEZONE
    if not NonPvpZone.getNonPvpZone(s.x1 + 1, s.y1 + 1) then
        NonPvpZone.addNonPvpZone("Refugio Estacion Villalba", s.x1, s.y1, s.x2 + 1, s.y2 + 1)
    end
end
Events.OnServerStarted.Add(onServerStarted)
