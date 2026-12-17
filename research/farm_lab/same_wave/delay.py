from pathlib import Path
f=Path('run.lua')
s=f.read_text(encoding='utf-8-sig')
assert 'phase="play"\n act(z,t,h,units)' in s
Path('original.lua').write_text(s)
s=s.replace('phase="play"\n act(z,t,h,units)','phase="play"').replace('else act(z,t,h,units) end','elseif t-z.t>=.10 then act(z,t,h,units) end')
f.write_text(s)

