"""Six type options side by side on real frames. python3 -I tools/font_board.py FRAMES_DIR OUT.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont
D, O = sys.argv[1:]; N = {'A': 'Outfit', 'B': 'Bebas Neue', 'C': 'Saira Extra Condensed', 'D': 'Krona One', 'E': 'Bodoni Moda', 'F': 'Big Shoulders'}
cw, ch, g, h = 640, 800, 40, 110; b = Image.new('RGB', (g * 3 + cw * 4 + 16, g + (ch + h + g) * 3), (16, 17, 24)); d = ImageDraw.Draw(b); f = lambda n, s: ImageFont.truetype(f'.work/fonts/{n}.ttf', s)
for i, k in enumerate(N):
    x, y = g + i % 2 * (cw * 2 + 8 + g), g + i // 2 * (ch + h + g); d.text((x, y + 78), k, font=f('outfit-800', 96), fill=(255, 160, 70), anchor='ls'); d.text((x + 96, y + 76), N[k], font=f('outfit-500', 58), fill='white', anchor='ls')
    for j, n in enumerate(('fleet', 'ring')): b.paste(Image.open(f'{D}/B_{n}_{k}.png').resize((cw, ch), Image.LANCZOS), (x + j * (cw + 8), y + h))
b.save(O, quality=93); print(b.size)
