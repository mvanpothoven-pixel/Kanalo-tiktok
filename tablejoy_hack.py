"""TableJoy news-reaction reel: the reservation-system hack (Het Parool screenshot) → 'oh no' → drop → TableJoy.

Usage: python3 tablejoy_hack.py OUT.mp4 [silent]
Edit CONFIG below once the brand assets and the security facts are confirmed. While CONFIG["concept"] is True every
TableJoy frame carries a CONCEPT stamp so a draft can't go online by accident.
Music and sound effects are synthesised (datalek.py / house_music.py); add platform audio to the silent version.
"""
import os, sys, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import kanalo_video as kv
import chat_breakup as cb
import datalek as dl
import house2

dl.hm = house2   # punchier house after the drop (same make(path, dur, seed) signature)

CONFIG = dict(
    concept=False,                                  # True puts a CONCEPT stamp on every Tablejoy frame
    # Points answer the hack in the article (fake WhatsApp deposit requests to guests, leaked guest data)
    # and are each backed by tablejoy.app (home page, privacy policy, switching page) — no invented claims.
    headline=("Je gasten", "verdienen beter."),
    checks=[
        # answers the fake €200 deposit messages
        ("Aanbetaling in je eigen widget.", "Je gast betaalt bij het boeken, op jouw site."),
        ("Berichten in jouw huisstijl.", "Bevestigingen en herinneringen die gasten herkennen."),
        ("Geen boekingspagina van een ander.", "Gasten reserveren rechtstreeks bij jou."),
        # answers the leaked guest data
        ("Jij blijft eigenaar van je gasten.", "Wij verwerken hun gegevens alleen namens jou."),
        ("Nooit verkocht of gedeeld.", "Niet aan advertentienetwerken of databrokers."),
        ("Geen tracking.", "Geen cookies van derden, geen advertentie-SDK's."),
        ("Wachtwoorden versleuteld.", "Opgeslagen als hash, nooit leesbaar."),
        # answers 'who do I call when it goes wrong'
        ("Een team dat je kent.", "Bel, mail of app. Meestal binnen een werkdag antwoord."),
    ],
    switch=("Overstappen?", "30 dagen gratis.", "Wij zetten je reserveringen en gasten over.", "Geen opstartkosten, maandelijks opzegbaar."),
    source="Bron: Het Parool, 2 december 2026",
)

# Tablejoy house style (from tablejoy.app): cream, deep green, gold; Outfit for headings, Figtree for text
GREEN, GOLD, CREAM, CREAM2, INK2 = (8, 62, 44), (208, 164, 58), (251, 247, 235), (242, 234, 219), (88, 104, 96)
FDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "tablejoy")
_tf = {}
def TF(family, size, wght):
    k = (family, size, wght)
    if k not in _tf:
        f = ImageFont.truetype(os.path.join(FDIR, "fonts", f"{family}-VF.ttf"), size)
        f.set_variation_by_axes([wght]); _tf[k] = f
    return _tf[k]

LOGO = Image.open(os.path.join(FDIR, "logo.png")).convert("RGBA")


def logo_on(dark, height):
    lg = LOGO.resize((int(LOGO.width * height / LOGO.height), height), Image.LANCZOS)
    if dark:   # deep-green letters become cream on the green background
        px = np.array(lg); green = (px[..., 1] < 110) & (px[..., 3] > 0) & (px[..., 0] < 90)
        px[green, 0], px[green, 1], px[green, 2] = CREAM; lg = Image.fromarray(px)
    return lg


def tx(img, s, xy, font, fill, alpha=1.0, anchor="la", italic=False):
    if alpha <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text(xy, s, font=font, fill=tuple(fill) + (int(255 * alpha),), anchor=anchor)
    if italic:   # Outfit has no italic: shear like the brand's slanted accent words
        yc = xy[1] + (font.size * 0.75 if anchor[1] in 'at' else 0)
        lay = lay.transform(lay.size, Image.AFFINE, (1, 0.2, -0.2 * yc, 0, 1, 0), resample=Image.BICUBIC)
    img.paste(lay, (0, 0), lay)


