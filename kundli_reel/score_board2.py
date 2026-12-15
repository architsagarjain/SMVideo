"""Board of the six round-2 score designs on background 1 with the phone (top of frame, where the score sits).
Usage: python3 score_board2.py OUT.jpg"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import kundli as K, kundli_looks as L, score_v2 as S
t = 19.6; scr = K.screen_img(K.state_at(t), K.scroll_at(t))
tw, th, lab, pad, cols = 640, 560, 60, 16, 3
B = Image.new("RGB", (cols * tw + (cols + 1) * pad, 2 * (th + lab) + 3 * pad), (24, 10, 16)); d = ImageDraw.Draw(B)
f = ImageFont.truetype(os.path.join(L.FONTS, "Poppins-SemiBold.ttf"), 26)
for i, st in enumerate(range(1, 7)):
    img = L.bg(1, t).copy(); K.draw_phone(img, scr, K.W / 2, K.PH_Y, K.PH_S, 0, 0, 0, glow=.3)
    lay = S.layer(st, 29); K.paste(img, lay, K.W / 2, 60 + lay.shape[0] / 2)
    im = Image.fromarray((np.clip(img[:945], 0, 1) * 255).astype(np.uint8)).resize((tw, th), Image.LANCZOS)
    x = pad + (i % cols) * (tw + pad); y = pad + (i // cols) * (th + lab + pad)
    d.text((x + 4, y + 14), f"{st}   {S.NAMES[st]}", font=f, fill=(242, 190, 98)); B.paste(im, (x, y + lab))
B.save(sys.argv[1], quality=90); print(B.size)
