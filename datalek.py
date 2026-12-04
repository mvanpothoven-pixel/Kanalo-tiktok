"""'Datalek? Bij Kanalo valt er niks te lekken' — news-reaction reel (1080x1920, 30fps).

Act 1 (oh no): a generic news card about the reservation-system hack + a fake €200 payment message,
sad descending 'wah wah' melody. Act 2 (boom): bass drop, flash, Kanalo privacy facts, free switch, end card.
No outlet branding, no company names, no real links; all music and sounds are synthesised here.
Usage: python3 datalek.py OUT.mp4 [silent]   (silent = sound effects only, no music)
"""
import os, sys, subprocess, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import kanalo_video as kv
import chat_breakup as cb
import house_music as hm

W, H, FPS = 1080, 1920, 30
BOOM = 5.6          # the drop
SWITCH = 12.2       # "Overstappen? Gratis."
END = 14.8          # end card
DUR = 17.4

RED_BG = kv.glow_bg((120, 18, 18), cy=0.45, strength=0.6)
BRAND_BG = kv.BGS["brand"]
PHONE = Image.open(os.path.join(kv.HERE, "overlays", "phone_gids_nl.png")).convert("RGBA")
ENDCARD = Image.open(os.path.join(kv.HERE, "overlays", "end_nl.png")).convert("RGB")

CHECKS = ["Geen account nodig", "Geen e-mail of telefoonnummer", "Je login blijft op je eigen toestel", "Geen reclame, geen ad-trackers"]


def news_card():
    w, h = 940, 520
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w, h], 36, fill=(250, 250, 248))
    d.rounded_rectangle([48, 46, 250, 104], 12, fill=(214, 40, 40))
    d.text((149, 75), "NIEUWS", font=kv.F(36, "Bold"), fill="white", anchor="mm")
    d.text((272, 75), "vandaag", font=kv.F(34, "Medium"), fill=(120, 120, 128), anchor="lm")
    f = kv.F(66, "Bold"); y = 150
    for line in ["Hack bij reserverings-", "systeem van restaurants"]:
        d.text((48, y), line, font=f, fill=(18, 18, 22), anchor="la"); y += 80
    f2 = kv.F(42, "Medium"); y += 24
    for line in ["Gasten krijgen nepverzoek:", "„betaal €200 vooruit”"]:
        d.text((48, y), line, font=f2, fill=(70, 70, 78), anchor="la"); y += 56
    return im


def scam_bubble():
    w = 860; im = Image.new("RGBA", (w + 20, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 0, w + 20, 300], 40, fill=(38, 38, 41))
    d.polygon([(50, 260), (2, 300), (80, 296)], fill=(38, 38, 41))
    f = kv.F(48, "Regular")
    cb.draw_rich(im, (62, 78), "Hoi! Je reservering voor", f, 48, (255, 255, 255))
    cb.draw_rich(im, (62, 140), "vrijdag staat klaar.", f, 48, (255, 255, 255))
    cb.draw_rich(im, (62, 202), "Betaal eerst €200 aanbetaling:", f, 48, (255, 255, 255))
    d.rounded_rectangle([62, 226, 400, 280], 14, fill=(10, 132, 255))
    d.text((231, 253), "Nu betalen", font=kv.F(36, "Bold"), fill="white", anchor="mm")
    return im


NEWS = news_card(); SCAM = scam_bubble()


def paste_rot(img, im, cx, cy, ang=0.0, sc=1.0, alpha=1.0):
    if alpha <= 0: return
    if sc != 1: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    if ang: im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    img.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def rich_center(img, s, cy, size, fill=(255, 255, 255), alpha=1.0, w="Bold"):
    if alpha <= 0: return
    f = kv.F(size, w); tw = cb.text_w(s, f, size)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cb.draw_rich(lay, ((W - tw) / 2, cy + size * 0.35), s, f, size, tuple(fill) + (255,))
    if alpha < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * alpha)))
    img.paste(lay, (0, 0), lay)


