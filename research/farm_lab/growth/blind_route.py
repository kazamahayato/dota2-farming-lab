from pathlib import Path
import pandas as pd, numpy as np, json,math,re
from free_build import s
from lupa.lua51 import LuaRuntime
root=Path(__file__).resolve().parent
out=root/'oracle'
local=root.parents[1]/'local'
def cut(a,b):
    i=s.index(a)
    return s[i:s.index(b,i)]
lua=(root/'free_test.py').read_text().split("lua.execute('''")[1].split('local all=')[0]
lua+='''
local team={}
local rescue={fail={}}
local function finish() end
local function unit(u)
 return {GetAbsOrigin=function()return Vector(u.x,u.y)end,GetHealth=function()return u.hp end,
 GetTeamNumber=function()return u.team end,GetUnitName=function()return u.name end,
 GetMinimumGoldBounty=function()return u.lo end,GetMaximumGoldBounty=function()return u.hi end,
 GetCreationTime=function()return u.birth end,GetPhysicalArmorValue=function()return u.armor end,
 GetMana=function()return 0 end,GetMaxHealth=function()return u.mx end,
 entindex=function()return u.id end,IsNull=function()return false end,IsAlive=function()return true end}
end
'''
lua+=cut('local function living','local function safe')+cut('local R={gold','local function pay')+cut('local function tag','local dry=')+cut('local function landing','local function scoreTempo')+cut('R.model={PH','local function calibrate')+cut('local function route(','local function reportH')+cut('local function choose(','local function result(')
lua+='''
return function(t,x,y,cd,damage,interval,rows)
 local ab={GetLevel=function()return 4 end,GetCooldown=function()return 6 end,
 IsFullyCastable=function()return cd<=0 end,GetCooldownTimeRemaining=function()return cd end}
 local z={dir=1,bf=true,lh=0,wild=0,h={FindAbilityByName=function()return ab end,
 GetSecondsPerAttack=function()return interval end,GetAverageTrueAttackDamage=function()return damage end}}
 team[3]={t2=unit({x=-128,y=6016})}
 local list={}
 for _,r in ipairs(rows) do
  list[#list+1]=unit(r)
  if r.past then X.life[r.id]={t=t-1.6,hp=r.past,dps=0} end
 end
 sense(t,list) forecast(t,list)
 local a=choose(z,t,list,Vector(x,y))
 if not a then return end
 return a.id,a.p.x,a.p.y,a.useBlink,a.estTime,H.routes[1]
end
'''
vm=LuaRuntime(unpack_returned_tuples=True)
cfg=json.loads((out/'hp.json').read_text())
def site(x,y):
    d,i=min((math.hypot(x-a,y-b),i) for i,(a,b) in enumerate(zip(cfg['X'][:11],cfg['Y'][:11])))
    return chr(65+i) if d<800 else '?'
