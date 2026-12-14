"""Simple 'real app on a device + music' TikToks (style of the 313K video).
Usage: python3 device_demo.py OUT_DIR [id ...]
Only real Kanalo demo screens from ./assets (fictional content)."""
import os, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFilter
import kanalo_video as kv

W, H, FPS = 1080, 1920, 30
A = kv.ASSETS
A["iphone_gids"] = kv.load("iphone_gids.png")
# English UI for all posts (Mike, 16 Nov): use assets/en/* where available
for _n in ["atv_home", "atv_movies", "atv_gids", "as_movies", "as_manage", "as_subs", "iphone_gids"]:
    _p = os.path.join(kv.HERE, "assets", "en", _n + ".png")
    if os.path.exists(_p): A[_n] = Image.open(_p).convert("RGB")

VIDEOS = [
    dict(id="d1_bestscreen", dev="tv", screens=["atv_home", "atv_movies"], dur=8,
         hook="The IPTV player that fits\nyour best screen.", seed=11),
    dict(id="d2_zeroads", dev="phone", screens=["as_movies", "as_detail"], dur=8,
         hook="Your own playlist.\nZero ads.", seed=12),
    dict(id="d3_guide", dev="phone", screens=["iphone_gids"], scroll=True, dur=8,
         hook="A real TV guide\nfor your IPTV. Finally.", seed=13),
    dict(id="d4_detail", dev="phone", screens=["iphone_detail"], scroll=True, dur=8,
         hook="Every movie with poster,\ntrailer & cast.", seed=14),
    dict(id="d5_subs", dev="phone", screens=["as_subs"], dur=7,
         hook="Subtitles exactly\nhow you like them.", seed=15),
    dict(id="d6_manage", dev="phone", screens=["as_manage"], dur=7,
         hook="Hide the channels\nyou never watch.", seed=16),
    dict(id="d7_everywhere", dev="combo", screens=["atv_gids", "iphone_gids"], dur=8,
         hook="iPhone & Apple TV.\nOne app.", seed=17),
]


VIDEOS2 = [
    dict(id="e1_stoppaying", dev="tv", screens=["atv_movies", "atv_home"], dur=8,
         hook="STOP paying for an IPTV\nplayer full of ads.", seed=21),
    dict(id="e2_better", dev="tv", screens=["atv_gids", "atv_home"], dur=8,
         hook="Your IPTV deserves\na better player.", seed=22),
    dict(id="e3_movienight", dev="tv", screens=["atv_movies"], dur=7,
         hook="Movie night,\nsorted.", seed=23),
    dict(id="e4_noaccount", dev="phone", screens=["as_detail", "as_movies"], dur=8,
         hook="No account. No ads.\nJust your playlist.", seed=24),
    dict(id="e5_livetv", dev="tv", screens=["atv_home", "atv_gids"], dur=8,
         hook="Live TV that actually\nlooks good.", seed=25),
    dict(id="e6_stillpaying", dev="phone", screens=["as_movies", "as_subs"], dur=8,
         hook="Wait\u2026 you're still\nwatching ads?", seed=26),
    dict(id="e7_mike", dev="combo", screens=["atv_home", "as_movies"], dur=8,
         hook="I'm Mike. I built the\nIPTV player I wanted.", seed=27),
]

# Nov 18: variants of the 15.9K 'poster, trailer & cast' video, each with its own music style
VIDEOS3 = [
    dict(id="f1_posters", dev="phone", screens=["iphone_detail"], scroll=True, dur=8, music="lofi",
         hook="POV: your IPTV playlist\nfinally has posters.", seed=31),
    dict(id="f2_trailer", dev="combo", screens=["atv_movies", "iphone_detail"], dur=8, music="synthwave",
         hook="Trailer. Cast. Rating.\nFor every movie.", seed=32),
    dict(id="f3_library", dev="phone", screens=["as_movies", "iphone_detail"], dur=8, music="phonk",
         hook="Not a list of names.\nA real movie library.", seed=33),
    dict(id="f4_tv", dev="tv", screens=["atv_movies", "atv_home"], dur=8, music="afro",
         hook="Your IPTV movies,\nbut on the big screen.", seed=34),
]

