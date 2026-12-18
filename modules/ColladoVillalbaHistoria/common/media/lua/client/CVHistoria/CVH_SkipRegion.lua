-- El ultimo tren: story mode skips the region screen of a new world.
-- B42 always shows MapSpawnSelect when a world is created (it also holds the world name and
-- seed), and lists every region of every active map. With the story module active, the screen
-- selects the Collado Villalba region and moves on by itself, once per new game; Back from the
-- next screen leads to the game mode list, not back here. CVH_Spawn then puts the character on
-- the platform. Without the story module the screen stays vanilla.
require "CVHistoria/CVH_Config"
require "OptionScreens/MapSpawnSelect"
require "OptionScreens/NewGameScreen"
require "OptionScreens/WorldSelect"

if not MapSpawnSelect or not NewGameScreen then return end

local skipped = false
local worldSkipped = false

-- With other maps active B42 first shows the world screen (one entry per map group). Story mode
-- picks the Collado Villalba world the same way, once per new game.
if WorldSelect then
    local vanillaWorldVisible = WorldSelect.setVisible
    function WorldSelect:setVisible(visible, joypadData)
        vanillaWorldVisible(self, visible, joypadData)
        if not visible or worldSkipped or not CVH.SKIP_REGION_SELECT then return end
        if not (MainScreen and MainScreen.instance and MainScreen.instance.createWorld) then return end
        local items = self.listbox and self.listbox.items or {}
        local idx
        for i, it in ipairs(items) do
            if tostring(it.text or (it.item and it.item.name) or ""):find(CVH.REGION_NAME, 1, true) then idx = i break end
        end
        if not idx then print("CVH world skip: world not found, vanilla screen kept") return end
        worldSkipped = true
        self.listbox.selected = idx
        local ok, err = pcall(function() self:onSelectWorld() self:clickNext() end)
        if not ok then
            print("CVH world skip failed, vanilla screen kept: " .. tostring(err))
            vanillaWorldVisible(self, true, joypadData)
        end
    end
end

local function findRegion(items)
    for i, it in ipairs(items or {}) do
        local r = it.item and it.item.region
        if r and r.name and tostring(r.name):find(CVH.REGION_NAME, 1, true) then return i end
    end
end

local vanillaSpawnVisible = MapSpawnSelect.setVisible
function MapSpawnSelect:setVisible(visible, joypadData)
    vanillaSpawnVisible(self, visible, joypadData)
    if not visible or skipped or not CVH.SKIP_REGION_SELECT then return end
    if not (MainScreen and MainScreen.instance and MainScreen.instance.createWorld) then return end
    local i = findRegion(self.listbox and self.listbox.items)
    if not i then print("CVH region skip: region not found, vanilla screen kept") return end
    skipped = true
    self.listbox.selected = i
    self.previousScreen = "NewGameScreen"
    local ok, err = pcall(function() self:clickNext() end)
    if not ok then
        print("CVH region skip failed, vanilla screen kept: " .. tostring(err))
        vanillaSpawnVisible(self, true, joypadData)
    end
end

local vanillaNewGameVisible = NewGameScreen.setVisible
function NewGameScreen:setVisible(visible, joypadData)
    if visible then skipped = false worldSkipped = false end            -- a new game may skip again
    return vanillaNewGameVisible(self, visible, joypadData)
end
