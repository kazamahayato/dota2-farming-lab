local enableTempo=ENABLE
local T={all={},pre={},post={},full={},miss=0,unhit=0,api=0,arrivals=0,road=0,windup=0,errRoad=0,errWind=0}
local stable,added,short,extraCount,delay,missing,stableErr,stableOld,stableN=0,0,0,0,0,0,0,0,0
local function predictCamp(z,a,interval,raw)
 local maxHits,sum,plain,spread=0,0,0,0
 for _,u in ipairs(a.group) do
  local armor=u:GetPhysicalArmorValue(false)
  local factor=1-.06*armor/(1+.06*math.abs(armor))
  local hp=u:GetHealth()/factor
  local burn=math.min(40,u:GetMana()*.5)
  local hits=math.ceil(hp/(raw+10+burn))
  maxHits=math.max(maxHits,hits)
  sum=sum+hits
  spread=spread+dist(u:GetAbsOrigin(),a.center)
  plain=plain+hp
 end
 local count=a.size
 local overlap=math.max(.15,math.min(.85,.88-spread/count/550))
 local swings=sum
 if z.bf and count>1 then
  local parallel=plain/(raw+10+raw*.48*(count-1)*overlap)
  swings=math.min(sum,math.max(maxHits,parallel+.45))
 end
 local work=math.max(0,swings-1)*interval+.13*(count-1)
 a.work=.8*work+.2*math.max(0,a.sec-.55)
 a.wind=.22+interval*.32
 a.newSec=a.work+a.wind
end
local function scoreTempo(a,z)
 if not a.newSec then return end
 if not a.lastKill then T.miss=T.miss+1 return end
 if not a.hitAt then T.unhit=T.unhit+1 return end
 local elapsed=a.killTime-a.t
 if a.original then
  if a.extra>0 then
   added=added+1 extraCount=extraCount+a.extra
   if a.origTime then delay=delay+a.killTime-a.origTime else missing=missing+1 end
  end
  if a.origKills<a.size then short=short+1
  else
   stableN=stableN+1
   stableErr=stableErr+math.abs(a.origTime-a.t-a.travel-a.newSec)
   stableOld=stableOld+math.abs(a.origTime-a.t-a.travel-a.sec)
   if a.extra==0 then stable=stable+1 end
  end
 end
 local toHit=a.hitAt-a.t
 local work=elapsed-toHit
 local travel=a.travel
 if a.arrived and a.arrived<=a.hitAt then
  T.arrivals=T.arrivals+1
  T.road=T.road+a.arrived-a.t
  T.windup=T.windup+a.hitAt-a.arrived
  T.errRoad=T.errRoad+math.abs(travel-(a.arrived-a.t))
  T.errWind=T.errWind+math.abs(a.wind-(a.hitAt-a.arrived))
 end
 local old=travel+a.sec
 local new=travel+a.newSec
 local function add(r)
  r.n=(r.n or 0)+1
  r.old=(r.old or 0)+math.abs(elapsed-old)
  r.new=(r.new or 0)+math.abs(elapsed-new)
  r.win=(r.win or 0)+(math.abs(elapsed-new)<math.abs(elapsed-old) and 1 or 0)
  r.hit=(r.hit or 0)+math.abs(toHit-travel-a.wind)
  r.work=(r.work or 0)+math.abs(work-a.work)
  r.bias=(r.bias or 0)+new-elapsed
  r.move=(r.move or 0)+toHit
  r.clear=(r.clear or 0)+work
  r.hitBias=(r.hitBias or 0)+travel+a.wind-toHit
  r.splash=(r.splash or 0)+(a.cleave or 0)
 end
 add(T.all) add(a.key:sub(1,1)=="B" and T.post or T.pre)
 if a.matched==a.size then add(T.full) end
end
local function timeReport()
 for _,key in ipairs({"pre","post","full","all"}) do
  local r=T[key]
  if r.n then
   local n=r.n
   print(string.format("ERR %s %d old %.2f new %.2f win %d bias %.2f",key,n,r.old/n,r.new/n,r.win,r.bias/n))
   print(string.format("PART %s hit %.2f work %.2f avg %.2f %.2f bias %.2f splash %d",key,r.hit/n,r.work/n,r.move/n,r.clear/n,r.hitBias/n,r.splash))
  end
 end
 print(string.format("IDS same %d added %d short %d extra %d delay %.1f missing %d",stable,added,short,extraCount,delay,missing))
 print(string.format("ORIG %d old %.2f new %.2f",stableN,stableOld/math.max(1,stableN),stableErr/math.max(1,stableN)))
 local k=math.max(1,T.arrivals)
 print(string.format("NEAR %d road %.2f wind %.2f errors %.2f %.2f",T.arrivals,T.road/k,T.windup/k,T.errRoad/k,T.errWind/k))
 print("LOST "..T.miss.." nohit "..T.unhit.." fallback "..T.api)
end
