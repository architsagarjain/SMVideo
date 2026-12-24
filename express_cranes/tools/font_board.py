"""python3 -I tools/font_board.py FRAMES_DIR OUT.jpg : lays the six typefaces out as one board"""
import sys
from PIL import Image, ImageDraw, ImageFont
D, O = sys.argv[1:]; N = {'A': 'Outfit', 'B': 'Urbanist', 'C': 'Poppins', 'D': 'Saira Condensed', 'E': 'Big Shoulders', 'F': 'Bebas Neue'}; w, h, g = 400, 500, 12; BW = 3 * w + 2 * g
b = Image.new('RGB', (2 * BW + 3 * 60, 3 * (h + 110) + 60), '#fff'); d = ImageDraw.Draw(b); f = ImageFont.truetype('.work/fonts/outfit-800.ttf', 58); f2 = ImageFont.truetype('.work/fonts/outfit-500.ttf', 44)
for i, l in enumerate('ABCDEF'):
    x, y = 60 + (i % 2) * (BW + 60), 40 + (i // 2) * (h + 110); d.text((x, y), l, font=f, fill='#F26522'); d.text((x + 62, y + 12), N[l], font=f2, fill='#2E3192')
    for j, k in enumerate((485, 1130, 1605)): b.paste(Image.open(f'{D}/{l}{k}.png').convert('RGB').resize((w, h), Image.LANCZOS), (x + j * (w + g), y + 84))
b.save(O, quality=93)
