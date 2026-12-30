"""Kanalo feature stills (real app screens in iPhone frames), 6 languages.
Run in a dir with Outfit-VF.ttf, kn_logo.png and the Kanalo assets (iphone_detail.png, as_movies.png, as_subs.png, as_manage.png).
Output: kfeat_<lang>_XX.png, kn_reveal_<lang>.png, kn_endcard_<lang>.png"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
BG, ACC, WHITE = (22, 14, 39), (185, 138, 240), (255, 255, 255)

T = {
 "en": dict(f=[("MOVIES", "Every movie with", "poster, trailer & cast."), ("LIBRARY", "Your playlist as", "a real library."), ("SUBTITLES", "Subtitles exactly", "how you like them."), ("YOUR CHANNELS", "Hide the channels", "you never watch.")],
            more=("AND MORE", "One app.", "Every Apple screen."), items=["iPhone, iPad & Apple TV", "M3U & Xtream", "Multiple playlists", "Synced via iCloud", "No ads", "No account needed"],
            rev=("Same playlist.", "Finally beautiful."), end=("Your playlist.", "Zero ads.", "Free on the App Store")),
 "nl": dict(f=[("FILMS", "Elke film met", "poster, trailer en cast."), ("BIBLIOTHEEK", "Je playlist als", "een echte bibliotheek."), ("ONDERTITELS", "Ondertitels precies", "zoals jij wilt."), ("JOUW ZENDERS", "Verberg de zenders", "die je nooit kijkt.")],
            more=("EN NOG MEER", "Eén app.", "Elk Apple-scherm."), items=["iPhone, iPad en Apple TV", "M3U en Xtream", "Meerdere playlists", "Sync via iCloud", "Geen reclame", "Geen account nodig"],
            rev=("Zelfde playlist.", "Eindelijk mooi."), end=("Jouw playlist.", "Nul reclame.", "Gratis in de App Store")),
 "fr": dict(f=[("FILMS", "Chaque film avec", "affiche, bande-annonce, casting."), ("BIBLIOTHÈQUE", "Ta playlist comme", "une vraie bibliothèque."), ("SOUS-TITRES", "Des sous-titres", "comme tu les aimes."), ("TES CHAÎNES", "Cache les chaînes", "que tu ne regardes jamais.")],
            more=("ET PLUS ENCORE", "Une seule app.", "Tous tes écrans Apple."), items=["iPhone, iPad et Apple TV", "M3U et Xtream", "Plusieurs playlists", "Synchro via iCloud", "Zéro pub", "Aucun compte requis"],
            rev=("Même playlist.", "Enfin belle."), end=("Ta playlist.", "Zéro pub.", "Gratuit sur l'App Store")),
 "de": dict(f=[("FILME", "Jeder Film mit", "Cover, Trailer und Besetzung."), ("BIBLIOTHEK", "Deine Playlist als", "echte Bibliothek."), ("UNTERTITEL", "Untertitel genau", "so, wie du willst."), ("DEINE SENDER", "Blende Sender aus,", "die du nie schaust.")],
            more=("UND MEHR", "Eine App.", "Jeder Apple-Bildschirm."), items=["iPhone, iPad und Apple TV", "M3U und Xtream", "Mehrere Playlists", "Sync über iCloud", "Keine Werbung", "Kein Konto nötig"],
            rev=("Gleiche Playlist.", "Endlich schön."), end=("Deine Playlist.", "Null Werbung.", "Gratis im App Store")),
 "es": dict(f=[("PELÍCULAS", "Cada peli con", "carátula, tráiler y reparto."), ("BIBLIOTECA", "Tu playlist como", "una biblioteca de verdad."), ("SUBTÍTULOS", "Subtítulos justo", "como te gustan."), ("TUS CANALES", "Oculta los canales", "que nunca ves.")],
            more=("Y MÁS", "Una sola app.", "Todas tus pantallas Apple."), items=["iPhone, iPad y Apple TV", "M3U y Xtream", "Varias playlists", "Sincronizado con iCloud", "Sin anuncios", "Sin cuenta"],
            rev=("La misma playlist.", "Por fin bonita."), end=("Tu playlist.", "Cero anuncios.", "Gratis en la App Store")),
 "it": dict(f=[("FILM", "Ogni film con", "locandina, trailer e cast."), ("LIBRERIA", "La tua playlist come", "una vera libreria."), ("SOTTOTITOLI", "Sottotitoli proprio", "come piacciono a te."), ("I TUOI CANALI", "Nascondi i canali", "che non guardi mai.")],
            more=("E ALTRO ANCORA", "Una sola app.", "Ogni schermo Apple."), items=["iPhone, iPad e Apple TV", "M3U e Xtream", "Più playlist", "Sincronizzate con iCloud", "Zero pubblicità", "Nessun account"],
            rev=("Stessa playlist.", "Finalmente bella."), end=("La tua playlist.", "Zero pubblicità.", "Gratis sull'App Store")),
}
SCREENS = ["iphone_detail.png", "as_movies.png", "as_subs.png", "as_manage.png"]


def font(size, weight="Bold"):
    f = ImageFont.truetype("Outfit-VF.ttf", size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f


def bg():
    im = Image.new("RGB", (W, H), BG)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((-200, 700, W + 200, H + 500), fill=255)
    im.paste(Image.new("RGB", (W, H), (70, 30, 110)), (0, 0), m.filter(ImageFilter.GaussianBlur(160)).point(lambda v: v * 0.8))
    return im


def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *img.size), r, fill=255)
    img = img.convert("RGBA"); img.putalpha(m); return img


def phone(path):
    scr = Image.open(path).convert("RGB"); sc = min(560 / scr.width, 1180 / scr.height)
    scr = scr.resize((int(scr.width * sc), int(scr.height * sc)), Image.LANCZOS); bez = 20
    dev = Image.new("RGBA", (scr.width + 2 * bez, scr.height + 2 * bez), (0, 0, 0, 0))
    ImageDraw.Draw(dev).rounded_rectangle((0, 0, *dev.size), 78, fill=(40, 40, 46, 255))
    ImageDraw.Draw(dev).rounded_rectangle((3, 3, dev.width - 3, dev.height - 3), 76, fill=(8, 8, 10, 255))
    r = rounded(scr, 58); dev.paste(r, (bez, bez), r); return dev


def text_block(d, kicker, l1, l2, y):
    fk = font(34, "SemiBold"); d.text(((W - d.textlength(kicker, font=fk)) / 2, y), kicker, font=fk, fill=ACC)
    y += 64
    for t, c in ((l1, WHITE), (l2, ACC)):
        f = font(80)
        while d.textlength(t, font=f) > W - 100: f = font(f.size - 4)
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c); y += int(f.size * 1.12)


logo = Image.open("kn_logo.png").convert("RGBA").resize((300, 300), Image.LANCZOS); logo = rounded(logo, 66)
for lg, t in T.items():
    for i, ((k, l1, l2), scr) in enumerate(zip(t["f"], SCREENS), 1):
        im = bg(); d = ImageDraw.Draw(im); text_block(d, k, l1, l2, 120)
        dev = phone(scr); x = (W - dev.width) // 2; y = 1180 - dev.height // 2
        glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).rounded_rectangle((x, y, x + dev.width, y + dev.height), 80, fill=255)
        im.paste(Image.new("RGB", (W, H), (150, 90, 230)), (0, 0), glow.filter(ImageFilter.GaussianBlur(60)).point(lambda v: v * 0.5))
        im.paste(dev, (x, y), dev); im.save(f"kfeat_{lg}_{i:02d}.png")
    k, l1, l2 = t["more"]; im = bg(); d = ImageDraw.Draw(im); text_block(d, k, l1, l2, 320)
    fi = font(54, "SemiBold"); y = 680
    for it in t["items"]:
        tw = d.textlength(it, font=fi); x = (W - tw - 70) / 2
        d.ellipse((x, y + 14, x + 42, y + 56), fill=ACC); d.line((x + 11, y + 35, x + 19, y + 44, x + 32, y + 25), fill=BG, width=6)
        d.text((x + 70, y), it, font=fi, fill=WHITE); y += 118
    im.save(f"kfeat_{lg}_05.png")
    for name, lines, sub in ((f"kn_reveal_{lg}.png", t["rev"], None), (f"kn_endcard_{lg}.png", t["end"][:2], t["end"][2])):
        im = bg(); d = ImageDraw.Draw(im); im.paste(logo, ((W - 300) // 2, 560), logo)
        fk = font(64); d.text(((W - d.textlength("Kanalo", font=fk)) / 2, 890), "Kanalo", font=fk, fill=WHITE)
        y = 1040; f = font(80)
        for txt, c in ((lines[0], WHITE), (lines[1], ACC)):
            ff = f
            while d.textlength(txt, font=ff) > W - 100: ff = font(ff.size - 4)
            d.text(((W - d.textlength(txt, font=ff)) / 2, y), txt, font=ff, fill=c); y += 96
        if sub:
            fs = font(46, "SemiBold"); d.text(((W - d.textlength(sub, font=fs)) / 2, y + 50), sub, font=fs, fill=WHITE)
        im.save(name)
print("ok")
