import blind_route as br
from paired_plan import *
orig=br.lua
rows=[]
for m,r,t,times in cases:
 for cd in (None,0,1):
  for ms in (335,393):
   br.lua=orig 
   j=br.lua.index('local function route(')
   br.lua=br.lua[:j]+br.lua[j:].replace('/335','/'+str(ms)).replace('*335','*'+str(ms))
   if cd!=None:br.lua=br.lua.replace('local cd=ab:GetCooldownTimeRemaining()','local cd='+str(cd))
   a=plan(m,cache/(m+'-data'),times[:1],True).iloc[0]
   rows.append(dict(rank=r,ms=ms,cd=a.cd if cd==None else cd,mode='original' if cd==None else 'changed',first=a.ai,jump=a.jump,seconds=a['dt'],path=a.path))
z=pd.DataFrame(rows)
z.to_csv(out/'paired_sensitivity.csv',index=False,encoding='utf-8-sig')
print(z[['rank','ms','cd','mode','first','jump','seconds']].round(2))

