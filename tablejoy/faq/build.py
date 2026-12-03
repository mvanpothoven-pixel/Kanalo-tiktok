"""Tablejoy Instagram story highlight 'FAQ' in the tablejoy.app house style (cream / deep green / gold,
Outfit headings with slanted gold accent, Figtree text). 1080x1920 PNG, content inside the story safe zone.
Run: python3 tablejoy/faq/build.py OUT_DIR"""
import json, os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = json.load(open(os.path.join(HERE, "icons.json")))
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
GREEN, GOLD, CREAM = "#083e2c", "#d0a43a", "#fbf7eb"

def icon(name, color):
    return ICONS[name].replace('color="#123e2c"', f'color="{color}"').replace("#123e2c", color)

CSS = f"""
@font-face{{font-family:Outfit;src:url('fonts/Outfit-VF.ttf')}}
@font-face{{font-family:Figtree;src:url('fonts/Figtree-VF.ttf')}}
*{{margin:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;font-family:Figtree,sans-serif}}
body.cream{{background:{CREAM};color:{GREEN}}} body.green{{background:{GREEN};color:{CREAM}}}
.top{{position:absolute;left:110px;right:110px;top:250px;display:flex;align-items:center;justify-content:space-between}}
.top img{{height:66px}}
.tag{{display:flex;align-items:center;gap:22px;font-size:23px;font-weight:600;letter-spacing:7px}}
.tag:before{{content:"";width:52px;height:3px;background:{GOLD}}}
.main{{position:absolute;left:110px;right:110px;top:440px;bottom:330px;display:flex;flex-direction:column}}
.eyebrow{{font-size:28px;font-weight:700;letter-spacing:6px;color:{GOLD};margin-bottom:28px}}
h1{{font-family:Outfit;font-weight:600;font-size:112px;line-height:1.0;letter-spacing:-3px}}
h1 em{{display:inline-block;font-style:normal;color:{GOLD};transform:skewX(-11deg);transform-origin:left bottom}}
.rule{{width:150px;height:6px;background:{GOLD};border-radius:3px;margin-top:44px}}
.sub{{font-size:44px;line-height:1.38;margin-top:44px;opacity:.88;max-width:820px}}
.steps{{margin-top:70px;display:flex;flex-direction:column;gap:34px}}
.step{{display:flex;gap:36px;align-items:flex-start;background:rgba(251,247,235,.07);border:1px solid rgba(251,247,235,.14);border-radius:36px;padding:40px 44px}}
.num{{font-family:Outfit;font-weight:600;font-size:76px;line-height:.9;color:{GOLD};min-width:110px}}
.step b{{display:block;font-family:Outfit;font-weight:600;font-size:50px;margin-bottom:10px}}
.step span{{font-size:36px;line-height:1.35;opacity:.85}}
.grid{{margin-top:76px;display:grid;grid-template-columns:1fr 1fr;gap:30px}}
.card{{background:#fff;border-radius:40px;padding:44px 40px;box-shadow:0 22px 50px rgba(8,62,44,.10);min-height:330px}}
.card .ic{{width:100px;height:100px;border-radius:28px;background:{GREEN};display:flex;align-items:center;justify-content:center;margin-bottom:34px}}
.card .ic svg{{width:52px;height:52px}}
.card b{{display:block;font-family:Outfit;font-weight:600;font-size:46px;margin-bottom:12px}}
.card span{{font-size:32px;line-height:1.35;opacity:.8}}
.badge{{display:inline-block;margin-left:10px;font-family:Figtree;font-size:22px;font-weight:700;letter-spacing:2px;background:{GOLD};color:{GREEN};border-radius:20px;padding:6px 14px;vertical-align:middle}}
.checks{{margin-top:76px;display:flex;flex-direction:column;gap:56px}}
.check{{display:flex;gap:38px;align-items:flex-start}}
.box{{flex:none;width:84px;height:84px;border-radius:22px;background:{GOLD};display:flex;align-items:center;justify-content:center}}
.box svg{{width:44px;height:44px}}
.check b{{display:block;font-family:Outfit;font-weight:600;font-size:50px;margin-bottom:8px}}
.check span{{font-size:36px;line-height:1.35;opacity:.85}}
.big{{font-family:Outfit;font-weight:600;font-size:330px;line-height:.85;color:{GOLD};letter-spacing:-12px;margin-top:40px}}
.bigl{{font-family:Outfit;font-weight:600;font-size:96px;line-height:1;margin-top:10px}}
.pills{{display:flex;flex-wrap:wrap;gap:22px;margin-top:60px}}
.pill{{border:2px solid rgba(251,247,235,.35);border-radius:60px;padding:20px 34px;font-size:32px;font-weight:600}}
.tap{{position:absolute;left:0;right:0;bottom:640px;text-align:center;font-size:34px;font-weight:600;letter-spacing:4px;color:{GOLD}}}
.cover{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:26px}}
.cover .q{{font-family:Outfit;font-weight:600;font-size:230px;letter-spacing:-6px;color:{CREAM}}}
.cover .q em{{font-style:normal;color:{GOLD};display:inline-block;transform:skewX(-11deg)}}
"""

