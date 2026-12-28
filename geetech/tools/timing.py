"""Film clock (30 fps, cut to the music). Shared by the 3D scenes, the assembly and the score."""
N=2120
SC=[('open',0,160),('bore',160,320),('piles',320,533),('proj',533,853),('wall',853,1334),('road',1334,1494),('core',1494,1707),('end',1707,2120)]   # cuts sit on the bars of the music (134.95 bpm, 53.35 frames a bar)
START={n:a for n,a,b in SC}
def sm(x,a,b): t=min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
def eo(x,a,b): t=min(max((x-a)/(b-a),0),1); return 1-(1-t)**3
def back(x,a,b,k=1.2): t=min(max((x-a)/(b-a),0),1)-1; return t*t*((k+1)*t+k)+1
def key(x,K):
    """Smooth path through (frame, tuple) keys (Catmull-Rom)."""
    if x<=K[0][0]: return K[0][1]
    for i in range(len(K)-1):
        a,p=K[i]; b,q=K[i+1]
        if x<=b:
            t=(x-a)/(b-a); o=K[i-1] if i else None; e=K[i+2] if i+2<len(K) else None; r=[]
            for k in range(len(p)): m0=(q[k]-o[1][k])/(b-o[0])*(b-a) if o else 0; m1=(e[1][k]-p[k])/(e[0]-a)*(b-a) if e else 0; r.append((2*t**3-3*t*t+1)*p[k]+(t**3-2*t*t+t)*m0+(3*t*t-2*t**3)*q[k]+(t**3-t*t)*m1)
            return tuple(r)
    return K[-1][1]
PG=[((i-19.5)*3.3,j*3.3) for i in range(40) for j in range(50)]                         # exactly 2,000 piles
import math
PT=[16+min(math.hypot(x*.9,y+4)*.62,104)+((i*37)%11)*.4 for i,(x,y) in enumerate(PG)]                # frame each pile breaks the surface
def pile_count(t): return sum(1 for q in PT if t>=q+3)
PROJ=[('BPTP','SKY NEST'),('AMBIENCE','ISLAND'),('PURI','CONSTRUCTION'),('LARSEN & TOUBRO','SAIL ISP, BURNPUR'),('NHAI','KANDHAL, ODISHA'),('HINDALCO','INDUSTRIES LIMITED')]
PF=[20+45*i for i in range(6)]                                                            # slab i starts to push out
