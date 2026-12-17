from long_compare import *
br.lua=br.lua.replace('1200-t','3000-t')
rows=[];extra=[]
for m,t in cases:
 a=data(m,True)
 q,v,r=process(m,t+24)
 rows.append(r)
 nt=[t,t+60,t+120]
 if t==1621:nt[0]=1623
 z=br.plan(m,cache/(m+'.fulldata'),nt,True)
 print(z[['match','t','ai','path']].to_string(index=False))
 extra.append(z)
pd.concat(rows).to_csv(out/'long_shift.csv',index=False,encoding='utf-8-sig')
pd.concat(extra).to_csv(out/'long_minutes.csv',index=False,encoding='utf-8-sig')
