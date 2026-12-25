"""Grade a key scene: backdrop glow, bloom, vignette, grain, type. post.py in.png out.png mode [x y] """
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1350
def font(s,w): f=ImageFont.truetype('assets/fonts/Montserrat.ttf',s); f.set_variation_by_axes([w]); return f
def grade(p,gc=(.5,.4),light=False):
    a=np.asarray(Image.open(p).convert('RGBA').resize((W,H),3)).astype(np.float32)/255; y,x=np.mgrid[0:H,0:W].astype(np.float32); x/=W; y/=H
    d=np.hypot((x-gc[0])*W/H,y-gc[1]); g=np.exp(-(d/.36)**2)[...,None]
    bg=(np.array([.985,.98,.975])*(1-.10*d[...,None])) if light else (np.array([.050,.006,.010])+g*np.array([.36,.035,.045]))
    im=a[...,:3]*a[...,3:]+bg*(1-a[...,3:])
    if not light:
        hi=np.clip(im-.62,0,1)*1.5; b=sum(cv2.GaussianBlur(hi,(0,0),q)*k for q,k in((6,.34),(22,.34),(70,.42))); im=1-(1-np.clip(im,0,1))*(1-np.clip(b,0,1))
        im*=1-.42*np.clip(np.hypot((x-.5)*1.15,y-.5)-.32,0,1)[...,None]**1.1*1.6
    im+=np.random.default_rng(1).normal(0,.008,(H,W,1)); return Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8))
def line(d,xy,t,s,w=800,c='white',a='mm'): d.text(xy,t,font=font(s,w),fill=c,anchor=a)
if __name__=='__main__':
    Y=(255,196,60); T={ # scene: glow centre, light?, lines
     'open':((.5,.22),0,[((540,150),'2026',150,900,'white'),((540,262),'A YEAR UNDER CONTROL',50,800,Y)]),
     'products':((.5,.3),0,[((540,1290),'PRODUCTS',74,900,'white')]),
     'units':((.5,.30),0,[((540,215),'UNITS SUPPLIED',74,900,'white')]),
     'world':((.5,.45),0,[((540,1190),'INDIA TO THE WORLD',66,900,'white'),((540,1262),'7 markets, one control',42,600,Y)]),
     'growth':((.5,.55),0,[((540,985),'GROWTH',100,900,'white'),((540,1072),'over 2025',46,600,Y)]),
     'people':((.5,.5),0,[]), 'press':((.4,.4),1,[])}
    k,i,o=sys.argv[1:4]; gc,l,L=T[k]; im=grade(i,gc,bool(l)); d=ImageDraw.Draw(im)
    for q in L: line(d,q[0],q[1],q[2],q[3],q[4],q[5] if len(q)>5 else 'mm')
    im.save(o)
