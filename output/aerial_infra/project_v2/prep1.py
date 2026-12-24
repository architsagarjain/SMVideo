import numpy as np, cv2
from PIL import Image
from rembg import remove,new_session
I='/tmp/claude-0/-home-user-SMVideo/6d60a714-ae1f-5c8b-b1f7-8925b43b16b9/images/'
s=new_session('isnet-general-use')
for n,k,y0,y1 in ((14,'night',920,1465),(13,'dawn',860,1400)):
    im=Image.open(I+f'{n}.webp').convert('RGB'); im.resize((1080,1920),Image.LANCZOS).save(k+'.png')
    c=im.crop((130,y0,890,y1)); m=remove(c,session=s,only_mask=True)
    M=Image.new('L',im.size,0); M.paste(m,(130,y0)); M.resize((1080,1920),Image.LANCZOS).save(k+'_lift.png')
a=cv2.imread('night.png'); b=cv2.imread('dawn.png')
ma=cv2.imread('night_lift.png',0); mb=cv2.imread('dawn_lift.png',0)
o=cv2.SIFT_create(6000); ka,da=o.detectAndCompute(a,(ma>128).astype(np.uint8)); kb,db=o.detectAndCompute(b,(mb>128).astype(np.uint8))
g=[p for p,q in cv2.BFMatcher().knnMatch(da,db,k=2) if p.distance<.75*q.distance]
A,inl=cv2.estimateAffinePartial2D(np.float32([ka[p.queryIdx].pt for p in g]),np.float32([kb[p.trainIdx].pt for p in g]),ransacReprojThreshold=3)
print(len(g),inl.sum(),A); np.save('A.npy',A)
w=cv2.warpAffine(a,A,(1080,1920)); 
v=np.hstack([a[1050:1700,200:1000],(w[980:1630,150:950]//2+b[980:1630,150:950]//2)]); cv2.imwrite('v1.png',v)
g1=cv2.merge([ma,ma,ma]); g2=cv2.merge([mb,mb,mb]); cv2.imwrite('v2.png',np.hstack([a[1050:1700,200:1000]*(g1[1050:1700,200:1000]>128),b[980:1630,150:950]*(g2[980:1630,150:950]>128)]))
cv2.imwrite('v3.png',cv2.resize(a[1280:1560,540:860],None,fx=3,fy=3))
