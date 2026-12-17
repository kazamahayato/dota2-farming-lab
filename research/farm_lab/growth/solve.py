from pathlib import Path
import pandas as pd,numpy as np,json,subprocess,io
b=Path(__file__).resolve().parent
out=b/'oracle';out.mkdir(exist_ok=True)
s=pd.read_csv(b/'camp_est.csv')
s=s[(s.x+5805)*.25385+s.y>=3946].reset_index(drop=True)
s['site']=list('ABCDEFGHIJK')
s.to_csv(out/'sites.csv',index=False)
def solve(name,phase=0,window=12,lane=171,loc=(-6220,4560),late=1,**kw):
 cfg=dict(X=s.x.tolist()+[loc[0],loc[0],-6220],Y=s.y.tolist()+[loc[1],loc[1],4560],G=s.avg.round().astype(int).tolist()+[lane]*2,Pre=[14,16,11,10,14,19,17,16,14,14,11,12,12],Post=[6,7,5,5,7,8,7,7,6,6,5,8,8],Late=[5,6,4,4,6,7,6,6,5,5,4,7,7],Phase=phase,Window=window,CD=6,Fixed=191,Speed=335,Range=960,Scale=1.10,Stack=1,Name=name)
 cfg.update(kw)
 f=out/(name+'.json');f.write_text(json.dumps(cfg))
 r=pd.read_csv(io.BytesIO(subprocess.check_output([b/'opt.exe',f]))).iloc[::-1].reset_index(drop=True)
 r.loc[r.blink==599,'blink']=np.nan
 r['depart']=r.end.shift(1,fill_value=600)
 r['travel_wait']=r.start-r.depart
 r['elapsed']=r.end-r.depart
 r['x']=r.site.map(dict(zip('ABCDEFGHIJKL',cfg['X'])))
 r['y']=r.site.map(dict(zip('ABCDEFGHIJKL',cfg['Y'])))
 r['cum']=r.gain.cumsum()
 assert r.gain.sum()==r.score[0] and (r.travel_wait>=0).all() and r.end.max()<=1200
 r.to_csv(out/(name+'.csv'),index=False)
 l=r.site=='L'
 rec=dict(case=name,gold=r.gain.sum(),farm=r.gain.sum()/10,lanes=l.sum(),camps=r.loc[~l,'groups'].sum(),stacks=(r.groups==2).sum(),blink=r.blink.count(),bf=r.bf[0]+600,states=r.states[0],lane_gold=r[l].gain.sum(),neutral=r[~l].gain.sum())
 print(rec,flush=True)
 return rec
if __name__=='__main__':
 rows=[solve('base'),solve('dynamic',Fixed=999),solve('no_stack',Stack=0),solve('jungle',lane=0),solve('walk',Range=0),solve('no_growth',Fixed=9999),solve('late',phase=14),solve('short',window=5),solve('far',loc=(-4450,5750)),solve('slow',Scale=1.30,CD=7),solve('low_lane',lane=129),solve('fast',Scale=1,Speed=360,Post=[5,6,4,4,6,7,6,6,5,5,4,6,6],Late=[4,5,4,4,5,6,5,5,5,4,4,6,6])]
 pd.DataFrame(rows).to_csv(out/'sensitivity.csv',index=False)
