"""Kanalo feature stills (real app screens in iPhone frames), 6 languages.
Run in a dir with Outfit-VF.ttf, kn_logo.png and the Kanalo assets (iphone_detail.png, as_movies.png, as_subs.png, as_manage.png).
Output: kfeat_<lang>_XX.png, kn_reveal_<lang>.png, kn_endcard_<lang>.png"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
BG, ACC, WHITE = (22, 14, 39), (185, 138, 240), (255, 255, 255)

T = {
 "nl": dict(who=("Kleinzoon","Opa"), s1=("Zondagmiddag.","Opa wil gewoon tv kijken."), s2=("Maar eerst reclame.","En een lijst van 3.000 namen."),
   d3=("Hoi opa! Lukt het weer niet?","Ach jongen... al die knoppen."), d4=("Kijk, ik zet je eigen playlist in Kanalo.","Op mijn eigen tv?"),
   f=[("FILMS","Elke film met","poster, trailer en cast."),("BIBLIOTHEEK","Zijn eigen playlist,","netjes op een rij."),("ONDERTITELS","Ondertitels groter.","Precies zoals opa wil."),("ZENDERS","Alleen de zenders","die hij echt kijkt.")],
   more=("EN NOG MEER","Eén app.","Elk Apple-scherm."), items=["iPhone, iPad en Apple TV","M3U en Xtream","Meerdere playlists","Sync via iCloud","Geen reclame","Geen account nodig"],
   d5=("Geen reclame meer!","Zo simpel, opa."), s6=("Geen reclame.","Gewoon zijn zondag."), rev=("Zelfde playlist.","Eindelijk simpel."), end=("Jouw playlist.","Nul reclame.","Gratis in de App Store")),
 "en": dict(who=("Grandson","Grandpa"), s1=("Sunday afternoon.","Grandpa just wants to watch TV."), s2=("But first, ads.","And a list of 3,000 names."),
   d3=("Hi Grandpa! Not working again?","Oh, all these buttons..."), d4=("Look, I'm putting your own playlist in Kanalo.","On my own TV?"),
   f=[("MOVIES","Every movie with","poster, trailer & cast."),("LIBRARY","His own playlist,","neatly organised."),("SUBTITLES","Bigger subtitles.","Just how Grandpa likes it."),("CHANNELS","Only the channels","he actually watches.")],
   more=("AND MORE","One app.","Every Apple screen."), items=["iPhone, iPad & Apple TV","M3U & Xtream","Multiple playlists","Synced via iCloud","No ads","No account needed"],
   d5=("No more ads!","That simple, Grandpa."), s6=("No ads.","Just his Sunday."), rev=("Same playlist.","Finally simple."), end=("Your playlist.","Zero ads.","Free on the App Store")),
 "fr": dict(who=("Petit-fils","Papi"), s1=("Dimanche après-midi.","Papi veut juste regarder la télé."), s2=("Mais d'abord, des pubs.","Et une liste de 3 000 noms."),
   d3=("Salut Papi ! Ça ne marche toujours pas ?","Oh, tous ces boutons..."), d4=("Regarde, je mets ta propre playlist dans Kanalo.","Sur ma télé à moi ?"),
   f=[("FILMS","Chaque film avec","affiche, bande-annonce, casting."),("BIBLIOTHÈQUE","Sa propre playlist,","bien rangée."),("SOUS-TITRES","Des sous-titres plus grands.","Comme Papi les aime."),("CHAÎNES","Seulement les chaînes","qu'il regarde vraiment.")],
   more=("ET PLUS ENCORE","Une seule app.","Tous les écrans Apple."), items=["iPhone, iPad et Apple TV","M3U et Xtream","Plusieurs playlists","Synchro via iCloud","Zéro pub","Aucun compte requis"],
   d5=("Plus de pub !","C'est tout simple, Papi."), s6=("Zéro pub.","Juste son dimanche."), rev=("Même playlist.","Enfin simple."), end=("Ta playlist.","Zéro pub.","Gratuit sur l'App Store")),
 "de": dict(who=("Enkel","Opa"), s1=("Sonntagnachmittag.","Opa will einfach fernsehen."), s2=("Aber erst Werbung.","Und eine Liste mit 3.000 Namen."),
   d3=("Hallo Opa! Klappt's wieder nicht?","Ach, all diese Knöpfe..."), d4=("Schau, ich packe deine eigene Playlist in Kanalo.","Auf meinem eigenen Fernseher?"),
   f=[("FILME","Jeder Film mit","Cover, Trailer und Besetzung."),("BIBLIOTHEK","Seine eigene Playlist,","schön geordnet."),("UNTERTITEL","Größere Untertitel.","Genau wie Opa es mag."),("SENDER","Nur die Sender,","die er wirklich schaut.")],
   more=("UND MEHR","Eine App.","Jeder Apple-Bildschirm."), items=["iPhone, iPad und Apple TV","M3U und Xtream","Mehrere Playlists","Sync über iCloud","Keine Werbung","Kein Konto nötig"],
   d5=("Keine Werbung mehr!","So einfach, Opa."), s6=("Keine Werbung.","Einfach sein Sonntag."), rev=("Gleiche Playlist.","Endlich einfach."), end=("Deine Playlist.","Null Werbung.","Gratis im App Store")),
 "es": dict(who=("Nieto","Abuelo"), s1=("Domingo por la tarde.","El abuelo solo quiere ver la tele."), s2=("Pero primero, anuncios.","Y una lista de 3.000 nombres."),
   d3=("¡Hola, abuelo! ¿Otra vez no funciona?","Ay, tantos botones..."), d4=("Mira, pongo tu propia playlist en Kanalo.","¿En mi propia tele?"),
   f=[("PELÍCULAS","Cada peli con","carátula, tráiler y reparto."),("BIBLIOTECA","Su propia playlist,","bien ordenada."),("SUBTÍTULOS","Subtítulos más grandes.","Como le gustan al abuelo."),("CANALES","Solo los canales","que de verdad ve.")],
   more=("Y MÁS","Una sola app.","Todas las pantallas Apple."), items=["iPhone, iPad y Apple TV","M3U y Xtream","Varias playlists","Sincronizado con iCloud","Sin anuncios","Sin cuenta"],
   d5=("¡Se acabaron los anuncios!","Así de fácil, abuelo."), s6=("Sin anuncios.","Solo su domingo."), rev=("La misma playlist.","Por fin fácil."), end=("Tu playlist.","Cero anuncios.","Gratis en la App Store")),
 "it": dict(who=("Nipote","Nonno"), s1=("Domenica pomeriggio.","Il nonno vuole solo guardare la TV."), s2=("Ma prima, la pubblicità.","E una lista di 3.000 nomi."),
   d3=("Ciao nonno! Non funziona di nuovo?","Eh, tutti questi tasti..."), d4=("Guarda, metto la tua playlist su Kanalo.","Sulla mia TV?"),
   f=[("FILM","Ogni film con","locandina, trailer e cast."),("LIBRERIA","La sua playlist,","tutta in ordine."),("SOTTOTITOLI","Sottotitoli più grandi.","Proprio come piace al nonno."),("CANALI","Solo i canali","che guarda davvero.")],
   more=("E ALTRO ANCORA","Una sola app.","Ogni schermo Apple."), items=["iPhone, iPad e Apple TV","M3U e Xtream","Più playlist","Sincronizzate con iCloud","Zero pubblicità","Nessun account"],
   d5=("Basta pubblicità!","Facile così, nonno."), s6=("Zero pubblicità.","Solo la sua domenica."), rev=("Stessa playlist.","Finalmente facile."), end=("La tua playlist.","Zero pubblicità.","Gratis sull'App Store")),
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



import json
logo = Image.open("kn_logo.png").convert("RGBA").resize((300, 300), Image.LANCZOS); logo = rounded(logo, 66)
for lg, t in T.items():
    for i, ((k, l1, l2), scr) in enumerate(zip(t["f"], SCREENS), 1):
        im = bg(); d = ImageDraw.Draw(im); text_block(d, k, l1, l2, 120)
        dev = phone(scr); x = (W - dev.width) // 2; y = 1180 - dev.height // 2
        glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).rounded_rectangle((x, y, x + dev.width, y + dev.height), 80, fill=255)
        im.paste(Image.new("RGB", (W, H), (150, 90, 230)), (0, 0), glow.filter(ImageFilter.GaussianBlur(60)).point(lambda v: v * 0.5))
        im.paste(dev, (x, y), dev); im.save(f"ofeat_{lg}_{i:02d}.png")
    k, l1, l2 = t["more"]; im = bg(); d = ImageDraw.Draw(im); text_block(d, k, l1, l2, 320)
    fi = font(54, "SemiBold"); y = 680
    for it in t["items"]:
        tw = d.textlength(it, font=fi); x = (W - tw - 70) / 2
        d.ellipse((x, y + 14, x + 42, y + 56), fill=ACC); d.line((x + 11, y + 35, x + 19, y + 44, x + 32, y + 25), fill=BG, width=6)
        d.text((x + 70, y), it, font=fi, fill=WHITE); y += 118
    im.save(f"ofeat_{lg}_05.png")
    for name, lines, sub in ((f"o_reveal_{lg}.png", t["rev"], None), (f"o_endcard_{lg}.png", t["end"][:2], t["end"][2])):
        im = bg(); d = ImageDraw.Draw(im); im.paste(logo, ((W - 300) // 2, 560), logo)
        fk = font(64); d.text(((W - d.textlength("Kanalo", font=fk)) / 2, 890), "Kanalo", font=fk, fill=WHITE)
        y = 1040
        for txt, c in ((lines[0], WHITE), (lines[1], ACC)):
            ff = font(80)
            while d.textlength(txt, font=ff) > W - 100: ff = font(ff.size - 4)
            d.text(((W - d.textlength(txt, font=ff)) / 2, y), txt, font=ff, fill=c); y += 96
        if sub:
            fs = font(46, "SemiBold"); d.text(((W - d.textlength(sub, font=fs)) / 2, y + 50), sub, font=fs, fill=WHITE)
        im.save(name)
    gs, op = t["who"]
    spec = {"font": "Outfit-VF.ttf", "accent": "#B98AF0", "music": "kn_music3.mp3", "ambience": 0.35, "shots": [
        {"src": "o1.mp4", "dur": 4.4, "lines": list(t["s1"]), "accent_line": 1},
        {"src": "o2.mp4", "dur": 4.4, "lines": list(t["s2"]), "accent_line": 1},
        {"src": "o3.mp4", "dur": 4.8, "dialogue": [{"who": gs, "text": t["d3"][0], "at": 0.4, "to": 2.4}, {"who": op, "text": t["d3"][1], "at": 2.8}]},
        {"src": "o4.mp4", "dur": 4.8, "dialogue": [{"who": gs, "text": t["d4"][0], "at": 0.3, "to": 2.5}, {"who": op, "text": t["d4"][1], "at": 2.9}]},
        {"still": f"o_reveal_{lg}.png", "dur": 2.6, "zoom": 0.04}] +
        [{"still": f"ofeat_{lg}_{i:02d}.png", "dur": 2.7, "zoom": 0.045} for i in range(1, 6)] +
        [{"src": "o5.mp4", "dur": 4.8, "dialogue": [{"who": op, "text": t["d5"][0], "at": 0.4, "to": 2.4}, {"who": gs, "text": t["d5"][1], "at": 2.8}]},
         {"src": "o6.mp4", "dur": 4.4, "lines": list(t["s6"]), "accent_line": 1},
         {"still": f"o_endcard_{lg}.png", "dur": 3.6, "zoom": 0.03}]}
    json.dump(spec, open(f"opa_spec_{lg}.json", "w"), ensure_ascii=False, indent=1)
print("ok")
