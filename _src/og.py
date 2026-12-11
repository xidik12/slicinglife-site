"""Rebuilds assets/studio/img/og.jpg (1200x630 social card): the studio emblem, used unscaled at its native 236 px,
as the label of a record, with the site's own fonts. Run from the repo root: python3 _src/og.py  (needs Pillow + fontTools)."""
import tempfile
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = tempfile.mkdtemp()
for n in ["BonaNova-700-latin", "GolosText-400-900-latin", "BonaNova-400-italic-latin"]:
    f = TTFont(f"assets/ig/fonts/{n}.woff2"); f.flavor = None; f.save(f"{S}/{n}.ttf")
W,H=1200,630
im=Image.new("RGB",(W,H),(12,11,21)); d=ImageDraw.Draw(im)
for r in range(760,0,-8):
    a=40*(1-r/760)**1.6
    d.ellipse((900-r,140-r,900+r,140+r),fill=(int(12+a*.25),int(11+a*.35),int(21+a*1.05)))
im=im.filter(ImageFilter.GaussianBlur(6)); d=ImageDraw.Draw(im)
cx,cy,R=900,330,250
d.ellipse((cx-R-2,cy-R-2,cx+R+2,cy+R+2),fill=(70,62,110))
d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(20,18,30))
for rr in range(R-6,int(R*0.36),-5):
    c=26 if (rr//5)%2 else 31
    d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),outline=(c,c-2,c+12),width=2)
sheen=Image.new("L",(W,H),0); s=ImageDraw.Draw(sheen); s.pieslice((cx-R,cy-R,cx+R,cy+R),-70,-30,fill=38); s.pieslice((cx-R,cy-R,cx+R,cy+R),110,150,fill=26)
im.paste((200,190,255),(0,0),sheen.filter(ImageFilter.GaussianBlur(18)))
L=int(R*0.62)
lab=Image.new("RGB",(L*2,L*2)); ld=ImageDraw.Draw(lab)
for i in range(L,0,-1):
    t=i/L; ld.ellipse((L-i,L-i,L+i,L+i),fill=(int(40+60*(1-t)),int(20+30*(1-t)),int(80+90*(1-t))))
mask=Image.new("L",(L*2,L*2),0); ImageDraw.Draw(mask).ellipse((0,0,L*2,L*2),fill=255)
im.paste(lab,(cx-L,cy-L),mask)
em=Image.open("assets/studio/img/emblem.png").convert("RGBA")
im.paste(em,(cx-118,cy-118),em)
d=ImageDraw.Draw(im)
bona=ImageFont.truetype(f"{S}/BonaNova-700-latin.ttf",86); golos=ImageFont.truetype(f"{S}/GolosText-400-900-latin.ttf",30); it=ImageFont.truetype(f"{S}/BonaNova-400-italic-latin.ttf",34)
golos.set_variation_by_axes([500])
d.text((72,200),"Incognito",font=bona,fill=(242,240,252)); d.text((72,292),"Generation",font=bona,fill=(242,240,252))
d.text((76,420),"Independent music and game studio",font=golos,fill=(205,200,232))
d.text((76,466),"Music since 2021, games ever since.",font=it,fill=(170,155,255))
im.save("assets/studio/img/og.jpg",quality=88,optimize=True,progressive=True)


# per-page cards (1200x630): the page's own art, cover-cropped, a night grade on the left and the title in the site's fonts
import os
os.makedirs("assets/studio/img/og", exist_ok=True)


def card(src, out, title, sub, focus=(0.5, 0.5), band=False):
    art = Image.open(src).convert("RGB")
    if band:  # a wide strip (Elemental Arena creatures): full width along the bottom, title above it
        art = art.crop((0, 8, art.width, art.height)); art = art.resize((W, round(art.height * W / art.width)), Image.LANCZOS)
        c = Image.new("RGB", (W, H), (12, 11, 21)); c.paste(art, (0, H - art.height))
    else:
        s = max(W / art.width, H / art.height)
        art = art.resize((round(art.width * s), round(art.height * s)), Image.LANCZOS)
        x = round((art.width - W) * focus[0]); y = round((art.height - H) * focus[1])
        c = art.crop((x, y, x + W, y + H))
        shade = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(shade)
        for i in range(W):
            sd.line((i, 0, i, H), fill=int(230 * max(0, 1 - i / (W * 0.75)) ** 1.2))
        c.paste((12, 11, 21), (0, 0), shade)
    d = ImageDraw.Draw(c)
    big = ImageFont.truetype(f"{S}/BonaNova-700-latin.ttf", 72); small = ImageFont.truetype(f"{S}/GolosText-400-900-latin.ttf", 28)
    small.set_variation_by_axes([500])
    y0 = (188 if band else 360) - 86 * (len(title) - 1)
    for k, line in enumerate(title):
        d.text((72, y0 + k * 86), line, font=big, fill=(242, 240, 252))
    d.text((76, y0 + len(title) * 86 + 18), sub, font=small, fill=(205, 200, 232))
    em = Image.open("assets/studio/img/emblem.png").convert("RGBA"); em.thumbnail((84, 84))
    c.paste(em, (72, 64), em)
    d.text((72 + em.width + 18, 64 + em.height // 2 - 16), "Incognito Generation", font=small, fill=(242, 240, 252))
    c.save(f"assets/studio/img/og/{out}.jpg", quality=86, optimize=True, progressive=True)


G = "assets/studio/img/games/"
card(G + "final-stand/key-art.jpg", "final-stand", ["Final Stand:", "Heart of the Grove"], "Hero defense for one to five players", (0.62, 0.5))
card(G + "final-stand/key-art.jpg", "games", ["Seven games,", "one studio."], "Music since 2021, games ever since", (0.62, 0.5))
card(G + "elemental-arena/key-art-creatures.jpg", "elemental-arena", ["Elemental Arena"], "Elemental creatures that fight by your voice", band=True)