def plan(m,source=None,starts=None,observed=False):
    base=local/'farm_extract/v2'/str(m)
    if source is not None:base=source
    def load(k):return pd.read_parquet(base/(k+'.parquet')).sort_values(['t','tick'],kind='stable')
    h,p,u,d,inv=map(load,['H','P','U','D','I'])
    if source is not None:
        blink=pd.read_parquet(base/'B.parquet').t.tolist()
    else:
        blink=[float(l.split()[1]) for l in (local/f'benchLegs/{m}.txt').read_text().splitlines() if l.startswith('B ')]
        kills=pd.read_csv(out/'batch_kills.csv')
        starts=[float(kt)+.25 for kt in sorted(kills.loc[(kills.match==m)&(kills.t>=840)&(kills.t<1180),'t'].unique())]
    res=[]
    for t in starts:
        hero=h[h.t<=t].iloc[-1]
        if t-hero.t>.5 or hero.hp<=0 or hero.side!=3:continue
        items=inv[(inv.t<=t)&(inv.container=='H')&(inv.slot<6)].drop_duplicates('slot',keep='last').item.tolist()
        if 'item_bfury' not in items:continue
        x,y=(hero.x-128)*128,(hero.y-128)*128
        if y+.25385*(x+5805)<3946:continue
        meta=u[u.t<=t].copy()
        meta['birth']=meta.groupby('handle').t.transform('min')
        meta=meta.drop_duplicates('handle',keep='last')
        obs=p[p.t<=t].drop_duplicates('handle',keep='last')
        obs=obs[(obs.life==0)&(obs.hp>0)&~obs.handle.isin(d[d.t<=t].handle)]
        obs=obs.merge(meta[['handle','kind','team','name','gold_min','gold_max','birth','armor']],on='handle')
        obs=obs[obs.kind.isin(['L','S','N'])].copy()
        obs.x=(obs.x-128)*128
        obs.y=(obs.y-128)*128
        if source is None and ((obs.kind=='N')&(np.hypot(obs.x-x,obs.y-y)<670)).any():continue
        past=p[p.t<=t-1.6].drop_duplicates('handle',keep='last').set_index('handle').hp
        rows=[dict(x=r.x,y=r.y,id=r.handle,team=r.team,name=r.name,birth=r.birth,hp=r.hp,mx=r.maxhp,
              lo=r.gold_min,hi=r.gold_max,armor=r.armor,past=int(past[r.handle]) if r.handle in past else None) for r in obs.fillna(0).itertuples()]
        cd=max(0,max([b for b in blink if b<=t]+[0])+6-t)
        atk=(hero.dmg_min+hero.dmg_max)/2+np.nan_to_num(hero.bonus)
        interval=hero.bat*100/(100+hero.agi+25*('item_power_treads' in items))
        if observed:
            gaps=h[h.t<=t].last_attack.diff()
            gaps=gaps[(gaps>.35)&(gaps<.8)].tail(6)
            if len(gaps): interval=float(gaps.median())
        ans=vm.execute(lua)(t,x,y,cd,atk,interval,vm.table_from(rows,recursive=True))
        if not ans: continue
        aid,ax,ay,jump,dt,path=ans
        target='L' if aid.startswith('L') else site(ax,ay)
        variants={}
        for name,mp,speed,delay in [('burn',80,1,0),('faster',0,.9,0),('slower',0,1.1,0),('cd7',0,1,1)]:
            alt=lua.replace('GetMana=function()return 0','GetMana=function()return '+str(mp)).replace('GetCooldown=function()return 6','GetCooldown=function()return '+str(6+delay))
            wait=max(0,max([b for b in blink if b<=t]+[0])+6+delay-t)
            test=vm.execute(alt)(t,x,y,wait,atk,interval*speed,vm.table_from(rows,recursive=True))
            variants[name]='L' if test[0].startswith('L') else site(test[1],test[2])
        res.append(dict(**variants,interval=interval,match=m,t=t,x=x,y=y,level=hero.level,mana=hero.mana,cd=cd,ai=target,ax=ax,ay=ay,jump=jump,dt=dt,path=path))
    return pd.DataFrame(res)
def compare(plans):
    ev=pd.read_csv(out/'events.csv')
    result=[]
    for r in plans.to_dict('records'):
        g=ev[(ev.match==r['match'])&(ev.t>r['t'])&(ev.t<=r['t']+60)&(ev.gold>0)].sort_values('t')
        if not len(g):continue
        a=g.iloc[0]
        r.update(player='L' if a.lane else a.site,px=a.x,py=a.y,first=a.t,gold=a.gold,quiet=a.quiet,
          inside=a.y+.25385*(a.x+5805)>=3946,actual=' '.join('L' if b.lane else b.site for b in g.itertuples()))
        result.append(r)
    return pd.DataFrame(result)
if __name__=='__main__':
    plans=plan(9143609974)
    plans.to_csv(out/'blind_plans.csv',index=False)
    r=compare(plans)
    r.to_csv(out/'blind_compare.csv',index=False)
    print(r.round(2).to_string(index=False))

