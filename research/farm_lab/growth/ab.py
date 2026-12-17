from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent
p=root.parent/'micro_rl'/'build.py'
exec(p.read_text(encoding='utf-8-sig').split("src='-- Single-player")[0],d:={'__file__':str(p)})
s=(p.parent/'stage3b.lua').read_text(encoding='utf-8-sig')
s=s.replace('local trainN,testN=108,72','local trainN,testN=0,72\nwin=2')
g=(root/'generated.lua').read_text()
new=g[g.index('local function lethal'):g.index('local prior=')].replace('local function act','local function upgraded')
old=(p.parent/'stage3b_candidate.lua').read_text().split('return act')[0].replace('local function act','local function original')
s=s[:s.index('local function act(')]+'''
local function living(u) return u and not u:IsNull() and u:IsAlive() end
local function send(z,a) ExecuteOrderFromTable(a) end
'''+old+new+'''
local function act(z,t)
 z.h=h z.bf=true z.choices=z.choices or 0
 if z.j==1 then original(z,t,h,units) else upgraded(z,t,h,units) end
end
'''+s[s.index('local function begin()'):]
s=s.replace('  loadHero()','''  loadHero()
  h:AddItem(assert(CreateItem("item_broadsword",h,h)))
  h:AddItem(assert(CreateItem("item_recipe_bfury",h,h)))''')
s=s.replace('math.abs(h:GetAverageTrueAttackDamage(nil)-98)<=1','h:GetAverageTrueAttackDamage(nil)>123').replace('for i=0,5 do assert(h:GetItemInSlot(i):GetAbilityName()==S.items[i],"inventory") end','assert(h:HasItemInInventory("item_bfury"),"inventory")')
s=s.replace('THREE END','AB END').replace(' for j,a in ipairs(A) do print(string.format("TRAIN',' for j,a in ipairs({}) do print(string.format("TRAIN')
src='-- Growth AB\nlocal S='+d['lua'](d['data'])+'\n'+d['shared']+s+'\n'+d['setup']
d['LuaRuntime']().execute(src)
pack=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons/farm_growth_ab')
dest=pack/'scripts/vscripts/addon_game_mode.lua'
if pack.exists():assert dest.read_bytes().startswith(b'-- Growth AB')
dest.parent.mkdir(exist_ok=True,parents=True)
(pack/'addoninfo.txt').write_bytes((p.parent.parent/'live_probe/addoninfo.txt').read_bytes())
dest.write_bytes(src.encode('ascii'))
print(len(src))