def top_bar(img, dark, alpha=1.0):
    lg = logo_on(dark, 64); lg2 = lg.copy(); lg2.putalpha(lg.split()[3].point(lambda v: int(v * alpha)))
    img.paste(lg2, (72, 250), lg2)
    col = CREAM if dark else GREEN
    f = TF("Figtree", 26, 600); label = "M O R E   J O Y ,   L E S S   C H A O S"
    d = ImageDraw.Draw(img); w = d.textlength(label, font=f)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl_ = ImageDraw.Draw(lay)
    dl_.line([(W - 72 - w - 90, 282), (W - 72 - w - 24, 282)], fill=GOLD + (int(255 * alpha),), width=3)
    dl_.text((W - 72, 282), label, font=f, fill=tuple(col) + (int(255 * alpha),), anchor="rm")
    img.paste(lay, (0, 0), lay)


def pill(img, cx, cy, s="tablejoy.app", alpha=1.0):
    f = TF("Figtree", 34, 700); d = ImageDraw.Draw(img); w = d.textlength(s, font=f)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle([cx - w / 2 - 34, cy - 34, cx + w / 2 + 34, cy + 34], 34, fill=GOLD + (int(255 * alpha),))
    dd.text((cx, cy), s, font=f, fill=GREEN + (int(255 * alpha),), anchor="mm"); img.paste(lay, (0, 0), lay)


W, H, FPS = 1080, 1920, 30
BOOM, SWITCH, END, DUR = 7.8, 16.0, 18.6, 21.2
T_S2, T_SCAM, T_OH, T_WAIT = 2.8, 5.2, 5.8, 7.0     # slide 2 (names), fake message, oh no, wait
SHOT2 = Image.open(os.path.join(kv.HERE, "assets", "tablejoy", "parool_namen.png")).convert("RGB")
CROP2 = (0, 421, SHOT2.width, 421 + SHOT2.width * 16 // 9)   # full 9:16 frame; names land above the caption zone
_k = SHOT2.width / 920                               # boxes measured on a 920-px-wide view
NAMES = [tuple(int(v * _k) for v in b) for b in [(505, 1385, 737, 1432), (37, 1443, 260, 1492), (272, 1443, 442, 1492), (504, 1443, 700, 1492)]]
SHOT = Image.open(os.path.join(kv.HERE, "assets", "tablejoy", "parool_kop.png")).convert("RGB")
# crop: masthead → end of the intro paragraph (source px), drop the status bar and app chrome
CROP = (0, 150, SHOT.width, 150 + SHOT.width * 16 // 9)       # full 9:16 frame from just below the status bar
HL = (48, 1088, 917, 1290)          # "200 euro vooruit te betalen" in source px


def stamp(img):
    if not CONFIG["concept"]: return img
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W / 2, H / 2), "CONCEPT", font=kv.F(230, "Black") if True else None, fill=(208, 164, 58, 70), anchor="mm")
    lay = lay.rotate(28, resample=Image.BICUBIC)
    img.paste(lay, (0, 0), lay); return img


