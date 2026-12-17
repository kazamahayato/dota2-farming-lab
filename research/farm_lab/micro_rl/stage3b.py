from pathlib import Path
import sys,random,json
b=Path(__file__).resolve().parent
exec((b/'build.py').read_text(encoding='utf-8-sig').split("src='-- Single-player")[0])
arms=[[84,99,3,140,70,35,0,0,0,0],[88,101,3,140,70,35,0,100,.12,.22],[88,101,3,140,80,43,0,95,.16,.10],[87,101,3,140,70,35,0,100,.15,.30],[88,101,3,140,85,45,0,100,.12,.20],[88,101,3,140,70,35,0,100,.19,.35]]
waves=[]
for seed in range(54):
 r=random.Random(87000+seed)
 full=seed%3==0
 goal=[[-4800,3904],[-4032,832],[-4032,4672],[-6592,7744]][seed%4]
 waves.append(dict(goal=goal,x=r.choice([-1,1])*r.randint(110,320),y=r.randint(50,270),gap=r.randint(45,95),width=r.randint(68,97),rx=r.randint(-80,80),ry=r.randint(245,310),hp=([562]*3+[312] if full else [r.randint(150,550) for _ in range(3)]+[r.randint(120,312)]),ally=([562]*3+[312] if full else [r.randint(270,562) for _ in range(3)]+[r.randint(170,312)])))
(b/'stage3b_waves.json').write_text(json.dumps(waves,indent=1))
s=(b/'speed.lua').read_text(encoding='utf-8-sig')
s=s[s.index('local speed0'):]
s=s[:s.index('local arms=')]+'local arms='+lua(arms)+'\nlocal waves='+lua(waves)+'\nlocal trainN,testN=108,72\nlocal blocks={}\nlocal initial=19\n'+s[s.index('local A='):]
s=s.replace('ms=0','ms=0,dist=0').replace('if active.dead==4 then','if active.dead==4 then active.dist=math.floor((h:GetAbsOrigin()-active.goal):Length2D()+.5) ')
s=s[:s.index('local function choose()')]+'''local function score(a)
 return (12000*a.lh-a.ms-1000*a.dist/385)/a.n
end
local function choose()
 local best,top=nil,-math.huge
 for j=2,#arms do
  local a=A[j]
  local value=score(a)-(a.lh<.95*4*a.n and 1000000 or 0)
  if value>top then top=value best=j end
 end
 return best
end
'''+s[s.index('local function lane'):]
s=s.replace('local a=arms[z.j]', 'local a=arms[z.j]')
s=s.replace('seed=600+','seed=').replace(' h:Stop() h:SetIdleAcquire',' local w=waves[seed]\n h:Stop() h:SetIdleAcquire').replace('-6300+((seed%2==0) and 145 or -145),3650+seed%3*27','-6300+w.x,3600+w.y').replace('local z={j=j','local z={goal=xy(w.goal),j=j')
s=s[:s.index('  local life=')]+'''  local u=lane(2,false,q*w.width,-w.gap,w.hp[q+2])
  z.ids[u:entindex()]=true
  lane(3,false,q*w.width,w.gap,w.ally[q+2])
 end
 z.ids[lane(2,true,w.rx,-w.ry,w.hp[4]):entindex()]=true
 lane(3,true,-w.rx,w.ry,w.ally[4])
'''+s[s.index(' active=z'):]
s=s.replace('local utility=hp-.18*d','local utility=hp+a[10]*((u:GetAbsOrigin()-z.goal):Length2D()-(p-z.goal):Length2D())-.18*d')
s=s.replace(' if ready then\n  z.id=', ''' if a[8]>0 and (z.dead>=2 or z.j==3 or z.j==6) then
  local v=target:GetAbsOrigin()
  local aim=v+(z.goal-v):Normalized()*a[8]
  local delay=z.lastDmg and t-z.lastDmg<a[9]
  if (not ready or delay) and (p-aim):Length2D()>28 then
   if z.moving~=id or t-z.lastMove>.13 then
    z.moving=id z.lastMove=t z.moves=z.moves+1
    ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=1,Position=aim,Queue=0})
   end
   return
  end
 end
 if ready then
  z.id=''')
s=s.replace('a.ms=a.ms+z.ms','a.ms=a.ms+z.ms a.dist=a.dist+z.dist').replace('(z.seed-initial)/10','(z.seed-initial)/6').replace('r.lh=r.lh+lh','r.dist=r.dist+z.dist r.lh=r.lh+lh').replace('   act(z,t)','   if t-z.t>=.10 then act(z,t) end')
s=s[:s.index('local function finish()')]+'''local function finish()
 for j,a in ipairs(A) do print(string.format("TRAIN %d LH%d MS%d DIST%d G%d",j,a.lh,a.ms,a.dist,a.g)) end
 for i,r in ipairs(blocks) do print(string.format("PAIR %02d %s MS%d DIST%d G%d",i,r.line,r.ms,r.dist,r.g)) end
 print("THREE END win "..win.." HUD "..h:GetLastHits().." speed "..Convars:GetFloat("host_timescale"))
end
'''+s[s.index('local function run()'):]
(b/'stage3b.lua').write_text(s,encoding='ascii')
src='-- Single-player farm stage3b\nlocal S='+lua(data)+'\n'+shared+s+'\n'+setup
LuaRuntime().execute(src)
pack=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons/farm_exit_b')
dest=pack/'scripts/vscripts/addon_game_mode.lua'
if pack.exists():assert dest.read_bytes().startswith(b'-- Single-player farm stage3b')
dest.parent.mkdir(exist_ok=True,parents=True)
(pack/'addoninfo.txt').write_bytes((b.parent/'live_probe/addoninfo.txt').read_bytes())
dest.write_bytes(src.encode('ascii'))
print(len(src),data['items'])

