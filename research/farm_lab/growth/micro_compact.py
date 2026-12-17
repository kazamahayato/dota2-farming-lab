from pathlib import Path
exec(Path('micro_test.py').read_text(encoding='utf-8-sig').split('LuaRuntime().execute(s)')[0])
s=s[:s.index('local function flushdata()')]+r'''
local function flushdata()
 local by={}
 for _,line in ipairs(logrows) do
  local a={}
  for f in line:gmatch('%S+') do a[#a+1]=f end
  local j=tonumber(a[1])
  local u=by[j] or {hits={},spec={},n=0,delays={},damage={},ids={},last=0,start=tonumber(a[2]),lvl=a[3],bag=a[4],other=0,loss=0}
  by[j]=u
  local name=a[6]:sub(1,3)..a[6]:gsub('^%a+',''):gsub('_(%a)%a+','%1')
  local t=tonumber(a[2])
  if a[7]=='1' then u.spec[#u.spec+1]=name
  else
   if not u.ids[a[5]] and tonumber(a[8])<tonumber(a[15])-5 then u.loss=u.loss+1 end
   u.ids[a[5]]=true
   if t-u.last>.15 then
    if u.n>0 then u.delays[#u.delays+1]=string.format('%02d',math.min(99,math.floor((t-u.last)*100+.5))) end
    u.n=u.n+1 u.last=t u.hits[u.n]=0
   end
   u.hits[u.n]=u.hits[u.n]+1
   if tonumber(a[14])<=0 then u.damage[#u.damage+1]=name end
  end
 end
 for j,u in ipairs(by) do
  local bag=u.bag
  local phase=bag:find('yasha') and 3 or bag:find('blade_of_alacrity') and 2 or bag:find('boots_of_elves') and 1 or 0
  local c=0 for _ in pairs(u.ids) do c=c+1 end
  local first=u.damage[1] or 'na'
  print(string.format('HX %d %d %s %d %d %d %d %s %s %d %s %s',j,u.start,u.lvl,phase,u.loss,c,100*(u.last-u.start)+.5,table.concat(u.spec,','),first,#u.damage,table.concat(u.hits,''),table.concat(u.delays,'')))
 end
end
'''+s[s.index('local function audit(z,u,kill,hit)'):]
s=s.replace("u.last-u.start)+.5","u.last-u.start)+.5")
exec('LuaRuntime().execute(s)'+Path('micro_test.py').read_text(encoding='utf-8-sig').split('LuaRuntime().execute(s)')[1].split('from http.server')[0])