def slide1(t, shake=0.0):
    img = Image.new("RGB", (W, H), (245, 245, 243))
    src = SHOT.crop(CROP); sc0 = W / src.width
    # slow push-in towards the €200 line
    z = 1.0   # full width, no side crop; the push is vertical
    hx = (HL[0] + HL[2]) / 2; hy = (HL[1] + HL[3]) / 2 - CROP[1]
    sc = sc0 * z
    im = src.resize((int(src.width * sc), int(src.height * sc)), Image.LANCZOS)
    fx, fy = hx * sc, hy * sc
    tx = W / 2 - fx; ty = 900 - fy
    x0 = shake
    y_rest = (H - src.height * sc0) / 2
    yy = 0   # the screenshot fills the frame; no push (it would open a gap)
    img.paste(im, (int(x0), int(yy)))
    # red marker circle around the €200 line
    if t > 1.0:
        a = kv.ease(kv.prog(t, 1.0, 1.5))
        bx0, by0 = x0 + HL[0] * sc - 18, yy + (HL[1] - CROP[1]) * sc - 14
        bx1, by1 = x0 + HL[2] * sc + 18, yy + (HL[3] - CROP[1]) * sc + 14
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([bx0, by0, bx1, by1], 40, outline=(230, 30, 30, int(255 * a)), width=12)
        img.paste(lay, (0, 0), lay)
    # source credit
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([40, 240, 40 + d.textlength(CONFIG["source"], font=kv.F(34, "Medium")) + 40, 300], 14, fill=(0, 0, 0, 160))
    d.text((60, 270), CONFIG["source"], font=kv.F(34, "Medium"), fill=(255, 255, 255, 235), anchor="lm")
    img.paste(lay, (0, 0), lay)
    return img


def credit(img):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([40, 240, 40 + d.textlength(CONFIG["source"], font=kv.F(34, "Medium")) + 40, 300], 14, fill=(0, 0, 0, 160))
    d.text((60, 270), CONFIG["source"], font=kv.F(34, "Medium"), fill=(255, 255, 255, 235), anchor="lm")
    img.paste(lay, (0, 0), lay)


def slide2(t, shake=0.0):
    img = Image.new("RGB", (W, H), (245, 245, 243))
    src = SHOT2.crop(CROP2); sc = W / src.width
    im = src.resize((W, int(src.height * sc)), Image.LANCZOS); y0 = 0
    img.paste(im, (int(shake), y0))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, (x0, y_0, x1, y_1) in enumerate(NAMES):
        a = kv.ease(kv.prog(t, T_S2 + 0.7 + i * 0.35, T_S2 + 0.85 + i * 0.35))
        if a <= 0: continue
        d.rounded_rectangle([x0 * sc - 8 + shake, y0 + (y_1 - CROP2[1]) * sc - 4, x1 * sc + 8 + shake, y0 + (y_1 - CROP2[1]) * sc + 6], 4, fill=(230, 30, 30, int(255 * a)))
        d.rounded_rectangle([x0 * sc - 12 + shake, y0 + (y_0 - CROP2[1]) * sc - 8, x1 * sc + 12 + shake, y0 + (y_1 - CROP2[1]) * sc + 10], 16, outline=(230, 30, 30, int(255 * a)), width=7)
    img.paste(lay, (0, 0), lay)
    credit(img); return img


def act1(t):
    shake = np.sin(t * 55) * 10 * max(0, 1 - (t - T_OH) / 1.6) if t > T_OH else 0.0
    if t < T_S2:
        img = slide1(t, shake)
    else:
        p = kv.ease(kv.prog(t, T_S2, T_S2 + 0.35))
        img = slide1(T_S2, 0) if p < 1 else None
        two = slide2(t, shake)
        if img is None: img = two
        else: img.paste(two.crop((0, 0, int(W * p) or 1, H)), (int(W * (1 - p)), 0))
    if t > T_SCAM:
        q = kv.back(kv.prog(t, T_SCAM, T_SCAM + 0.3))
        dl.paste_rot(img, dl.SCAM, W / 2 - 20 + shake, 470, sc=0.85 + 0.15 * q, alpha=kv.ease(kv.prog(t, T_SCAM, T_SCAM + 0.2)))
    if t > T_OH:
        a = kv.ease(kv.prog(t, T_OH, T_OH + 0.25)); zz = 0.6 + 0.4 * kv.back(kv.prog(t, T_OH, T_OH + 0.35))
        img = Image.blend(img, Image.new("RGB", (W, H), (40, 0, 0)), 0.72 * a)
        emo = cb.emoji_img("😬", int(240 * zz)); img.paste(emo, (int(W / 2 - emo.width / 2 + shake), int(900 - emo.height / 2)), emo)
        dl.rich_center(img, "Oh nee. Oh nee. Oh nee nee nee.", 1090, 62, alpha=a)
    if t > T_WAIT:
        a = kv.ease(kv.prog(t, T_WAIT, T_WAIT + 0.4))
        img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.6 * a)
        dl.rich_center(img, "Wacht even…", H / 2 - 30, 84, alpha=a)
    return img


