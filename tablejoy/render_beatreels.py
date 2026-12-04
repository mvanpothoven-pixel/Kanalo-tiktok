"""Render tablejoy/beatreels.html to 1080x1920 MP4s with a house3.py track underneath.
Usage: python3 tablejoy/render_beatreels.py OUT_DIR [id ...]      (no ids = all)
       python3 tablejoy/render_beatreels.py OUT_DIR --stills id    (PNG stills at 0.2/2/5/7/9.5/14 beats... for checking)"""
import os, sys, subprocess, json
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import house3

FPS, DUR = 30, 8.0
IDS = ["bevestigen", "gasten-crm", "gratis", "bonnenrol", "plattegrond", "bestellen", "een-dashboard", "host-app", "no-shows",
       "cadeaubon", "team", "overstappen", "talen", "meer-zaken", "een-menukaart", "3-maanden", "google"]


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    args = sys.argv[2:]; stills = "--stills" in args; ids = [a for a in args if a != "--stills"] or IDS
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        for n, rid in enumerate(ids):
            pg.goto(f"file://{HERE}/beatreels.html?r={rid}"); pg.evaluate("window.ready")
            if stills:
                for t in (0.2, 1.5, 3.0, 5.0, 7.0, 9.5, 14.0):
                    sec = 0.2 if t == 0.2 else t * 60 / 124
                    pg.evaluate(f"seek({sec})"); pg.screenshot(path=os.path.join(out, f"{rid}_{t}.jpg"), type="jpeg", quality=70)
                continue
            wav = os.path.join(out, f"{rid}.wav"); house3.make(wav, DUR, seed=n + 1)
            mp4 = os.path.join(out, f"tablejoy_{rid}.mp4")
            ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-", "-i", wav,
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                                   "-shortest", "-movflags", "+faststart", mp4], stdin=subprocess.PIPE)
            for i in range(int(DUR * FPS)):
                pg.evaluate(f"seek({i / FPS})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close(); ff.wait(); os.remove(wav)
            print("ok", mp4, flush=True)
        b.close()


if __name__ == "__main__":
    main()