# Dec 7: week of Dec 10-14, 11 s, own background colour + language per video, hook visible in frame 0 (cover)
VIDEOS4 = [
    dict(id="g01_de_posters", lang="de", dev="tv", screens=["atv_movies"], dur=11, music="synthwave", seed=401,
         bg=(20, 110, 120), hook="Deine Filme.\nEndlich mit Postern."),
    dict(id="g02_it_detail", lang="it", dev="phone", screens=["iphone_detail"], scroll=True, dur=11, music="lofi", seed=402,
         bg=(150, 30, 60), hook="Ogni film con locandina,\ntrailer e cast."),
    dict(id="g03_fr_guide", lang="fr", dev="combo", screens=["atv_gids", "iphone_gids"], dur=11, music="afro", seed=403,
         bg=(30, 60, 170), hook="Un vrai guide TV\npour ta playlist."),
    dict(id="g04_en_atvguide", lang="en", dev="tv", screens=["atv_gids"], dur=11, music="phonk", seed=404,
         bg=(190, 100, 20), hook="Live TV with a real guide.\nOn your Apple TV."),
    dict(id="g05_nl_gids", lang="nl", dev="phone", screens=["iphone_gids"], scroll=True, dur=11, music="synthwave", seed=405,
         bg=(20, 130, 70), hook="Eindelijk een echte\ntv-gids voor je IPTV."),
    dict(id="g06_de_manage", lang="de", dev="phone", screens=["as_manage"], dur=11, music="phonk", seed=406,
         bg=(170, 30, 140), hook="Sender, die du nie schaust?\nEinfach ausblenden."),
    dict(id="g07_es_bigscreen", lang="es", dev="tv", screens=["atv_movies", "atv_gids"], dur=11, music="afro", seed=407,
         bg=(80, 40, 190), hook="Tu IPTV en la tele grande.\nSin anuncios."),
    dict(id="g08_it_combo", lang="it", dev="combo", screens=["atv_movies", "iphone_detail"], dur=11, music="lofi", seed=408,
         bg=(10, 120, 160), hook="iPhone e Apple TV.\nUna sola app."),
    dict(id="g09_en_subs", lang="en", dev="phone", screens=["as_subs"], dur=11, music="lofi", seed=409,
         bg=(200, 60, 40), hook="Big subtitles.\nYour size. Your colour."),
    dict(id="g10_fr_movies", lang="fr", dev="phone", screens=["as_movies"], dur=11, music="synthwave", seed=410,
         bg=(170, 130, 20), hook="Ta soirée film,\nsans une seule pub."),
]
for _v in VIDEOS4: _v["hook0"] = True

