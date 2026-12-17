from pathlib import Path
s=Path(__file__).with_name('audit_extract.py').read_text(encoding='utf-8-sig').replace('benchAudit','benchPrice').replace(" and r['match'] in wanted","").replace('&& strings.HasPrefix(name,"npc_dota_neutral_")','&& (strings.HasPrefix(name,"npc_dota_neutral_") || strings.HasPrefix(name,"npc_dota_creep_") || strings.HasSuffix(name,"_siege"))').replace('%.1f %d\\n",actualTime','%.1f %d %d\\n",actualTime').replace('x,y,m.GetValue())','x,y,m.GetValue(),m.GetHealth())')
exec(s)
