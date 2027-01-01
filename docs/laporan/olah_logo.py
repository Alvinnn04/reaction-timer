"""Mempertajam logo: bentuk diambil dari versi yang diperbesar, warna diisi rata, latar transparan."""
import sys
import numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1:3]
im = Image.open(src).convert("RGB"); K, D, X0, X1, Y0 = 16, 2, 80, 240, 60
RED, DRED, GRAY, DGRAY, INK = (237, 50, 55), (177, 44, 47), (132, 133, 135), (96, 96, 98), (35, 31, 32)
def part(y0, y1, paint, blur):
    c = im.crop((X0, y0, X1, y1))
    b = np.asarray(c.resize((c.width*K, c.height*K), Image.LANCZOS).filter(ImageFilter.GaussianBlur(K*blur))).astype(float)
    yy, xx = np.mgrid[0:b.shape[0], 0:b.shape[1]]
    col = paint(xx / K + X0, yy / K + y0).astype(float)
    ink = np.linalg.norm(b - 255, axis=2) > .5 * np.linalg.norm(col - 255, axis=2)
    box = lambda m: np.asarray(Image.fromarray(m.astype(np.uint8)).resize((c.width*K//D, c.height*K//D), Image.BOX))
    return Image.fromarray(np.dstack([box(col), box(ink * 255)]), "RGBA")
pick = lambda m, a, b: np.where(m[..., None], np.array(a), np.array(b))
book = part(60, 103, lambda x, y: pick(x < 165.4, RED, DRED), .5)
u = part(103, 188, lambda x, y: pick((x > 151.6) & (x < 179.4) & (y > 143), DGRAY, GRAY), .7)
text = part(188, 260, lambda x, y: pick(x < 0, INK, INK), .35)
S = K // D; full = Image.new("RGBA", ((X1-X0)*S, 200*S), (0, 0, 0, 0))
for y, p in ((60, book), (103, u), (188, text)): full.paste(p, (0, (y-Y0)*S))
full = full.crop(full.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()); full.save(out); print(full.size)
