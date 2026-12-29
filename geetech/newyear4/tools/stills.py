"""Adds the line to still 3 and lays out the storyboard -> newyear4/stills"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
def grade(im):
    """printed reds back to the brand red (the film curve lifts them to coral); cream, gold and charcoal stay"""
    x=np.asarray(im.convert('RGB')).astype(np.float32)/255; r,g,b=x[...,0],x[...,1],x[...,2]; mx=x.max(2); mn=x.min(2); sat=(mx-mn)/np.maximum(mx,1e-3); hue=np.clip(1-np.abs(g-b)/np.maximum(mx-mn,1e-3)/.32,0,1); k=(hue*np.clip((sat-.38)/.22,0,1)*(r>=mx))[...,None]
    y=x.copy(); y[...,1:]=x[...,1:]*(.36+.0*mx[...,None]); y[...,0]=r*.93; bg=np.clip((.30-mn)/.12,0,1)[...,None]; return Image.fromarray(((x*(1-k*(1-bg*.75))+y*k*(1-bg*.75)).clip(0,1)*255+.5).astype(np.uint8))
O='newyear4/stills/'; r=[grade(Image.open(f'.work/ny4/s{k}.png')) for k in(1,2,3,4)]
f=ImageFont.truetype('assets/Montserrat-900.ttf',98); sh=Image.new('L',r[2].size,0); d=ImageDraw.Draw(sh); L=(('A new page',96),('to build on.',206))
for t,y in L: d.text((72,y+6),t,font=f,fill=90)
r[2].paste((60,0,4),(0,0),sh.filter(ImageFilter.GaussianBlur(9))); d=ImageDraw.Draw(r[2]); [d.text((72,y),t,font=f,fill=(252,244,230)) for t,y in L]
for i,n in enumerate(('1_last_page','2_it_turns','3_it_builds','4_the_wish')): r[i].save(O+n+'.jpg',quality=95)
b=Image.new('RGB',(4*1080+3*30,1350),'white'); [b.paste(q,(i*1110,0)) for i,q in enumerate(r)]; b.resize((2205,675),Image.LANCZOS).save(O+'gee_tech_calendar_storyboard.jpg',quality=93)
