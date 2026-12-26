import sys; sys.argv=['x']; exec(open('tools/keys.py').read().split("for i,(a,b)")[0])
from PIL import Image, ImageDraw
import glob
for n,big,small,c1,c2 in(('k5w','200+','STRONG TEAM',DK,DK),('k4w','25+','DEALERS & DISTRIBUTORS',WH,(255,214,110)),('k6w','30+ YEARS','MOST OF OUR TEAM, WITH US',DK,DK)):
    im=Image.new('RGBA',(2000,800)); d=ImageDraw.Draw(im); d.text((1000,440),big,font=font(430 if len(big)<5 else 300,900),fill=c1,anchor='ms'); d.text((1000,650),small,font=fit(small,800,1560,170),fill=c2,anchor='ms'); im.save(f'.work/tex/{n}.png')
for f in glob.glob('.work/ev/?.png'):
    im=Image.open(f).convert('RGBA'); m=Image.new('L',(1280,1280)); ImageDraw.Draw(m).rounded_rectangle((0,0,1279,1279),240,fill=255); im.putalpha(m.resize(im.size,3)); im.save(f[:-4]+'r.png')
