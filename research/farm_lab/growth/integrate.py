from pathlib import Path
b=Path(__file__).resolve().parent
f=b/'horizon_build.py'
s=f.read_text(encoding='utf-8-sig')
s=s.replace("exec(base[base.index", """road='local road={'+','.join('{'+l+'}' for l in read('road_top.csv').splitlines())+'}\\\\n'
s=s.replace('local function observe(',road+read('front.lua')+'\\\\nlocal function observe(')
s=s.replace(' local b=z.h:FindAbilityByName',' forecast(t,list)\\\\n local b=z.h:FindAbilityByName')
s=s.replace('  elseif a.kind=="L" and top(a.p) then laneSeen=true end','''  elseif a.kind=="L" and top(a.p) then
   laneSeen=true
   if H.front and a.units[H.front] and side(z,H.meet)>0 then
    a.p=H.meet a.eta=H.eta H.used=(H.used or 0)+1
   end
  end''')
s=s.replace('local eta=30-t%30','local eta=H.eta').replace('if laneSeen then eta=math.max(eta,19) end','if laneSeen or H.front then eta=eta+30 end')
s=s.replace('if eta<horizon then opts[#opts+1]={p=xy(z.home)','if eta<horizon and side(z,H.meet)>0 then opts[#opts+1]={p=H.meet')
s=s.replace('start-(a.after or 0)-5','start-(a.after or a.eta or 0)-5')
s=s.replace('  if creep and best<=near then','''  if creep and best<=near and n==0 and selected and H.front and selected.units[H.front] and H.eta>0 and side(z,H.meet)>0 and dist(p,H.meet)>650 then
   mode="go" dest=H.meet
  elseif creep and best<=near then''')
s=s.replace(' for i=1,#H.routes do print(H.routes[i]) end',''' for i=1,#H.routes do print(H.routes[i]) end
 print("FORECAST "..(H.used or 0))
 if AppendToLogFile then
  local ok=pcall(AppendToLogFile,"farm_horizon01.log",table.concat(R.rows,"\\\\\\\\n").."\\\\\\\\n"..table.concat(H.routes,"\\\\\\\\n").."\\\\\\\\n")
  print("LOG "..tostring(ok))
 end''')
exec(base[base.index""")
f.write_text(s,encoding='utf-8')

