-- El ultimo tren: shared configuration. Coordinates are base-map squares measured in the
-- 0.2 map (600 x 600) and shifted by OFFSET to the map in use (Mini Alpha 1: 8700 x 6600).
CVH = CVH or {}

CVH.VERSION = "0.4.1-dev"
CVH.OFFSET = { x = 2700, y = 4200 }          -- set to 0,0 for the 0.2/0.3 600 m map
CVH.MISSIONS_ENABLED = false                 -- Mini Alpha 1: no missions (code kept)
-- Story-mode onboarding: welcome point, one basic kit, world map locked until the welcome talk.
-- Sandbox play = enable only the base map mod (ColladoVillalba), or set this to false.
CVH.ONBOARDING = true
-- Story mode skips the new-world region screen and picks the Collado Villalba region (name and
-- seed keep their defaults). Sandbox play: enable only the base map, which keeps the vanilla screen.
CVH.SKIP_REGION_SELECT = true
CVH.REGION_NAME = "Collado Villalba"

local O = CVH.OFFSET
local function P(x, y) return { x = x + O.x, y = y + O.y } end
CVH.P = P

-- Red outline drawn by the project owner over the station satellite view (closed polygon).
-- The stretch between the Maximino Idigoras block and Julio Gonzalez Valerio is closed by
-- the block itself; the polygon still runs along it so zombies are removed there too.
CVH.PERIMETER = {
    P(144, 436), P(199, 441), P(220, 449), P(216, 469), P(209, 478),
    P(274, 488), P(285, 504), P(278, 542), P(270, 555), P(262, 580),
    P(240, 593), P(224, 598), P(182, 599), P(109, 575), P(113, 566), P(129, 509),
}

-- Controlled accesses (open squares in the fence, each with a guard post).
CVH.GATES = {
    P(171, 439), P(172, 439), P(173, 439),        -- north: Plaza de la Estacion
    P(121, 541), P(121, 542), P(121, 543),        -- west: Calle Antonio Varela
    P(282, 520), P(282, 521), P(282, 522),        -- east: Julio Gonzalez Valerio / Rafael Alberti
}

-- Green points: static guard posts (placeholders until B42 NPCs are viable).
CVH.GUARDS = {
    P(146, 440), P(197, 445), P(208, 452), P(276, 493), P(279, 506),
    P(272, 544), P(120, 560), P(117, 569), P(177, 595),
}

-- Northern edge of the first track (0.2 frame), sampled every 10 squares from the base-map
-- BMP: the main platform runs between the station hall (y <= 545) and this line.
CVH.RAIL_TOP = { [100] = 525, [110] = 525, [120] = 527, [130] = 530, [140] = 533, [150] = 535,
    [160] = 537, [170] = 541, [180] = 541, [190] = 545, [200] = 545, [210] = 549, [220] = 549,
    [230] = 553, [240] = 553, [250] = 557, [260] = 558, [270] = 561, [280] = 562 }
function CVH.railTop(x)                      -- x in the map in use; returns y in the map in use
    local lx = x - O.x
    local a = math.max(100, math.min(270, math.floor(lx / 10) * 10))
    local t = math.max(0, math.min(1, (lx - a) / 10))
    return math.floor(CVH.RAIL_TOP[a] + (CVH.RAIL_TOP[a + 10] - CVH.RAIL_TOP[a]) * t + 0.5) + O.y
end
CVH.PLATFORM_DEPTH = 5                       -- paved platform squares north of the first track

-- Station hall (building 0183 of the 0.2 map, rotated 14 degrees): ground-floor row spans, 0.2
-- frame. The south-west face looks onto the tracks (platform door 226,543, entered from the
-- west); the north-west face onto the plaza (door 231,525).
CVH.STATION_SPANS = { [517] = { 238, 242 }, [518] = { 237, 242 }, [519] = { 236, 243 }, [520] = { 236, 243 },
    [521] = { 235, 243 }, [522] = { 234, 244 }, [523] = { 233, 244 }, [524] = { 232, 244 }, [525] = { 231, 245 },
    [526] = { 230, 245 }, [527] = { 229, 245 }, [528] = { 228, 246 }, [529] = { 228, 246 }, [530] = { 227, 246 },
    [531] = { 226, 247 }, [532] = { 225, 247 }, [533] = { 224, 247 }, [534] = { 223, 248 }, [535] = { 222, 247 },
    [536] = { 221, 246 }, [537] = { 220, 245 }, [538] = { 219, 246 }, [539] = { 219, 247 }, [540] = { 218, 248 },
    [541] = { 217, 249 }, [542] = { 222, 250 }, [543] = { 226, 251 }, [544] = { 231, 251 }, [545] = { 235, 252 },
    [546] = { 245, 252 }, [547] = { 246, 252 }, [548] = { 247, 251 }, [549] = { 249, 250 } }