CHECK = icon("FaCheck", GREEN) if "FaCheck" in ICONS else ""

def top(dark):
    logo = "logo_cream.png" if dark else "logo.png"
    return f"<div class=top><img src='{logo}'><div class=tag>MORE JOY, LESS CHAOS</div></div>"

def page(theme, body):
    return f"<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head><body class={theme}>{body}</body></html>"

SLIDES = [
    ("01_vraag", "cream", top(False) + """<div class=main style="justify-content:center;top:380px">
      <div class=eyebrow>FAQ</div>
      <h1>Hoe makkelijk<br>is <em>Tablejoy?</em></h1><div class=rule></div>
      <p class=sub>Eén platform voor je hele restaurant: reserveren, online bestellen, keukenscherm en kassa.</p>
      <p class=sub style="font-weight:700;opacity:1">Kort antwoord: heel makkelijk →</p><div class=pills style="margin-top:90px"><div class=pill style="border-color:rgba(8,62,44,.25)">Reserveren</div><div class=pill style="border-color:rgba(8,62,44,.25)">Bestellen</div><div class=pill style="border-color:rgba(8,62,44,.25)">Keukenscherm</div><div class=pill style="border-color:rgba(8,62,44,.25)">Kassa</div></div></div>"""),
    ("02_stappen", "green", top(True) + """<div class=main>
      <h1>Live in<br><em>3 stappen.</em></h1>
      <div class=steps>
        <div class=step><div class=num>01</div><div><b>Plak je URL</b><span>Wij halen je huisstijl, foto's en gegevens op.</span></div></div>
        <div class=step><div class=num>02</div><div><b>Vul je tafels in</b><span>Check de basis, je plattegrond en je diensten.</span></div></div>
        <div class=step><div class=num>03</div><div><b>Embedden &amp; live</b><span>Eén stukje code op je site. Nog dezelfde dag reserveringen.</span></div></div>
      </div></div>"""),
    ("03_modules", "cream", top(False) + f"""<div class=main>
      <h1>Vier modules.<br><em>Eén systeem.</em></h1>
      <div class=grid>
        <div class=card><div class=ic>{icon('FaCalendarDays', CREAM)}</div><b>Reserveren</b><span>Widget in je eigen huisstijl</span></div>
        <div class=card><div class=ic>{icon('FaBagShopping', CREAM)}</div><b>Bestellen</b><span>Vaste € 0,35, geen commissie</span></div>
        <div class=card><div class=ic>{icon('FaFire', CREAM)}</div><b>Keukenscherm</b><span>Bonnen direct op volgorde</span></div>
        <div class=card><div class=ic>{icon('FaCashRegister', CREAM)}</div><b>Kassa</b><span>Early access</span></div>
      </div></div>"""),
    ("04_overstappen", "green", top(True) + f"""<div class=main>
      <h1>Overstappen?<br><em>Wij regelen het.</em></h1>
      <div class=checks>
        <div class=check><div class=box>{CHECK}</div><div><b>Wij zetten alles over</b><span>Je reserveringen en je gasten.</span></div></div>
        <div class=check><div class=box>{CHECK}</div><div><b>Meestal in een middag live</b><span>Zonder setup-kosten.</span></div></div>
        <div class=check><div class=box>{CHECK}</div><div><b>Een team dat je kent</b><span>Bel, mail of app. Meestal binnen een werkdag antwoord.</span></div></div>
      </div></div>"""),
    ("05_gratis", "green", top(True) + """<div class=main style="top:420px">
      <h1>Probeer het</h1><div class=big>3</div><div class=bigl><em style="font-style:normal;color:#d0a43a;display:inline-block;transform:skewX(-11deg)">maanden gratis.</em></div>
      <div class=pills><div class=pill>Geen setup-kosten</div><div class=pill>Maandelijks opzegbaar</div></div></div>
      <div class=tap>TIK OP DE LINK ↓</div>"""),
]

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    tmp = os.path.join(HERE, "_tmp.html")
    def shot(theme, body, name):
        open(tmp, "w").write(page(theme, body)); pg.goto("file://" + tmp); pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(OUT, f"tablejoy_faq_{name}.png"))
    for name, theme, body in SLIDES:
        shot(theme, body, name)
    shot("green", "<div class=cover><div class=q>FAQ<em>?</em></div></div>", "00_cover")
    b.close(); os.remove(tmp)
print("ok")
