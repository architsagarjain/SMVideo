"""Option boards (stills): 8 backgrounds behind the static phone, 7 score designs. Usage: python3 look_options.py OUTDIR"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import kundli as K, kundli_looks as L
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
PH_Y, PH_S = 1040, .86
def header(img, light):
    col = (122, 22, 52) if light else (255, 222, 150)
    g = ((150, 40, 70), (110, 16, 46)) if light else ((255, 240, 205), (232, 172, 84))
    K.paste(img, K.text_layer("FREE  ·  36-POINT", "Poppins-SemiBold.ttf", 34, fill=col, track=8, shadow=not light), K.W / 2, 215)
    K.paste(img, K.text_layer("Kundli Match", L.CG, 120, wght=650, grad=g, shadow=not light), K.W / 2, 320)
def board(tiles, labels, path, cols=4):
    tw, th = 420, 747; lab = 56; pad = 14
    rows = (len(tiles) + cols - 1) // cols
    B = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * (th + lab) + (rows + 1) * pad), (24, 10, 16)); d = ImageDraw.Draw(B)
    f = ImageFont.truetype(os.path.join(L.FONTS, "Poppins-SemiBold.ttf"), 22)
    for i, (im, lb) in enumerate(zip(tiles, labels)):
        x = pad + (i % cols) * (tw + pad); y = pad + (i // cols) * (th + lab + pad)
        d.text((x + 4, y + 14), lb, font=f, fill=(242, 190, 98))
        B.paste(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).resize((tw, th), Image.LANCZOS), (x, y + lab))
    B.save(path, quality=90); print(path, B.size)
# backgrounds: typing moment
t = 11.5; scr = K.screen_img(K.state_at(t), K.scroll_at(t), *K.tap_at(t))
cf = K.clip("e4").at(1.0) if os.path.exists(os.path.join(K.SRC, "e4.mp4")) else None
tiles = []
for s in range(1, 9):
    img = L.bg(s, t, cf).copy()
    K.draw_phone(img, scr, K.W / 2, PH_Y, PH_S, 0, 0, 0, glow=.3 if L.is_light(s) else 1.0)
    header(img, L.is_light(s)); K.CAP_DARK = L.is_light(s); K.captions(img, t); K.CAP_DARK = False; tiles.append(img)
board(tiles, [f"{s}  {L.BG_NAMES[s]}" for s in range(1, 9)], os.path.join(OUT, "background_options.jpg"))
# scores: after the reveal, on background 2 (maroon)
t = 19.6; scr = K.screen_img(K.state_at(t), K.scroll_at(t))
tiles = []
for s in range(1, 8):
    img = L.bg(2, t).copy(); K.draw_phone(img, scr, K.W / 2, PH_Y, PH_S, 0, 0, 0)
    lay = L.score_layer(s, 29); K.paste(img, lay, K.W / 2, 230 if lay.shape[0] < 300 else 240); tiles.append(img)
board(tiles, [f"{s}  {L.SCORE_NAMES[s]}" for s in range(1, 8)], os.path.join(OUT, "score_options.jpg"))
