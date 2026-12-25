"""Assemble the 1200x1200 post. compose.py remote.png plate.png out.png"""
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R,P,O=sys.argv[1:4]; N=2; W=1200*N; MAR=(94,0,0); RED=(176,12,20); INK=(28,24,26)
def font(s,w):
    f=ImageFont.truetype('assets/fonts/Montserrat.ttf',round(s*N)); f.set_variation_by_axes([w]); return f
def trim(im,t=24): im=im.convert('RGBA'); return im.crop(im.split()[3].point(lambda v:255*(v>t)).getbbox())
def sized(im,w): w=round(w*N); return im.resize((w,round(im.height*w/im.width)),3)
def shadow(cv,a,off,blur,op,col=(30,16,18)):
    m=Image.new('L',cv.size); m.paste(a,off); m=m.filter(ImageFilter.GaussianBlur(blur*N)).point(lambda v:int(v*op)); cv.paste(Image.new('RGB',cv.size,col),(0,0),m)
cv=Image.open(P).convert('RGB').resize((W,W),3)
v=np.asarray(cv).astype(np.float32); x=np.linspace(0,1,W)[None,:]; y=np.linspace(0,1,W)[:,None]      # soften behind the headline
k=(np.clip(1-(x/.50),0,1)**.6*np.clip((.66-y)/.16,0,1)*.80)[...,None]; cv=Image.fromarray((v*(1-k)+np.array([250,250,252])*k).astype(np.uint8))
# house corner accent
d=ImageDraw.Draw(cv); q=lambda *p:[(a*N,b*N) for a,b in p]
# real products on the podium
def put(name,w,cx,by):
    im=Image.open(f'assets/products/{name}.png').convert('RGBA'); A=np.array(im); n,lab,st,_=cv2.connectedComponentsWithStats((A[...,3]>24).astype(np.uint8))
    keep=[i for i in range(1,n) if st[i,4]>.004*st[1:,4].max()]; A[...,3]*=np.isin(lab,keep).astype(np.uint8)          # drop cut-out specks
    im=sized(trim(Image.fromarray(A)),w); X,Y=round(cx*N-im.width/2),round(by*N-im.height); a=np.asarray(im.split()[3])>90
    low=np.where(a.any(0),a.shape[0]-1-a[::-1].argmax(0),-1); near=low>a.shape[0]*.80                                  # contact shadow hugs the underside
    for thick,dy,bl,op in((26,4,12,.55),(10,0,3.5,.75)):
        m=np.zeros((a.shape[0]+80*N,a.shape[1]+120*N),np.uint8)
        for i in np.where(near)[0]: y=low[i]; m[max(0,y-thick*N//2):y+thick*N//2,i+60*N]=255
        shadow(cv,Image.fromarray(m),(X-60*N,Y+dy*N),bl,op)
    cv.paste(im,(X,Y),im)
put('brake',300,196,985); put('joystick',148,408,1000); put('spark',208,272,1052)
# remote
r=trim(Image.open(R)); h=round(1058*N); r=r.resize((round(r.width*h/r.height),h),3); X,Y=W-r.width-round(12*N),round(20*N)
shadow(cv,r.split()[3],(X-round(26*N),Y+round(26*N)),26,.42); cv.paste(r,(X,Y),r)
# logo: the client's own artwork, recoloured from nothing, taken from their post and vector-size file
post=Image.open('assets/ref_post.png').convert('RGB'); lg=post.crop((370,18,830,146)); g=np.asarray(lg.convert('L')).astype(np.float32); a=np.clip((236-g)/(236-52),0,1); L=np.zeros((*g.shape,4),np.uint8); L[...,:3]=(78,14,16); L[...,3]=(a*255)
L=trim(Image.fromarray(L,'RGBA'),60); L=sized(L,424); cv.paste(L,(40*N,38*N),L)
d=ImageDraw.Draw(cv)
# tag
t="2026 IN REVIEW"; f=font(31,800); tw=f.getlength(t)/N; x0,y0,x1,y1=40,214,40+tw+64,268
d.polygon(q((x0+16,y0),(x1,y0),(x1-16,y1),(x0,y1)),fill=(136,8,14)); d.text(((x0+x1)/2*N,(y0+y1)/2*N),t,font=f,fill='white',anchor='mm')
for i in(0,1): a=x1+8+i*15; d.polygon(q((a,y0),(a+8,y0),(a-8,y1),(a-16,y1)),fill=(200,30,34))
yy=364
for t,c,s in(("A YEAR",INK,92),("UNDER",INK,92),("CONTROL.",RED,92)):
    s=min(s,92*452*N/font(92,900).getlength("CONTROL.")); d.text((36*N,yy*N),t,font=font(s,900),fill=c,anchor='ls'); yy+=86
for i,t in enumerate(("From steel plants","to the bullet train.")): d.text((40*N,(594+i*38)*N),t,font=font(31,600),fill=(52,44,46),anchor='ls')
# footer: exact pixels from the client's posts
ft=post.crop((0,1098,1200,1200)).resize((W,102*N),3); cv.paste(ft,(0,1098*N))
im=cv.resize((1200,1200),3); im.save(O); print('ok',O)