def act2(t):
    img = Image.new("RGB", (W, H), CREAM); u = t - BOOM
    top_bar(img, False, alpha=kv.ease(kv.prog(u, 0.0, 0.3)))
    l1, l2 = CONFIG["headline"]
    tx(img, l1, (72, 350), TF("Outfit", 92, 600), GREEN, alpha=kv.ease(kv.prog(u, 0.05, 0.3)))
    tx(img, l2, (72, 458), TF("Outfit", 92, 600), GOLD, alpha=kv.ease(kv.prog(u, 0.2, 0.45)), italic=True)
    for i, (title, sub) in enumerate(CONFIG["checks"]):
        t0 = 0.8 + i * 0.5; a = kv.ease(kv.prog(u, t0, t0 + 0.25)); dx = (1 - kv.ease(kv.prog(u, t0, t0 + 0.35))) * 60
        if a <= 0: continue
        y = 600 + i * 110
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x = 72 + dx
        d.rounded_rectangle([x, y, x + 70, y + 70], 18, fill=GREEN + (int(255 * a),))
        d.line([(x + 20, y + 37), (x + 31, y + 48), (x + 51, y + 24)], fill=CREAM + (int(255 * a),), width=6, joint="curve")
        d.text((x + 96, y + 2), title, font=TF("Outfit", 40, 600), fill=GREEN + (int(255 * a),), anchor="la")
        d.text((x + 96, y + 52), sub, font=TF("Figtree", 27, 400), fill=INK2 + (int(255 * a),), anchor="la")
        img.paste(lay, (0, 0), lay)
    tx(img, "Bron: tablejoy.app", (72, 1462), TF("Figtree", 26, 500), INK2, alpha=0.8 * kv.ease(kv.prog(u, 4.6, 5.0)))
    if u < 0.3: img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.9 * (1 - u / 0.3))
    return stamp(img)


def act3(t):
    img = Image.new("RGB", (W, H), GREEN); u = t - SWITCH
    top_bar(img, True)
    a, b, c, d2 = CONFIG["switch"]
    tx(img, a, (72, 700), TF("Outfit", 112, 600), CREAM, alpha=kv.ease(kv.prog(u, 0, 0.25)))
    tx(img, b, (72, 840), TF("Outfit", 112, 600), GOLD, alpha=kv.ease(kv.prog(u, 0.3, 0.55)), italic=True)
    tx(img, c, (72, 1050), TF("Figtree", 44, 500), CREAM2, alpha=kv.ease(kv.prog(u, 0.9, 1.2)))
    tx(img, d2, (72, 1120), TF("Figtree", 44, 500), CREAM2, alpha=kv.ease(kv.prog(u, 1.2, 1.5)))
    pill(img, 72 + 160, 1290, alpha=kv.ease(kv.prog(u, 1.5, 1.8)))
    return stamp(img)


