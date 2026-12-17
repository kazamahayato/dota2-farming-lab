from paired_data import *
from blind_route import plan,out
cases=[('9146788038','冠绝',1129.0334,[1133.60,1140.90,1148.66]),('9145888364','传奇',1056.70,[1061.27,1069.63,1077.23])]
if __name__=='__main__':
 rows=[]
 for m,r,t,times in cases:
  a=plan(m,cache/(m+'-data'),times,True)
  a['rank']=r
  rows.append(a)
 plans=pd.concat(rows)
 plans.to_csv(out/'paired_ai.csv',index=False)
 print(plans.round(2).to_string(index=False))
