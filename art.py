"""Sky4you 3D logo: golden splash light with bluish rays."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def font(size):
    for f in ("ariblk.ttf", "DejaVuSans-Bold.ttf"):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default(size)

def logo(name, w=1920, h=1080, boot=False):
    rng = np.random.default_rng(4)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = x - w/2, y - h/2
    r = np.hypot(dx, dy) / w
    ang = np.arctan2(dy, dx)
    img = np.zeros((h, w, 3), np.float32) + (3, 8, 28)
    # blue rays
    rays = np.zeros_like(r)
    for n in (11, 23, 41):
        rays += np.clip(np.sin(ang*n + rng.uniform(0, 6)), 0, 1) ** 6
    img += (rays * np.exp(-r*2.2) * np.clip(r*5, 0, 1))[..., None] * (20, 110, 255)
    # golden glow
    img += np.exp(-(dx/(w*.27))**2 - (dy/(h*.2))**2)[..., None] * (255, 170, 20)
    img += np.exp(-(r/.07)**2)[..., None] * (120, 110, 60)
    if boot:  # calmer light, black edges to match the boot screen
        img *= np.clip((.5 - np.hypot(dx/w, dy/h)) * 4, 0, 1)[..., None]
        img *= (.3 + .7*np.clip(np.abs(dy)/(h*.18), 0, 1))[..., None]
    base = Image.fromarray(img.clip(0, 255).astype(np.uint8))
    # splash sparks
    sp = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(sp)
    for _ in range(0 if boot else 650):
        a = rng.uniform(0, 2*np.pi)
        rr = rng.gamma(3, w*.045)
        px, py = w/2 + np.cos(a)*rr*1.3, h/2 + np.sin(a)*rr*.75
        s = rng.uniform(1, 5) * w/1920
        d.line([(px, py), (px + np.cos(a)*s*7, py + np.sin(a)*s*5)], fill=(255, 200, 60), width=max(1, int(s)))
        d.ellipse([px-s, py-s, px+s, py+s], fill=(255, 225, 120))
    glow = sp.filter(ImageFilter.GaussianBlur(w/240))
    base = Image.fromarray(np.clip(np.array(base, int) + np.array(sp, int) + np.array(glow, int), 0, 255).astype(np.uint8))
    # 3D gold lettering
    size = int(w*(.3 if boot else .2))
    while font(size).getlength(name) > w*(.94 if boot else .8): size -= 4
    f = font(size)
    mask = Image.new("L", (w, h))
    ImageDraw.Draw(mask).text((w/2, h/2), name, font=f, fill=255, anchor="mm")
    shadow = mask.filter(ImageFilter.GaussianBlur(w/80))
    base.paste((0, 0, 10), (0, int(h*.035)), shadow)
    depth = max(2, w//90)
    for i in range(depth, 0, -1):
        t = 1 - i/depth
        base.paste((int(70+110*t), int(35+70*t), int(5+10*t)), (i//2, i), mask)
    if boot:
        base.paste((0, 0, 0), (0, 0), mask.filter(ImageFilter.MaxFilter(2*(w//110)+1)))
    edge = mask.filter(ImageFilter.MaxFilter(2*max(1, w//640)+1))
    base.paste((255, 250, 205), (0, 0), edge)
    top, bot = mask.getbbox()[1], mask.getbbox()[3]
    t = np.clip((y - top) / (bot - top), 0, 1)
    face = np.stack([np.interp(t, [0, .45, .55, 1], c) for c in
                     ([255, 255, 190, 255], [240, 196, 125, 215], [150, 40, 5, 70])], -1)
    base.paste(Image.fromarray(face.astype(np.uint8)), (0, 0), mask)
    return base
