package main

import (
	"encoding/json"
	"fmt"
	"math"
	"os"
)

type Config struct {
	X, Y, G, Pre, Post, Late                             []int
	Phase, Window, CD, Fixed, Speed, Range, Stack, Start int
	Scale                                                float64
	Name                                                 string
}
type Key struct{ M, P, Mask int }
type Pt struct{ T, B, G, F int }
type Node struct {
	Pt
	K                    Key
	Prev                 *Node
	At, Cast, Gain, Mult int
}

var c Config
var lim = 600

func main() {
	f, _ := os.Open(os.Args[1])
	if e := json.NewDecoder(f).Decode(&c); e != nil {
		panic(e)
	}
	fronts := map[Key][]Pt{}
	q := make([][]*Node, lim+1)
	start := &Node{Pt{0, 0, 0, c.Fixed}, Key{0, 13, 0}, nil, 0, -1, 0, 0}
	q[0] = append(q[0], start)
	best := start
	visited := 0
	var distances [14][13]int
	for i := 0; i < 14; i++ {
		for j := 0; j < 13; j++ {
			distances[i][j] = int(math.Round(math.Hypot(float64(c.X[i]-c.X[j]), float64(c.Y[i]-c.Y[j])) * c.Scale))
		}
	}
	for t, bucket := range q {
		if t%60 == 0 && t > 0 {
			for key := range fronts {
				if key.M < t/60 {
					delete(fronts, key)
				}
			}
		}
		for _, a := range bucket {
			k := a.K
			v := fronts[k]
			skip := false
			for _, u := range v {
				if u.G >= a.G && u.B <= a.B && u.F <= a.F {
					skip = true
					break
				}
			}
			if skip {
				continue
			}
			fronts[k] = append(v, a.Pt)
			visited++
			if a.G > best.G {
				best = a
			}
			m := t / 60
			for j := 0; j < 13; j++ {
				if c.G[j] == 0 {
					continue
				}
				bit := 1 << j
				d := distances[k.P][j]
				for mode := 0; mode < 2; mode++ {
					blink := -1
					ready := a.B
					move := int(math.Ceil(float64(max(0, d-140)) / float64(c.Speed)))
					if mode == 1 {
						blink = max(t, ready)
						if c.Range == 0 || d-(blink-t)*c.Speed <= 500 {
							continue
						}
						dur := int(math.Ceil(.35 + float64(max(0, d-(blink-t)*c.Speed-140-c.Range))/float64(c.Speed)))
						if blink-t+dur >= move {
							continue
						}
						move = blink - t + dur
						cd := c.CD
						if blink < 60 {
							cd += 2
						}
						ready = blink + cd
					}
					for epoch := m; epoch <= m+1 && epoch < 10; epoch++ {
						base := 60 * epoch
						if epoch == m && k.Mask&bit != 0 {
							continue
						}
						at := max(t+move, base)
						if j >= 11 {
							open := base + c.Phase + (j-11)*30
							at = max(at, open)
							if at > open+c.Window {
								continue
							}
						} else if epoch > m {
							if k.P == j {
								continue
							}
							at = max(at, base+1)
						}
						if at >= base+60 {
							continue
						}
						for mult := 1; mult <= 2; mult++ {
							s := at
							if mult == 2 {
								if c.Stack == 0 || j >= 11 || epoch == 9 || s > base+54 {
									continue
								}
								s = base + 54
							}
							dur := c.Post[j]
							if s < a.F {
								dur = c.Pre[j]
							} else if s >= 420 {
								dur = c.Late[j]
							}
							if mult == 1 && s < a.F && a.F < base+60 && a.F+c.Post[j] < s+dur && (j < 11 || a.F <= base+c.Phase+(j-11)*30+c.Window) {
								s = a.F
								dur = c.Post[j]
							}
							end := s + dur
							if mult == 2 {
								end = base + 62 + int(math.Ceil(float64(dur)*1.6))
							}
							if end > lim {
								continue
							}
							mask := bit
							if epoch == m {
								mask |= k.Mask
							}
							if end/60 > epoch {
								mask = 0
								if j < 11 {
									mask = bit
								}
							}
							gain := mult * c.G[j]
							gold := a.G + gain
							bf := a.F
							if bf == 999 && 309+gold+end*88/60 >= 1400 {
								bf = end + 21
							}
							nk := Key{end / 60, j, mask}
							nb := max(ready, end)
							dominated := false
							for _, u := range fronts[nk] {
								if u.G >= gold && u.B <= nb && u.F <= bf {
									dominated = true
									break
								}
							}
							if !dominated {
								q[end] = append(q[end], &Node{Pt{end, nb, gold, bf}, nk, a, s, blink, gain, mult})
							}
						}
					}
				}
			}
		}
		q[t] = nil
	}
	fmt.Println("case,score,bf,states,site,start,end,blink,gain,groups")
	for a := best; a.Prev != nil; a = a.Prev {
		fmt.Printf("%s,%d,%d,%d,%c,%d,%d,%d,%d,%d\n", c.Name, best.G, best.F, visited, "ABCDEFGHIJKLL"[a.K.P], 600+a.At, 600+a.T, 600+a.Cast, a.Gain, a.Mult)
	}
}
