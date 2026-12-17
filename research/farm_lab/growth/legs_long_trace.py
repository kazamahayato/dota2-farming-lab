import legs_lane as lane
lab=lane.lab
lab.put(' local horizon=math.min(60,1200-t)', ''' H.range=ab:GetLevel()>=4 and 1100 or 960
 local horizon=math.min(60,1200-t)''')
lab.put('d-untilReady*335-1100','d-untilReady*335-H.range-140')
lab.put('math.min(960,dist(p,dest)-140)','math.min(z.dir==1 and H.range or 960,dist(p,dest)-140)')
lab.put('   edge=math.min(edge,side(z,p))','''   if H.prevPos and dist(H.prevPos,p)>1020 and t-H.posT<.4 then
 H.jumps=(H.jumps or 0)+1 H.jumpMax=math.max(H.jumpMax or 0,dist(H.prevPos,p)) end
 H.prevPos=p H.posT=t
   edge=math.min(edge,side(z,p))''')
lab.put('   showlegs()', '''   print("JUMPS "..(H.jumps or 0).." max "..(H.jumpMax or 0))
   showlegs()''')
lab.deploy('farm_long_trace',lab.s)

