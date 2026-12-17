import expiry_build as b
lab=b.lab
put=lab.put
put('local X={',lab.read('oracle/expiry_table.lua')+'local X={')
put('local function deadlines(a,t)', '''local function curve(m)
 if m.hp>600 or m.hp>=m.mx then return nil end
 local d=m.dps
 local k=(d<=10 and 1 or d<=25 and 2 or d<=50 and 3 or d<=85 and 4 or 5)
 return survival[5*(math.ceil(m.hp/100)-1)+k]
end
local function deadlines(a,t)''')
put('hp=hp,dps=dps,r=r','hp=hp,mx=u:GetMaxHealth(),dps=dps,r=r')
put('  if not m.r.due', '''  m.curve=curve(m)
  if m.curve then X.order=X.order+1 end
  if not m.r.due''')
put('  total=total+m.v*math.max(0,math.min(1,.5+(m.ttl-arrival-.5)/(2*spread)))','''  local keep=math.max(0,math.min(1,.5+(m.ttl-arrival-.5)/(2*spread)))
  if m.curve then
   local when=math.min(25,arrival+.5)
   local i=math.floor(when)
   local prob=m.curve[i+1]+(when-i)*((m.curve[i+2] or 0)-m.curve[i+1])
   local w=m.tower and .2 or .7
   keep=(1-w)*keep+w*prob*math.max(0,math.min(1,(32-arrival)/7))
  end
  total=total+m.v*keep''')
put('   summary()', '''   summary()
   print("FITTED "..X.order)
   for _,k in ipairs({"PH","PL","PN","BL","BN","BH"}) do
    local m=R.model[k]
    print(string.format("FIT %s   %d    %.2f    %.2f",k,m.n,m.g,m.s))
   end''')
if __name__=='__main__':
 lab.deploy('farm_survive',lab.s)
