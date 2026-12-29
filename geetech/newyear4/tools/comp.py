"""Grade, headline, grain. comp.py FRAMES still OUT f,f | comp.py FRAMES film OUT.mp4   (run with the bpy python)"""
import sys,subprocess,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1350; ss=lambda x:(lambda q:q*q*(3-2*q))(min(max(x,0),1)); out3=lambda x:1-(1-min(max(x,0),1))**4
def grade(x):                                                                       # RGB 0..1: printed reds back to the brand red, the rest stays
    r,g,b=x[...,0],x[...,1],x[...,2]; mx=x.max(2); mn=x.min(2); sat=(mx-mn)/np.maximum(mx,1e-3); hue=np.clip(1-np.abs(g-b)/np.maximum(mx-mn,1e-3)/.32,0,1); k=hue*np.clip((sat-.38)/.22,0,1)*(r>=mx); bg=np.clip((.30-mn)/.12,0,1); k=(k*(1-bg*.75))[...,None]; y=np.stack([r*.93,g*.36,b*.36],2); return x*(1-k)+y*k
F=ImageFont.truetype('assets/Montserrat-900.ttf',98); LN=[]
for t in('A new page','to build on.'): im=Image.new('L',(960,130),0); ImageDraw.Draw(im).text((4,4),t,font=F,fill=255); LN.append(np.asarray(im).astype(np.float32)/255)
R=np.random.default_rng(8); GR=[cv2.GaussianBlur(R.normal(0,1,(H,W)).astype(np.float32),(0,0),.7)*.011 for _ in range(12)]
def head(x,t):
    A=np.zeros((H,W),np.float32)
    for i,l in enumerate(LN):
        q=out3((t-4.55-.16*i)/.8); o=ss((t-9.0-.07*i)/.42)
        if q<=0 or o>=1: continue
        dy=(1-q)*118-o*o*118; m=cv2.warpAffine(l,np.float32([[1,0,0],[0,1,dy]]),(l.shape[1],l.shape[0]),flags=cv2.INTER_LINEAR); y=92+110*i; h=min(130,H-y); a=A[y:y+h,68:68+960]; np.maximum(a,m[:h],out=a)
    if A.max()>0: s=cv2.GaussianBlur(np.roll(A,6,0),(0,0),9)[...,None]*.38; x=x*(1-s)+np.float32([.23,0,.015])*s; x=x*(1-A[...,None])+np.float32([.988,.957,.90])*A[...,None]
    return x
def frame(d,f):
    a=cv2.imread(f'{d}/{f:04d}.png')[...,2::-1].astype(np.float32)/255; a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4) if a.shape[1]!=W else a; a=a+.45*(a-cv2.GaussianBlur(a,(0,0),1.1)); x=head(grade(a.clip(0,1)),f/30)+GR[f%12][...,None]; return (x.clip(0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    d,m,o=sys.argv[1:4]
    if m=='still': r=[frame(d,int(f)) for f in sys.argv[4].split(',')]; cv2.imwrite(o,np.hstack(r)[...,::-1],[1,93])
    else:
        p=subprocess.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','newyear4/output/music.wav','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','slow','-crf','17','-maxrate','14M','-bufsize','28M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t','15','-movflags','+faststart',o],stdin=subprocess.PIPE)
        for f in range(450): p.stdin.write(frame(d,f).tobytes())
        p.stdin.close(); sys.exit(p.wait())
