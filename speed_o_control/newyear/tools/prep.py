"""Hero cut-outs at higher resolution, from the client's own product photos -> .work/ny/p"""
from PIL import Image
L=open('.work/p80/list.txt').read().split('\n')
for i in (57,61,51,28):
    im=Image.open('.work/dl/'+L[i]).convert('RGBA'); a=im.split()[3].point(lambda v:255 if v>20 else 0); im=im.crop(a.getbbox()); k=1100/max(im.size); im=im.resize((round(im.width*k),round(im.height*k)),3); im.save(f'.work/ny/p/{i}.png'); print(i,im.size,im.getpixel((2,2)),im.split()[3].getextrema())
