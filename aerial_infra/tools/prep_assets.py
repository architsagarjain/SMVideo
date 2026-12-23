"""Export the image layers Remotion needs into video/public/img:
  <key>.jpg       graded photo (long side 1600)
  <key>_cut.png   subject cut-out (photo x BiRefNet mask, alpha), same size as the photo
  <key>_line.png  blueprint line drawing (cyan strokes on transparent), same size
"""
import os, numpy as np, cv2
from PIL import Image
OUT = "video/public/img"
PHOTOS = {
    "hero":    "assets/projects/top/1QkGCx3ZiJqfZTLOGdgpQ4uGTQGSGTC1Q.jpg",
    "climb":   "assets/projects/top/1CwUSMTjwpQ-RKJMr4OsKG0dNKQ2Xc_5o.jpg",
    "night":   "assets/projects/top/15eqVbi4IpnLGW9If79hsG1P7CZiDO2Ed.jpg",
    "fleet":   "assets/photos/img4.jpg",
    "hours":   "assets/projects/datacentre/1_54ZGXFW78CSMb7Usd3fmlYfjAocUFMk.jpg",
    "safe":    "assets/projects/top/1nM0XdXcu1MK54Iovqvq0Zjhr7zEQW9br.jpg",
    "growth":  "assets/projects/top/1RX1xPLBEy_IMapcutOp9rpT8ncO7JQYZ.jpg",
    "red":     "assets/projects/top/18kcg_qsyopt-nMVtPMmuv0WksI_SkXZz.jpg",
    "tall":    "assets/projects/varanasi/1l48vUGqYAcjUcqSQ65FrhmNLm3Gjck42.jpg",
    # montage (no cut-out needed)
    "m_stadium": "assets/projects/varanasi/1hqvW7civcvAAu2lyymaH5c6PwVkh5y8z.jpg",
    "m_airport": "assets/projects/chennai/17iB7zz2asfL6btZIA37Z2VbF3W8e0cYH.jpg",
    "m_airport2": "assets/projects/navimumbai/1QfWXJLyZ2hCkjksF8n3cpfcVhshX6Tfk.jpg",
    "m_dc":      "assets/projects/datacentre/1_54ZGXFW78CSMb7Usd3fmlYfjAocUFMk.jpg",
    "m_mall":    "assets/projects/outletmall/1T_KB-Kt4wKVe0BfB7Uu1IcENSV2fc8YE.jpg",
    "m_mall2":   "assets/projects/outletmall/11CLhkRf9r7DmGXAguZQum6bZXdezduAi.jpg",
    "m_night":   "assets/projects/top/1g2evsaVzW_Xt0RT0jNUEV0hXM3aUILY9.jpg",
    "m_green":   "assets/projects/top/1EzRfEXH1dDmB3_N_lpkCC8KRP6Rx88rZ.jpg",
}
os.makedirs(OUT, exist_ok=True)

def grade(a):
    a = a.astype(np.float32)
    g = a.mean(2, keepdims=True); a = g + (a - g) * 1.12          # a touch more colour
    a = (a - 128) * 1.06 + 130                                     # gentle contrast
    return np.clip(a, 0, 255).astype(np.uint8)

for key, path in PHOTOS.items():
    im = Image.open(path).convert("RGB"); im.thumbnail((1600, 1600), Image.LANCZOS)
    a = grade(np.asarray(im))
    Image.fromarray(a).save(f"{OUT}/{key}.jpg", quality=93)
    m = "assets/masks/" + os.path.splitext(os.path.basename(path))[0] + ".png"
    if os.path.exists(m) and not key.startswith("m_"):
        mk = np.asarray(Image.open(m).convert("L").resize(im.size, Image.LANCZOS)).astype(np.float32)
        mk = np.clip((mk - 60) * 1.6, 0, 255)                     # firm up the edge, drop faint haze
        Image.fromarray(np.dstack([a, mk.astype(np.uint8)]), "RGBA").save(f"{OUT}/{key}_cut.png", optimize=True)
    if key in ("hero", "climb", "hours", "safe", "fleet"):
        g = cv2.bilateralFilter(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), 9, 60, 9)
        e = cv2.Canny(g, 50, 130).astype(np.float32) / 255
        e = np.maximum(e, cv2.GaussianBlur(e, (0, 0), 1.2) * 1.4).clip(0, 1)
        line = np.dstack([np.full_like(a[..., :1], 140), np.full_like(a[..., :1], 220), np.full_like(a[..., :1], 255), (e * 255).astype(np.uint8)[..., None]])
        Image.fromarray(line, "RGBA").save(f"{OUT}/{key}_line.png", optimize=True)
    print(key, im.size)
