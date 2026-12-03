"""Tablejoy Instagram story highlight 'FAQ' (1080x1920 PNG) in the style of a minimal FAQ story set.
Run: python3 tablejoy/faq/build.py OUT_DIR"""
import json, os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = json.load(open(os.path.join(HERE, "icons.json")))
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

CSS = f"""
@font-face{{font-family:Outfit;src:url('file://{HERE}/fonts/Outfit-VF.ttf')}}
@font-face{{font-family:Figtree;src:url('file://{HERE}/fonts/Figtree-VF.ttf')}}
*{{margin:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;background:#f6f4ee;color:#123e2c;font-family:Figtree,sans-serif;overflow:hidden}}
.wrap{{position:absolute;left:110px;right:110px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}}
h1{{font-family:Outfit;font-weight:400;font-style:italic;font-size:104px;line-height:1.08;letter-spacing:-2px;transform:skewX(-8deg)}}
h1 b{{font-weight:600;color:#c9a23e}}
p.sub{{font-size:46px;line-height:1.35;margin-top:44px;color:#2c4a3c;font-weight:400}}
.rows{{margin-top:90px;width:100%;display:flex;flex-direction:column;gap:70px}}
.row{{display:flex;align-items:center;gap:56px;text-align:left}}
.row .ic{{flex:none;width:120px;height:120px;display:flex;align-items:center;justify-content:center}}
.row .t{{font-size:44px;line-height:1.3}}
.row .t b{{display:block;font-weight:600;font-size:46px}}
.logo{{position:absolute;left:0;right:0;bottom:250px;display:flex;justify-content:center}}
.logo img{{height:78px}}
.hint{{margin-top:120px;font-size:38px;color:#2c4a3c}}
.space{{height:230px;width:620px;margin-top:70px}}
.cover{{width:1080px;height:1920px;display:flex;align-items:center;justify-content:center}}
.cover span{{font-family:Outfit;font-style:italic;font-size:150px;letter-spacing:6px}}
"""

def page(body):
    return f"<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head><body>{body}</body></html>"

LOGO = f"<div class=logo><img src='file://{HERE}/logo.png'></div>"
def rows(items):
    return "<div class=rows>" + "".join(f"<div class=row><div class=ic>{ICONS[i]}</div><div class=t><b>{a}</b>{b}</div></div>" for i, a, b in items) + "</div>"

SLIDES = {
    "01_hallo": f"<div class=wrap><h1>Zeg hallo tegen <b>Tablejoy</b></h1><p class=sub>Wat heb je nodig om te beginnen?<br>Bijna niks.</p></div>{LOGO}",
    "02_opzetten": "<div class=wrap><h1>Opzetten is super makkelijk:</h1>" + rows([
        ("FaLink", "Plak je website", "Wij halen je kleuren, logo en menu op"),
        ("FaChair", "Zet je tafels klaar", "Plattegrond en diensten in een paar minuten"),
        ("FaCode", "Widget op je site", "In je eigen huisstijl"),
        ("FaCalendarCheck", "Klaar!", "Gasten boeken zelf, dag en nacht"),
    ]) + f"</div>{LOGO}",
    "03_alles": "<div class=wrap><h1>Alles in <b>één</b> systeem</h1>" + rows([
        ("FaCalendarDays", "Reserveren", "Met wachtlijst en aanbetaling"),
        ("FaBagShopping", "Online bestellen", "Vaste € 0,35, geen commissie"),
        ("FaFire", "Keukenscherm", "Bonnen direct op volgorde"),
        ("FaCashRegister", "Kassa", "Dezelfde gasten, dezelfde kaart"),
    ]) + f"</div>{LOGO}",
    "04_hulp": f"<div class=wrap><h1>Wij helpen je!</h1><p class=sub>Overstappen? Wij zetten je reserveringen en gasten over. Meestal ben je in een middag live.</p>" + rows([
        ("FaHeadset", "Hulp van het team zelf", "Bel, mail of app, meestal binnen een werkdag"),
    ]) + f"</div>{LOGO}",
    "05_gratis": f"<div class=wrap><h1>Probeer alles <b>3&nbsp;maanden gratis</b></h1><p class=sub>Geen opstartkosten.<br>Daarna maandelijks opzegbaar.</p><div class=space></div><p class=hint>Tik op de link om te starten</p></div>{LOGO}",
}

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for name, body in SLIDES.items():
        tmp=os.path.join(HERE,'_tmp.html'); open(tmp,'w').write(page(body)); pg.goto('file://'+tmp); pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, f"tablejoy_faq_{name}.png"))
    tmp=os.path.join(HERE,"_tmp.html"); open(tmp,"w").write(page("<div class=cover><span>FAQ</span></div>")); pg.goto("file://"+tmp); pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(OUT, "tablejoy_faq_00_cover.png"))
    b.close(); os.remove(os.path.join(HERE, '_tmp.html'))
print("ok")
