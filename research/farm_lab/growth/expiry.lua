local X={life={},loss={},n=0,tests=0,err=0,old=0,untilT=0,decisions=0,order=0}
local function sense(t,list)
 if t<X.untilT then return end
 X.untilT=t+.34
 X.allies={}
 for _,u in ipairs(list) do
  if living(u) and lane(u) and top(u:GetAbsOrigin()) then
   if u:GetTeamNumber()==3 then
    X.allies[#X.allies+1]=u:GetAbsOrigin()
   else
    local i=u:entindex()
    local hp=u:GetHealth()
    local r=X.life[i]
    if not r or t-r.t>2 then r={t=t,hp=hp,dps=0} X.life[i]=r end
    local dt=t-r.t
    if dt>.1 then
     local w=math.exp(-dt/1.6)
     r.dps=r.dps*w+(1-w)*math.max(0,r.hp-hp)/dt
     r.hp=hp r.t=t
    end
   end
  end
 end
end
local function deadlines(a,t)
 local line={}
 local pressure=0
 for _,p in ipairs(X.allies or {}) do
  if dist(p,a.group[1]:GetAbsOrigin())<900 then pressure=pressure+1 end
 end
 local sum=0
 for _,u in ipairs(a.group) do
  local r=X.life[u:entindex()] or {}
  local hp=u:GetHealth()
  local dps=r.dps or 0
  local price=44
  if u.GetMinimumGoldBounty and u.GetMaximumGoldBounty then
   local v=(u:GetMinimumGoldBounty()+u:GetMaximumGoldBounty())*.5
   if v>0 then price=v end
  end
  local p=u:GetAbsOrigin()
  local tower=dist(p,team[3].t2:GetAbsOrigin())<800
  line[#line+1]={hp=hp,dps=dps,r=r,v=price,tower=tower}
  sum=sum+dps
 end
 table.sort(line,function(a,b) return a.hp/(12+a.dps)<b.hp/(12+b.dps) end)
 local rate=math.max(35,math.min(235,math.max(pressure,pressure==0 and 4 or 0)*19+.4*sum))
 local elapsed=pressure>0 and 0 or (a.eta or H.eta or 0)
 for _,m in ipairs(line) do
  local d=math.max(rate,m.tower and 185 or 0)
  elapsed=elapsed+m.hp/d
  m.ttl=math.min(elapsed,m.hp/math.max(1,m.dps))
  if not m.r.due and m.ttl<24 then
   m.r.due=t+m.ttl m.r.ref=t+(a.eta or 0)+13.5
  end
 end
 a.dead=line
 a.gain=0
 for _,m in ipairs(line) do a.gain=a.gain+m.v end
 X.n=X.n+1
end
local function remaining(a,arrival)
 local total=0
 for _,m in ipairs(a.dead) do
  local spread=math.min(4,.8+m.ttl*.2)
  total=total+m.v*math.max(0,math.min(1,.5+(m.ttl-arrival-.5)/(2*spread)))
 end
 return total/math.max(1,a.gain)
end
local function calibrate(u,z,t)
 local r=X.life[u:entindex()]
 X.life[u:entindex()]=nil
 if not r or not r.due or z==team[3] or dist(team[3].h:GetAbsOrigin(),u:GetAbsOrigin())<850 then return end
 X.tests=X.tests+1 X.err=X.err+math.abs(t-r.due) X.old=X.old+math.abs(t-r.ref)
end
local function summary()
 local counts={0,0,0,0,0,0,0}
 for _,r in pairs(opp) do for j=1,7 do counts[j]=counts[j]+r[j] end end
 print("COUNT "..table.concat(counts,"  "))
 print(string.format("ETA tests %d err %.1f old %.1f scored %d",X.tests,X.err,X.old,X.n))
 print(string.format("GOLD %d  L %d  N %d BF %.1f  CLIP %d",R.gold,R.why[13] or 0,R.why[14] or 0,team[3].bf or 0,team[3].clip))
end
