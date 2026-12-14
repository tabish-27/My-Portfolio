"""
Animated email-signature banner (light theme, 1400x300).
Usage:  python make_signature_gif.py photo.jpg
Output: signature-banner.gif
Needs:  pip install pillow
"""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

PHOTO = sys.argv[1] if len(sys.argv) > 1 else "photo.jpg"
OUT = "signature-banner.gif"

W, H, S = 1400, 300, 2           # final size, supersampling factor
VIOLET, DARK, GREY = "#7c3aed", "#1e1b4b", "#4b5563"
PILL_BG, PILL_BORDER, PILL_TEXT = "#f5f3ff", "#c4b5fd", "#5b21b6"
BORDER = "#e4defa"

TAGLINE = "Building fast, scalable web products."
CONTACTS_L = [("MOBILE", "+91 72688 54610 | WhatsApp"), ("EMAIL", "tabishjaved2030@gmail.com")]
CONTACTS_R = [("WEB", "my-portfolio-uipf.vercel.app"), ("CITY", "Noida, India")]
PILLS = ["LinkedIn", "GitHub", "LeetCode"]

FRAMES, MS = 60, 80

BOLD = [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
REG = [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf",
       "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
       "/System/Library/Fonts/Supplemental/Arial.ttf"]


def font(paths, size):
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size * S)
    raise SystemExit("No usable font found - edit BOLD/REG paths in the script.")


f_name, f_role = font(BOLD, 54), font(BOLD, 21)
f_tag, f_val = font(REG, 25), font(REG, 24)
f_lab, f_pill = font(BOLD, 19), font(BOLD, 21)


def s(v):
    return int(v * S)


def spaced(d, xy, text, fnt, fill, gap):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill)
        x += d.textlength(ch, font=fnt) + gap * S


# ---- static background (drawn once) ----
bg = Image.new("RGB", (s(W), s(H)), "white")
card = Image.new("L", bg.size, 0)
ImageDraw.Draw(card).rounded_rectangle([s(6), s(6), s(W - 6), s(H - 6)], radius=s(26), fill=255)
d = ImageDraw.Draw(bg)
d.rounded_rectangle([s(6), s(6), s(W - 6), s(H - 6)], radius=s(26), outline=BORDER, width=s(2))
# full-width accent bar, clipped to the rounded card
bar = Image.new("RGB", bg.size, "white")
ImageDraw.Draw(bar).rectangle([0, 0, s(W), s(13)], fill=VIOLET)
top_mask = Image.new("L", bg.size, 0)
ImageDraw.Draw(top_mask).rectangle([0, 0, s(W), s(13)], fill=255)
bg.paste(bar, mask=Image.composite(card, Image.new("L", bg.size, 0), top_mask))
d = ImageDraw.Draw(bg)

# avatar: ONE ring only
CX, CY, R_PHOTO, R_RING = 150, 152, 92, 104
photo = Image.open(PHOTO).convert("RGB")
side = min(photo.size)
center_x, center_y = photo.width // 2, photo.height // 3
left, top = center_x - side // 4, center_y - side // 4
photo = photo.crop((left, top, left + side // 2, top + side // 2))
photo = photo.resize((s(R_PHOTO * 2),) * 2, Image.LANCZOS)
pm = Image.new("L", photo.size, 0)
ImageDraw.Draw(pm).ellipse([0, 0, photo.width - 1, photo.height - 1], fill=255)
bg.paste(photo, (s(CX - R_PHOTO), s(CY - R_PHOTO)), pm)
d.ellipse([s(CX - R_RING), s(CY - R_RING), s(CX + R_RING), s(CY + R_RING)],
          outline=VIOLET, width=s(4))

# text block
TX = 300
d.text((s(TX), s(26)), "Tabish Javed", font=f_name, fill=DARK)
spaced(d, (s(TX), s(92)), "FULL STACK DEVELOPER", f_role, VIOLET, 4)
d.text((s(TX), s(126)), "</>", font=f_tag, fill=VIOLET)
TAG_X = TX + d.textlength("</> ", font=f_tag) / S


def contacts(col_x, val_x, rows, y0):
    for i, (lab, val) in enumerate(rows):
        y = y0 + i * 36
        d.text((s(col_x), s(y + 2)), lab, font=f_lab, fill=VIOLET)
        d.text((s(val_x), s(y)), val, font=f_val, fill="#111827")


contacts(TX, TX + 125, CONTACTS_L, 168)
contacts(800, 800 + 90, CONTACTS_R, 168)

x = TX
for label in PILLS:
    w = d.textlength(label, font=f_pill) / S + 44
    d.rounded_rectangle([s(x), s(236), s(x + w), s(274)], radius=s(19),
                        fill=PILL_BG, outline=PILL_BORDER, width=s(2))
    d.text((s(x + 22), s(243)), label, font=f_pill, fill=PILL_TEXT)
    x += w + 14

# ---- frames ----
frames = []
for i in range(FRAMES):
    im = bg.copy()
    g = ImageDraw.Draw(im)
    # orbiting dot on the same single ring
    a = -math.pi / 2 + 2 * math.pi * i / FRAMES
    dx, dy = CX + R_RING * math.cos(a), CY + R_RING * math.sin(a)
    g.ellipse([s(dx - 8), s(dy - 8), s(dx + 8), s(dy + 8)], fill="white", outline=VIOLET, width=s(3))
    g.text((s(TAG_X), s(126)), TAGLINE, font=f_tag, fill=GREY)
    frames.append(im.resize((W, H), Image.LANCZOS))

palette = frames[0].quantize(colors=256, method=Image.MEDIANCUT)
pal = [f.quantize(palette=palette, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
pal[0].save(OUT, save_all=True, append_images=pal[1:], duration=MS, loop=0, optimize=True, disposal=1)
print(f"Saved {OUT} ({os.path.getsize(OUT)/1024:.0f} KB, {W}x{H})")
