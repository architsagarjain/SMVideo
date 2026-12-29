"""Site photos of the closing montage, enhanced from the client's originals -> video/public/w5/m_*.jpg (1620x2025). work5.py i,i"""
import sys,cv2,numpy as np; sys.path.insert(0,'tools'); import sr
L=[('drive_01',.5,1),('900t_12',.30,1.0),('drive_20',.4,1),('900t_06',.62,1.0),('drive_06',.5,1),('drive_18',.4,1),('900t_19',.36,1.12)]
for i in map(int,sys.argv[1].split(',')):
    n,cy,z=L[i]; im=cv2.imread(f'assets/sites/{n}.jpg'); im=im[:1440] if n=='900t_12' else im; h,w=im.shape[:2]; cw=min(w,h*.8)/z; ch=cw*1.25; x=int((w-cw)*(.62 if n=='900t_19' else .5)); y=int((h-ch)*cy); c=im[y:y+int(ch),x:x+int(cw)]
    b=cv2.resize(c,(1620,2025),interpolation=cv2.INTER_AREA if cw>1620 else cv2.INTER_CUBIC).astype(np.float32)
    o=b if cw>2000 else .82*cv2.resize(sr.up(c),(1620,2025),interpolation=cv2.INTER_AREA)+.18*b
    l=o.mean(2); lo,hi=np.percentile(l,(.5,99.5)); o=np.clip((o-lo*.7)/(hi-lo*.7),0,1); q=(o*255).astype(np.uint8); q=cv2.cvtColor(q,cv2.COLOR_BGR2LAB); q[...,0]=cv2.addWeighted(q[...,0],.6,cv2.createCLAHE(1.6,(6,6)).apply(q[...,0]),.4,0); o=cv2.cvtColor(q,cv2.COLOR_LAB2BGR).astype(np.float32)
    g=o.mean(2,keepdims=True); o=g+(o-g)*1.16; o=o+(o-cv2.GaussianBlur(o,(0,0),1.5))*.35; cv2.imwrite(f'video/public/w5/m_{i}.jpg',np.clip(o,0,255),[1,94]); print(n,c.shape,flush=True)
