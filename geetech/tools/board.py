"""Storyboard: titles over the key frames -> board.jpg"""
import sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
INK=(28,26,30); RED=(214,30,26); WH=(255,255,255); F=lambda s,w=900:(lambda f:(f.set_variation_by_axes([w]),f)[1])(ImageFont.truetype('assets/Montserrat.ttf',s))
B=[('open',[('THE YEAR',96,900,INK,150),('BELOW THE SURFACE',72,900,RED,232)]),('bore',[('21 YEARS',170,900,WH,1140),('OF GOING DEEPER, SINCE 2005',54,800,WH,1230)]),('piles',[('2,000 PILES',150,900,INK,210),('NABINAGAR THERMAL POWER PLANT',48,800,RED,280)]),('wall',[('BUILT INTO INDIA',100,900,INK,170),('POWER · METRO · ROADS · TOWERS',50,800,RED,240)]),
   ('road',[('BHUBANESWAR TO PURI',70,900,INK,210),('NHAI HIGHWAY PROJECT, ODISHA',50,800,RED,285)]),('core',[('OUR STRONGEST LAYER',74,900,WH,170),('OUR PEOPLE',66,800,WH,255)]),('end',[('WHAT WE BUILD BELOW',72,900,INK,150),("HOLDS WHAT'S NEXT",72,900,RED,232)])]
def frame(n,L):
    p=f'.work/kf/{n}.png'
    if not os.path.exists(p): return None
    im=Image.open(p).convert('RGB').resize((1080,1350),Image.LANCZOS)
    for t,s,w,c,y in L:
        f=F(s,w); 
        if c==WH: sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).text((540,y+4),t,font=f,fill=190,anchor='ms'); im.paste((20,8,4),(0,0),sh.filter(ImageFilter.GaussianBlur(14)))
        ImageDraw.Draw(im).text((540,y),t,font=f,fill=c,anchor='ms')
    lg=Image.open('assets/gt_mark.png').convert('RGBA'); lg.thumbnail((96,96)); 
    if n=='end':
        d=Image.open('assets/gt_logo_wide.png').convert('RGBA'); print('wide',d.size)
    return im
R=[x for x in(frame(n,L) for n,L in B) if x]; w=int(sys.argv[2]); n=int(sys.argv[3]); h=w*5//4; b=Image.new('RGB',(n*(w+14)+14,-(-len(R)//n)*(h+14)+14),(245,243,240))
for i,x in enumerate(R): b.paste(x.resize((w,h),Image.LANCZOS),(14+i%n*(w+14),14+i//n*(h+14)))
b.save(sys.argv[1],quality=92)
