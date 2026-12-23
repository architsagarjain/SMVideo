"""Cache BiRefNet subject masks for project photos: python3 tools/cutout.py photo.jpg [...] -> assets/masks/<name>.png"""
import os, sys
from rembg import remove, new_session
from PIL import Image
s = new_session("birefnet-general")
os.makedirs("assets/masks", exist_ok=True)
for p in sys.argv[1:]:
    out = "assets/masks/" + os.path.splitext(os.path.basename(p))[0] + ".png"
    if os.path.exists(out): continue
    im = Image.open(p).convert("RGB"); sz = im.size; im.thumbnail((1280, 1280))
    remove(im, session=s, only_mask=True).resize(sz, Image.LANCZOS).save(out); print(out)
