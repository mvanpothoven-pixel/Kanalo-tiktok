"""TableJoy news-reaction reel: the reservation-system hack (Het Parool screenshot) → 'oh no' → drop → TableJoy.

Usage: python3 tablejoy_hack.py OUT.mp4 [silent]
Edit CONFIG below once the brand assets and the security facts are confirmed. While CONFIG["concept"] is True every
TableJoy frame carries a CONCEPT stamp so a draft can't go online by accident.
Music and sound effects are synthesised (datalek.py / house_music.py); add platform audio to the silent version.
"""
import os, sys, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw
import kanalo_video as kv
import chat_breakup as cb
import datalek as dl

CONFIG = dict(
    concept=True,                                   # set False only with confirmed facts + real logo
    name="TableJoy",
    color=(32, 160, 120),                           # placeholder brand colour
    logo=None,                                      # e.g. "assets/tablejoy/logo.png"
    headline=("Bij TableJoy", "zijn je gasten veilig."),
    checks=[                                        # VOORBEELD — replace with facts TableJoy can prove
        "Nooit betaallinks via WhatsApp",
        "Inloggen met tweestapsverificatie",
        "Gastgegevens versleuteld in de EU",
        "AVG-proof, jij houdt de regie",
    ],
    switch=("Overstappen?", "Gratis.", "Wij zetten je reserveringen over."),
    end_line="Reserveren zonder zorgen.",
    source="Bron: Het Parool, 2 december 2026",
)

W, H, FPS = 1080, 1920, 30
BOOM, SWITCH, END, DUR = 5.6, 12.2, 14.8, 17.4
SHOT = Image.open(os.path.join(kv.HERE, "assets", "tablejoy", "parool_kop.png")).convert("RGB")
# crop: masthead → end of the intro paragraph (source px), drop the status bar and app chrome
CROP = (0, 200, SHOT.width, 1940)
HL = (48, 1088, 917, 1290)          # "200 euro vooruit te betalen" in source px


def brand_bg():
    c = CONFIG["color"]
    return kv.glow_bg(tuple(int(v * 0.75) for v in c), cy=0.4, strength=0.55)


BG2 = brand_bg()


def stamp(img):
    if not CONFIG["concept"]: return img
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W / 2, H / 2), "CONCEPT", font=kv.F(230, "Black") if True else None, fill=(255, 255, 255, 46), anchor="mm")
    lay = lay.rotate(28, resample=Image.BICUBIC)
    img.paste(lay, (0, 0), lay); return img


def act1(t):
    shake = np.sin(t * 55) * 10 * max(0, 1 - (t - 3.0) / 1.6) if t > 3.0 else 0.0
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
    yy = y_rest + (min(y_rest, ty) - y_rest) * 0.6 * kv.ease(kv.prog(t, 0.6, 2.6))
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
    d.rounded_rectangle([40, H - 120, 40 + d.textlength(CONFIG["source"], font=kv.F(34, "Medium")) + 40, H - 60], 14, fill=(0, 0, 0, 150))
    d.text((60, H - 90), CONFIG["source"], font=kv.F(34, "Medium"), fill=(255, 255, 255, 230), anchor="lm")
    img.paste(lay, (0, 0), lay)
    if t > 1.9:
        q = kv.back(kv.prog(t, 1.9, 2.2))
        dl.paste_rot(img, dl.SCAM, W / 2 - 20 + shake, 1430, sc=0.85 + 0.15 * q, alpha=kv.ease(kv.prog(t, 1.9, 2.1)))
    if t > 3.0:
        a = kv.ease(kv.prog(t, 3.0, 3.25)); zz = 0.6 + 0.4 * kv.back(kv.prog(t, 3.0, 3.35))
        dim = Image.new("RGB", (W, H), (40, 0, 0)); img = Image.blend(img, dim, 0.72 * a)
        emo = cb.emoji_img("😬", int(240 * zz)); img.paste(emo, (int(W / 2 - emo.width / 2 + shake), int(560 - emo.height / 2)), emo)
        dl.rich_center(img, "Oh nee. Oh nee. Oh nee nee nee.", 760, 62, alpha=a)
    if t > 4.6:
        a = kv.ease(kv.prog(t, 4.6, 5.0))
        img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.6 * a)
        dl.rich_center(img, "Wacht even…", H / 2 - 30, 84, alpha=a)
    return img


