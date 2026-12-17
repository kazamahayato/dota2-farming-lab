from scan import *
H=[1,145,114]
def lineup():
 for i in range(5,9):
  for k,x in pubs(i).items():
   for h in H:
    if h in x['radiant_team']+x['dire_team']:yield i,h,k
if __name__=='__main__':
 a=list(lineup());b=[]
 for n in range(17):
  for i in range(5,9):
   for h in H:
    ks=[k for r,j,k in a if (r,j)==(i,h)]
    if n<len(ks):b.append(ks[n])
 batch([(k,'matches/'+str(k)) for k in dict.fromkeys(b)])