# Dec 14: week of Dec 15-21, 11 s, language mix from installs (EN/FR 3, DE/IT/ES/NL 2)
VIDEOS5 = [
    dict(id="h01_fr_detail", lang="fr", dev="phone", screens=["iphone_detail"], scroll=True, dur=11, music="afro", seed=501,
         bg=(120, 30, 160), hook="Chaque film avec affiche,\nbande-annonce et casting."),
    dict(id="h02_en_movies", lang="en", dev="tv", screens=["atv_movies"], dur=11, music="lofi", seed=502,
         bg=(15, 90, 150), hook="Your IPTV movies.\nFinally with posters."),
    dict(id="h03_de_guide", lang="de", dev="combo", screens=["atv_gids", "iphone_gids"], dur=11, music="lofi", seed=503,
         bg=(160, 60, 20), hook="Ein echter TV-Guide.\nAuf iPhone und Apple TV."),
    dict(id="h04_it_subs", lang="it", dev="phone", screens=["as_subs"], dur=11, music="synthwave", seed=504,
         bg=(20, 120, 100), hook="Sottotitoli come\npiacciono a te."),
    dict(id="h05_es_detail", lang="es", dev="phone", screens=["iphone_detail"], scroll=True, dur=11, music="phonk", seed=505,
         bg=(170, 25, 50), hook="Cada peli con carátula,\ntráiler y reparto."),
    dict(id="h06_nl_movies", lang="nl", dev="tv", screens=["atv_movies", "atv_gids"], dur=11, music="afro", seed=506,
         bg=(40, 50, 140), hook="Je eigen playlist.\nOp het grote scherm."),
    dict(id="h07_en_manage", lang="en", dev="phone", screens=["as_manage"], dur=11, music="synthwave", seed=507,
         bg=(110, 140, 20), hook="1,000 channels?\nHide the ones you skip."),
    dict(id="h08_fr_atvguide", lang="fr", dev="tv", screens=["atv_gids"], dur=11, music="lofi", seed=508,
         bg=(180, 40, 110), hook="La TV en direct,\navec un vrai guide."),
    dict(id="h09_de_movies", lang="de", dev="phone", screens=["as_movies", "iphone_detail"], dur=11, music="afro", seed=509,
         bg=(25, 100, 60), hook="Keine Namensliste.\nEine echte Filmbibliothek."),
    dict(id="h10_it_guide", lang="it", dev="phone", screens=["iphone_gids"], scroll=True, dur=11, music="phonk", seed=510,
         bg=(200, 90, 30), hook="Una vera guida TV\nper la tua playlist."),
    dict(id="h11_es_combo", lang="es", dev="combo", screens=["atv_movies", "iphone_detail"], dur=11, music="lofi", seed=511,
         bg=(60, 30, 120), hook="iPhone y Apple TV.\nUna sola app."),
    dict(id="h12_nl_subs", lang="nl", dev="phone", screens=["as_subs"], dur=11, music="phonk", seed=512,
         bg=(10, 110, 170), hook="Ondertitels precies\nzoals jij wilt."),
    dict(id="h13_en_combo", lang="en", dev="combo", screens=["atv_gids", "iphone_gids"], dur=11, music="afro", seed=513,
         bg=(150, 20, 20), hook="Same playlist.\nEvery Apple screen."),
    dict(id="h14_fr_manage", lang="fr", dev="phone", screens=["as_manage"], dur=11, music="synthwave", seed=514,
         bg=(30, 130, 130), hook="1 000 chaînes ?\nCache celles que tu zappes."),
]
for _v in VIDEOS5: _v["hook0"] = True

FOOT = {"en": "Kanalo · free on the App Store", "fr": "Kanalo · gratuit sur l'App Store", "de": "Kanalo · gratis im App Store",
        "es": "Kanalo · gratis en la App Store", "it": "Kanalo · gratis sull'App Store", "nl": "Kanalo · gratis in de App Store"}

BGIMG = kv.glow_bg((110, 50, 200), cy=0.52, strength=0.75, r=1000).convert("RGB")
_BG = {}


def bg_for(v):
    c = v.get("bg")
    if not c: return BGIMG
    if c not in _BG: _BG[c] = kv.glow_bg(c, cy=0.52, strength=0.75, r=1000).convert("RGB")
    return _BG[c]


