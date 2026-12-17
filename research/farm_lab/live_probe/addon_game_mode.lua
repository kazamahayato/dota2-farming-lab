-- Local custom-game smoke test. Only one small move; no remote code execution.
local url="http://127.0.0.1:18765/farm/v1"
local n, pending, sent, finished, first = 0, false, false, false, nil
local function report(msg) print("[FARM] "..msg) end
function Precache(ctx) PrecacheUnitByNameSync("npc_dota_hero_antimage",ctx) end
local function tick()
    if finished or n>=60 then return nil end
    if pending then return 0.1 end
    local st=GameRules:State_Get()
    if st>=DOTA_GAMERULES_STATE_POST_GAME then return nil end
    if st<DOTA_GAMERULES_STATE_PRE_GAME or GameRules:IsGamePaused() then return 0.25 end
    local hero=PlayerResource:GetSelectedHeroEntity(0)
    if not hero or hero:IsNull() or not hero:IsAlive() then return 0.25 end
    if hero:GetUnitName()~="npc_dota_hero_antimage" then report("wrong hero");return nil end
    if PlayerResource:GetPlayerCount()>1 then report("single player only");return nil end
    local p=hero:GetAbsOrigin()
    if first==nil then first=p;report("Anti-Mage ready") end
    n=n+1
    local body=string.format("%d,%.3f,%.2f,%.2f,%d,%d,%d,%d",n,GameRules:GetGameTime(),p.x,p.y,hero:GetHealth(),math.floor(hero:GetMana()),PlayerResource:GetGold(0),sent and 1 or 0)
    if n==1 then report(body) end
    local req=CreateHTTPRequestScriptVM("POST",url)
    req:SetHTTPRequestRawPostBody("text/plain",body)
    req:SetHTTPRequestAbsoluteTimeoutMS(1800)
    pending=true
    req:Send(function(r)
        pending=false
        if r.StatusCode~=200 then
            if n<4 then report("No local response "..tostring(r.StatusCode)) end
            return
        end
        if r.Body=="done" then finished=true;report("PASS - position confirmed");return end
        if sent or not hero:IsAlive() or (hero:GetAbsOrigin()-first):Length2D()>40 then return end
        local dx,dy=string.match(r.Body or "","^move (-?%d+) (-?%d+)$")
        if not dx then return end
        dx,dy=tonumber(dx),tonumber(dy)
        if dx*dx+dy*dy>320*320 then return end
        local dest=GetGroundPosition(p+Vector(dx,dy,0),hero)
        sent=true
        ExecuteOrderFromTable({UnitIndex=hero:entindex(),OrderType=DOTA_UNIT_ORDER_MOVE_TO_POSITION,Position=dest,Queue=false})
        report("Applied "..r.Body)
    end)
    return 0.25
end
function Activate()
    report("Loaded local single-player probe")
    local gm=GameRules:GetGameModeEntity()
    gm:SetCustomGameForceHero("npc_dota_hero_antimage")
    GameRules:SetCustomGameSetupAutoLaunchDelay(1)
    GameRules:SetHeroSelectionTime(2)
    GameRules:SetStrategyTime(0)
    GameRules:SetShowcaseTime(0)
    GameRules:SetPreGameTime(4)
    gm:SetContextThink("FarmProbe",tick,0.5)
end
