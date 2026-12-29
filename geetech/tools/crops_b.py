"""Portrait crops for the new-joiner cards -> .work/tex/j_*.jpg. Reads downloaded photos: run with -I."""
import sys,cv2,numpy as np; sys.path.insert(0,'tools')
from PIL import Image,ImageOps
import photos
D='.work/dl2/z/New Bies/'
# name: file, head centre x, top of head y, chin y (source px), width:height
S={'push':(D+'PUSHPENDRA CHAUDHARY - DEPUTY PROJECT MANAGER.jpeg',487,148,480,1),'abhi':('.work/dl2/abhishek.jpeg',482,402,574,1),'nish':(D+'NISHANT CHAUDHARY - ENGINEER.jpeg',1918,1294,1720,1),'gagan':(D+'GAGAN - ASSITANT, BILLING ENGINEER.jpeg',558,26,422,1),
 'seema':(D+'SEEMA - HR EXECUTIVE.jpeg',564,22,691,2),'harp':(D+'HARPREET KAUR - ASSITANT EXECUTIVE.jpeg',811,82,495,2),'ankush':(D+'ANKUSH DHIMAN - STORE INCHARGE.jpeg',700,459,803,2),'vinod':(D+'VINOD PASWAN - STORE INCHARGE.jpeg',804,0,722,2)}
AS={1:476/322,2:476/372}; HF={1:.66,2:.64}
for n,(f,cx,t,c,b) in S.items():
    a=np.asarray(ImageOps.exif_transpose(Image.open(f)).convert('RGB'))[...,::-1]; H,W=a.shape[:2]; h=(c-t)/HF[b]; w=h*AS[b]; y0=t-h*.11; x0=cx-w/2
    if y0<0 and n!='seema': y0=0
    p=[max(0,int(-y0)),max(0,int(y0+h-H)),max(0,int(-x0)),max(0,int(x0+w-W))]
    if any(p): print(n,'pad',p); a=cv2.copyMakeBorder(a,*p,cv2.BORDER_REPLICATE)
    y0+=p[0]; x0+=p[2]; q=a[int(y0):int(y0+h),int(x0):int(x0+w)]; ow=1000; oh=round(ow/AS[b]); q=cv2.resize(q,(ow,oh),interpolation=cv2.INTER_AREA if q.shape[1]>ow else cv2.INTER_CUBIC); o=q.astype(np.float32)/255; o=o*.6+photos.clean(q)*.4; cv2.imwrite(f'.work/tex/j_{n}.jpg',(np.clip(o,0,1)*255+.5).astype(np.uint8),[1,95]); print(n,int(w),int(h))
r=[cv2.resize(cv2.imread(f'.work/tex/j_{n}.jpg'),(476,372 if S[n][4]==2 else 322)) for n in S]; r=[cv2.copyMakeBorder(q,0,372-q.shape[0],0,6,0) for q in r]; cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[:4]),np.hstack(r[4:])]))
