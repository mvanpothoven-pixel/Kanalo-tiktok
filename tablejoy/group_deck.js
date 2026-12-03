// Tablejoy pitch deck for a horeca group, in the group's own colours.
// Usage: node tablejoy/group_deck.js config.json out.pptx
// config: { group, venues:[...], count, palette:{dark, ink, accent, light, bg}, headFont, bodyFont, timing:"jan"|"soon" }
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const RDS = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa6");
const { applyTheme } = require(process.env.PPTX_SKILL
  ? path.join(process.env.PPTX_SKILL, "scripts/apply_theme.js")
  : "/root/.claude/skills/synced/d752703c-1f28-4827-9471-d28303befa74_af7f87f4-4a6a-41bb-9a99-b49bdf11e4f6/pptx/scripts/apply_theme.js");

const cfg = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const OUT = process.argv[3];
const P = cfg.palette;
const LOGO = path.join(__dirname, "tj_logo.png");

async function icon(Comp, hex) {
  const svg = RDS.renderToStaticMarkup(React.createElement(Comp, { color: "#" + hex, size: 256 }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const THEME = {
    name: cfg.group + " x Tablejoy",
    headFontFace: cfg.headFont || "Cambria",
    bodyFontFace: cfg.bodyFont || "Calibri",
    colors: { dk1: P.ink, lt1: "FFFFFF", dk2: P.dark, lt2: P.light, accent1: P.accent, accent2: P.dark,
      accent3: P.light, accent4: P.ink, accent5: P.accent, accent6: P.dark, hlink: P.accent, folHlink: P.dark },
  };
  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = cfg.group + " x Tablejoy";
  pres.author = "Mike van Pothoven, Tablejoy";
  const C = pres.SchemeColor;

  pres.defineSlideMaster({ title: "Dark", background: { color: P.dark } });
  pres.defineSlideMaster({ title: "Content", background: { color: "FFFFFF" },
    objects: [{ text: { text: "tablejoy.app", options: { x: 8.1, y: 5.15, w: 1.4, h: 0.3, fontSize: 10, color: P.ink, align: "right", isTextBox: true } } }],
    placeholders: [], slideNumber: { x: 0.5, y: 5.15, w: 0.5, h: 0.3, fontSize: 10, color: P.ink } });

  const title = (s, t) => s.addText(t, { x: 0.5, y: 0.4, w: 9, h: 0.8, fontFace: THEME.headFontFace, fontSize: 32, bold: true, color: C.text1, margin: 0, isTextBox: true, objectName: "Title" });

  // 1 cover
  pres.addSection({ title: "Start" });
  let s = pres.addSlide({ masterName: "Dark", sectionTitle: "Start" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.38, y: 4.75, w: 1.4, h: 0.55, fill: { color: "FFFFFF" }, rectRadius: 0.1, objectName: "Logo chip" });
  s.addImage({ path: LOGO, x: 0.5, y: 4.85, w: 1.15, h: 0.35, objectName: "Tablejoy logo" });
  s.addText("Voorstel voor", { x: 0.5, y: 1.2, w: 9, h: 0.4, fontSize: 16, color: P.accent, margin: 0, isTextBox: true });
  s.addText(cfg.group + " × Tablejoy", { x: 0.5, y: 1.6, w: 9, h: 1.2, fontFace: THEME.headFontFace, fontSize: 44, bold: true, color: "FFFFFF", margin: 0, isTextBox: true, fit: "shrink" });
  s.addText("Eén systeem voor al jullie zaken: reserveren, bestellen, keuken en kassa", { x: 0.5, y: 2.85, w: 8, h: 0.6, fontSize: 18, color: P.light, margin: 0, isTextBox: true });

  // 2 problem
  pres.addSection({ title: "Nu" });
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Nu" });
  title(s, "Nu: per zaak losse systemen");
  const now = [["Reserveren", "Een abonnement per vestiging, vaak met kosten per gast", fa.FaCalendarDays],
    ["Kassa", "Een apart systeem dat los staat van je reserveringen", fa.FaCashRegister],
    ["Online bestellen", "Een platform dat een percentage van elke bestelling neemt", fa.FaBagShopping]];
  for (let i = 0; i < 3; i++) {
    const x = 0.5 + i * 3.07;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.5, w: 2.85, h: 2.9, fill: { color: C.background2 }, rectRadius: 0.15, objectName: "Card " + (i + 1) });
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: 1.8, w: 0.7, h: 0.7, fill: { color: C.accent1 }, objectName: "Icon circle " + (i + 1) });
    s.addImage({ data: await icon(now[i][2], "FFFFFF"), x: x + 0.47, y: 1.97, w: 0.36, h: 0.36, objectName: "Icon " + (i + 1) });
    s.addText(now[i][0], { x: x + 0.3, y: 2.7, w: 2.3, h: 0.45, fontSize: 20, bold: true, color: C.text1, margin: 0, isTextBox: true });
    s.addText(now[i][1], { x: x + 0.3, y: 3.15, w: 2.3, h: 1.0, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true });
  }

  // 3 solution
  pres.addSection({ title: "Tablejoy" });
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Tablejoy" });
  title(s, "Met Tablejoy: alles in één");
  const one = [["Reserveren", "Widget op jullie eigen site, in jullie huisstijl", fa.FaCalendarCheck],
    ["Afhalen en bezorgen", "Vaste € 0,35 per bestelling, geen commissie", fa.FaMotorcycle],
    ["Keukenscherm", "Bestellingen direct en op volgorde in de keuken", fa.FaFire],
    ["Kassa", "Werkt met dezelfde gasten en dezelfde menukaart", fa.FaCreditCard]];
  for (let i = 0; i < 4; i++) {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.5 + col * 4.6, y = 1.45 + row * 1.6;
    s.addShape(pres.shapes.OVAL, { x, y, w: 0.75, h: 0.75, fill: { color: C.accent1 }, objectName: "Feature circle " + (i + 1) });
    s.addImage({ data: await icon(one[i][2], "FFFFFF"), x: x + 0.19, y: y + 0.19, w: 0.37, h: 0.37, objectName: "Feature icon " + (i + 1) });
    s.addText(one[i][0], { x: x + 0.95, y: y - 0.02, w: 3.4, h: 0.4, fontSize: 20, bold: true, color: C.text1, margin: 0, isTextBox: true });
    s.addText(one[i][1], { x: x + 0.95, y: y + 0.4, w: 3.4, h: 0.7, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true });
  }

  // 4 venues
  pres.addSection({ title: cfg.group });
  s = pres.addSlide({ masterName: "Content", sectionTitle: cfg.group });
  title(s, "Voor al jullie zaken");
  const v = cfg.venues.slice(0, 8);
  const cols = v.length > 4 ? 4 : v.length, rows = Math.ceil(v.length / cols);
  const cw = (9 - (cols - 1) * 0.3) / cols;
  v.forEach((name, i) => {
    const x = 0.5 + (i % cols) * (cw + 0.3), y = 1.45 + Math.floor(i / cols) * 1.25;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: cw, h: 1.0, fill: { color: i === 0 ? C.accent1 : C.background2 }, rectRadius: 0.12, objectName: "Venue " + (i + 1) });
    s.addText(name, { x: x + 0.2, y, w: cw - 0.4, h: 1.0, fontSize: 15, bold: true, color: i === 0 ? "FFFFFF" : C.text1, valign: "middle", margin: 0, isTextBox: true, fit: "shrink" });
  });
  s.addText("Elke zaak een eigen widget in jullie huisstijl, met plattegrond, gastenprofielen, wachtlijst en aanbetalingen.", { x: 0.5, y: 1.45 + rows * 1.25 + 0.05, w: 9, h: 0.6, fontSize: 14, color: C.text1, margin: 0, isTextBox: true });

  // 5 offer
  pres.addSection({ title: "Aanbod" });
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Aanbod" });
  title(s, "Ons aanbod voor " + cfg.group);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 1.45, w: 4.2, h: 3.2, fill: { color: C.accent1 }, rectRadius: 0.15, objectName: "Offer card" });
  s.addText("6", { x: 0.8, y: 1.6, w: 3.6, h: 1.6, fontFace: THEME.headFontFace, fontSize: 96, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
  s.addText("maanden gratis voor horecagroepen", { x: 0.8, y: 3.25, w: 3.6, h: 0.9, fontSize: 20, bold: true, color: "FFFFFF", margin: 0, valign: "top", isTextBox: true });
  const pts = ["Geen opstartkosten", "Daarna maandelijks opzegbaar", "Wij zetten reserveringen en gasten over", "Hulp van het team zelf, meestal binnen een werkdag"];
  s.addText(pts.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < pts.length - 1 } })),
    { x: 5.1, y: 1.6, w: 4.4, h: 2.9, fontSize: 16, color: C.text1, paraSpaceAfter: 12, valign: "top", isTextBox: true });

  // 6 next step
  pres.addSection({ title: "Volgende stap" });
  s = pres.addSlide({ masterName: "Dark", sectionTitle: "Volgende stap" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.38, y: 4.75, w: 1.4, h: 0.55, fill: { color: "FFFFFF" }, rectRadius: 0.1, objectName: "Logo chip" });
  s.addImage({ path: LOGO, x: 0.5, y: 4.85, w: 1.15, h: 0.35, objectName: "Tablejoy logo" });
  const head = cfg.timing === "jan" ? "In januari een halfuur kennismaken?" : "Een halfuur kennismaken?";
  const sub = cfg.timing === "jan" ? "We snappen dat het nu druk is. Na de feestdagen laten we graag zien hoe het werkt." : "We laten graag zien hoe het werkt voor jullie zaken.";
  s.addText(head, { x: 0.5, y: 1.2, w: 9, h: 1.0, fontFace: THEME.headFontFace, fontSize: 36, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
  s.addText(sub, { x: 0.5, y: 2.25, w: 8.5, h: 0.6, fontSize: 18, color: P.light, margin: 0, isTextBox: true });
  s.addText([{ text: "Mike van Pothoven", options: { bold: true, breakLine: true } }, { text: "06-30118801  ·  Mike@Tablejoy.app  ·  tablejoy.app" }],
    { x: 0.5, y: 3.2, w: 9, h: 0.8, fontSize: 16, color: "FFFFFF", margin: 0, isTextBox: true });

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
