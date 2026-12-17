from pathlib import Path
import sys,json
root=Path(__file__).resolve().parent
duo=root.parent/'duo'
p=root.parent/'micro_rl'/'build.py'
exec((duo/'build.py').read_text(encoding='utf-8-sig').split('\nsrc=')[0].split("p=root.parent/'micro_rl'/'build.py'\n")[1])
def read(x):return x.read_text(encoding='utf-8-sig')
setup=setup.replace('return not initializing','return started or not initializing')
common=read(duo/'common.lua').replace('local function hook(gm)',read(root/'economy.lua')+'\nlocal function hook(gm)')
common=common.replace('z.prev=PlayerResource:GetGold(z.pid) z.start=z.prev','beginGrowth(z)')
common=common.replace('   if now()-(z.lastDmg', '''   if z.bf and a.entindex_inflictor_const and a.entindex_inflictor_const>0 then
    local item=EntIndexToHScript(a.entindex_inflictor_const)
    local victim=EntIndexToHScript(a.entindex_victim_const)
    if item and not item:IsNull() and item:GetAbilityName()=="item_bfury" and living(victim) and lane(victim) then
     z.splash=z.splash+1
     if victim:GetHealth()<=a.damage then z.sidekills=z.sidekills+1 end
    end
   end
   if now()-(z.lastDmg''').replace('if z==r then r.lh=r.lh+1','''if z==r then
     if now()-(r.lastKill or 0)<.06 then r.multi=r.multi+1 end
     r.lastKill=now() r.lh=r.lh+1''')
act=read(root/'cleave.lua')+'\n'+act.replace('local cap=ranged and a[2] or a[1]','local cap=lethal(h,u)\n   local extra,kills=cone(z,u,p,units,focus)').replace('local utility=hp+', 'local utility=hp+extra+').replace('if hp>cap+a[5]+12*f and utility>benefit','if (hp>cap+a[5]+12*f or kills>0) and utility>benefit').replace('if r<rank then','if hp<=cap then r=r-.7*extra end\n   if r<rank then').replace('z.id=id z.issued=t','if z.bf and cone(z,target,p,units,focus)>0 then z.choices=z.choices+1 end\n  z.id=id z.issued=t')
play=read(duo/'play.lua').replace('local gold=PlayerResource:GetGold(z.pid)','local gold=funds(z)').replace('if round==10','if round==20').replace(' if t>=600+round*30 then',' for i=2,3 do progress(team[i],t) end\n if t>=600+round*30 then').replace('for _,l in ipairs(logs) do print("F "..l) end','for _,l in ipairs(logs) do if not l:match("^%d") then print("F "..l) end end').replace('local z=team[i] z.h:Stop()','local z=team[i] z.h:Stop() finalGrowth(z)').replace('local old=prior','local old=prior')
src='-- Duo growth\nlocal S='+d['lua'](d['data'])+'\n'+shared+common+'\n'+act+play+'\n'+setup
tail=read(duo/'build.py').split('prior={int')[1]
exec(('prior={int'+tail).replace("root/'prior.json'","root/'prior.json'").replace('farm_duo','farm_growth').replace('Duo local','Duo growth'))
(root/'generated.lua').write_text(src,encoding='ascii')