def shadow(img, box, r, blur=40, alpha=170):
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle(box, r, fill=alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    img.paste((0, 0, 0), (0, 0), sh)


def screen_content(src, sw, sh, scroll_k=None):
    """fit src to width sw; if taller, scroll (scroll_k 0..1) or top-align; if shorter, pad dark."""
    s = sw / src.width
    im = src.resize((sw, max(1, int(src.height * s))), Image.LANCZOS)
    if im.height >= sh:
        oy = int((im.height - sh) * (scroll_k if scroll_k is not None else 0))
        return im.crop((0, oy, sw, oy + sh))
    out = Image.new("RGB", (sw, sh), im.getpixel((sw // 2, im.height - 2)))
    out.paste(im, (0, 0))
    return out


def phone(img, cx, cy, sw, sh, content):
    bz = 16; r = 78
    box = (cx - sw // 2 - bz, cy - sh // 2 - bz, cx + sw // 2 + bz, cy + sh // 2 + bz)
    shadow(img, (box[0] + 10, box[1] + 30, box[2] + 10, box[3] + 30), r)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, r, fill=(28, 28, 32), outline=(90, 90, 100), width=3)
    m = Image.new("L", (sw, sh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, sw - 1, sh - 1], r - bz, fill=255)
    img.paste(content, (cx - sw // 2, cy - sh // 2), m)


def tvset(img, cx, cy, sw, sh, content):
    bz = 14; r = 18
    box = (cx - sw // 2 - bz, cy - sh // 2 - bz, cx + sw // 2 + bz, cy + sh // 2 + bz)
    shadow(img, (box[0], box[1] + 30, box[2], box[3] + 30), r)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, r, fill=(16, 16, 20), outline=(70, 70, 80), width=2)
    d.rounded_rectangle((cx - 70, box[3], cx + 70, box[3] + 50), 6, fill=(40, 40, 46))
    d.rounded_rectangle((cx - 190, box[3] + 46, cx + 190, box[3] + 60), 7, fill=(52, 52, 60))
    img.paste(content, (cx - sw // 2, cy - sh // 2))


def frame(v, t):
    d = v["dur"]; img = bg_for(v).copy()
    k_in = kv.ease(kv.prog(t, 0.0, 0.7))
    rise = int((1 - k_in) * 140)
    bob = int(math.sin(t * 1.6) * 8)
    scr = v["screens"]
    # which screen / crossfade
    def pick(sw, sh, scroll=False):
        if len(scr) == 1 or v["dev"] == "combo":
            return screen_content(A[scr[0]], sw, sh, kv.ease(kv.prog(t, 1.2, d - 1.2)) if scroll else None)
        sw_t = d * 0.5
        a = screen_content(A[scr[0]], sw, sh); b = screen_content(A[scr[1]], sw, sh)
        return Image.blend(a, b, kv.ease(kv.prog(t, sw_t - 0.25, sw_t + 0.25)))
    if v["dev"] == "tv":
        sw, sh = 980, int(980 * A[scr[0]].height / A[scr[0]].width)
        z = 1 + 0.05 * kv.prog(t, 0, d)
        c = pick(sw, sh)
        tvset(img, W // 2, 1000 + rise + bob, sw, sh, c)
    elif v["dev"] == "phone":
        sw, sh = 600, 1260
        phone(img, W // 2, 1110 + rise + bob, sw, sh, pick(sw, sh, v.get("scroll")))
    else:
        tw = 900; th = int(tw * A[scr[0]].height / A[scr[0]].width)
        tvset(img, W // 2 - 40, 820 + rise + bob, tw, th, screen_content(A[scr[0]], tw, th))
        k2 = kv.ease(kv.prog(t, 0.5, 1.3))
        sw, sh = 330, 700
        phone(img, W // 2 + 290, 1260 + int((1 - k2) * 900) - bob, sw, sh,
              screen_content(A[scr[1]], sw, sh, kv.ease(kv.prog(t, 1.5, d - 0.8))))
    # hook text
    ka = 1.0 if v.get("hook0") else kv.ease(kv.prog(t, 0.15, 0.6))
    lines = v["hook"].split("\n")
    for i, ln in enumerate(lines):
        kv.text(img, ln, W // 2, 205 + i * 92, 74, alpha=ka)
    # brand footer
    kf = kv.ease(kv.prog(t, 0.9, 1.5))
    lab = FOOT.get(v.get("lang", "en"), FOOT["en"]); tw = kv.F(40, "SemiBold").getlength(lab)
    x0 = int(W / 2 - (tw + 84) / 2)
    kv.logo(img, x0 + 32, 1815, 64, alpha=kf)
    kv.text(img, lab, x0 + 84, 1815, 40, alpha=kf, w="SemiBold", anchor="lm")
    return img


def render(v, out):
    n = int(v["dur"] * FPS)
    tmp = os.path.join(out, v["id"] + "_v.mp4")
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "17", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(v, i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    mus = os.path.join(out, v["id"] + "_m.wav")
    if v.get("music"):
        subprocess.run([sys.executable, os.path.join(kv.HERE, "music_styles.py"), v["music"], mus, str(v["dur"] + 1), str(v["seed"])],
                       check=True, stdout=subprocess.DEVNULL)
    else:
        subprocess.run([sys.executable, os.path.join(kv.HERE, "house_music.py"), mus, str(v["dur"] + 1), str(v["seed"])], check=True,
                       stdout=subprocess.DEVNULL)
    final = os.path.join(out, v["id"] + ".mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tmp, "-i", mus, "-map", "0:v", "-map", "1:a",
                    "-af", f"afade=in:d=0.3,afade=out:st={v['dur'] - 0.8}:d=0.8", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", final], check=True)
    os.remove(tmp); os.remove(mus)
    return final


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    ids = sys.argv[2:]
    for v in VIDEOS + VIDEOS2 + VIDEOS3 + VIDEOS4 + VIDEOS5:
        if ids and v["id"] not in ids: continue
        if "preview" in ids:
            pass
        print(render(v, out))
