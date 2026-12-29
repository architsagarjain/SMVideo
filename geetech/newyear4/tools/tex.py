"""Printed calendar pages and the name plate -> .work/ny4/tex"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T='.work/ny4/tex/'; R=np.random.default_rng(5); RED,INK,PAP=(214,28,24),(38,38,44),(250,245,235); F=lambda s,w=900: ImageFont.truetype(f'assets/Montserrat-{w}.ttf',int(s))
def fibre(im,a=3.):
    x=np.asarray(im.convert('RGB')).astype(float); n=R.normal(0,1,x.shape[:2]); n=np.asarray(Image.fromarray((n*40+128).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)-128; return Image.fromarray((x+n[...,None]*a/10).clip(0,255).astype(np.uint8))
def logo(im,w,y,x=None): l=Image.open('assets/gt_logo_wide.png').convert('RGBA'); l=l.resize((int(w),int(w*l.height/l.width)),Image.LANCZOS); im.paste(l,(int((im.width-w)/2 if x is None else x),int(y)),l)
def page(num,mon,day,name,w=2000,h=2200):
    im=Image.new('RGB',(w,h),PAP); d=ImageDraw.Draw(im); logo(im,1040,150); d.rectangle((0,470,w,690),fill=RED); d.text((w/2,580),mon,font=F(138),fill='white',anchor='mm')
    d.text((w/2,1330),num,font=F(1080),fill=RED,anchor='mm'); d.text((w/2,1985),day,font=F(150,700),fill=INK,anchor='mm'); fibre(im).save(T+name)
page('31','DECEMBER 2026','Thursday','p31.png'); page('1','JANUARY 2027','Friday','p1.png')
im=Image.new('RGB',(2000,520),PAP); logo(im,1700,62); fibre(im,2).save(T+'plate.png')
