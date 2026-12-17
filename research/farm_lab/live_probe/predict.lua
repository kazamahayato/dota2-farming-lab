local function predict(x,y,hp,mana)
    local best={}
    for _,v in ipairs(examples) do
        local d=math.sqrt((x/512-v[1])^2+(y/512-v[2])^2+(hp/400-v[3])^2+(mana/250-v[4])^2)
        if d<=3 and (not best[v[7]] or d<best[v[7]][1]) then best[v[7]]={d,v} end
    end
    local chosen={}
    for _,r in pairs(best) do table.insert(chosen,r) end
    table.sort(chosen,function(a,b) if a[1]==b[1] then return a[2][7]<b[2][7] end return a[1]<b[1] end)
    local xsum,ysum,wsum=0,0,0
    for i=1,math.min(4,#chosen) do
        local r=chosen[i]
        local w=1/(r[1]+0.45)
        xsum=xsum+w*r[2][5];ysum=ysum+w*r[2][6];wsum=wsum+w
    end
    local norm=math.sqrt(xsum*xsum+ysum*ysum)
    if wsum==0 or norm<0.2*wsum then return nil end
    return math.floor(256*xsum/norm+0.5),math.floor(256*ysum/norm+0.5),math.min(4,#chosen)
end
