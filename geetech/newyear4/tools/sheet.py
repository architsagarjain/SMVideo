import sys,cv2,glob,numpy as np
o,c=sys.argv[1],int(sys.argv[2]); r=[]
for p in sys.argv[3:]: a=cv2.resize(cv2.imread(p)[...,:3],(324,405),interpolation=3); cv2.putText(a,p[-8:-4],(6,20),0,.55,(0,255,255),1); r.append(a)
while len(r)%c: r.append(r[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(r[i:i+c]) for i in range(0,len(r),c)]),[1,88])
