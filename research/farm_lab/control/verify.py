"""Recheck deployment, replay split, Lua parity counts and manual live records."""
import hashlib,json,csv
from pathlib import Path
b=Path(__file__).resolve().parent
bundle='\n'.join((b/n).read_text(encoding='utf-8-sig') for n in ['model.lua','actions.lua','suite.lua']).encode('ascii')
dest=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons/farm_lab_probe/scripts/vscripts/addon_game_mode.lua')
meta=json.loads((b/'metrics.json').read_text())
def verify():
    assert len(set(meta['train']))==11 and len(set(meta['test']))==4
    assert not set(meta['train'])&set(meta['test'])
    assert all(meta[n]['parity']==meta[n]['test']>0 for n in ['rank','commit','orderPolicy'])
    assert hashlib.sha256((b/'model.lua').read_text(encoding='ascii').split('\n',1)[1].encode('ascii')).hexdigest()[:12]==meta['id']
    print('model',meta['id'],'bundle',hashlib.sha256(bundle).hexdigest())
    if dest.exists(): assert bundle==dest.read_bytes()
    if (b/'field.csv').exists():
        for x in csv.DictReader((b/'field.csv').open(encoding='utf-8-sig')):
            assert int(x['aimed'])<=int(x['kills'])<=int(x['last_hits'])
            if x['unassigned'] and x['kill_gold']:
                assert int(x['unassigned'])+int(x['kill_gold'])==int(x['delta'])
            print(x['run'],x['stage'],x['kills'],x['delta'])
if __name__=='__main__':verify()
