"""Tablejoy feature reels in the house style (cream / deep green / gold, Outfit + Figtree), 1080x1920, ~9.6 s.

Hook (cream, green line + gold slanted line) → three points on deep green → end card with logo and tablejoy.app.
All copy is in SPECS below and only states what tablejoy.app itself says. Synthesised house underneath (house2.py).
Everything sits inside the Reels safe zone (top 220 px, bottom 420 px) with 120 px side margins for cropped iPhones.
Usage: python3 tablejoy_reels.py OUT_DIR [id ...]
"""
import os, sys, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw
import kanalo_video as kv
import datalek as dl
import house2
import tablejoy_hack as th   # brand colours, fonts, logo, text helpers

W, H, FPS = 1080, 1920, 30
SIDE = 120
T_PTS, T_END, DUR = 2.8, 7.2, 9.6

SPECS = [
    dict(id="url-live", hook=("Van een URL naar", "een live widget."), pts=[("Plak je website.", "Onze AI haalt kleuren, logo en menu op."), ("Check je tafels.", "Diensten en plattegrond in een paar minuten."), ("Embed en live.", "Nog dezelfde dag reserveringen.")]),
    dict(id="huisstijl", hook=("Je widget in", "jouw huisstijl."), pts=[("Jouw kleuren en logo.", "Precies zoals je eigen site."), ("Licht of donker.", "Past bij elke zaak."), ("Geen boekingspagina van een ander.", "Gasten blijven op jouw site.")]),
    dict(id="plattegrond", hook=("Je zaal op", "één scherm."), pts=[("Visuele plattegrond.", "Al je tafels in één oogopslag."), ("Slepen en neerzetten.", "Tafels en stoelen per zaal."), ("Meerdere zalen.", "Terras, binnen, bovenzaal.")]),
    dict(id="gasten-crm", hook=("Weet wie er", "binnenkomt."), pts=[("Allergieën bij elke boeking.", "Geen verrassingen in de keuken."), ("Notities en tags.", "Verjaardag, vaste tafel, voorkeuren."), ("Vaste gasten herkennen.", "Met hun bezoekgeschiedenis.")]),
    dict(id="bestellen", hook=("Online bestellen,", "zonder commissie."), pts=[("Vaste € 0,35 per bestelling.", "Geen percentage van je omzet."), ("Op je eigen site.", "In jouw huisstijl."), ("Zelfde menukaart.", "Voor reserveren, bestellen en keuken.")]),
    dict(id="gratis", hook=("Online reserveren?", "Gratis."), pts=[("Tot 75 reserveringen per maand.", "Altijd gratis."), ("Geen betaalgegevens nodig.", "Gewoon beginnen."), ("Bevestigingsmails inbegrepen.", "In jouw huisstijl.")]),
    dict(id="host-app", hook=("Je hele avond in", "je broekzak."), pts=[("Tablejoy Host-app.", "Voor iPhone, iPad en Android."), ("Tafels toewijzen.", "Waar je ook staat in de zaak."), ("Zie wie er komt.", "Drukte, piekmoment, volgende gasten.")]),
    dict(id="geen-telefoon", hook=("Geen telefoon", "tijdens de service."), pts=[("Gasten boeken zelf.", "Dag en nacht, via je eigen site."), ("Minder fouten.", "Geen verkeerd genoteerde namen of tijden."), ("Jij hebt je handen vrij.", "Voor de gasten die er al zijn.")]),
    dict(id="no-shows", hook=("Minder", "no-shows."), pts=[("Aanbetaling per kaart.", "Bij het boeken, in je eigen widget."), ("Automatische herinneringen.", "Gasten vergeten hun tafel niet."), ("Tafels die echt vol zitten.", "Ook op drukke avonden.")]),
    dict(id="overstappen", hook=("Overstappen?", "Wij regelen het."), pts=[("Wij zetten alles over.", "Je reserveringen en je gasten."), ("Vanuit je huidige systeem.", "Of gewoon vanuit je reserveringsboek."), ("Meestal in een middag live.", "Eerst 3 maanden gratis.")]),
    dict(id="team", hook=("Hulp van mensen", "die je kent."), pts=[("Bel, mail of app.", "Met het team dat Tablejoy bouwt."), ("Snel antwoord.", "Meestal binnen een werkdag."), ("Uit Monnickendam.", "Gewoon om de hoek.")]),
    dict(id="meer-zaken", hook=("Meer dan één", "zaak?"), pts=[("Tot 3 restaurants.", "In één account, met Pro."), ("Eén dashboard.", "Alle zaken naast elkaar."), ("10 teamleden.", "Iedereen ziet wat hij nodig heeft.")]),
    dict(id="een-systeem", hook=("Eén menukaart.", "Overal."), pts=[("Reserveren en bestellen.", "Dezelfde gasten, dezelfde kaart."), ("Keukenscherm en kassa.", "Alles praat met elkaar."), ("Vanaf Starter alles erin.", "Zonder kosten per gast.")]),
]