def logo_block(img, cy, size, alpha=1.0):
    if CONFIG["logo"]:
        lg = Image.open(os.path.join(kv.HERE, CONFIG["logo"])).convert("RGBA")
        lg.thumbnail((size * 3, size)); lg.putalpha(lg.split()[3].point(lambda v: int(v * alpha)))
        img.paste(lg, (int(W / 2 - lg.width / 2), int(cy - lg.height / 2)), lg)
    else:
        kv.text(img, CONFIG["name"], W / 2, cy, int(size * 0.62), alpha=alpha)


def act2(t):
    img = BG2.copy(); u = t - BOOM
    l1, l2 = CONFIG["headline"]
    kv.text(img, l1, W / 2, 300, 76, alpha=kv.ease(kv.prog(u, 0.0, 0.2)))
    kv.text(img, l2, W / 2, 400, 86, fill=(255, 255, 255), alpha=kv.ease(kv.prog(u, 0.1, 0.3)))
    for i, s in enumerate(CONFIG["checks"]):
        t0 = 0.9 + i * 0.75; a = kv.ease(kv.prog(u, t0, t0 + 0.2)); x = 110 + (1 - kv.back(kv.prog(u, t0, t0 + 0.3))) * 80
        if a <= 0: continue
        y = 600 + i * 130
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse([x, y - 36, x + 72, y + 36], fill=(255, 255, 255, int(255 * a)))
        c = CONFIG["color"]
        d.line([(x + 19, y), (x + 32, y + 14), (x + 55, y - 15)], fill=tuple(c) + (int(255 * a),), width=10)
        d.text((x + 104, y), s, font=kv.F(52, "Bold"), fill=(255, 255, 255, int(255 * a)), anchor="lm")
        img.paste(lay, (0, 0), lay)
    logo_block(img, 1500, 180, alpha=kv.ease(kv.prog(u, 3.8, 4.3)))
    if u < 0.3: img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.9 * (1 - u / 0.3))
    return stamp(img)


def act3(t):
    img = BG2.copy(); u = t - SWITCH
    a, b, c = CONFIG["switch"]
    kv.text(img, a, W / 2, 720, 92, alpha=kv.ease(kv.prog(u, 0, 0.25)))
    p = kv.back(kv.prog(u, 0.3, 0.6))
    kv.text(img, b, W / 2, 880, int(150 * (0.7 + 0.3 * p)), alpha=kv.ease(kv.prog(u, 0.3, 0.45)))
    kv.text(img, c, W / 2, 1060, 52, w="Medium", alpha=kv.ease(kv.prog(u, 0.9, 1.2)))
    return stamp(img)


def endcard():
    img = BG2.copy()
    logo_block(img, 820, 260)
    kv.text(img, CONFIG["end_line"], W / 2, 1040, 58, w="Medium")
    return stamp(img)


END_IMG = None


def frame(t):
    global END_IMG
    if t < BOOM: return act1(t)
    if t < SWITCH: return act2(t)
    if t < END: return act3(t)
    if END_IMG is None: END_IMG = endcard()
    return END_IMG


def main(out, silent=False):
    tmp = tempfile.mkdtemp()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", f"{tmp}/v.mp4"], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    aud = dl.soundtrack(tmp, silent)
    if silent:
        fc = "[1]alimiter=limit=0.89,afade=t=out:st=%.2f:d=0.5[a]" % (DUR - 0.5); ins = ["-i", aud[0]]
    else:
        fc = ("[1]volume=1.0[f];[2]adelay=%d|%d,volume=0.6[m];[f][m]amix=inputs=2:normalize=0,alimiter=limit=0.89,afade=t=out:st=%.2f:d=0.6[a]"
              % (BOOM * 1000, BOOM * 1000, DUR - 0.6)); ins = ["-i", aud[0], "-i", aud[1]]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/v.mp4", *ins, "-filter_complex", fc,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out, DUR)


if __name__ == "__main__":
    main(sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == "silent")
