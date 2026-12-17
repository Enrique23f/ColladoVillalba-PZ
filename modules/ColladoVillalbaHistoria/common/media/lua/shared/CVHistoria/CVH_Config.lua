-- El último tren: shared configuration. Coordinates are world squares of the base map.
CVH = CVH or {}

CVH.VERSION = "0.3.0-dev"

-- Survivor refuge: station building and its outer plaza (inclusive bounds).
CVH.SAFEZONE = { x1 = 212, y1 = 510, x2 = 254, y2 = 544, z = 0 }

-- Controlled accesses: gaps left in the perimeter, guarded by the no-zombie rule.
CVH.GATES = {
    { x = 233, y = 510 }, { x = 234, y = 510 },   -- north, towards the town
    { x = 254, y = 527 }, { x = 254, y = 528 },   -- east, towards Calle Real
}

CVH.SPAWN = { x = 234, y = 532, z = 0 }

-- Vanilla B42 sprites only (no third-party assets).
CVH.SPRITE = {
    barrierNS = "fencing_01_96",
    barrierWE = "fencing_01_97",
    post      = "fencing_01_19",
    sign      = "location_military_generic_01_19",
    tent      = { "camping_01_0", "camping_01_1" },
    crate     = "location_military_generic_01_0",
    radio     = "appliances_radio_01_16",
    aid       = "location_community_medical_01_88",
    bed       = "location_community_medical_01_72",
    lamp      = "carpentry_02_59",
    campfire  = "camping_01_4",
}

function CVH.inSafezone(x, y)
    local s = CVH.SAFEZONE
    return x >= s.x1 and x <= s.x2 and y >= s.y1 and y <= s.y2
end

function CVH.isGate(x, y)
    for _, g in ipairs(CVH.GATES) do
        if g.x == x and g.y == y then return true end
    end
    return false
end