def endcard():
    img = Image.new("RGB", (W, H), GREEN)
    lg = logo_on(True, 190); img.paste(lg, (W // 2 - lg.width // 2, 640), lg)
    tx(img, "More joy,", (W / 2, 940), TF("Outfit", 104, 600), CREAM, anchor="mm")
    tx(img, "less chaos.", (W / 2 - 10, 1060), TF("Outfit", 104, 600), GOLD, anchor="mm", italic=True)
    tx(img, "Minder gedoe met reserveringen, meer tijd voor je gasten.", (W / 2, 1180), TF("Figtree", 34, 400), CREAM2, anchor="mm")
    pill(img, W / 2, 1330)
    return stamp(img)


END_IMG = None


def frame(t):
    global END_IMG
    if t < BOOM: return act1(t)
    if t < SWITCH: return act2(t)
    if t < END: return act3(t)
    if END_IMG is None: END_IMG = endcard()
    return END_IMG


# ---------- sound: an off-key, squeaky recorder from the first frame (own melody, not a cover) ----------
SR = dl.SR


def recorder_note(f, dur, cents, squeak, rng):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f * 2 ** (cents / 1200)
    wob = 1 + 0.012 * np.sin(2 * np.pi * 5.2 * t + rng.random() * 6) + 0.006 * np.sin(2 * np.pi * 0.7 * t)
    if squeak:   # overblown crack on the attack
        wob = wob * np.where(t < 0.09, 2.0, 1.0)
    ph = 2 * np.pi * np.cumsum(f * wob) / SR
    tone = np.sin(ph) + 0.18 * np.sin(3 * ph) + 0.06 * np.sin(5 * ph)
    breath = dl.np.convolve(rng.standard_normal(n), np.ones(6) / 6, "same") * 0.12
    chiff = rng.standard_normal(n) * np.exp(-t * 60) * 0.35
    env = np.minimum(1, t * 25) * np.minimum(1, (dur - t) * 10)
    return (tone + breath + chiff) * env


def ugly_recorder(total):
    rng = np.random.default_rng(4)
    # (MIDI note, length s, cents off, squeak)
    notes = [(69, 0.55, -30, False), (72, 0.55, 40, True), (71, 0.45, -45, False), (69, 0.7, 25, False),
             (64, 0.9, -35, True), (65, 0.45, 50, False), (64, 0.45, -20, False), (62, 0.45, 35, False),
             (59, 1.3, -60, True)]
    out = np.zeros(int(total * SR)); at = 0.05
    for m, d, c, sq in notes:
        d = d * (total - 0.2) / 5.85
        x = recorder_note(440 * 2 ** ((m - 69) / 12), d * 0.95, c, sq, rng)
        s0 = int(at * SR); e = min(len(out), s0 + len(x)); out[s0:e] += x[:e - s0]; at += d
    return out * 0.38


def soundtrack(tmp, silent):
    fx = np.zeros(int(DUR * SR))
    if not silent: dl.add(fx, ugly_recorder(BOOM - 0.1), 0.0, 1.0)
    dl.add(fx, dl.whoosh(0.35), T_S2 - 0.1, 0.6); dl.add(fx, dl.pop(), T_SCAM, 0.9)
    for i in range(4): dl.add(fx, dl.pop(), T_S2 + 0.7 + i * 0.35, 0.6)
    dl.add(fx, dl.whoosh(0.55), BOOM - 0.55, 0.9); dl.add(fx, dl.boom(), BOOM, 0.8)
    for i in range(len(CONFIG['checks'])): dl.add(fx, dl.pop(), BOOM + 0.8 + i * 0.5, 0.6)
    dl.add(fx, dl.boom() * 0.5, SWITCH + 0.3, 0.6)
    dl.write(f"{tmp}/fx.wav", fx)
    if silent: return [f"{tmp}/fx.wav"]
    house2.make(f"{tmp}/house.wav", DUR - BOOM, seed=11)
    return [f"{tmp}/fx.wav", f"{tmp}/house.wav"]


def main(out, silent=False):
    tmp = tempfile.mkdtemp()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", f"{tmp}/v.mp4"], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    aud = soundtrack(tmp, silent)
    if silent:
        fc = "[1]alimiter=limit=0.89,afade=t=out:st=%.2f:d=0.5[a]" % (DUR - 0.5); ins = ["-i", aud[0]]
    else:
        fc = ("[1]volume=1.0[f];[2]adelay=%d|%d,volume=0.5[m];[f][m]amix=inputs=2:normalize=0,alimiter=limit=0.89,afade=t=out:st=%.2f:d=0.6[a]"
              % (BOOM * 1000, BOOM * 1000, DUR - 0.6)); ins = ["-i", aud[0], "-i", aud[1]]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/v.mp4", *ins, "-filter_complex", fc,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out, DUR)


if __name__ == "__main__":
    main(sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == "silent")
