"""Turns the kundli still and its two clean plates into layers. usage: python3 -I prep_layers.py GENDIR"""
import cv2, numpy as np, sys, json
G=sys.argv[1]; r=lambda n:cv2.resize(cv2.imread(f"{G}/{n}"),(1296,2304),interpolation=cv2.INTER_AREA)
o,n,b=r("6.png"),cv2.imread(f"{G}/nt_a.png"),cv2.imread(f"{G}/bg_a.png")
q=[cv2.IMWRITE_JPEG_QUALITY,95]; cv2.imwrite("assets/k_tied.jpg",o,q); cv2.imwrite("assets/k_paper.jpg",n,q); cv2.imwrite("assets/k_silk.jpg",b,q)
g=n[...,1].astype(np.float32); m=((g>92)&(cv2.absdiff(n,b).max(2)>40)).astype(np.uint8); m[:900]=0; m[1840:]=0
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((71,1),np.uint8)); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cs=sorted(cs,key=cv2.contourArea)[-2:]
box={}
for c in cs:
    a=np.zeros(m.shape,np.uint8); cv2.drawContours(a,[c],-1,255,-1); a=cv2.GaussianBlur(cv2.erode(a,np.ones((3,3),np.uint8)),(0,0),1); x,y,w,h=cv2.boundingRect(c); k="L" if x<500 else "R"; box[k]=[x,y,w,h]
    cv2.imwrite(f"assets/k_{k}.png",np.dstack([n,a])[y:y+h,x:x+w])
print(json.dumps(box))
