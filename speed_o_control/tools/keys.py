"""Printed faces for the 3D remote -> .work/tex. Every number comes from the client's questionnaire."""
import math
from PIL import Image, ImageDraw, ImageFont
F='assets/fonts/Montserrat.ttf'; MAR=(128,4,12); YEL=(250,186,26); WH=(255,255,255); DK=(94,0,0)
KEYS=[("80","PRODUCTS"),("4","NEW IN 2026"),("25,000+","UNITS SUPPLIED"),("10–20%","GROWTH"),("25+","DEALERS"),("200+","TEAM")]
def font(s,w):
    f=ImageFont.truetype(F,s); f.set_variation_by_axes([w]); return f
def fit(t,w,wd,mx):
    s=mx
    while font(s,w).getlength(t)>wd: s-=2
    return font(s,w)
def key(n,big,small,bg,c1,c2):
    W,H=1130,840; im=Image.new('RGBA',(W*2,H*2)); d=ImageDraw.Draw(im); im=im.resize((W,H),3); d=ImageDraw.Draw(im)
    f=fit(big,900,1010,400); g=fit(small,800,960,136)
    b=f.getbbox(big,anchor='ls'); h=-b[1]; gh=-g.getbbox('H',anchor='ls')[1]; gap=74; y=(H-(h+gap+gh))/2
    d.text((W/2,y+h),big,font=f,fill=c1,anchor='ms'); d.text((W/2,y+h+gap+gh),small,font=g,fill=c2,anchor='ms'); im.save(f'.work/tex/k{n}.png')
for i,(a,b) in enumerate(KEYS): key(i,a,b,*((MAR,WH,(255,214,110)) if i%2==0 else (YEL,DK,DK)))
def cap(n,top,yr):
    im=Image.new('RGBA',(1000,1000)); d=ImageDraw.Draw(im)
    d.text((500,395),top,font=font(118,800),fill=WH,anchor='ms'); d.text((500,640),yr,font=font(262,900),fill=WH,anchor='ms'); im.save(f'.work/tex/{n}.png')
cap('stop','STOP','2026'); cap('start','START','2027')
# top panel: maroon, SOC emblem, four lit LEDs
em=Image.open('assets/logo_rrc.png').convert('RGBA').split()[3].crop((1462,0,1772,356)); em=em.crop(em.getbbox())
p=Image.new('RGBA',(1720*2,300*2)); d=ImageDraw.Draw(p); d.rounded_rectangle((0,0,3439,599),290,fill=MAR); p=p.resize((1720,300),3); d=ImageDraw.Draw(p)
e=em.resize((round(em.width*210/em.height),210),3); p.paste(Image.new('RGBA',e.size,WH+(255,)),(130,45),e)
d.text((390,152),"SINCE 1982",font=font(128,800),fill=(255,214,110),anchor='lm')
for i in range(4): x=1300+i*92; d.ellipse((x-30,120,x+30,180),fill=(90,255,120) if i else (255,214,90))
p.save('.work/tex/panel.png')
