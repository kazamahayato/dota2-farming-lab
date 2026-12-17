-- Executes up to four moves in the local single-player test. No network dependency.
local function log(s) print("[FARM2] "..s) end
local function xy(p) return string.format("%.2f %.2f",p.x,p.y) end
function Precache(ctx) PrecacheUnitByNameSync("npc_dota_hero_antimage",ctx) end
local steps=0
local startPos,goal,issuedAt,done=nil,nil,nil,false
local function step()
    if done then return nil end
    local state=GameRules:State_Get()
    if state>=DOTA_GAMERULES_STATE_POST_GAME then return nil end
    if state<DOTA_GAMERULES_STATE_PRE_GAME or GameRules:IsGamePaused() then return 0.25 end
    local h=PlayerResource:GetSelectedHeroEntity(0)
    if not h or h:IsNull() or not h:IsAlive() then return 0.25 end
    if PlayerResource:GetPlayerCount()>1 or h:GetUnitName()~="npc_dota_hero_antimage" then
        log("wrong scene");return nil
    end
    local t=GameRules:GetGameTime()
    local p=h:GetAbsOrigin()
    if not startPos then
        startPos=Vector(p.x,p.y,p.z)
        return 0.4
    end
    if not goal then
        if (p-startPos):Length2D()>20 then log("player already moving - skip");return nil end
        local hp,mp=h:GetHealth(),math.floor(h:GetMana())
        local dx,dy,count=predict(p.x,p.y,hp,mp)
        steps=steps+1
        log("STEP "..steps.." START "..xy(p).." HP "..hp.." MP "..mp)
        if not dx then log("No supported state");return nil end
        goal=GetGroundPosition(p+Vector(dx,dy,0),h)
        if (goal-p):Length2D()>265 then log("Skipped large step");return nil end
        issuedAt=t
        log("PREDICT "..dx.." "..dy.." GAMES "..count.." TARGET "..xy(goal))
        ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=DOTA_UNIT_ORDER_MOVE_TO_POSITION,Position=goal,Queue=0})
        return 0.2
    end
    local dist=(p-goal):Length2D()
    local moved=(p-startPos):Length2D()
    local ok=dist<20 and moved>225 and t-issuedAt>=1.05
    if ok or t-issuedAt>4 then
        log((ok and "PASS " or "MISS ").."END "..xy(p)..string.format(" MOVED %.2f ERROR %.2f DT %.3f",moved,dist,t-issuedAt))
        if ok and steps<4 then
            startPos,goal,issuedAt=nil,nil,nil
            return 0.2
        end
        done=true
        log("STOP "..modelID.." after "..steps.." moves")
        return nil
    end
    return 0.2
end
function Activate()
    log("Loaded "..modelID)
    local gm=GameRules:GetGameModeEntity()
    gm:SetCustomGameForceHero("npc_dota_hero_antimage")
    GameRules:SetCustomGameSetupAutoLaunchDelay(1)
    GameRules:SetHeroSelectionTime(2)
    GameRules:SetStrategyTime(0)
    GameRules:SetShowcaseTime(0)
    GameRules:SetPreGameTime(4)
    gm:SetContextThink("FarmPolicyV2",step,0.5)
end
