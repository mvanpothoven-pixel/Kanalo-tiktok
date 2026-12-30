"""Render Tablejoy feature stills (real website screenshots in iPhone/iPad frames) for the brand film.
Run in a dir with Outfit-VF.ttf and tjsite/img/*.png (downloaded from tablejoy.app/marketing).
Output: feat_XX.png, tj_reveal.png, tj_endcard.png (1080x1920)."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
G, GOLD, CREAM = (8, 62, 44), (208, 164, 58), (251, 247, 235)
IMG = "tjsite/img/"


def font(size, weight="Bold"):
    f = ImageFont.truetype("Outfit-VF.ttf", size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f


def bg():
    im = Image.new("RGB", (W, H), CREAM)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(glow)
    d.ellipse((-300, 900, W + 300, H + 700), fill=(221, 231, 218, 255))
    im.paste(glow.filter(ImageFilter.GaussianBlur(120)), (0, 0), glow.filter(ImageFilter.GaussianBlur(120)))
    return im


def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *img.size), r, fill=255)
    img = img.convert("RGBA"); img.putalpha(m); return img


def device(shot, kind):
    scr = Image.open(IMG + shot).convert("RGB")
    if kind == "phone":
        sc = min(560 / scr.width, 1180 / scr.height); bez, rad, srad = 22, 78, 58
    else:
        sc = min(960 / scr.width, 900 / scr.height); bez, rad, srad = 26, 46, 22
    scr = scr.resize((int(scr.width * sc), int(scr.height * sc)), Image.LANCZOS)
    dev = Image.new("RGBA", (scr.width + 2 * bez, scr.height + 2 * bez), (0, 0, 0, 0))
    ImageDraw.Draw(dev).rounded_rectangle((0, 0, *dev.size), rad, fill=(22, 24, 23, 255))
    dev.paste(rounded(scr, srad), (bez, bez), rounded(scr, srad))
    if kind == "phone":  # dynamic island
        ImageDraw.Draw(dev).rounded_rectangle((dev.width // 2 - 70, bez + 16, dev.width // 2 + 70, bez + 52), 18, fill=(10, 10, 10, 255))
    return dev


def place(im, dev, cy):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); x = (W - dev.width) // 2; y = int(cy - dev.height / 2)
    ImageDraw.Draw(sh).rounded_rectangle((x + 10, y + 40, x + dev.width - 10, y + dev.height + 30), 60, fill=(8, 40, 28, 90))
    im.paste(sh.filter(ImageFilter.GaussianBlur(40)), (0, 0), sh.filter(ImageFilter.GaussianBlur(40)))
    im.paste(dev, (x, y), dev)


def text_block(d, kicker, l1, l2, y):
    fk = font(34, "SemiBold"); d.text(((W - d.textlength(kicker, font=fk)) / 2, y), kicker, font=fk, fill=GOLD)
    f = font(80); y += 64
    for t, c in ((l1, G), (l2, GOLD)):
        while d.textlength(t, font=f) > W - 110: f = font(f.size - 4)
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c); y += int(f.size * 1.12)


FEATS = [
    ("product_widget-terracotta-nl.png", "phone", "RESERVEREN", "Gasten boeken zelf.", "In jouw huisstijl."),
    ("app_home-nl.png", "phone", "DE TABLEJOY-APP", "Je hele avond", "in één oogopslag."),
    ("app_timeline-nl.png", "tablet", "TIJDLIJN", "Alle reserveringen", "op één tijdlijn."),
    ("app_floor-nl.png", "tablet", "PLATTEGROND", "Je zaal live.", "Slepen en neerzetten."),
    ("app_guests-nl.png", "phone", "GASTEN-CRM", "Allergieën en vaste gasten", "bij elke boeking."),
    ("product_ordering-nl.png", "phone", "ONLINE BESTELLEN", "Je eigen bestelsite.", "Afhalen of bezorgen."),
    ("product_kitchen-nl.png", "tablet", "KEUKENSCHERM", "Bestellingen direct", "in de keuken."),
    ("product_pos-nl.png", "tablet", "KASSA", "Afrekenen in", "hetzelfde systeem."),
    ("app_reviews-nl.png", "phone", "REVIEWS", "Alle reviews", "op één plek."),
]

for i, (shot, kind, k, l1, l2) in enumerate(FEATS, 1):
    im = bg(); d = ImageDraw.Draw(im); text_block(d, k, l1, l2, 120)
    dev = device(shot, kind); place(im, dev, 1180 if kind == "phone" else 1100)
    im.save(f"feat_{i:02d}.png")

# "and more" card
im = bg(); d = ImageDraw.Draw(im); text_block(d, "EN NOG VEEL MEER", "Alles in één.", "Eén dashboard.", 300)
items = ["Wachtlijst", "Aanbetalingen tegen no-shows", "Reserveren via Google", "WhatsApp naar gasten", "Widget in 5 talen", "Cadeaubonnen", "Bevestigingen & herinneringen"]
fi = font(52, "SemiBold"); y = 640
for t in items:
    tw = d.textlength(t, font=fi); x = (W - tw - 70) / 2
    d.ellipse((x, y + 14, x + 40, y + 54), fill=G); d.line((x + 10, y + 34, x + 18, y + 43, x + 31, y + 24), fill=CREAM, width=6)
    d.text((x + 70, y), t, font=fi, fill=G); y += 112
im.save("feat_10.png")

# reveal + end card with the real logo
logo = Image.open(IMG + "logo.png").convert("RGBA")
for name, l1, l2, sub in (("tj_reveal.png", "Eén systeem voor", "je hele restaurant.", "Reserveren · Bestellen · Keuken · Kassa"),
                          ("tj_endcard.png", "More joy,", "less chaos.", "Gratis starten op tablejoy.app")):
    im = bg(); d = ImageDraw.Draw(im); lw = 680; lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(lg, ((W - lw) // 2, 640), lg); y = 640 + lg.height + 80; f = font(80)
    for t, c in ((l1, G), (l2, GOLD)):
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c); y += 96
    fs = font(44, "SemiBold"); d.text(((W - d.textlength(sub, font=fs)) / 2, y + 50), sub, font=fs, fill=G)
    im.save(name)
print("ok")