def act1(t):
    shake = 0.0
    if t > 3.0: shake = np.sin(t * 55) * 10 * max(0, 1 - (t - 3.0) / 1.6)
    img = RED_BG.copy()
    # cover line, visible from frame 0
    rich_center(img, "Je reserveert alleen een tafeltje…", 250, 58)
    sc = 1.04 - 0.04 * kv.ease(kv.prog(t, 0.0, 0.5))
    paste_rot(img, NEWS, W / 2 + shake, 630, ang=(-2 if t > 3.0 else 0), sc=sc)
    if t > 1.7:
        q = kv.back(kv.prog(t, 1.7, 2.0))
        paste_rot(img, SCAM, W / 2 - 30 + shake, 1120, sc=0.85 + 0.15 * q, alpha=kv.ease(kv.prog(t, 1.7, 1.9)))
    if t > 3.0:
        a = kv.ease(kv.prog(t, 3.0, 3.25)); z = 0.6 + 0.4 * kv.back(kv.prog(t, 3.0, 3.35))
        emo = cb.emoji_img("😬", int(220 * z)); img.paste(emo, (int(W / 2 - emo.width / 2 + shake), int(1470 - emo.height / 2)), emo)
        rich_center(img, "Oh nee. Oh nee. Oh nee nee nee.", 1680, 60, alpha=a)
    if t > 4.6:   # dim + "wacht…"
        a = kv.ease(kv.prog(t, 4.6, 5.0))
        img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.55 * a)
        rich_center(img, "Wacht even…", H / 2 - 30, 84, alpha=a)
    return img


def act2(t):
    img = BRAND_BG.copy()
    u = t - BOOM
    # flash on the drop
    zoom = 1 + 0.06 * max(0, 1 - u / 0.35)
    kv.text(img, "Bij Kanalo valt er", W / 2, 300, 76, alpha=kv.ease(kv.prog(u, 0.0, 0.2)))
    kv.text(img, "niks te lekken.", W / 2, 400, 96 if zoom == 1 else int(96 * zoom), grad=True, alpha=kv.ease(kv.prog(u, 0.1, 0.3)))
    for i, s in enumerate(CHECKS):
        t0 = 0.9 + i * 0.75; a = kv.ease(kv.prog(u, t0, t0 + 0.2)); x = 120 + (1 - kv.back(kv.prog(u, t0, t0 + 0.3))) * 80
        if a <= 0: continue
        y = 580 + i * 118
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse([x, y - 34, x + 68, y + 34], fill=(70, 220, 140, int(255 * a)))
        d.line([(x + 18, y), (x + 30, y + 13), (x + 52, y - 14)], fill=(10, 9, 16, int(255 * a)), width=9)
        d.text((x + 100, y), s, font=kv.F(52, "Bold"), fill=(255, 255, 255, int(255 * a)), anchor="lm")
        img.paste(lay, (0, 0), lay)
    # phone rises from the bottom
    pp = kv.ease(kv.prog(u, 0.6, 1.4))
    ph = PHONE.resize((520, int(520 * PHONE.height / PHONE.width)), Image.LANCZOS)
    img.paste(ph, (int(W / 2 - ph.width / 2), int(H + 40 - 900 * pp)), ph)
    if u < 0.3:
        a = 1 - u / 0.3
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.9 * a)
    return img