def frame(spec, t):
    u = t
    if t < T_PTS:   # hook on cream
        img = Image.new("RGB", (W, H), th.CREAM)
        th.top_bar(img, False)
        a = kv.ease(kv.prog(u, 0.0, 0.25)); b = kv.ease(kv.prog(u, 0.25, 0.55))
        l1, l2 = spec["hook"]
        f = th.TF("Outfit", 104 if max(len(l1), len(l2)) <= 16 else 88, 600)
        th.tx(img, l1, (SIDE, 640), f, th.GREEN, alpha=max(a, 1.0 if t == 0 else a))
        th.tx(img, l2, (SIDE, 640 + f.size + 20), f, th.GOLD, alpha=b if t > 0 else 1.0, italic=True)
        d = ImageDraw.Draw(img); ww = int(240 * kv.ease(kv.prog(u, 0.6, 1.1)))
        if ww > 0: d.line([(SIDE, 640 + 2 * f.size + 80), (SIDE + ww, 640 + 2 * f.size + 80)], fill=th.GOLD, width=6)
        return img
    if t < T_END:   # three points on deep green
        img = Image.new("RGB", (W, H), th.GREEN); u = t - T_PTS
        th.top_bar(img, True)
        l1, l2 = spec["hook"]
        th.tx(img, l1, (SIDE, 380), th.TF("Outfit", 64, 600), th.CREAM)
        th.tx(img, l2, (SIDE, 452), th.TF("Outfit", 64, 600), th.GOLD, italic=True)
        for i, (title, sub) in enumerate(spec["pts"]):
            t0 = 0.25 + i * 0.7; a = kv.ease(kv.prog(u, t0, t0 + 0.25)); dx = (1 - kv.ease(kv.prog(u, t0, t0 + 0.35))) * 60
            if a <= 0: continue
            y = 640 + i * 230; x = SIDE + dx
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle([x, y, x + 84, y + 84], 22, fill=th.GOLD + (int(255 * a),))
            d.line([(x + 24, y + 44), (x + 37, y + 57), (x + 61, y + 29)], fill=th.GREEN + (int(255 * a),), width=8, joint="curve")
            tf = th.TF("Outfit", 46 if len(title) <= 26 else 40, 600)
            d.text((x + 116, y + 4), title, font=tf, fill=th.CREAM + (int(255 * a),), anchor="la")
            d.text((x + 116, y + 66), sub, font=th.TF("Figtree", 31, 400), fill=th.CREAM2 + (int(220 * a),), anchor="la")
            img.paste(lay, (0, 0), lay)
        return img
    img = Image.new("RGB", (W, H), th.GREEN); u = t - T_END   # end card
    lg = th.logo_on(True, 170); a = kv.ease(kv.prog(u, 0, 0.3))
    lg2 = lg.copy(); lg2.putalpha(lg.split()[3].point(lambda v: int(v * a)))
    img.paste(lg2, (W // 2 - lg.width // 2, 680), lg2)
    th.tx(img, "More joy,", (W / 2, 960), th.TF("Outfit", 92, 600), th.CREAM, anchor="mm", alpha=kv.ease(kv.prog(u, 0.15, 0.45)))
    th.tx(img, "less chaos.", (W / 2 - 10, 1066), th.TF("Outfit", 92, 600), th.GOLD, anchor="mm", italic=True, alpha=kv.ease(kv.prog(u, 0.3, 0.6)))
    th.pill(img, W / 2, 1230, "Gratis starten · tablejoy.app", alpha=kv.ease(kv.prog(u, 0.5, 0.8)))
    return img


def render(spec, out_dir, seed):
    out = os.path.join(out_dir, f"tablejoy_{spec['id']}.mp4"); tmp = tempfile.mkdtemp()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", f"{tmp}/v.mp4"], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(spec, i / FPS).tobytes())
    p.stdin.close(); p.wait()
    house2.make(f"{tmp}/m.wav", DUR, seed=seed)
    fx = np.zeros(int(DUR * dl.SR))
    for i in range(3): dl.add(fx, dl.pop(), T_PTS + 0.25 + i * 0.7, 0.6)
    dl.add(fx, dl.whoosh(0.4), T_PTS - 0.3, 0.5); dl.add(fx, dl.whoosh(0.4), T_END - 0.3, 0.5)
    dl.write(f"{tmp}/fx.wav", fx)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/v.mp4", "-i", f"{tmp}/m.wav", "-i", f"{tmp}/fx.wav", "-filter_complex",
                    "[1]volume=0.32[m];[2]volume=0.9[f];[m][f]amix=inputs=2:normalize=0,alimiter=limit=0.89,afade=t=in:d=0.3,afade=t=out:st=%.2f:d=0.6[a]" % (DUR - 0.6),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    return out


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); only = set(sys.argv[2:])
    for i, s in enumerate(SPECS):
        if only and s["id"] not in only: continue
        print(render(s, out, 20 + i), flush=True)
