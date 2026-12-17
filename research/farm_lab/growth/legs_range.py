import legs_build as lab
lab.put(' local horizon=math.min(60,1200-t)', ''' local range=ab:GetSpecialValueFor("blink_range")
 local raw=ab:GetCastRange(p,nil)
 H.raw=raw H.special=range
 H.range=(range>=850 and range<=1400 and range) or (raw>=850 and raw<=1400 and raw) or 960
 local horizon=math.min(60,1200-t)''')
lab.put('d-untilReady*335-1100','d-untilReady*335-H.range-140')
lab.put('math.min(960,dist(p,dest)-140)','math.min(z.dir==1 and H.range or 960,dist(p,dest)-140)')
lab.put('   showlegs()', '''   print("RANGE "..tostring(H.range).." raw "..tostring(H.raw).." special "..tostring(H.special))
   showlegs()''')
lab.deploy('farm_range',lab.s)
