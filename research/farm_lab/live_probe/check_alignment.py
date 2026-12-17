"""Replay-only movement, attack target and blink audits. Never writes to the live port."""
from policy import *
import pandas as pd, json
def audit():
    base=HERE.parents[1]/'local/farm_extract/v2'
    samples=[];counts=[]
    for path in sorted(base.glob('*/orders_live.parquet')):
        m=int(path.parent.name)
        orders=pd.read_parquet(path).sort_values('tick',kind='stable')
        orders['dt']=orders.t.shift(-1)-orders.t
        h=pd.read_parquet(path.parent/'H.parquet').sort_values('tick').drop_duplicates('tick')
        selected=orders[(orders.t>=0)&(orders.order==1)&(orders.dt>1)&(~orders.queued)&(orders.hp>0)&(orders.controlled==1)]
        for v in selected.itertuples():
            start=np.array([v.grid_x,v.grid_y])*128-16384
            target=np.array([v.x_world,v.y_world])
            duration=min(2.5,v.dt-.04)
            distance=np.linalg.norm(target-start)
            if not 100<distance<200*(duration-.2):continue
            i=np.searchsorted(h.tick.values,v.tick+duration*30,side='right')-1
            if i<0 or h.t.iloc[i]<=v.t:continue
            end=h.iloc[i][['x','y']].values*128-16384
            samples.append(dict(match=m,t=v.t,sec=h.t.iloc[i]-v.t,start_x=start[0],start_y=start[1],target_x=target[0],target_y=target[1],
                                final_x=end[0],final_y=end[1],distance=distance,error=np.linalg.norm(end-target)))
        v=orders[(orders.t>=600)&(orders.t<1200)]
        b=v[(v.order==5)&(v.ability_class=='CDOTA_Ability_AntiMage_Blink')]
        slot=int(pd.read_csv(HERE.parent/'manifest.csv').set_index('match').loc[m].slot)
        events=json.loads((base.parents[1]/'games'/f'{m}.json').read_bytes())['players'][slot]['stats']['abilityCastEvents']
        casts=[e['time'] for e in events if 600<=e['time']<1200 and e['ability']=='antimage_blink']
        a=v[v.order==4]
        counts.append(dict(match=m,moves=int((v.order==1).sum()),attack=len(a),attack_class=a.target_class.notna().sum(),
                           attack_creep=a.target_class.isin(['CDOTA_BaseNPC_Creep_Lane','CDOTA_BaseNPC_Creep_Neutral','CDOTA_BaseNPC_Creep_Siege']).sum(),
                           blink_orders=len(b),blink_casts=len(casts),preceded=sum(((t-b.t).between(0,.7)).any() for t in casts)))
    z=pd.DataFrame(samples);z.to_csv(HERE/'move_endpoints.csv',index=False,float_format='%.4f')
    w=pd.DataFrame(counts);w.to_csv(HERE/'action_audit.csv',index=False)
    print('Short move sample:',len(z),'games',z.match.nunique(),'median error',z.error.median(),'within 50',int((z.error<=50).sum()))
    print(w.drop(columns='match').sum())
def loopback():
    # Exercise the same HTTP handler on a disposable endpoint with held-out recordings.
    import listener,threading,tempfile,urllib.request
    data=pd.read_csv(HERE/'opening_examples.csv')
    policy=Policy()
    with tempfile.TemporaryDirectory() as tmp, listener.HTTPServer(('127.0.0.1',0),listener.Bridge) as http:
        old=listener.LOG
        listener.LOG=Path(tmp)/'replay_test.jsonl'
        http.timeout=3
        try:
            test=data[data.fold==0]
            for row in test.itertuples():
                http.origin=http.goal=None;http.done=False
                msg=f'3,{row.t:.3f},{row.x:.2f},{row.y:.2f},{row.hp},{int(row.mana)},0,0'
                th=threading.Thread(target=http.handle_request,daemon=True);th.start()
                req=urllib.request.Request(f'http://127.0.0.1:{http.server_port}/farm/v1',data=msg.encode())
                with urllib.request.urlopen(req,timeout=3) as r:reply=r.read().decode()
                th.join(3)
                action,_=policy.predict(row.x,row.y,row.hp,row.mana)
                assert reply=='move %d %d'%tuple(action)
            print('Held-out replay to HTTP consistency:',len(test))
        finally:listener.LOG=old
if __name__=='__main__':audit();loopback()