def act3(t):
    img = BRAND_BG.copy(); u = t - SWITCH
    lg = kv.ASSETS["logo"].resize((240, 240), Image.LANCZOS); m = Image.new("L", lg.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, 239, 239], 54, fill=int(255 * kv.ease(kv.prog(u, 0, 0.3))))
    img.paste(lg, (W // 2 - 120, 390), m)
    kv.text(img, "Overstappen?", W / 2, 720, 92, alpha=kv.ease(kv.prog(u, 0, 0.25)))
    p = kv.back(kv.prog(u, 0.3, 0.6))
    kv.text(img, "Gratis.", W / 2, 880, int(150 * (0.7 + 0.3 * p)), grad=True, alpha=kv.ease(kv.prog(u, 0.3, 0.45)))
    kv.text(img, "Je eigen playlist werkt meteen.", W / 2, 1060, 54, w="Medium", alpha=kv.ease(kv.prog(u, 0.9, 1.2)))
    kv.text(img, "iPhone · iPad · Apple TV", W / 2, 1150, 44, fill=(200, 196, 220), w="Medium", alpha=kv.ease(kv.prog(u, 1.2, 1.5)))
    return img


def frame(t):
    if t < BOOM: return act1(t)
    if t < SWITCH: return act2(t)
    if t < END: return act3(t)
    return ENDCARD


# ---------- sound ----------
SR = 44100


def tone(f, dur, vib=0.0, kind="tri"):
    n = int(dur * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + vib * np.sin(2 * np.pi * 5.5 * t))) / SR
    x = (2 / np.pi) * np.arcsin(np.sin(ph)) if kind == "tri" else np.sin(ph)
    env = np.minimum(1, t * 40) * np.minimum(1, (dur - t) * 12)
    return x * env


def sad_melody():
    # four descending 'wah's (own melody), last one long and wobbly
    out = np.zeros(int(2.6 * SR)); pos = 0
    for f, d, v in [(392, 0.42, 0.01), (370, 0.42, 0.01), (349, 0.42, 0.012), (330, 1.2, 0.03)]:
        x = tone(f, d, v) * 0.5 + tone(f * 2, d, v, "sin") * 0.12
        out[pos:pos + len(x)] += x; pos += int((d + 0.04) * SR)
    return out


def boom():
    n = int(1.4 * SR); t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (38 + 90 * np.exp(-t * 9)) * t) * np.exp(-t * 2.6)
    noise = np.random.default_rng(3).standard_normal(n) * np.exp(-t * 14) * 0.25
    return (sub + noise) * 0.95


def whoosh(dur=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.random.default_rng(9).standard_normal(n); y = np.zeros(n); s = 0.0; a = 0.02
    for i in range(n): a = 0.02 + 0.3 * (i / n); s += a * (x[i] - s); y[i] = s
    return y * np.sin(np.pi * t / dur) * 0.5


def pop():
    n = int(0.08 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1200 * t * (1 + 0.8 * t)) * np.exp(-t * 50) * 0.35


def tension(dur=2.9):
    # clock ticks + a low pulsing drone while the news sinks in
    n = int(dur * SR); t = np.arange(n) / SR; out = np.sin(2 * np.pi * 55 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 2 * t)) * 0.18
    for k in range(int(dur / 0.25)):
        s = int(k * 0.25 * SR); ln = int(0.03 * SR); tt = np.arange(ln) / SR
        if s + ln <= n: out[s:s + ln] += np.sin(2 * np.pi * (2400 if k % 2 else 1800) * tt) * np.exp(-tt * 160) * 0.35
    return out * np.minimum(1, t * 4)


def write(path, x):
    x = np.clip(x, -1, 1); data = (x * 32767).astype(np.int16)
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())


def add(buf, x, at, g=1.0):
    s = int(at * SR); e = min(len(buf), s + len(x)); buf[s:e] += x[:e - s] * g


def soundtrack(tmp, silent):
    fx = np.zeros(int(DUR * SR))
    add(fx, tension(), 0.0, 1.0); add(fx, pop(), 0.2, 0.8); add(fx, pop(), 1.7, 1.0)
    if not silent: add(fx, sad_melody(), 2.9, 0.75)
    add(fx, whoosh(0.55), BOOM - 0.55, 0.9); add(fx, boom(), BOOM, 0.8)
    for i in range(4): add(fx, pop(), BOOM + 0.9 + i * 0.75, 0.7)
    add(fx, boom() * 0.5, SWITCH + 0.3, 0.6)
    write(f"{tmp}/fx.wav", fx)
    if silent: return [f"{tmp}/fx.wav"]
    hm.make(f"{tmp}/house.wav", DUR - BOOM, seed=11)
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
        fc = "[1]alimiter=limit=0.89,afade=t=out:st=%.2f:d=0.5[a]" % (DUR - 0.5)
        ins = ["-i", aud[0]]
    else:
        fc = ("[1]volume=1.0[f];[2]adelay=%d|%d,volume=0.6[m];[f][m]amix=inputs=2:normalize=0,alimiter=limit=0.89,afade=t=out:st=%.2f:d=0.6[a]"
              % (BOOM * 1000, BOOM * 1000, DUR - 0.6))
        ins = ["-i", aud[0], "-i", aud[1]]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/v.mp4", *ins, "-filter_complex", fc,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out, DUR)


if __name__ == "__main__":
    main(sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == "silent")
