"""80 different product cut-outs from the client's Drive -> .work/p80/NN.png"""
import re, cv2, numpy as np, collections
L=[l.strip() for f in('cut.txt','cut2.txt') for l in open('.work/dl/'+f)]
bad=re.compile(r'min\.png|HAND|ITOWA|BATTERY|Gemini|SQ01|unnamed|knob|IMG_40|UNIVERSAL_MC_WITHOUT|knob|Winner|IMG_4678_01|SAFEDUCT_7_BAR|BIOMATRIC|_8_STEEL|sanora|COPPER_HEAD',re.I); G=collections.OrderedDict(); seen=[]
for l in L:
    if bad.search(l): continue
    im=cv2.imread('.work/dl/'+l,-1)
    if im is None or im.ndim<3 or im.shape[2]<4: continue
    if im.dtype!=np.uint8: im=(im/256).astype(np.uint8)
    a=im[...,3]; h,w=a.shape
    if (a>30).mean()<.02 or max(a[0,w//2],a[h//2,0],a[h//2,-1],a[2,2],a[-3,-3])>40: continue                       # grey backdrop still attached
    n,lab,st,_=cv2.connectedComponentsWithStats((a>30).astype(np.uint8)); big=st[1:,4].max(); a[~np.isin(lab,[i for i in range(1,n) if st[i,4]>.01*big])]=0
    ys,xs=np.where(a>30); im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=520/max(im.shape[:2]); im=cv2.resize(im,None,fx=k,fy=k,interpolation=3 if k<1 else 2)
    t=cv2.resize(im,(24,24),interpolation=3).astype(float); t[...,:3]*=t[...,3:]/255
    if any(np.abs(t-q).mean()<3.2 for q in seen): continue
    seen.append(t); c=re.split(r'_(?=[A-Z0-9]+_)',l.split('/')[1]); key='_'.join(l.split('/')[1].split('_')[:5]); G.setdefault(key,[]).append((l,im))
print({k:len(v) for k,v in G.items()},sum(map(len,G.values())))
out=[]
while len(out)<80 and any(G.values()):
    for k in list(G):
        if G[k] and len(out)<80: out.append(G[k].pop(0))
rng=np.random.default_rng(5); o=rng.permutation(len(out))
for i,j in enumerate(o): cv2.imwrite(f'.work/p80/{i:02d}.png',out[j][1])
open('.work/p80/list.txt','w').write('\n'.join(out[j][0] for j in o)); print(len(out))
