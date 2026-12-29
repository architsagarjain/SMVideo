"""Which film frames show the TEAM key (patch6 has an image for them, or the ending's hero remote) -> 'a-b,a-b' end exclusive"""
import os,sys
SH=[(0,180,'o'),(180,340,''),(340,360,'k0'),(360,510,''),(510,840,''),(840,1180,''),(1180,1200,'k1'),(1200,1300,''),(1300,1320,'k2'),(1320,1500,'p'),(1500,1620,'s'),(1620,1890,'e')]
def on(s,f):
    q=f'.work/patch6/{s}/{f:04d}'
    if os.path.exists(f'.work/fr/{s}/{f:04d}.png'):
        assert os.path.exists(q+'.png') or os.path.exists(q+'.skip'),q; return os.path.exists(q+'.png')
    assert s in('remote','light'),(s,f); return on(s,f-1) or on(s,f+1)
def dep(i,f):
    a,b,k=SH[i]; f=min(max(f,0),b-a-1)
    if k=='o': return on('remote',f)
    if k[:1]=='k': return on('remote',200+20*int(k[1])+f)
    if k=='p': return on('people',f)
    if k=='s': g=300+f; return (g<390 and on('remote',g)) or (g>=372 and on('light',g))
    return k=='e'
r=[]
for F in range(1890):
    i=next(i for i,(a,b,_) in enumerate(SH) if a<=F<b); a=SH[i][0]; d=dep(i,F-a); n=9 if a in(180,360,1200,1320) else 4 if a in(340,1180,1300,510,840,1500) else 6 if a==1620 else 0
    if i and F<a+n: d=d or dep(i-1,9999)
    if d: r.append(F)
R=[]
for F in r:
    if R and F<=R[-1][1]+3: R[-1][1]=F+1
    else: R.append([F,F+1])
print(','.join(f'{a}-{b}' for a,b in R)); print(sum(b-a for a,b in R),'frames of 1890',file=sys.stderr)