-- Notch in the south face (outdoor squares inside the spans).
CVH.STATION_HOLES = { [543] = { 241, 241 }, [544] = { 240, 242 }, [545] = { 239, 243 } }
function CVH.inStation(x, y)
    local lx, ly = x - O.x, y - O.y
    local s, h = CVH.STATION_SPANS[ly], CVH.STATION_HOLES[ly]
    if s == nil or lx < s[1] or lx > s[2] then return false end
    return h == nil or lx < h[1] or lx > h[2]
end
CVH.STATION_DOORS = { platform = P(225, 543), plaza = P(230, 525) }   -- outdoor square in front of each door

-- Arrival: on the platform, outdoors, by the tracks and four steps from the platform door.
CVH.SPAWN = { x = 224 + O.x, y = 547 + O.y, z = 0 }
-- Route: platform -> hall -> coordinator -> plaza. Coordinator desk inside the hall (lobby).
CVH.WELCOME = P(231, 537)
CVH.COORDINATOR = P(231, 536)
CVH.KIT = { "Base.Bag_Schoolbag", "Base.WaterBottle", "Base.TinnedBeans", "Base.Crisps",
            "Base.Bandage", "Base.Matches", "Base.HandTorch", "Base.Battery", "Base.Notebook", "Base.Pencil" }

-- Floors (vanilla): plaza cobbles, platform slabs. Only natural (grass) floors are replaced.
CVH.FLOOR = { plaza = "floors_exterior_tilesandstone_01_4", platform = "floors_exterior_tilesandstone_01_0" }

-- Vanilla B42 sprites only.
CVH.SPRITE = {
    barrierNS = "fencing_01_96", barrierWE = "fencing_01_97", post = "fencing_01_19",
    sandbag   = { W = "carpentry_02_12", N = "carpentry_02_13", E = "carpentry_02_14", S = "carpentry_02_15" },
    stake     = "crafted_04_124",
    logfence  = { "crafted_04_115", "crafted_04_116" },
    sign      = "location_military_generic_01_19",
    tent      = { "camping_01_0", "camping_01_1" },
    crate     = "location_military_generic_01_0",
    radio     = "appliances_radio_01_16",
    aid       = "location_community_medical_01_88",
    bed       = "location_community_medical_01_72",
    lamp      = "carpentry_02_59",
    campfire  = "camping_01_4",
    table     = "furniture_tables_low_01_0",
    bench     = "furniture_seating_outdoor_01_0",
    stove     = "appliances_cooking_01_0",
    flood     = "lighting_outdoor_01_48",
    jersey    = "street_decoration_01_28",
    roadblock = "street_decoration_01_56",
    barrel    = "location_military_generic_01_6",
    warning   = "location_military_generic_01_21",
    welcome   = "location_military_generic_01_19",
    canopy    = { "walls_decoration_01_68", "walls_decoration_01_70" },   -- awning on a north wall, facing south
    mannequin = { male = "location_shop_mall_01_68", female = "location_shop_mall_01_65" },
}
-- Mannequins wear real items (the script "outfit" does not dress a placed mannequin in B42.23).
CVH.WARDROBE = {
    CVHGuard = { "Base.Hat_Army", "Base.Jacket_ArmyCamoGreen", "Base.Trousers_CamoGreen", "Base.Vest_BulletArmy",
                 "Base.Shoes_ArmyBoots" },
    CVHCoordinator = { "Base.Hat_Beret", "Base.Tshirt_ArmyGreen", "Base.Trousers_ArmyService", "Base.Shoes_ArmyBoots" },
}

local bx1, by1, bx2, by2 = 1e9, 1e9, -1e9, -1e9
for _, p in ipairs(CVH.PERIMETER) do
    bx1 = math.min(bx1, p.x); by1 = math.min(by1, p.y); bx2 = math.max(bx2, p.x); by2 = math.max(by2, p.y)
end
CVH.BOUNDS = { x1 = bx1, y1 = by1, x2 = bx2, y2 = by2 }
CVH.SAFEZONE = CVH.BOUNDS   -- kept for older callers

-- Even-odd point in polygon, on square centres.
function CVH.inSafezone(x, y)
    local b = CVH.BOUNDS
    if x < b.x1 or x > b.x2 or y < b.y1 or y > b.y2 then return false end
    local px, py, inside, poly = x + 0.5, y + 0.5, false, CVH.PERIMETER
    local j = #poly
    for i = 1, #poly do
        local a, c = poly[i], poly[j]
        if (a.y > py) ~= (c.y > py) and px < (c.x - a.x) * (py - a.y) / (c.y - a.y) + a.x then inside = not inside end
        j = i
    end
    return inside
end

-- A gate opens the outline squares within one square of any listed gate square, so the opening
-- stays contiguous where the outline is diagonal.
function CVH.isGate(x, y)
    for _, g in ipairs(CVH.GATES) do
        if math.abs(g.x - x) <= 1 and math.abs(g.y - y) <= 1 then return true end
    end
    return false
end
