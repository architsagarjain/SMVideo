"""Lighter earth in the finished 3D frames without rendering them again. repaint.py lut | FROM PASSDIR OUTDIR a:b:step|a,b
Each frame is taken back to linear light, the earth (alpha of the pass) gets its new colour with the old light on it, and goes through the same film look again."""
import sys,os,numpy as np,cv2
from scipy.ndimage import map_coordinates as mc
L='.work/agx.npz'; G=49; LO,HI=-12.5,5.5; PK=16.; cv2.setNumThreads(1)
if sys.argv[1]=='lut':                                                                    # measure Blender's AgX High Contrast look, and its inverse on a grid of display colours
    import bpy; from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
    s=bpy.context.scene; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'; s.view_settings.exposure=0; ax=np.linspace(LO,HI,G); g=np.stack(np.meshgrid(ax,ax,ax,indexing='ij'),-1).reshape(-1,3); im=bpy.data.images.new('l',G*G,G,alpha=False,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'
    px=np.ones((G**3,4),np.float32); px[:,:3]=2.**g; im.pixels.foreach_set(px.ravel()); im.update(); r=s.render.image_settings; r.file_format='PNG'; r.color_mode='RGB'; r.color_depth='16'; im.save_render(os.path.abspath('.work/lut.png'),scene=s)
    y=cv2.imread('.work/lut.png',-1)[::-1,:,::-1].astype(np.float64).reshape(-1,3)/65535; F=y.reshape(G,G,G,3); q=np.linspace(0,1,33); Q=np.stack(np.meshgrid(q,q,q,indexing='ij'),-1).reshape(-1,3); k=(g.max(1)-g.min(1)<9); a=LinearNDInterpolator(y[k]+np.random.default_rng(1).normal(0,1e-6,(k.sum(),3)),g[k])(Q); b=NearestNDInterpolator(y[k],g[k])(Q); I=np.where(np.isnan(a),b,a).reshape(33,33,33,3); np.savez(L,F=F,I=I); raise SystemExit
D=np.load(L); F,I=D['F'],D['I']
def look(t,c): s=c.shape; c=np.clip(c.reshape(-1,3),0,t.shape[0]-1).T; return np.stack([mc(t[...,k],c,order=1,mode='nearest',prefilter=False) for k in range(3)],-1).reshape(s)
inv=lambda p:2.**look(I,p*32); fwd=lambda x:look(F,(np.log2(np.maximum(x,2.**LO))-LO)/(HI-LO)*(G-1))
LUM=np.float64((.2126,.7152,.0722)); WARM=np.float64((1.08,1.0,.86)); SAT=1.15; GAIN=1.16
def rim(o,p,a):
    """Same for the outline between the earth and everything that is not repainted."""
    E=(a>.99).astype(np.float64); K=(a<.01).astype(np.float64); g=lambda v:cv2.GaussianBlur(v,(0,0),1.1).reshape(v.shape); e,k=g(E),g(K); z=(a>.01)&(a<.99)&(e>.12)&(k>.12); return np.where(z,g(o*E)/np.maximum(e,1e-6)*a+g(p*K)/np.maximum(k,1e-6)*(1-a),o)
def edges(o,rd,C,a):
    """Clean outline of the red numerals: a pixel that is part numeral, part earth is mixed again from its clean neighbours by how much of each it holds."""
    er=lambda m:cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float64)[...,None]; ful=a[...,0]>.99; R=er((rd[...,0]>.95)&ful); E=er((rd[...,0]<.02)&ful); near=lambda v,m:cv2.GaussianBlur(v*m,(0,0),1.6).reshape(v.shape)/np.maximum(cv2.GaussianBlur(m,(0,0),1.6)[...,None],1e-6)
    d=lambda m:cv2.dilate(m,np.ones((5,5),np.uint8))[...,None]>0; z=d(R)&d(E)&(R<.5)&(E<.5)&ful[...,None]; w=np.clip(1-C[...,1:2]/np.maximum(near(C[...,1:2],E),1e-4),0,1); return np.where(z,near(o,R)*w+near(o,E)*(1-w),o)
def paint(fr,ps,gain=1.):
    p=fr[...,::-1].astype(np.float64)/255; h,w=p.shape[:2]; q=ps if ps.shape[:2]==(h,w) else cv2.resize(ps,(w,h),interpolation=cv2.INTER_AREA); a=q[...,3:].astype(np.float64)/65535; C=q[...,2::-1].astype(np.float64)/65535*PK
    g=(C@LUM)[...,None]; rd=np.clip((C[...,:1]-2*C[...,1:2])/(C[...,:1]+1e-6)*1.03,0,1); C0=C; C=C*1.25*rd+np.maximum(g+(C-g)*SAT,0)*WARM*GAIN*gain*(1-rd); x=inv(p); l=(x@LUM)[...,None]; n=l*C; n=n/(1+np.maximum(n.max(-1,keepdims=True)-1.6,0)*.5); y=fwd(n); a=np.clip(a,0,1); o=p*(1-a)+(p+y-fwd(x))*a; o=rim(o,p,a); o=edges(o,rd,C0,a) if rd.max()>.5 else o; return (np.clip(o,0,1)[...,::-1]*255+.5).astype(np.uint8)
if __name__=='__main__':
    A,P,O,q=sys.argv[1:5]; NM=sys.argv[5]+'_' if len(sys.argv)>5 else ''; os.makedirs(O,exist_ok=True)
    for f in (range(*map(int,q.split(':'))) if ':' in q else map(int,q.split(','))):
        t=f'{O}/{NM}{f:0{3 if NM else 4}d}.png'
        if os.path.exists(t) and not os.environ.get('FORCE'): continue
        ps=cv2.imread(f'{P}/'+os.path.basename(t),-1); cv2.imwrite(f'{O}/.t{os.getpid()}.png',paint(cv2.imread(f'{A}/'+os.path.basename(t)),ps,1.45 if not NM and 320<=f<533 else 1.)); os.replace(f'{O}/.t{os.getpid()}.png',t)
