"""Compose a Hello-Vera-style brand film: AI shots + captions + notification cards + end card + music.
Usage: python3 compose.py spec.json out.mp4
spec = {"w":1080,"h":1920,"font":"Outfit-VF.ttf","accent":"#E8B64C","music":"x.mp3","ambience":0.25,
        "shots":[{"src":"a.mp4","dur":4.6,"lines":["Zaterdagavond.","Volle zaal."],"accent_line":1,
                  "notif":{"app":"TABLEJOY","title":"...","body":"..."},"screen":"atv.png"}],
        "end":{"bg":"#0E3B2E","logo":"logo.png","logo_w":560,"line1":"More joy,","line2":"less chaos.","sub":"tablejoy.app"}}"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
W, H = spec.get("w", 1080), spec.get("h", 1920)
TMP = os.path.splitext(OUT)[0] + "_tmp"; os.makedirs(TMP, exist_ok=True)
FONT = spec["font"]; ACC = spec.get("accent", "#E8B64C"); FPS = 30; XF = 0.35


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_name(weight)
    except Exception:
        try: f.set_variation_by_axes([800])
        except Exception: pass
    return f


def run(cmd):
    subprocess.run(cmd, check=True)


def caption_png(lines, accent_line, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # bottom gradient like the reference (dark, purple-free neutral)
    grad = Image.new("L", (1, H))
    for y in range(H):
        t = max(0.0, (y - H * 0.45) / (H * 0.55)); grad.putpixel((0, y), int(200 * min(1, t) ** 1.3))
    shade = Image.new("RGBA", (W, H), (8, 8, 12, 255)); shade.putalpha(grad.resize((W, H)))
    im = Image.alpha_composite(im, shade)
    d = ImageDraw.Draw(im); size = 74
    while size > 50 and max(d.textlength(l, font=font(size)) for l in lines) > W - 120: size -= 2
    f = font(size)
    y = int(H * 0.60)
    for i, ln in enumerate(lines):
        col = ACC if i == accent_line else "#FFFFFF"
        tw = d.textlength(ln, font=f)
        x = (W - tw) / 2
        d.text((x + 3, y + 4), ln, font=f, fill=(0, 0, 0, 140))
        d.text((x, y), ln, font=f, fill=col)
        y += int(size * 1.24)
    im.save(path)


def dialogue_png(who, text, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grad = Image.new("L", (1, H))
    for y in range(H):
        t = max(0.0, (y - H * 0.5) / (H * 0.5)); grad.putpixel((0, y), int(190 * min(1, t) ** 1.2))
    shade = Image.new("RGBA", (W, H), (8, 8, 12, 255)); shade.putalpha(grad.resize((W, H))); im = Image.alpha_composite(im, shade)
    d = ImageDraw.Draw(im); fl = font(34, "Bold"); size = 60
    while size > 42 and d.textlength(text, font=font(size)) > W - 170: size -= 2
    words = text.split(); rows = []; cur = ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font(size)) > W - 170: rows.append(cur); cur = w_
        else: cur = t
    rows.append(cur)
    x, y = 84, int(H * 0.70)
    d.ellipse((x, y + 8, x + 22, y + 30), fill=ACC); d.text((x + 34, y), who.upper(), font=fl, fill=ACC)
    y += 54
    for r in rows:
        d.text((x + 3, y + 4), r, font=font(size), fill=(0, 0, 0, 140)); d.text((x, y), r, font=font(size), fill="#FFFFFF"); y += int(size * 1.2)
    im.save(path)


def notif_png(n, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, x1 = 60, 130, W - 60
    fb, ft, fs = font(34, "SemiBold"), font(50, "Bold"), font(42, "Regular")
    body = n["body"]; words = body.split(); rows = []; cur = ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=fs) > (x1 - x0 - 80): rows.append(cur); cur = w_
        else: cur = t
    rows.append(cur)
    y1 = y0 + 186 + 56 * len(rows)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 14, x1, y1 + 14), 38, fill=(0, 0, 0, 110))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), 38, fill=(250, 246, 236, 245))
    if n.get("icon"):
        ic = Image.open(n["icon"]).convert("RGBA").resize((64, 64)); mask = Image.new("L", (64, 64), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 64, 64), 15, fill=255); im.paste(ic, (x0 + 36, y0 + 26), mask)
    d.text((x0 + 118, y0 + 40), n["app"], font=fb, fill=(110, 110, 110))
    d.text((x1 - 100, y0 + 40), n.get("time", "nu"), font=fb, fill=(140, 140, 140))
    d.text((x0 + 36, y0 + 112), n["title"], font=ft, fill=(25, 25, 25))
    for i, r in enumerate(rows): d.text((x0 + 36, y0 + 178 + 56 * i), r, font=fs, fill=(60, 60, 60))
    im.save(path)


def shot_clip(i, s):
    out = f"{TMP}/s{i}.mp4"; dur = s["dur"]
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1"
    if s.get("still"):
        frames = int(dur * FPS)
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", s["still"], "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
             "-filter_complex", f"[0:v]scale={W*2}:{H*2},zoompan=z='1+{s.get('zoom',0.05)}*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},setsar=1[v]",
             "-map", "[v]", "-map", "1:a", "-t", str(dur), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", out])
    elif s.get("screen"):
        # background: blurred still of src (or dark), real app screen in a TV frame with slow zoom
        bg = f"{TMP}/bg{i}.png"
        if s.get("src"):
            run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.2", "-i", s["src"], "-frames:v", "1", "-vf", vf, bg])
            Image.open(bg).filter(ImageFilter.GaussianBlur(28)).point(lambda p: p * 0.45).save(bg)
        else:
            Image.new("RGB", (W, H), (12, 12, 16)).save(bg)
        scr = Image.open(s["screen"]).convert("RGB"); sc = min(1000 / scr.width, 1180 / scr.height); sw = int(scr.width * sc); sh_ = int(scr.height * sc)
        scr = scr.resize((sw, sh_)); fr = Image.new("RGBA", (sw + 24, sh_ + 24), (0, 0, 0, 0)); m = Image.new("L", fr.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, *fr.size), 46 if sh_ >= 900 else 18, fill=255)
        ImageDraw.Draw(fr).rounded_rectangle((0, 0, *fr.size), 46 if sh_ >= 900 else 18, fill=(18, 18, 20, 255))
        sm = Image.new("L", scr.size, 0); ImageDraw.Draw(sm).rounded_rectangle((0, 0, *scr.size), 36 if sh_ >= 900 else 10, fill=255)
        fr.paste(scr, (12, 12), sm)
        base = Image.open(bg).convert("RGBA"); glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        top = int(H * 0.30) if sh_ < 900 else 70
        ImageDraw.Draw(glow).rounded_rectangle(((W - sw) // 2 - 30, top - 30, (W + sw) // 2 + 30, top + sh_ + 50), 30, fill=(120, 150, 255, 90))
        base = Image.alpha_composite(base, glow.filter(ImageFilter.GaussianBlur(40)))
        base.paste(fr, ((W - sw) // 2 - 12, top - 12), fr); still = f"{TMP}/still{i}.png"; base.convert("RGB").save(still)
        frames = int(dur * FPS)
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", still, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
             "-filter_complex", f"[0:v]scale={W*2}:{H*2},zoompan=z='1+0.06*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},setsar=1[v]",
             "-map", "[v]", "-map", "1:a", "-t", str(dur), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", out])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-i", s["src"], "-t", str(dur), "-vf", vf, "-af", "aresample=44100,aformat=channel_layouts=stereo",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", out])
    # overlays
    ov = []
    if s.get("lines"):
        p = f"{TMP}/cap{i}.png"; caption_png(s["lines"], s.get("accent_line", -1), p); ov.append((p, 0.35, None))
    for j, dl in enumerate(s.get("dialogue", [])):
        p = f"{TMP}/d{i}_{j}.png"; dialogue_png(dl["who"], dl["text"], p); ov.append((p, dl["at"], dl.get("to")))
    if s.get("notif"):
        p = f"{TMP}/n{i}.png"; notif_png(s["notif"], p); ov.append((p, s["notif"].get("at", 1.4), None))
    if ov:
        o2 = f"{TMP}/s{i}o.mp4"; inputs = ["-i", out]; fc = []; last = "0:v"
        for k, (p, t0, t1) in enumerate(ov):
            inputs += ["-loop", "1", "-t", str(dur), "-i", p]
            t1 = (dur - 0.45) if t1 is None else t1
            fc.append(f"[{k+1}:v]format=rgba,fade=t=in:st={t0}:d=0.3:alpha=1,fade=t=out:st={t1}:d=0.3:alpha=1[o{k}]")
            fc.append(f"[{last}][o{k}]overlay=0:0:shortest=1[v{k}]"); last = f"v{k}"
        run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "0:a",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", o2])
        out = o2
    return out


def end_clip(e, dur):
    im = Image.new("RGB", (W, H), e["bg"]); d = ImageDraw.Draw(im)
    lg = Image.open(e["logo"]).convert("RGBA"); lw = e.get("logo_w", 560); lg = lg.resize((lw, int(lg.height * lw / lg.width)))
    if e.get("logo_round"):
        m = Image.new("L", lg.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *lg.size), int(lw * 0.22), fill=255); lg.putalpha(m)
    ly = int(H * 0.36); im.paste(lg, ((W - lw) // 2, ly), lg)
    f1 = font(76); y = ly + lg.height + 70
    for txt, col in ((e.get("line1", ""), "#FFFFFF"), (e.get("line2", ""), ACC)):
        if txt:
            d.text(((W - d.textlength(txt, font=f1)) / 2, y), txt, font=f1, fill=col); y += 92
    if e.get("sub"):
        f2 = font(44, "SemiBold"); d.text(((W - d.textlength(e["sub"], font=f2)) / 2, y + 30), e["sub"], font=f2, fill="#FFFFFF")
    p = f"{TMP}/end.png"; im.save(p); out = f"{TMP}/end.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", p, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(dur),
         "-vf", f"fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.5", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-ar", "44100", out])
    return out


clips = [shot_clip(i, s) for i, s in enumerate(spec["shots"])]
durs = [s["dur"] for s in spec["shots"]]
if spec.get("end"):
    clips.append(end_clip(spec["end"], spec["end"].get("dur", 3.2))); durs.append(spec["end"].get("dur", 3.2))
# xfade chain
inputs = []; [inputs.extend(["-i", c]) for c in clips]
fc = []; lv, la = "0:v", "0:a"; t = durs[0]
for k in range(1, len(clips)):
    off = t - XF
    fc.append(f"[{lv}][{k}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[xv{k}]")
    fc.append(f"[{la}][{k}:a]acrossfade=d={XF}[xa{k}]")
    lv, la = f"xv{k}", f"xa{k}"; t = off + durs[k]
total = t
fc.append(f"[{la}]volume={spec.get('ambience',0.25)}[amb]")
fc.append(f"[{len(clips)}:a]atrim=0:{total:.3f},afade=t=in:d=0.6,afade=t=out:st={total-1.2:.3f}:d=1.2,volume=0.9[mus]")
fc.append("[amb][mus]amix=inputs=2:duration=first:normalize=0[a]")
run(["ffmpeg", "-v", "error", "-y", *inputs, "-i", spec["music"], "-filter_complex", ";".join(fc), "-map", f"[{lv}]", "-map", "[a]",
     "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT])
print("ok", OUT, round(total, 2))
